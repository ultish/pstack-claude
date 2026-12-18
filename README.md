# pstack-claude

A Claude Code port of poteto's [`pstack`](https://github.com/cursor/plugins) and the `cursor-team-kit` skills it depends on. Both come from Cursor's open-source [`cursor/plugins`](https://github.com/cursor/plugins) repo. The skills are theirs, so read the upstream repo for what `pstack` is and why you'd want it. This repo ports it to Claude Code and builds a project-local Codex edition from the same plugins.

Last synced through upstream commit [`ab87fbc2`](https://github.com/cursor/plugins/commit/ab87fbc2134ca71833bfb23e44ac4cb398960053) on 2026-12-07. `docs/upstream-sync.md` has the details, including where this port differs.

## Install

```
/plugin marketplace add ultish/pstack-claude
/plugin install pstack@pstack-claude
/plugin install cursor-team-kit@pstack-claude
```

For a local clone, pass the path on disk to `/plugin marketplace add`.

The Codex build includes all 75 skills from both plugins. See the [Codex installation and startup guide](ports/codex/README.md).

## Session hook and options

pstack-claude's `pstack` plugin ships a `SessionStart` hook that upstream doesn't have. It tells each new session to run engineering work (code, design docs, plans, reviews) through `poteto-mode`, and to answer questions about existing code with `how` or `why`. The hook is on by default, and so is a second instruction that stops the model from starting `arena` on its own. Arena fans out several parallel attempts, which is costly. It still runs when you type `/arena` or say "arena this". `interrogate` and the eval playbook borrow some of arena's steps, and they still run their own parallel subagents.

Set these under `env` in `~/.claude/settings.json` or `.claude/settings.json`.

| Variable | Effect |
| --- | --- |
| `PSTACK_DISABLE_SESSION_HOOK=1` | Turns the hook off. The rest of the plugin still works. Wins over the others. |
| `PSTACK_ENABLE_ARENA=1` | Drops the "don't start arena" line, so upstream behavior returns. |
| `PSTACK_DISABLE_WORKTREES=1` | Adds a line telling the model not to create git worktrees or use `isolation: "worktree"` on Agent calls on its own initiative, and to work in the current checkout and branch. An explicit user request for a worktree or worktree isolation is still honored. It overrides playbooks and skills that recommend worktrees. Unset leaves behavior unchanged. |
| `PSTACK_SESSION_HOOK_FILE` | Absolute path to a file whose text is injected instead of the bundled text. Falls back to the bundled text if unset or unreadable. `~` is not expanded. |

To edit the wording, copy [`session-start-context.md`](plugins/pstack/hooks/session-start-context.md) and point `PSTACK_SESSION_HOOK_FILE` at your copy. The arena and worktree lines are added after your file's text.

The arena line is an instruction to the model, not a hard block. Skills and playbooks stay as upstream.

## Differences from upstream

- GitHub and GitLab both work. Skills that call a PR host detect `gh` or `glab` first, and the `babysit` watcher reads GitLab directly. See `docs/gitlab-support.md`.
- `docs/index.html` is a browsable map of every skill, playbook, and agent.
- Cursor-only features (Cursor Projects, Origin, Gemini panel seats, `-fast` model slugs) are translated or left out. `docs/upstream-sync.md` lists each one.

## Docs

- `docs/cursor-to-claude.md` maps Cursor's tool names, frontmatter, model slugs, and paths to Claude Code's.
- `docs/gitlab-support.md` describes `gh`/`glab` detection.
- [Upstream sync workflow](docs/upstream-sync.md#how-to-compare-next-time) records the last comparison and includes the Codex review step for the next sync.
