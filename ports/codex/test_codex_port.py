"""Acceptance tests using disposable source checkouts and consumer projects."""

from contextlib import redirect_stderr, redirect_stdout
import hashlib
import io
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest

import codex_port as port
from installation import RECEIPT
from port_files import File, load_json, tree_digest, write_json


PORT_DIR = Path(__file__).resolve().parent
PLAIN = "pstack/principle-boundary-discipline"
COMMENTS = "cursor-team-kit/get-pr-comments"
POTETO = "pstack/poteto-mode"
DEPENDENT = "pstack/fixture-dependent"
OTHER = "pstack/fixture-other"
HELPER = "plugins/cursor-team-kit/scripts/git-host.sh"


def relative_skill(skill):
    plugin, name = skill.split("/")
    return Path("plugins") / plugin / "skills" / name


def snapshot(root):
    return {p.relative_to(root).as_posix(): File.read(p) for p in root.rglob("*") if p.is_file()}


def git(root, *args):
    subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True)


class PortTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.workspace = Path(self.temp.name)
        self.root = self.workspace / "source"
        self.root.mkdir()
        self.project = self.workspace / "consumer"
        self.project.mkdir()
        self.skills = self.project / ".agents" / "skills"
        (self.root / port.PORT).mkdir(parents=True)
        git(self.root, "init", "-q")
        for skill in (PLAIN, COMMENTS):
            path = relative_skill(skill)
            target = self.root / path
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copytree(port.ROOT / path, target)
        (self.root / HELPER).parent.mkdir()
        shutil.copy2(port.ROOT / HELPER, self.root / HELPER)
        self.create_skill(DEPENDENT)
        self.create_skill(OTHER)
        entries = load_json(port.ROOT / port.MANIFEST)["skills"]
        manifest = {"schemaVersion": 1, "skills": {
            PLAIN: entries[PLAIN],
            COMMENTS: entries[COMMENTS],
            DEPENDENT: self.entry(DEPENDENT, requires=[COMMENTS]),
            OTHER: self.entry(OTHER, resources=[{"source": HELPER}]),
        }}
        self.write_manifest(manifest)
        rules = load_json(port.ROOT / port.RULES)
        write_json(self.root / port.RULES, {COMMENTS: rules[COMMENTS]})

    def create_skill(self, skill):
        path = self.root / relative_skill(skill)
        path.mkdir(parents=True)
        name = path.name
        (path / "SKILL.md").write_text(
            f"---\nname: {name}\ndescription: A fixture.\n---\n\nFixture body.\n",
            encoding="utf-8",
        )
        return path

    def entry(self, skill, **fields):
        entry = {"status": "passthrough", "name": skill.split("/")[1], "resources": [],
                 "requires": [], **fields}
        entry["reviewedDigest"] = tree_digest(
            port.read_inputs(self.root, skill, entry, port.discover(self.root)[skill]))
        return entry

    def write_manifest(self, manifest):
        write_json(self.root / port.MANIFEST, manifest)

    def command(self, *args, succeeds=True):
        stdout, stderr = io.StringIO(), io.StringIO()
        with redirect_stdout(stdout), redirect_stderr(stderr):
            result = port.main(list(map(str, args)), root=self.root)
        output = stdout.getvalue() + stderr.getvalue()
        self.assertEqual(result == 0, succeeds, output)
        return output

    def test_checked_out_manifest_and_support_table(self):
        manifest = port.load_manifest(port.ROOT)["skills"]
        discovery = port.discover(port.ROOT)
        self.assertEqual(set(manifest), set(discovery))
        guide = (port.ROOT / port.PORT / "README.md").read_text()
        with redirect_stdout(io.StringIO()) as stdout:
            self.assertEqual(port.main(["list"]), 0)
        rows = "\n".join(line for line in guide.splitlines() if line.startswith("| `$"))
        self.assertEqual(rows, stdout.getvalue().rstrip())

    def test_installed_poteto_routes_and_audits_worktrees(self):
        # Install the real port into an unrelated checkout, using only installed helpers.
        with redirect_stdout(io.StringIO()):
            self.assertEqual(port.main(["install", str(self.project)]), 0)
        installed = self.skills / "poteto-mode"
        source = port.ROOT / relative_skill(POTETO)
        playbooks = {path.name for path in (source / "playbooks").glob("*.md")}
        router = (installed / "SKILL.md").read_text()
        self.assertEqual(set(re.findall(r"\]\(playbooks/([^)]*)\)", router)), playbooks)
        for name in playbooks:
            playbook = (installed / "playbooks" / name).read_text()
            self.assertNotRegex(playbook, r"CLAUDE_PLUGIN_ROOT|~/\.claude|claude-opus|/loop")
        self.assertTrue(os.access(installed / "scripts/watch-pr/watch-pr", os.X_OK))

        if not shutil.which("jq"):
            return
        git(self.project, "init", "-q")
        git(self.project, "-c", "user.name=Fixture", "-c", "user.email=fixture@example.test",
            "commit", "--allow-empty", "-m", "fixture")
        git(self.project, "remote", "add", "origin", "https://gitlab.example.test/group/project.git")
        worktree = self.workspace / "worker checkout"
        git(self.project, "worktree", "add", "-b", "fixture-worker", str(worktree))
        fixtures = self.workspace / "bin"
        fixtures.mkdir()
        cli = fixtures / "glab"
        cli.write_text(
            "#!/bin/sh\n"
            '[ "$1 $2" = "mr list" ] || exit 2\n'
            "printf '%s\\n' "
            '\'[{"iid":7,"state":"opened","source_branch":"fixture-worker"}]\'\n'
        )
        cli.chmod(0o755)
        result = subprocess.run(
            ["bash", str(installed / "scripts/worktree-audit.sh"), "-b", "HEAD"],
            cwd=self.project, env={**os.environ, "PATH": f"{fixtures}{os.pathsep}{os.environ['PATH']}"},
            check=True, capture_output=True, text=True,
        )
        self.assertIn(f"\t#7/OPENED\tunknown\thold-open-pr\t{worktree.resolve()}\n", result.stdout)
        git(self.project, "worktree", "remove", str(worktree))

    def test_full_install_and_startup_hook(self):
        with redirect_stdout(io.StringIO()):
            self.assertEqual(port.main(["install", str(self.project)]), 0)
        manifest = port.load_manifest(port.ROOT)["skills"]
        self.assertEqual({skill.name for skill in self.skills.iterdir() if skill.is_dir()},
                         {entry["name"] for entry in manifest.values()})
        source_skills = port.discover(port.ROOT)
        for source_id, entry in manifest.items():
            path = next(path for path, relative in source_skills[source_id].items()
                        if relative == "SKILL.md")
            if "disable-model-invocation: true" in (port.ROOT / path).read_text():
                metadata = self.skills / entry["name"] / "agents/openai.yaml"
                self.assertIn("allow_implicit_invocation: false", metadata.read_text())

        config = json.loads(self.command("hook-config", self.project))
        hooks = config["hooks"]["SessionStart"]
        self.assertRegex("compact", hooks[0]["matcher"])
        command = shlex.split(hooks[0]["hooks"][0]["command"])
        helper = [sys.executable, command[1]]
        switches = ("PSTACK_DISABLE_SESSION_HOOK", "PSTACK_SESSION_HOOK_FILE",
                    "PSTACK_ENABLE_ARENA", "PSTACK_DISABLE_WORKTREES")
        env = {key: value for key, value in os.environ.items() if key not in switches}
        output = subprocess.check_output(helper, env=env, text=True)
        context = json.loads(output)["hookSpecificOutput"]["additionalContext"]
        self.assertIn("poteto-mode", context)
        self.assertIn("only on an explicit request", context)
        self.assertEqual(subprocess.check_output(helper, env={
            **env, "PSTACK_DISABLE_SESSION_HOOK": "1",
        }, text=True), "")
        custom = self.workspace / "custom-context.md"
        custom.write_text("Fixture routing.")
        output = subprocess.check_output(helper, env={
            **env, "PSTACK_SESSION_HOOK_FILE": str(custom), "PSTACK_ENABLE_ARENA": "1",
            "PSTACK_DISABLE_WORKTREES": "1",
        }, text=True)
        context = json.loads(output)["hookSpecificOutput"]["additionalContext"]
        self.assertTrue(context.startswith("Fixture routing."))
        self.assertIn("current checkout", context)
        self.assertNotIn("only on an explicit request", context)

    def test_canonical_digest_known_encoding(self):
        content_hash = hashlib.sha256(b"hello\x00").hexdigest()
        encoding = f'[["a","{content_hash}",1],["z","{content_hash}",64]]'.encode("ascii")
        files = {"z": File(b"hello\x00", 0o100), "a": File(b"hello\x00", 0o001)}
        self.assertEqual(tree_digest(files), hashlib.sha256(encoding).hexdigest())

    def test_discovery_add_remove_rename(self):
        manifest_before = (self.root / port.MANIFEST).read_bytes()
        added = "pstack/new-skill"
        path = self.create_skill(added)
        self.assertIn(f"added: {added}", self.command("check", succeeds=False))
        path.rename(path.with_name("renamed-skill"))
        target = self.root / relative_skill(DEPENDENT)
        target.rename(target.with_name("moved-dependent"))
        output = self.command("check", succeeds=False)
        self.assertIn("added: pstack/renamed-skill", output)
        self.assertIn("added: pstack/moved-dependent", output)
        self.assertIn(f"removed: {DEPENDENT}", output)
        self.assertEqual((self.root / port.MANIFEST).read_bytes(), manifest_before)

    def test_nested_files_mode_and_unrelated_digest(self):
        reference = self.root / relative_skill(PLAIN) / "references" / "nested" / "guide.md"
        reference.parent.mkdir(parents=True)
        reference.write_text("initial")
        self.assertEqual(self.command("check", succeeds=False).count("changed:"), 1)
        manifest_before = load_json(self.root / port.MANIFEST)
        self.command("accept", PLAIN)
        manifest_after = load_json(self.root / port.MANIFEST)
        self.assertEqual({s for s in manifest_before["skills"]
                          if manifest_before["skills"][s] != manifest_after["skills"][s]}, {PLAIN})
        self.command("check")
        reference.write_text("edited")
        self.assertIn(f"changed: {PLAIN}", self.command("check", succeeds=False))
        self.command("accept", PLAIN)
        reference.chmod(0o755)
        self.assertIn(f"changed: {PLAIN}", self.command("check", succeeds=False))
        self.command("accept", PLAIN)
        mtime = reference.stat().st_mtime
        os.utime(reference, (mtime + 1, mtime + 1))
        self.command("check")
        reference.unlink()
        self.assertIn(f"changed: {PLAIN}", self.command("check", succeeds=False))

    def test_shared_helper_reports_consumers_and_dependents(self):
        helper = self.root / HELPER
        helper.write_bytes(helper.read_bytes() + b"\n# fixture change\n")
        output = self.command("check", succeeds=False)
        self.assertIn(f"changed: {COMMENTS}", output)
        self.assertIn(f"changed: {OTHER}", output)
        self.assertIn(f"affected dependent: {DEPENDENT}", output)
        self.assertNotIn(PLAIN, output)
        helper.unlink()
        self.assertIn("missing or non-regular source file", self.command("build", succeeds=False))

    def test_upstream_sync_portable_and_stale_rule(self):
        self.command("build")
        self.command("install", self.project)
        installed = snapshot(self.skills)
        manifest_before = (self.root / port.MANIFEST).read_bytes()
        portable = self.root / relative_skill(PLAIN) / "SKILL.md"
        portable.write_bytes(portable.read_bytes() + b"\nA portable paragraph from upstream.\n")
        edited_sources = snapshot(self.root / "plugins")
        self.command("install", self.project, succeeds=False)
        self.assertEqual(snapshot(self.root / "plugins"), edited_sources)
        self.assertEqual(snapshot(self.skills), installed)
        self.assertEqual((self.root / port.MANIFEST).read_bytes(), manifest_before)
        self.command("accept", PLAIN)
        self.command("install", self.project)
        self.assertEqual((self.skills / portable.parent.name / "SKILL.md").read_bytes(),
                         portable.read_bytes())
        installed = snapshot(self.skills)
        built = snapshot(self.root / port.OUTPUT)

        adapted = self.root / relative_skill(COMMENTS) / "SKILL.md"
        adapted.write_bytes(adapted.read_bytes().replace(b"Detect the git host CLI",
                                                        b"Resolve the git host CLI"))
        self.command("accept", COMMENTS)
        self.command("check")
        edited_sources = snapshot(self.root / "plugins")
        manifest_after = (self.root / port.MANIFEST).read_bytes()
        failure = self.command("build", succeeds=False)
        for required in (COMMENTS, "SKILL.md", "installed-host-helper", "exactly once"):
            self.assertIn(required, failure)
        self.command("install", self.project, succeeds=False)
        self.assertEqual(snapshot(self.root / port.OUTPUT), built)
        self.assertEqual(snapshot(self.skills), installed)
        self.assertEqual(snapshot(self.root / "plugins"), edited_sources)
        self.assertEqual((self.root / port.MANIFEST).read_bytes(), manifest_after)
        rules = load_json(self.root / port.RULES)
        rule = rules[COMMENTS][0]
        rule["before"] = rule["before"].replace("Detect", "Resolve")
        write_json(self.root / port.RULES, rules)
        self.command("build")
        self.command("install", self.project)

        # A duplicate source block is ambiguous even after review.
        adapted.write_bytes(adapted.read_bytes() + rule["before"].encode("utf-8"))
        self.command("accept", COMMENTS)
        self.assertIn("exactly once", self.command("build", succeeds=False))

    def test_build_deterministic_and_inventory(self):
        reference = self.root / relative_skill(PLAIN) / "script"
        reference.write_text("exit 0\n")
        reference.chmod(0o751)
        self.command("accept", PLAIN)
        self.command("build")
        output = self.root / port.OUTPUT
        first = snapshot(output)
        self.command("build")
        self.assertEqual(snapshot(output), first)
        inventory = load_json(output / "inventory.json")["skills"]
        self.assertEqual({row["sourceId"] for row in inventory}, {PLAIN, COMMENTS, OTHER, DEPENDENT})
        for row in inventory:
            self.assertEqual(row["outputHash"], tree_digest(snapshot(output / "skills" / row["name"])))
        self.command("install", self.project)
        source = self.root / relative_skill(PLAIN)
        self.assertEqual(snapshot(source), snapshot(self.skills / source.name))

    def test_validation_prevents_publication(self):
        original = load_json(self.root / port.MANIFEST)
        for field, value, evidence in [
            ("status", "mystery", "unknown status"),
            ("requires", ["pstack/absent"], "missing dependency"),
            ("name", original["skills"][PLAIN]["name"], "install-name collision"),
            ("resources", [{"source": "../SKILL.md"}], "unsafe relative path"),
            ("resources", [{"source": HELPER, "destination": "SKILL.md"}], "output path collision"),
            ("resources", [{"source": HELPER, "destination": "SKILL.md/script"}], "output path collision"),
        ]:
            with self.subTest(field=field, value=value):
                manifest = load_json(self.root / port.MANIFEST)
                manifest["skills"][COMMENTS][field] = value
                self.write_manifest(manifest)
                self.assertIn(evidence, self.command("build", succeeds=False))
                self.assertFalse((self.root / port.OUTPUT).exists())
                self.write_manifest(original)
        manifest = load_json(self.root / port.MANIFEST)
        manifest["skills"][COMMENTS].update(
            status="deferred", reason="Fixture deferral.", enableWhen="Resolve the fixture.",
            resources=[])
        self.write_manifest(manifest)
        self.assertIn("is deferred", self.command("check", succeeds=False))
        manifest_file = self.root / port.MANIFEST
        manifest_file.write_text('{"schemaVersion":1,"skills":{"x":{},"x":{}}}')
        self.assertIn("duplicate JSON key", self.command("check", succeeds=False))

    def test_concurrent_install_and_clean_uninstall(self):
        command = [
            sys.executable, "-c",
            "import sys; from pathlib import Path; import codex_port; "
            "sys.exit(codex_port.main(['install', sys.argv[2]], root=Path(sys.argv[1])))",
            str(self.root), str(self.project),
        ]
        with subprocess.Popen(command, cwd=PORT_DIR, stdout=subprocess.PIPE,
                              stderr=subprocess.STDOUT) as first:
            with subprocess.Popen(command, cwd=PORT_DIR, stdout=subprocess.PIPE,
                                  stderr=subprocess.STDOUT) as second:
                results = [process.communicate(timeout=10)[0].decode()
                           for process in (first, second)]
                self.assertEqual((first.returncode, second.returncode), (0, 0), results)
        self.assertEqual(sum("up to date" in result for result in results), 1, results)
        self.command("uninstall", self.project)
        self.assertEqual(list(self.skills.iterdir()), [])
        self.assertIn("No Codex port installation", self.command("uninstall", self.project))

    def test_preflight_reinstall_retire_and_uninstall_with_edits(self):
        unrelated = self.skills / "get-pr-comments" / "SKILL.md"
        unrelated.parent.mkdir(parents=True)
        unrelated.write_text("user skill")
        self.assertIn("unrelated skill", self.command("install", self.project, succeeds=False))
        self.assertEqual(snapshot(self.skills), {"get-pr-comments/SKILL.md": File(b"user skill", 0)})
        other = unrelated.parent.with_name("user-skill")
        unrelated.parent.rename(other)

        self.command("install", self.project)
        inode = (self.skills / RECEIPT).stat().st_ino
        self.assertIn("up to date", self.command("install", self.project))
        self.assertEqual((self.skills / RECEIPT).stat().st_ino, inode)
        note = self.skills / "fixture-other" / "user-note"
        note.write_text("keep this")

        manifest = load_json(self.root / port.MANIFEST)
        del manifest["skills"][OTHER]
        shutil.rmtree(self.root / relative_skill(OTHER))
        self.write_manifest(manifest)
        self.command("install", self.project)
        self.assertFalse((note.parent / "SKILL.md").exists())
        self.assertEqual(note.read_text(), "keep this")

        modified = self.skills / "get-pr-comments" / "SKILL.md"
        modified.write_text("user edit")
        self.assertIn("locally modified", self.command("install", self.project, succeeds=False))
        self.assertIn("preserved locally modified", self.command("uninstall", self.project, succeeds=False))
        self.assertEqual(snapshot(self.skills), {
            RECEIPT: File.read(self.skills / RECEIPT),
            "get-pr-comments/SKILL.md": File(b"user edit", 0),
            "fixture-other/user-note": File(b"keep this", 0),
            "user-skill/SKILL.md": File(b"user skill", 0),
        })

    def test_interrupted_upgrade_keeps_old_tree_and_can_retry(self):
        self.command("install", self.project)
        old = snapshot(self.skills)
        portable = self.root / relative_skill(PLAIN) / "SKILL.md"
        portable.write_bytes(portable.read_bytes() + b"\nChanged after review.\n")
        self.command("accept", PLAIN)
        # Kill the actual installer process at the publishing boundary, after it staged the update.
        killed = subprocess.run([
            sys.executable, "-c",
            "import os, signal, sys; from pathlib import Path; import codex_port, installation; "
            "installation.publish = lambda *_: os.kill(os.getpid(), signal.SIGKILL); "
            "sys.exit(codex_port.main(['install', sys.argv[2]], root=Path(sys.argv[1])))",
            str(self.root), str(self.project),
        ], cwd=PORT_DIR, capture_output=True, check=False)
        self.assertEqual(killed.returncode, -9, killed.stderr.decode())
        self.assertEqual(snapshot(self.skills), old)
        self.command("install", self.project)
        self.assertEqual((self.skills / portable.parent.name / "SKILL.md").read_bytes(),
                         portable.read_bytes())

    def test_installed_comments_commands_use_both_fixture_remotes(self):
        self.command("install", self.project)
        # Remove the fixture source checkout before running any installed commands.
        helper = File.read(self.root / HELPER)
        shutil.rmtree(self.root)
        git(self.project, "init", "-q")
        git(self.project, "remote", "add", "origin", "https://github.com/fixture/review.git")
        skill = self.skills / "get-pr-comments"
        instructions = (skill / "SKILL.md").read_text()
        self.assertNotIn("CLAUDE_PLUGIN_ROOT", instructions)
        self.assertEqual(File.read(skill / "scripts/git-host.sh"), helper)
        shell_blocks = re.findall(r"```bash\n(.*?)```", instructions, re.S)
        self.assertEqual(len(shell_blocks), 3)
        commands = "\n".join(shell_blocks).replace("{owner}", "fixture").replace(
            "{repo}", "review").replace("<PR>", "42").replace("<MR>", "42")
        bin_dir = self.workspace / "bin"
        bin_dir.mkdir()
        for host, cli, calls in (
            ("github.com", "gh", ["pr view --json number,title,url,state",
                                  "api repos/fixture/review/pulls/42/comments",
                                  "pr view 42 --json comments"]),
            ("gitlab.example", "glab", ["mr view", "api projects/:id/merge_requests/42/discussions"]),
        ):
            stub = bin_dir / cli
            stub.write_text(
                '#!/usr/bin/env bash\nset -eu\n'
                'test "$(git remote get-url origin)" = "$FIXTURE_REMOTE"\n'
                'printf "%s %s\\n" "${0##*/}" "$*"\n'
            )
            stub.chmod(0o755)
            remote = f"https://{host}/fixture/review.git"
            git(self.project, "remote", "set-url", "origin", remote)
            env = {**os.environ, "SKILL_DIR": str(skill), "CLAUDE_PLUGIN_ROOT": "/unavailable",
                   "FIXTURE_REMOTE": remote, "PATH": f"{bin_dir}:/usr/bin:/bin"}
            output = subprocess.run(["bash", "-eu", "-c", commands], cwd=self.project, env=env,
                                    capture_output=True, text=True, check=True)
            self.assertEqual(output.stdout.splitlines(), [f"{cli} {call}" for call in calls])


if __name__ == "__main__":
    unittest.main()
