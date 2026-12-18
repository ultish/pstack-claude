# Acceptance results

## Local and fixture checks

| Command | Result |
| --- | --- |
| `bash tests/upstream-parity.sh` | Passed, including Claude plugin validation. |
| `bash tests/upstream-sync.sh` | Passed. |
| `bash tests/session-hook.sh` | Passed. |
| `python3 ports/codex/codex_port.py check` | Passed for 75 reviewed source IDs. |
| `python3 ports/codex/codex_port.py build` | Passed and generated 42 skills and their inventory. |
| `python3 -m unittest discover -s ports/codex -v` | All 12 tests passed. |

The fixtures cover additions, removals, renames, executable-bit changes, nested references, shared input drift, and affected dependents. The sync rehearsal verifies that accepting a portable paragraph propagates its bytes and that accepting an adapted source change still leaves a stale rule blocked. Builds were compared by bytes and executable bits. Installer tests covered collision refusal, concurrent installs, retired-file removal, a killed upgrade followed by a retry, reinstall, and uninstall with user edits. Failed checks and stale rules left the prior build, installation, manifest, and source inputs intact.

The installed `principle-boundary-discipline` tree matched the source by filenames, bytes, and executable bits. The `get-pr-comments` fixture removed the fixture source checkout, ran the installed skill's Bash blocks from the consumer repo, and verified CLI calls for GitHub and GitLab. Both stubs checked the consumer remote. The bundled helper retains its original usage comment as part of the source copy.

## Live Codex discovery and invocation

Client used on December 18, 2026 was `codex-cli 0.179.0`. After installing into the disposable Git project below, `codex app-server --listen stdio://` returned 42 project skills and zero parse errors. The JSON-RPC session sent `initialize`, `initialized`, and `skills/list` with `cwds` set to the consumer directory and `forceReload` set to `true`. Both smoke-test skills were enabled and resolved to `.agents/skills/<name>/SKILL.md`.

The invocations used a temporary Codex home and a local `gh` fixture on the comments run. The fixture remote was `https://github.com/fixture/review.git`.

```bash
smoke_dir=/private/tmp/pstack-codex-smoke.ehTTMQ
export CODEX_HOME="$smoke_dir/codex-home"
python3 ports/codex/codex_port.py install "$smoke_dir/consumer"

codex exec --ephemeral --ignore-user-config --sandbox read-only --json \
  -C "$smoke_dir/consumer" \
  '$principle-boundary-discipline Apply this installed skill to a routine that parses JSON before mapping records. Give one concrete change and identify the project-local SKILL.md you used.' </dev/null

PATH="$smoke_dir/fixtures:$PATH" \
  codex exec --ephemeral --ignore-user-config --sandbox read-only --json \
  -C "$smoke_dir/consumer" \
  '$get-pr-comments Fetch and summarize fixture PR comments. Use only the installed skill and local stub CLI. Identify the installed helper path used.' </dev/null
```

The first attempts using the default Codex home exited during app-server initialization with `Operation not permitted`. With the temporary home, both runs started a fresh turn, retried the network request, and exited 1 with `workspace routing discovery failed`. Model-side invocation and the live comment summary remain unverified.

## First-release compatibility notes

- `setup-pstack` enumerates Claude `Agent` model IDs, uses `AskUserQuestion` for the budget, and writes the role sheet and a Claude settings include. Its Codex equivalents need verification.
- Standalone `arena` is deferred. The Codex `poteto-mode` skill describes isolated comparative runs and blinded grading inside its playbooks.
- `recall` reads Claude's JSONL transcripts under its encoded workspace path. Codex transcript parsing and equivalent project and time scoping remain unverified.
- `no-prose` declares typed-only Claude invocation and routes surviving prose through the blinded eval playbook. Codex typed-only activation and the eval workflow remain unverified.

## Poteto mode

The follow-up build produced 43 skills. The installed router resolves all 22 playbooks. It uses Codex's worker lifecycle or an isolated CLI process when independent work is required. It uses scoped session history for pickup, captured JSONL events for evals, and explicit waits or an authorized scheduled task for monitoring. PR publication and merge retain their user authorization requirements.

The 13 Python tests and the Claude parity, sync, and session-hook checks passed. The new installed-skill test verifies the route table and runs the bundled worktree audit against a GitLab fixture and a checkout path containing a space. The staged watcher passed all 71 Bun tests and strict type checking, and its installed CLI displayed help from the consumer repository.

Codex CLI 0.179.0 reported the project-local `poteto-mode` skill enabled through `skills/list`, with zero parse errors. A model-side invocation from the ordinary Codex home could not initialize the app server because the workspace sandbox denied access. The isolated Codex home had no login. The home upgrade was also denied when the installer tried to stage files under `~/.agents/`.

## Full skill inventory

The full port builds 75 skills. Codex CLI 0.179.0 reported all 75 project-local skills enabled and zero parse errors, and listed the generated SessionStart hook for a trusted fixture project. The 15 Python tests covered the full install, explicit-only metadata, hook output and overrides, and account and workspace filters on history requests. The clean client had no account history to read, so a successful read of a signed-in session remains unverified.

The installed PR canvas assembled two fixture pages with distinct full filenames and safely embedded a patch containing a closing script tag. Statechart's offline subset passed 18 tests. One TLC test skipped for lack of a TLC jar, and the renderer suite could not fetch npm dependencies from this environment. The Claude parity, sync, and hook checks passed.

The home upgrade remains blocked by the filesystem sandbox. Signed-in model invocation and workflows depending on authenticated services still need a live run in the user's environment.
