#!/usr/bin/env python3
"""List or read Codex threads in an exact workspace via the local app server."""

import argparse
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import subprocess
import sys


@contextmanager
def app_server(cwd):
    with subprocess.Popen(
        ["codex", "app-server", "--listen", "stdio://"], cwd=cwd,
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, encoding="utf-8",
    ) as server:
        request_id = 0

        def send(message):
            print(json.dumps(message), file=server.stdin, flush=True)

        def request(method, params):
            nonlocal request_id
            request_id += 1
            send({"id": request_id, "method": method, "params": params})
            for line in server.stdout:
                event = json.loads(line)
                if event.get("id") == request_id:
                    if "error" in event:
                        raise ValueError(f"{method}: {event['error']['message']}")
                    return event["result"]
            raise ValueError(f"Codex app-server closed during {method}")

        try:
            request("initialize", {"clientInfo": {"name": "pstack-history", "version": "1"}})
            send({"method": "initialized"})
            yield request
        finally:
            if server.poll() is None:
                server.terminate()


def threads(request, cwd, cutoff=None, thread_id=None):
    for archived in (False, True):
        params = {"cwd": str(cwd), "archived": archived, "currentAccountOnly": True, "limit": 50}
        if thread_id:
            params["includedThreadIds"] = [thread_id]
        while True:
            page = request("thread/list", params)
            for thread in page["data"]:
                if Path(thread["cwd"]).resolve() != cwd:
                    continue
                if cutoff is None or thread["updatedAt"] >= cutoff:
                    yield thread
            if not page.get("nextCursor"):
                break
            params["cursor"] = page["nextCursor"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cwd", type=Path, default=Path.cwd())
    window = parser.add_mutually_exclusive_group()
    window.add_argument("--days", type=int, default=7)
    window.add_argument("--all", action="store_true", help="list the entire workspace history")
    parser.add_argument("--thread", help="read one thread, including its recorded turns")
    args = parser.parse_args()
    if args.days < 1:
        parser.error("--days must be positive")
    cwd = args.cwd.resolve(strict=True)
    cutoff = (datetime.now(timezone.utc) - timedelta(days=args.days)).timestamp()
    with app_server(cwd) as request:
        if args.thread:
            permitted = next((thread for thread in threads(request, cwd, thread_id=args.thread)
                              if thread["id"] == args.thread), None)
            if permitted is None:
                raise ValueError("thread not found in the selected workspace and account")
            thread = request("thread/read", {"threadId": args.thread, "includeTurns": True})["thread"]
            if Path(thread["cwd"]).resolve() != cwd:
                raise ValueError("thread workspace changed")
            print(json.dumps(thread, ensure_ascii=False))
        else:
            for thread in threads(request, cwd, cutoff=None if args.all else cutoff):
                fields = ("id", "name", "preview", "cwd", "updatedAt", "source")
                print(json.dumps({key: thread.get(key) for key in fields}, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        sys.exit(1)
