#!/usr/bin/env python3
"""Check, build, and install the Codex port from the local Claude plugins."""

import argparse
from collections import defaultdict
import os
from pathlib import Path, PurePosixPath
import posixpath
import re
import shlex
import subprocess
import sys
import tempfile

from installation import install, locked, publish, uninstall
from port_files import (
    DIGEST, NAME, File, checked_file, json_bytes, load_json, safe_path, tree_digest, validate_paths,
    write_json,
)


ROOT = Path(__file__).resolve().parents[2]
PORT = Path("ports/codex")
MANIFEST = PORT / "compatibility.json"
RULES = PORT / "rules.json"
OUTPUT = PORT / "dist"


def discover(root):
    # Include new, unignored local inputs and tracked files even if now ignored.
    # Read their working-tree bytes and modes, independent of the Git index.
    result = subprocess.run(
        ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard", "--", "plugins/"],
        cwd=root, check=True, stdout=subprocess.PIPE,
    )
    candidates = defaultdict(dict)
    for raw in sorted(set(result.stdout.split(b"\0")) - {b""}):
        path = os.fsdecode(raw)
        parts = PurePosixPath(path).parts
        if len(parts) < 5 or parts[0] != "plugins" or parts[2] != "skills":
            continue
        full_path = root / path
        if not full_path.exists() and not full_path.is_symlink():
            continue
        skill = f"{parts[1]}/{parts[3]}"
        candidates[skill][path] = "/".join(parts[4:])
    return {skill: paths for skill, paths in candidates.items() if "SKILL.md" in paths.values()}


def require_text(value, label):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label} must be nonempty text")


def validate_entry(skill, entry):
    if not re.fullmatch(fr"{NAME}/{NAME}", skill):
        raise ValueError(f"invalid skill ID: {skill}")
    if not isinstance(entry, dict):
        raise ValueError(f"{skill}: expected an object")
    status = entry.get("status")
    if status not in ("passthrough", "adapted", "deferred"):
        raise ValueError(f"{skill}: unknown status {status!r}")
    for field, pattern in (("name", NAME), ("reviewedDigest", DIGEST)):
        if not isinstance(entry.get(field), str) or not re.fullmatch(pattern, entry[field]):
            raise ValueError(f"{skill}: invalid {field}")
    for field in ("resources", "requires"):
        if not isinstance(entry.get(field), list):
            raise ValueError(f"{skill}: {field} must be a list")
    if any(not isinstance(dep, str) for dep in entry["requires"]):
        raise ValueError(f"{skill}: dependency IDs must be strings")
    if len(set(entry["requires"])) != len(entry["requires"]):
        raise ValueError(f"{skill}: duplicate dependency")
    if status == "deferred":
        require_text(entry.get("reason"), f"{skill} reason")
        require_text(entry.get("enableWhen"), f"{skill} enabling condition")
    sources = set()
    for resource in entry["resources"]:
        if not isinstance(resource, dict) or "source" not in resource:
            raise ValueError(f"{skill}: expected a resource with a source")
        source = safe_path(resource["source"]).as_posix()
        plugin, directory = skill.split("/")
        if source.startswith(f"plugins/{plugin}/skills/{directory}/") or source in sources:
            raise ValueError(f"{skill}: resource must be a distinct external input: {source}")
        sources.add(source)
        if "destination" in resource:
            if status != "adapted":
                raise ValueError(f"{skill}: bundled resources require adapted status")
            safe_path(resource["destination"])


def load_manifest(root):
    manifest = load_json(root / MANIFEST)
    if (not isinstance(manifest, dict) or type(manifest.get("schemaVersion")) is not int
            or manifest["schemaVersion"] != 1 or not isinstance(manifest.get("skills"), dict)):
        raise ValueError("expected a compatibility manifest with schemaVersion 1 and a skills object")
    entries = manifest["skills"]
    names = {}
    for skill, entry in entries.items():
        validate_entry(skill, entry)
        if entry["status"] != "deferred":
            name = entry["name"]
            if name in names:
                raise ValueError(f"install-name collision: {name} ({names[name]}, {skill})")
            names[name] = skill
    for skill, entry in entries.items():
        for dep in entry["requires"]:
            if dep not in entries:
                raise ValueError(f"{skill}: missing dependency {dep}")
            if entry["status"] != "deferred" and entries[dep].get("status") == "deferred":
                raise ValueError(f"{skill}: required skill {dep} is deferred")
    return manifest


def skill_name(file, label):
    match = re.match(r"\A---\r?\n(.*?)\r?\n---(?:\r?\n|$)", file.data.decode("utf-8"), re.S)
    if match:
        names = re.findall(r"^name:[ \t]*([^\r\n]+)", match[1], re.M)
        descriptions = re.findall(r"^description:[ \t]*([^\r\n]+)", match[1], re.M)
        if len(names) == 1 and len(descriptions) == 1 and descriptions[0].strip():
            name = names[0].strip().strip("\"'")
            if re.fullmatch(NAME, name):
                return name
    raise ValueError(f"{label}: invalid SKILL.md frontmatter name or description")


def read_inputs(root, skill, entry, paths):
    try:
        files = {path: File.read(checked_file(root, path)) for path in paths}
        for resource in entry["resources"]:
            path = resource["source"]
            files[path] = File.read(checked_file(root, path))
        return files
    except (ValueError, OSError) as exc:
        raise ValueError(f"{skill}: {exc}") from exc


def check(entries, discovery, inputs, invalid):
    current = set(discovery)
    recorded = set(entries)
    added = current - recorded
    removed = recorded - current
    changed = {skill for skill, files in inputs.items()
               if tree_digest(files) != entries[skill]["reviewedDigest"]}
    for label, skills in (("added", added), ("removed", removed), ("changed", changed)):
        for skill in sorted(skills):
            print(f"{label}: {skill}")
    for error in invalid.values():
        print(f"invalid source: {error}")
    drift = added | removed | changed | invalid.keys()
    if drift:
        affected = set(drift)
        while True:
            dependents = {skill for skill, entry in entries.items()
                          if affected.intersection(entry["requires"])} - affected
            if not dependents:
                break
            affected.update(dependents)
        for skill in sorted(affected - drift):
            print(f"affected dependent: {skill}")
        raise ValueError("unresolved Codex compatibility changes")
    print(f"Compatibility check passed for {len(entries)} skills.")


def load_rules(root, entries):
    rules = load_json(root / RULES)
    if not isinstance(rules, dict):
        raise ValueError("expected an object of adaptation rules keyed by skill ID")
    for skill, steps in rules.items():
        if skill not in entries or entries[skill]["status"] != "adapted":
            raise ValueError(f"{skill}: rules require an adapted skill")
        if not isinstance(steps, list):
            raise ValueError(f"{skill}: expected an ordered list of rules")
        seen = set()
        for step in steps:
            if not isinstance(step, dict) or set(step) != {"id", "path", "before", "after"}:
                raise ValueError(f"{skill}: expected rule id, path, before and after")
            require_text(step["id"], f"{skill} rule ID")
            if step["id"] in seen:
                raise ValueError(f"{skill}: duplicate rule {step['id']}")
            seen.add(step["id"])
            safe_path(step["path"])
            require_text(step["before"], f"{skill} rule {step['id']} source passage")
            if not isinstance(step["after"], str) or step["before"] == step["after"]:
                raise ValueError(f"{skill}: invalid replacement in rule {step['id']}")
    return rules


def render(entries, discovery, inputs, rules):
    rendered = {}
    inventory = []
    for skill, entry in sorted(entries.items()):
        if entry["status"] == "deferred":
            continue
        name = entry["name"]
        files = {relative: inputs[skill][source] for source, relative in discovery[skill].items()}
        original_name = skill_name(files["SKILL.md"], skill)
        if name != original_name and entry["status"] == "passthrough":
            raise ValueError(f"{skill}: a passthrough skill must keep its frontmatter name")
        for resource in entry["resources"]:
            if "destination" in resource:
                dest = resource["destination"]
                if dest in files:
                    raise ValueError(f"{skill}: output path collision at {dest}")
                files[dest] = inputs[skill][resource["source"]]
        validate_paths(files)
        for step in rules.get(skill, []):
            path = step["path"]
            file = files.get(path)
            before = step["before"].encode("utf-8")
            # Count overlapping occurrences as well.
            first = -1 if file is None else file.data.find(before)
            if first < 0 or file.data.find(before, first + 1) >= 0:
                raise ValueError(f"{skill}: {path}: rule {step['id']} must match exactly once")
            files[path] = File(file.data.replace(before, step["after"].encode("utf-8"), 1),
                               file.executable)
        if skill_name(files["SKILL.md"], skill) != name:
            raise ValueError(f"{skill}: generated frontmatter name must match {name}")
        rendered[name] = files
        inventory.append({"name": name, "sourceId": skill, "outputHash": tree_digest(files)})
    validate_links(entries, rendered)
    return rendered, inventory


def validate_links(entries, rendered):
    ids = {entry["name"]: skill for skill, entry in entries.items()
           if entry["status"] != "deferred"}
    files = {f"{name}/{path}" for name, tree in rendered.items() for path in tree}
    # Check relative Markdown file links. Cross-skill links must declare a dependency.
    link = re.compile(r"\]\((?![a-zA-Z][a-zA-Z0-9+.-]*:|[/#])([^\s()#]+)(?:#[^\s()]+)?\)")
    for name, tree in rendered.items():
        source_id = ids[name]
        for path, file in tree.items():
            if not path.endswith(".md"):
                continue
            for reference in link.findall(file.data.decode("utf-8")):
                dest = posixpath.normpath(posixpath.join(name, posixpath.dirname(path), reference))
                if dest not in files and not any(item.startswith(dest + "/") for item in files):
                    raise ValueError(f"{source_id}: {path}: broken link {reference}")
                other = ids.get(dest.split("/", 1)[0])
                if other != source_id and other not in entries[source_id]["requires"]:
                    raise ValueError(f"{source_id}: {path}: link {reference} requires {other}")


def build(root, rendered, inventory):
    output = root / OUTPUT
    with locked(output.parent / ".build.lock"):
        with tempfile.TemporaryDirectory(dir=output.parent, prefix=".build-") as temp:
            stage = Path(temp) / "dist"
            stage.mkdir(mode=0o755)
            for name, files in rendered.items():
                for relative, file in sorted(files.items()):
                    file.write(stage / "skills" / name / relative)
            (stage / "skills").mkdir(exist_ok=True)
            write_json(stage / "inventory.json", {"schemaVersion": 1, "skills": inventory})
            publish(stage, output)
    print(f"Built {len(inventory)} skills in {output}.")


def main(argv=None, root=ROOT):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("check", help="report unresolved compatibility changes")
    accept = commands.add_parser("accept", help="record reviewed digests for selected IDs")
    accept.add_argument("ids", nargs="+")
    commands.add_parser("list", help="print the support list from the manifest")
    commands.add_parser("build", help=f"build the checked-out sources into {OUTPUT}")
    hook_config = commands.add_parser("hook-config", help="print the optional Codex SessionStart config")
    hook_config.add_argument("project", type=Path, help="project or home where the skills are installed")
    for command in ("install", "uninstall"):
        action = commands.add_parser(command)
        action.add_argument("project", type=Path, help="existing consumer project directory")
    args = parser.parse_args(argv)
    try:
        if args.command == "uninstall":
            return uninstall(args.project)
        if args.command == "hook-config":
            hook = args.project.resolve() / ".agents/skills/poteto-mode/hooks/session-start.py"
            if not hook.is_file():
                raise ValueError(f"install poteto-mode first: {hook}")
            command = f"python3 {shlex.quote(str(hook))}"
            print(json_bytes({"hooks": {"SessionStart": [{
                "matcher": "^(startup|clear|compact)$",
                "hooks": [{"type": "command", "command": command, "timeout": 10}],
            }]}}, pretty=True).decode("ascii"))
            return 0
        manifest = load_manifest(root)
        entries = manifest["skills"]
        if args.command == "list":
            for skill, entry in sorted(entries.items()):
                if entry["status"] != "deferred":
                    print(f"| `${entry['name']}` | `{skill}` | {entry['status']} |")
            return 0
        discovery = discover(root)
        if args.command == "accept":
            for skill in sorted(set(args.ids)):
                if skill not in entries or skill not in discovery:
                    raise ValueError(f"{skill}: expected a discovered ID already in the manifest")
                entries[skill]["reviewedDigest"] = tree_digest(
                    read_inputs(root, skill, entries[skill], discovery[skill]))
            write_json(root / MANIFEST, manifest)
            return 0
        inputs = {}
        invalid = {}
        for skill in sorted(entries.keys() & discovery.keys()):
            try:
                inputs[skill] = read_inputs(root, skill, entries[skill], discovery[skill])
            except ValueError as exc:
                invalid[skill] = exc
        check(entries, discovery, inputs, invalid)
        rules = load_rules(root, entries)
        if args.command != "check":
            rendered, inventory = render(entries, discovery, inputs, rules)
            if args.command == "build":
                build(root, rendered, inventory)
            else:
                install(args.project, rendered)
        return 0
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
