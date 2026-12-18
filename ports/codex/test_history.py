"""Check the history adapter's workspace and account boundary."""

import importlib.util
from pathlib import Path
import tempfile
import unittest


resource = Path(__file__).resolve().parent / "resources/history.py"
spec = importlib.util.spec_from_file_location("codex_history", resource)
history = importlib.util.module_from_spec(spec)
spec.loader.exec_module(history)


class HistoryTests(unittest.TestCase):
    def test_history_is_scoped_before_selecting_threads(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp).resolve()
            workspace = base / "app"
            elsewhere = base / "app-copy"
            requests = []

            def request(method, params):
                self.assertEqual(method, "thread/list")
                self.assertEqual(params["cwd"], str(workspace))
                self.assertTrue(params["currentAccountOnly"])
                requests.append(params.copy())
                if params["archived"]:
                    return {"data": [{"id": "archived", "cwd": str(workspace), "updatedAt": 80}]}
                if params.get("cursor") == "next":
                    return {"data": [{"id": "older", "cwd": str(workspace), "updatedAt": 30}]}
                return {
                    "data": [
                        {"id": "active", "cwd": str(workspace), "updatedAt": 100},
                        {"id": "unrelated", "cwd": str(elsewhere), "updatedAt": 100},
                    ],
                    "nextCursor": "next",
                }

            results = list(history.threads(request, workspace, cutoff=60))
            self.assertEqual([row["id"] for row in results], ["active", "archived"])
            self.assertEqual(len(requests), 3)
            requests.clear()
            list(history.threads(request, workspace, thread_id="active"))
            self.assertTrue(all(params["includedThreadIds"] == ["active"] for params in requests))
