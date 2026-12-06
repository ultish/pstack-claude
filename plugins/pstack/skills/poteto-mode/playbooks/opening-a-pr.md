### Opening a PR

Invoked at the end of every other playbook.

Work from a git worktree off trunk, and keep unrelated work out of it. Rebase into small, landable commits. Run `/deslop` from `cursor-team-kit` over the diff before commit.

Title: `type(scope): subject`, naming a real symbol when one carries the change. Body: a one-minute briefing under 40 lines with these `##` headings in order, dropping empty ones: `## Why`, `## What changed`, `## Scope`, `## Tradeoffs` (only rejected alternatives a reviewer would otherwise ask about), `## Blast Radius`, `## Verification`.

Stack follow-ups by base branch. Open PRs/MRs ready, through the run's PR tool with `draft: false`. Without one, use the host CLI. Detect the host CLI with `bash "$CLAUDE_PLUGIN_ROOT/scripts/git-host.sh"`, which prints `gh` or `glab` (see `docs/gitlab-support.md` in the repo root). Then `gh pr create` without `--draft`, or `glab mr create` without `--draft`. Opening a PR does not start a babysit.
