# Adding Codex support to pstack-claude

Keep the two native Claude Code plugins as the maintained port. Generate Codex skills from that port with a small adapter owned by this repo. An upstream improvement then has one route into both editions, and a Claude-specific fix can still land in the file a Claude user actually runs.

## Preserve the upstream workflow

The upstream is Cursor’s `cursor/plugins`. This repo already translates its `pstack/` and `cursor-team-kit/` directories into `plugins/pstack/` and `plugins/cursor-team-kit/`. The baseline in `docs/upstream-sync.md` is a comparison point, currently `ab87fbc2`, with local decisions such as GitLab support. Continue that documented comparison and porting process. A direct Git merge would miss those translation decisions.

Keep Codex rules, tests, and installation logic under a new `ports/codex/` directory. Build from the local Claude tree after an upstream sync. Keep generated bundles out of source control and record the fork commit used to build each release. This lets maintainers reproduce a Codex issue even when two fork revisions share an upstream comparison point.

## Build a small end-to-end slice

1. Inventory the 59 pstack and 16 cursor-team-kit skills by plugin and skill name. Give each an explicit disposition in a Codex manifest — copy, adapt, or defer with a reason. Include reachable playbooks, agents, references, scripts, and cross-plugin calls. Have the build report new, renamed, or deleted skills for review.
2. Start with `principle-boundary-discipline` as a direct copy and `get-pr-comments` as the first adapted skill. The latter invokes `$CLAUDE_PLUGIN_ROOT/scripts/git-host.sh`. Bundle the existing helper inside the generated skill and generate instructions to resolve it from the installed skill directory. Preserve its GitHub and GitLab branches. Running from the user's repository must still detect that repository's remote.
3. Build into a clean staging directory. Copy portable files byte-for-byte, preserving executable bits. Use narrow, file-scoped substitutions for paths and invocation names. Require each expected passage to match exactly once. For different workflows, keep a reviewed section or file override and record the source digest so upstream edits trigger review. A global Claude-to-Codex word replacement would silently change examples while leaving broken behavior.
4. Target repository-local skills first. Install the generated skill directories under the consuming project's `.agents/skills/`, using stable names such as `pstack-poteto-mode` and `cursor-team-kit-get-pr-comments`. Rewrite cross-skill calls using that same name map. Track installed paths, detect collisions, and use the manifest to remove retired generated skills on upgrade. Verify discovery and invocation from a fresh Codex session before documenting the install command. Ship this slice before tackling orchestration.

## Adapt the skills by behavior

| Source area | Codex adaptation and acceptance criterion |
| --- | --- |
| Skill headers and calls | Carry over names via the name map and preserve descriptions. Review Claude invocation controls individually. For a typed-only skill such as `no-prose`, verify that ordinary requests cannot trigger it implicitly before exposing it. Resolve dependencies in both plugin trees, including calls inside help and recipes. |
| `setup-pstack` and `arena` | Replace `AskUserQuestion` with a user choice supported in the target session, with plain chat as fallback. Preserve budget and role semantics using available Codex models and effort settings. Have Codex skills explicitly read their own optional settings file. Exercise setup twice and verify it never edits Claude settings or adds a Claude include. |
| `poteto-mode`, its playbooks, `worker.md`, and the two agent definitions | Port the worker brief, role instructions, artifact handoff, and wait/join behavior together. Replace Claude's `Agent`, `subagent_type`, and isolation arguments with capabilities verified in the target Codex client. Test a parent collecting a worker result and cleaning up an isolated checkout. Where independent workers or judges are essential, report the missing capability and defer that workflow on unsupported clients. |
| `recall`, `automate-me`, and session pickup | Audit transcript assumptions individually. `recall` specifies Claude's encoded workspace directory and JSONL event format. Use a verified Codex history source with equivalent project and time scoping. Test with two projects and the active session. If history is unavailable, document the limitation and support an explicit handoff from the user. |
| Bundled resources | Preserve relative layout for `statechart` scripts, `pr-review-canvas` assets, and `poteto-mode` playbooks and PR watcher. Audit executable code as well as Markdown for host-specific paths. Run representative commands from an installed bundle outside the source checkout. |
| Session startup | Begin with explicit skill invocation. Treat automatic activation as a separate feature. If shipped, reproduce the semantics of the existing session hook, including opt-out, custom context, arena opt-in, and worktree preference. Verify each in a fresh session. Describe the activation difference in the Codex install guide. |

## Release and sync checks

- Run the existing Claude checks with `bash tests/upstream-parity.sh`, `bash tests/upstream-sync.sh`, and `bash tests/session-hook.sh`. Keep Claude installation instructions and the marketplace as the primary entry point. Add a short README link to the Codex install guide and its supported-skill list.
- In a separate Codex check, build twice and compare file contents and modes. Validate frontmatter, internal links, helper paths, skill names, and dependencies. Scan generated instructions for residual Claude paths, tool names, model IDs, and slash commands. Require a documented exception for intentional mentions. Advertise a skill only when its required dependencies ship.
- Exercise install, upgrade, and removal in a disposable consumer repo. In Codex, invoke the principle skill and fetch fixture review comments through stubbed GitHub and GitLab CLIs. Confirm both the helper path and the consumer working directory. Later releases add orchestration and history checks as those skills become supported.
- Rehearse a sync by editing a portable source paragraph, changing an overridden passage, and deleting a source skill in a temporary checkout. The first edit should propagate automatically, the second should identify the override needing review, and the deletion should surface a manifest mismatch. Make this check part of the normal upstream comparison workflow.
