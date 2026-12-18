# Upstream sync tracking

This repo re-derives `plugins/pstack` and `plugins/cursor-team-kit` from
[`cursor/plugins`](https://github.com/cursor/plugins) (upstream: `pstack/` and
`cursor-team-kit/` at the repo root) as native Claude Code plugins. It is a
translation, not a subtree/vendor pull, so there is no single upstream commit
this repo is "pinned to" — instead we track the upstream commit SHA we last
diffed against, so the next comparison only has to cover what changed since.

## Last compared

- **Upstream commit:** `ab87fbc2` (origin/main on 2026-12-07; last commit touching `pstack/`: `aa9d1dfe`)
- **Compared on:** 2026-12-07, for the items deferred on 2026-11-24 only
- **Prior sync point:** `9e278fe4` for the deferred items, `ab87fbc2` (U22) for everything else. See the entries below.

### Findings from this comparison (deferred items ported)

`plugins/pstack` bumped to `0.15.0`. The deferred items now follow upstream: `agents/`,
`poteto-mode` (SKILL, `worker.md`, every playbook, `check-plan` deleted), `how`, `why`,
`architect`, `arena`, `interrogate`, `reflect`, `swarm`, `figure-it-out`, `setup-pstack`,
`poteto-help`. The reference files upstream folded away are deleted. `shipping`,
`autopilot-full` and `autopilot-stack` are ported for the first time: upstream no longer needs
Graphite, so `TODO.md` is deleted. Upstream removed Orchestrate, so it is not ported. The
`aa9d1dfe` edits U22 left for this unit (the Eval playbook, and the `/no-prose` and `/statechart`
lines in `poteto-help`) are in. `no-prose` and Lean 4 `statechart` themselves came from U22. Check
with `bash tests/upstream-parity.sh`.

**Where this port differs, and why:**

| Upstream | Here | Reason |
| --- | --- | --- |
| Cursor Projects workers | `Agent` calls | No Projects in Claude Code. The `worker.md` kickoff line covers every agent. |
| Cursor cloud agents | `Agent` with `isolation: "remote"`, else a worktree | Closest equivalent. |
| Root agent's store | A directory the root names in the brief | No built-in store. |
| Origin forge (`origin pr`) | `gh` or `glab` through `scripts/git-host.sh` | No Origin CLI. GitLab support is a local feature. |
| `~/.cursor/rules/pstack-models.mdc` | `~/.claude/pstack-models.md` plus an `@` include | No always-applied rules. |
| Model slugs with effort (`-xhigh`) | Model plus the `Agent` tool's `effort` | Same control, separate parameter. The budget question is ported on this basis. |
| `-fast` slugs and fast-only rules | Left out | Fast mode is a session toggle, not a per-agent choice. |
| Gemini panel seat | `claude-sonnet-5-5` | No Gemini models. |
| Cross-judge and adversary from another vendor | A different Claude model family | Only one vendor. |
| `readonly` subagents | A "do not write or edit" instruction | `Agent` has no read-only flag. |
| Agent `is_background` | Left out | `Agent` calls already run in the background. |
| Cursor's built-in `babysit` and `create-skill` | Any same-named skill, and `plugin-dev:skill-development` | Not built in here. |
| `disable-model-invocation: true` | Only where the local file already had it, and on `no-prose` | Skills stay model-invocable. |
| `poteto-help` Cursor install, Custom Modes, guide links, `make-bot-ui` | Local Claude Code text | Cursor-only, or not ported. |
| `bugbot-triage.md` names Bugbot and "the active forge" | "the bot" (Copilot review, a GitLab review job, security review) and `gh`/`glab` PR/MR list and diffs | No Bugbot or Origin here. |
| Agent frontmatter (`is_background`, no triggers) | Claude `model`, `effort`, `color`; each description says when to use the agent | Claude Code picks agents by description and has no `is_background`. |
| `poteto-agent` finds the skill under `~/.cursor/plugins/` | Loads `pstack:poteto-mode` with the Skill tool | Cursor-only path. |
| Principle index entries by title | Each also names its `principle-*` skill | Skills are invoked by name here. |
| `worker.md` | One added line: on GitLab, read PR as merge request | GitLab support is a local feature. |
| `swarm` `cloud_base_branch` | The brief names the branch | `Agent` has no such parameter. |
| `setup-pstack` migration of old Gemini and Grok defaults | Migrates this port's old panel list instead | Those models were never written here. |
| `poteto-help` and recipes say "chat" | "session" | Claude Code's term. |
| `poteto-help` says only `/setup-pstack` loads from words | Lists the local typed-only skills | Local frontmatter differs; `tests/upstream-parity.sh` checks the list. |

**Still not ported from `9e278fe4..aa9d1dfe`:** README, guide, `plugin.json`, and the `harness/`
copies.

## Prior comparison (2026-12-07, U22, superseded by the entry above)

- **Upstream commit:** `ab87fbc2` (origin/main on 2026-12-05; 3 commits touch `pstack/` since `9e278fe4`, the last is `aa9d1dfe`; none touch `cursor-team-kit/`)
- **Compared on:** 2026-12-07
- **Prior sync point:** `9e278fe4`. See the entry below.

### Findings from this comparison (U22)

Method: the local `statechart` matched upstream `9e278fe4` apart from the package name, so it was
copied from upstream `HEAD`. `plugins/pstack` bumped to `0.14.0`. `cursor-team-kit` is unchanged.

- **Ported: `statechart` Lean 4 mode** (`4d5593ed`): `scripts/lean/`, its tests and corpus,
  `statechart.ts`, `worker.ts`, `SKILL.md`, `references/render.md`. The package stays
  `@pstack-claude/statechart`. Lean is not installed here, so the tests that need it were skipped.
- **Ported: `statechart` prose pass** (`eb55343a`). Its `harness/` copy is not ported.
- **Ported: new `no-prose` skill** (`aa9d1dfe`), typed-only. `.cursor/rules` and `.cursor/skills`
  became `.claude/rules` and `.claude/skills`. The "judge model from another vendor" became a judge
  subagent on a model other than the one that produced the runs, since the `Agent` tool only runs
  Claude models. Added to `docs/index.html`.
- **Deferred to the follow-up unit** (`aa9d1dfe`, files on the deferred list below):
  `poteto-mode/playbooks/eval.md` (controls, preregistration, bias checks), and in `poteto-help` the
  `/no-prose` row and close call, the new `/statechart` row wording, and the `/reframe` and
  `/no-prose` lines in `references/recipes.md`. Until `eval.md` is ported, `no-prose` step 3 follows
  the local Eval playbook.
- **Not ported:** README, `docs/guide/`, and the `plugin.json` version bumps.
- **Still deferred from U5:** the list in the entry below.

Both deferrals were ported in the entry above.

## Prior comparison (2026-11-24, superseded by the entry above)

- **Upstream commit:** `9e278fe4` (origin/main on 2026-11-24; 14 commits touch `pstack/` since `9580c23`)
- **Compared on:** 2026-11-24
- **Prior sync point:** `9580c23`. See the entry below.

### Findings from this comparison (U5, partial port)

Method: `git merge-file` with `9580c23` as base, taking upstream where the local file differed.
`plugins/pstack` bumped to `0.13.0`.

- **Ported:** new `reframe` skill (`2dd5c0c`, `9e278fe`), the `statechart` TypeScript rewrite
  (compiler, passes, backends, tests, corpus; `statechart.ts --help` runs under Node 26), the
  shortened `principle-*`, `unslop`, `technical-writing`, `teach`, `recall`, `show-me-your-work`,
  `benchmark-checklist`, `blast-radius`, `no-comments`, `sharpen`, `automate-me`, `ketchup-video`
  and `create-formal-verification-skill` texts. `no-comments` keeps `Agent` and `pstack:comment-sicko`.
  `disable-model-invocation` stays where the local file already had it.
- **Not ported, deferred (kept at the local U3 text):** `agents/`, `poteto-mode` (SKILL, playbooks,
  `worker.md`, `check-plan` deletion, Orchestrate removal), `how`, `why`, `architect`, `arena`,
  `interrogate`, `reflect`, `swarm`, `figure-it-out`, `setup-pstack`, `poteto-help` (beyond the
  `/reframe` row). Upstream rewrote these around Cursor Projects, Origin, `worker.md`, Gemini panel
  seats and `~/.cursor/rules/pstack-models.mdc`, and they need a hand translation. The reference
  files these skills use (`how/references`, `why/references`, and so on) stay because upstream
  folded them into one file.
- **Not ported:** README, guide, `plugin.json`, `automations/`.

## Prior comparison (2026-10-25, superseded by the entry above)

- **Upstream commit:** `9580c23696ac8d7abed0c166f2f9918800afb819` (HEAD on 2026-10-25; last commit
  touching `pstack/`: `e73df47`, 2026-10-23)
- **Compared on:** 2026-10-25
- **Prior sync point:** `eb4db2b` (2026-10-22). See the entry below.

### Local divergences to keep on the next sync

- **Session hook options** (`plugins/pstack/hooks/hooks.json`, README env table, `poteto-help` hook paragraph): `PSTACK_ENABLE_ARENA` and `PSTACK_DISABLE_WORKTREES`. Upstream has no hook. The arena line stops the model from starting `arena` itself, not skills that borrow its steps: `interrogate` and the eval playbook still spawn their own subagents, because upstream's `interrogate` runs its reviewers through arena's phases and silencing them would leave one model reviewing alone. When a sync adds another borrower, name it in the line (`tests/session-hook.sh` fails until it is). When a playbook or skill is synced, the worktree override line still wins over its worktree instructions, so leave them as upstream. Check with `bash tests/session-hook.sh`.

### Findings from this comparison (15 commits touch `pstack/` since `eb4db2b`, none touch `cursor-team-kit/`)

A new skill, a `statechart` rewrite, and small fixes. `plugins/pstack` bumped to `0.12.0`. Method:
`git merge-file` with the old upstream file as base, as in the entries below.

- **New skill, ported verbatim: `ketchup-video`** (`3c0fdb4`). In `poteto-help`'s table and
  `docs/index.html`.
- **Ported: `statechart` rewrite** (`7698375`, `4ec7ffa`, `076f4b2`, `00d5dec`): new scripts, the
  Pele renderer, `SKILL.md`, tests, and deleted `scripts/model/`. The test file ran: 57 pass, 93
  skipped because TLC is not installed here. `create-formal-verification-skill` gained its
  `/statechart` line.
- **Ported:** `watch-pr` polling and fork-head fixes, `check-plan.mjs` inline-code delimiters,
  `worktree-audit.sh` GNU `stat`/`date` flags (kept the local `git-host.sh` PR lookup), `swarm`
  result-table wording (kept the local step numbering), `reflect` rule against editing the plugin
  cache (paths changed to `~/.claude/...`).
- **Not ported:** `orch/store.ts` and its test (`3c596e7`, playbook not ported), the README, guide,
  `plugin.json` and the Cursor-only auto-update note (`a0b0ad9`).

## Prior comparison (2026-10-22, superseded by the entry above)

- **Upstream commit:** `eb4db2b55b2b7dec3d9282754cddf0a56bf4ff10` (HEAD on 2026-10-22; also the
  last commit touching `pstack/`, 2026-10-21)
- **Compared on:** 2026-10-22
- **Local commit at comparison time:** `6b5d75f` (fix(pstack): keep /visualize in ketchup with a Mermaid fallback)
- **Prior sync point:** `f713f14` (2026-10-16). See the entry below.

### Findings from this comparison (17 commits touch `pstack/` since `f713f14`, none touch `cursor-team-kit/`)

Three new skills and prose rewrites. `plugins/pstack` bumped to `0.11.0`. Method: `git merge-file`
with the old upstream file as base, as in the entry below.

- **New skills, ported verbatim: `create-formal-verification-skill`,
  `maintain-formal-verification-skill`, `statechart`** (`4382e68`, `7b353f7`, `6b78e9f`,
  `eb4db2b`). All typed-only. `statechart` brings its `scripts/` (Node, no dependencies). Its test
  file ran: 27 pass, 31 skipped because TLC is not installed here. They are in `poteto-help`'s
  table and `docs/index.html`.
- **Ported: `setup-pstack` step 9** offers a formal verification skill (`f9be7aa`), without
  upstream's "resolves wherever pstack is installed" aside. `poteto-help` gained the state check,
  the table rows, the setup wording, and a recipe.
- **Ported: `sharpen` rewrite** (`75fabac`, `88d4751`). It returns a rewritten prompt now.
  `ketchup` rewrite (`16541c6`, `bc14437`): every waiting item is listed. "chat" → "session" and
  the Mermaid fallback for `/visualize` stay.
- **Ported: `typescript-best-practices`** brand-from-type-guard rule (`0317eb8`).
- **Already true here:** skill `name` equals its folder (`a968159`). Checked every skill.
- **Not ported:** the generated Claude Code harness tree, its generator and CI, and
  `docs/harness/claude-code.md` (`182f2ce`, `1b80080`, `019a6a2`), since this repo is the Claude
  Code port itself. `~/.claude/rules` for model choices (`1b80080`): this repo keeps
  `~/.claude/pstack-models.md` plus an `@` include. The `poteto-help` paragraphs that describe
  upstream's Cursor install. The `autopilot` recipe lines (playbooks not ported). `make-bot-ui`
  rename (skill not ported). Version bumps, `README`, and guide edits.

## Prior comparison (2026-10-16, superseded by the entry above)

- **Upstream commit:** `f713f14203cd6420cec13cd7c55c32d598dbab68` (HEAD on 2026-10-16; last commit
  touching `pstack/`: `99743e9`, 2026-10-15)
- **Compared on:** 2026-10-16
- **Local commit at comparison time:** `cad9135` (feat(pstack): add arena-off default to the session hook; slim the README)
- **Prior sync point:** `dbf4981` (2026-10-14), compared 2026-10-14. See the entry below.

### Findings from that comparison (9 commits touch `pstack/` since `dbf4981`, none touch `cursor-team-kit/`)

One new skill, a `ketchup` rewrite, and prose cuts to the principle skills. `plugins/pstack`
bumped to `0.10.0`. Method: `git merge-file` with the old upstream file as base, the local file as
ours, and the new upstream file as theirs. It beat patch hunks because the translated lines broke
patch context.

- **New skill, ported: `sharpen`** (`79afd75`). Verbatim, typed-only. Added to `poteto-help`'s
  table and recipes and to `docs/index.html`.
- **Ported: `ketchup` rewrite** (`c86f349`, `afd51cf`). Reads like `/bro` in 150 words, embeds
  screenshots and videos. "chat" → "session"; `/visualize` kept, with a Mermaid fallback when it is missing.
  `poteto-help`'s row and the `docs/index.html` description follow.
- **Ported: principle skill rewrites** (`e5136d8`, `99743e9`). `principle-fix-root-causes`,
  `principle-attack-the-premise`, `principle-test-behavior-not-implementation`,
  `principle-type-system-discipline`, `principle-migrate-callers-then-delete-legacy-apis`
  (body emptied), and the `poteto-mode` Principles index text. Upstream now sets
  `disable-model-invocation: true` on these. Stripped here, per the model-invocable decision.
  The index keeps its `(**principle-<name>**)` references.
- **Ported:** `watch-pr` `gateOr` change in `github.ts` plus its test (`tsc --strict` clean, Bun
  tests not run); `interrogate/references/lead-judgment.md` intro deleted; `swarm` and
  `figure-it-out` prose cuts; `show-me-your-work` and `recall` step 4 wording;
  `multi-phase-plan` item 2, 5, 6 wording and the "one full swarm per head" checklist item.
- **Not ported:** the "pick each subagent's reasoning level and fast or standard speed" sentence
  and the `Match the model to the job` paragraph in `poteto-mode` (`ce649c0`). They assume
  Cursor's effort slugs, and the `Agent` tool here only sets effort on request. The
  `worktree-audit.sh` `origin pr list` rewrite (`.head`/lowercase state) would break the local
  `gh`/`glab` normalization. The `orchestrate`, `autopilot-*`, and `shipping` changes and the
  `orch/` store rewrite, since those playbooks and scripts are not ported. The
  `opening-a-pr` line that points at `shipping.md`. `plugin.json`, `README`, and guide edits.

## Prior comparison (2026-10-14, superseded by the entry above)

- **Upstream commit:** `dbf49813a39c1a5389c5e28cb8e4c1c2379e2454`
- **Compared on:** 2026-10-14
- **Local commit at comparison time:** `cdd6728`
- **Prior sync point:** `e5a8186` (2026-10-06)

### Findings from that comparison (23 commits touch `pstack/` since `e5a8186`, none touch `cursor-team-kit/`)

Two new skills, script fixes, and a prose-distillation pass that mostly did not port.
`plugins/pstack` bumped to `0.8.0`.

- **New skill, ported: `ketchup`** (`978ca6e`, `ea32d95`, `d00ba6e`). Catch-up reply built on
  visuals. Kept `disable-model-invocation: true`. "chat" → "session"; `/visualize` → "a rendered
  chart or diagram" (no such skill here).
- **New skill, ported: `in-your-own-words`** (`7d8d909`, `dbf4981`). Verbatim, typed-only.
  Both skills are in `poteto-help`'s table and close calls, `recipes.md`, `docs/index.html`,
  and the README. Neither is in `poteto-mode`'s routing, since both are typed-only.
- **Ported: `check-plan.mjs` fence handling** (`87c8103`) plus `check-plan.test.ts`. The
  `package.json` test script now includes it. `bun` is not installed here, so the new test was
  not run. The patch applied unchanged.
- **Ported: `watch-pr` review-thread pagination** (`ff8f83d`). `reviewThreadPage`,
  `resolveReviewThreads`, `buildReviewThreads`. `gitlab.ts` adapted: it now returns one raw page
  (`endCursor: null`) and reuses `buildReviewThreads` from `github.ts`, so its duplicate
  `isBugbot`/`passKey` are gone. `tsc --strict` is clean. Bun tests not run.
- **Ported: `worktree-audit.sh -b <ref>`** (`cf9a111`) and its playbook line. Local script keeps
  its GitLab host-CLI and `~/.claude/projects` changes.
- **Ported: `poteto-agent` is a delegate** (`2bd5dd4`, `b93e811`, `364a77e`). Description and body
  say the session that receives `/poteto-mode` runs the playbook. In place of upstream's
  `~/.cursor/plugins` search, the agent uses the path its parent gave, else loads
  `pstack:poteto-mode` with the Skill tool. `poteto-mode` gained the bundled-skills path line and
  the "never spawn poteto-agent to run the playbook" sentence.
- **Ported: playbook edits.** `babysit` drops the merge paragraph (step 9 still says it) and the
  Reply line; `trace-forensics` step 5; `opening-a-pr` commit-body line;
  `create-verification-skill` (usable-state launch, seed-data gotcha, stand-in proof);
  `poteto-help` setup-ask paragraph (`1e56b29`).
- **Ported where the text matched:** the prose cuts in `architect`, `how`, `interrogate`,
  `reflect`, `technical-writing`, `why` references, `principle-exhaust-the-design-space`,
  `principle-fix-root-causes` (`36cecbf` always-on signal line). About 45 other hunks (`why`,
  `unslop`, most `principle-*`, `poteto-mode` Principles index, `opening-a-pr` PR-description
  rewrite) did not apply because this repo's wording differs. They are cuts and rewording, not
  behavior, so they stay in the known gap below.
- **Not ported: model default changes** (`df58112`). Upstream dropped Sol and moved to Opus
  `xhigh` plus Grok. This repo's slugs have no effort suffix and never had Sol.
- **Not ported:** `plugin.json` Agent Plugins manifest (`e5a02f8`) and `.cursor-plugin` version
  bump; `comment-sicko` rename (`de2dba6`, this repo's agent was already `comment-sicko`);
  `unslop` description change (`bc697d0`, kept "Must always apply." because it is
  model-invocable here); `setup-pstack` budget edits (no effort suffix here); `mode: true` and
  `reminder` removal in `poteto-mode` (never ported); guide and README edits.
- **Known gap, still open:** the `00b14f1`/`08bd59b` distillation (about 25 files). Same advice
  as the 2026-09-26 entry: diff each file's untranslated prose against upstream `HEAD` rather
  than replaying commits.

## Prior comparison (2026-10-06, superseded by the entry above)

- **Upstream commit:** `e5a8186d7b43be8d6ac4452440fbead5f1a51c70`
- **Compared on:** 2026-10-06
- **Local commit at comparison time:** `5ac01d1`
- **Prior sync point:** `e43c7ee` (2026-10-04)

### Findings from that comparison (4 commits touch `pstack/` since `e43c7ee`, none touch `cursor-team-kit/`)

One new skill. `plugins/pstack` bumped to `0.7.0`.

- **New skill, ported: `poteto-help`** (`4e5b1cf`, `00b52d9`, `807c031`). A help router that
  answers pstack questions with a prompt to send and a link to the source file. Kept
  `disable-model-invocation: true` (upstream made it typed-only in `00b52d9` to keep its
  description out of every session's skill list). `references/prompting.md` copied verbatim.
  Translated in `SKILL.md` and `references/recipes.md`:
  - Public links point at `ultish/pstack-claude`, not `cursor/plugins`.
  - Setup uses `/plugin marketplace add` and `/plugin install`, `~/.claude/pstack-models.md`
    plus its `CLAUDE.md` include, and mentions the `SessionStart` hook and its two env vars.
    Dropped the reasoning-budget step (not ported, see the 2026-09-26 entry).
  - Custom Modes and Option+Enter have no Claude Code equivalent. Replaced with how the skill
    stays in context and the hook re-nudges after `/clear` and compaction.
  - `auto`/`inherit-parent` → `no model override`; `poteto-agent` → `pstack:poteto-agent`;
    cloud agents → subagents or `isolation: "worktree"`; `/create-skill` →
    `plugin-dev:skill-development`; Plan Mode → Claude Code's plan mode.
  - Dropped `make-bot-ui` (not ported), Shipping, Autopilot, and Orchestrate rows and recipes
    (deferred playbooks, see `TODO.md`), and Cursor's built-in babysit note.
  - "Only `/setup-pstack` loads from the user's words" is false here: most skills are
    model-invocable. The troubleshooting row names the four typed-only skills instead.
  - Guide-page links dropped: upstream's `docs/guide/` is Cursor user docs, not ported.
- Added to `docs/index.html` and the README skill list. Not added to `poteto-mode`'s routing:
  it's typed-only, and `poteto-mode` has nothing to route to it.
- **Not ported: guide and README edits** (`2cbf585`, parts of the others). Upstream's
  user-facing docs.

## Prior comparison (2026-10-04, superseded by the entry above)

- **Upstream commit:** `e43c7ee26e0038c6c1fa8380dd34ce86ff94cb2a` (HEAD on 2026-10-04; also the
  last commit touching `pstack/`, 2026-10-03)
- **Compared on:** 2026-10-04
- **Local commit at comparison time:** `ec3d46c` (fix(pstack): let the model invoke how, why,
  and unslop; rework the session hook)
- **Prior sync point:** `ecc249f` (2026-09-26), compared 2026-09-26. See the entry below.

### Findings from this comparison (4 commits touch `pstack/` since `ecc249f`, none touch `cursor-team-kit/`)

Three new skills. `plugins/pstack` bumped to `0.6.0`.

- **New skill, ported: `benchmark-checklist`** (`9511e60`..`23e4138`). Seven questions that vet
  a perf number. Dropped `disable-model-invocation` because `poteto-mode`, `perf-issue`, and
  `hillclimb` now tell the model to run it. Relative links rewritten to bold skill names.
- **New skill, ported: `principle-explain-the-number`.** Same frontmatter rule as the other
  `principle-*` skills (no `disable-model-invocation`). Added to `poteto-mode`'s Principles index.
- **New skill, ported: `correct`.** `operator` → `user`. Kept `disable-model-invocation: true`,
  since nothing calls it.
- **Ported: `architect` red flags** (`a586282`). Four new entries in `design-red-flags.md`
  (split ownership, two ways to do one task, importable internals, hand-synced list) and the
  agent-contributor line in `architect/SKILL.md`.
- **Ported: fresh subagents by default** (`23e4138`). New paragraph in `poteto-mode`'s
  Subagents section, matching `poteto-agent`'s description. `swarm` says "respawn" instead of
  "rerun".
- **Ported: perf mantras** (`e43c7ee`). `perf-issue` step 2 replaces the eight strategy
  families with the seven ordered mantras. `hillclimb` orders hypotheses by them and vets its
  harness with `benchmark-checklist`.
- **Ported: no shorthand reversal token** (`23e4138`). The ask trigger in `poteto-mode` now
  says to describe the alternative in plain words.
- **Ported: PR description headings** (`23e4138`). `opening-a-pr` uses `##` headings, adds
  `## What changed`, requires `## Scope` to name what the PR leaves out, and caps bullets.
- **Ported: hourly audit tick** (`23e4138`). `multi-phase-plan` arms `/loop 1h` instead of a
  30-minute dynamic loop. `check-plan.mjs` checks for `/loop 1h`. Re-linted the skeleton: 0
  problems, and 1 problem when the marker is removed.
- **Ported: schema-first cast rule** (`23e4138`). `typescript-best-practices/references/patterns.md`.
- **Ported: `technical-writing` source lines removed** (`23e4138`).
- **Not ported: built-in PR tool paragraph** in `opening-a-pr` (`23e4138`). Claude Code has no
  built-in PR tool.
- **Not ported, deferred playbooks:** the `autopilot-full.md` and `autopilot-stack.md` edits
  (hourly tick, fresh owners, push after every unit). Those playbooks don't exist here yet
  (see `TODO.md`).
- **Not ported: README/docs-guide edits.** Upstream's user-facing docs.
- **Ported, missed last time: Principles index lines** for `principle-attack-the-premise` and
  `principle-test-behavior-not-implementation` in `poteto-mode/SKILL.md`. The 2026-09-12 sync
  added the skills but not their index lines.

## Prior comparison (2026-09-26, superseded by the entry above)

- **Upstream commit:** `ecc249f1e306fc64ddf83c7bed16cacf7c2239db` (HEAD on 2026-09-26; the
  last commit touching `pstack/` is `12d587d`, 2026-09-23)
- **Compared on:** 2026-09-26
- **Local commit at comparison time:** `67473e5` (docs: add new principle skills to the
  reference map)
- **Prior sync point:** `f5bdd68` (2026-09-10), compared 2026-09-12. See the entry below.

### Findings from this comparison (6 commits touch `pstack/` since `f5bdd68`, none touch `cursor-team-kit/`)

No new skills. `plugins/pstack` bumped to `0.5.0` (removed a skill mode, changed defaults).

- **Ported: model defaults moved to Opus 5.5** (`70b2dc8`). Upstream moved its judgment
  default from Fable 5.1 to Opus 5.5 (`claude-opus-5-5-max`) and its code default to Grok 4.7,
  and cut every panel (arena, architect, interrogate) from four models to three. Translated
  here as `claude-opus-5-5` for every single-model default, and panels of
  `claude-opus-5-5`, `claude-fable-5-1`, `claude-sonnet-5` (dropping `claude-opus-4-6`,
  mirroring upstream's drop of its older Opus entry). Also fixed the stale `claude-fable-5`
  (no `-1`) slugs the 2026-09-12 sync left in `architect`, `arena`, `interrogate`, and
  `poteto-mode`. See `docs/cursor-to-claude.md` → Model slugs.
- **Ported: every routed skill reads its role line the same way** (`12d587d`). `how`,
  `why`, `reflect`, `swarm`, `arena`, `architect`, `interrogate` now say: use the line, else
  the default; leave `model` unset for `no model override` (this repo's translation of
  `auto`/`inherit-parent`); if the `Agent` tool rejects a slug, fall back to the default,
  then to the closest valid value from the error. `reflect`'s table gained a Role line
  column. `poteto-mode` names which line each code playbook reads.
- **Ported, missed last time: `how` critique mode removed** (`e8d856f`, 2026-09-07).
  The 2026-09-12 sync dismissed `e8d856f` as a prose pass, but it also deleted `how`'s
  Critique mode and its `critic-prompt.md`/`critique-rubric.md`. `12d587d`'s
  `setup-pstack` now drops `how critics` as a retired role, so porting that required the
  removal. `how/SKILL.md` now matches upstream's current structure; the two callers
  (`architect` Phase A, `investigation.md`) no longer mention Critique mode. `setup-pstack`
  drops retired role lines on re-run and lists them in step 3.
- **Ported: instruction cuts** (`70b2dc8`, `b0b9c7a`, "instructions Opus 5.5 does not
  need"). Deletion-only edits to `blast-radius`, `figure-it-out`, `interrogate` (SKILL +
  three references), `reflect` references ("Surface 3-5" → "List each"), `tdd`,
  `technical-writing` (Review checklist removed), `unslop` (self-audit step removed),
  `principle-prove-it-works`, `principle-sequence-verifiable-units`,
  `principle-guard-the-context-window`, `principle-never-block-on-the-human`,
  `principle-outcome-oriented-execution`, and the `bug-fix`, `feature`, `refactoring`,
  `pause-safely` playbooks.
- **Ported: `show-me-your-work` run boundaries and append-only audit** (`70b2dc8`,
  `12d587d`). New `start`-row rule for multi-run logs; the transcript audit now supersedes
  wrong rows instead of editing or cutting them. `scripts/log.sh` writes the header with
  `>>` when the file is missing *or empty* (`-s`), so a flaky stat can't truncate a log.
  Tested: new file, append, and pre-existing empty file.
- **Ported: `swarm` result discipline** (`70b2dc8`). Briefs name exact SHAs and
  measurement method; a worker lists every provable issue; results missing SHA/method are
  rerun once, then recorded as a gap.
- **Ported: `multi-phase-plan.md` verdict and tick changes** (`70b2dc8`). Status tick only
  reports new tracked changes; rebase policy keeps the merge base in fix rounds; the swarm
  verdict runs at the code-ready head and each patch-changing push, with two or more audit
  lanes. Upstream's switch of the lane model to the `swarm workers` line (`12d587d`) and
  the matching `check-plan.mjs` regex are no-ops here: the 2026-08-29 port already
  generalized both to "the swarm skill's worker model". Skeleton re-linted: 0 problems.
- **Ported: full-autonomy clause on the ask trigger** (`70b2dc8`, `poteto-mode/SKILL.md`),
  with `operator` → `the user`.
- **Not ported: `setup-pstack` budget ask** (`5bf2b15`). It rewrites the reasoning-effort
  suffix of each Cursor slug. Claude Code's `Agent` tool has no per-call effort parameter,
  so there is nothing to rewrite. Documented in `docs/cursor-to-claude.md`.
- **Not ported: Grok routing for bug-fix/perf/hillclimb** (`889ec4b`). Cursor-only model.
- **Not ported, deferred playbooks:** the `autopilot-full.md`/`autopilot-stack.md`/
  `shipping.md` edits in `70b2dc8` and `12d587d`, plus the matching autopilot-owner
  clauses in `babysit.md` step 4 and `opening-a-pr.md` (they only apply to autopilot
  owners, which don't exist here yet — see `TODO.md`).
- **Not ported: README/docs-guide edits** (`70b2dc8`, `b42effe`) — upstream's
  user-facing docs; this repo has its own.
- **Known gap, still open: the rest of `e8d856f`.** Its density and mannered-prose cuts
  touched 73 files, including `why/SKILL.md` (−114 lines) and every playbook. Only the
  `how` part is ported here. Several files still carry sentences upstream cut (for example
  the last lines of `principle-prove-it-works`). Worth one dedicated pass: diff each local
  file's untranslated prose against upstream `HEAD` rather than replaying the commit.

## Prior comparison (2026-09-12, superseded by the entry above)

- **Upstream commit at that comparison:** `f5bdd6826fd0a0d9cbc4347134c3a74a200b9d9d` (2026-09-10)
- **Local commit at that comparison:** `681e1da` (fix: dispatch poteto-agent with
  plugin-namespaced subagent_type)
- **Prior sync point:** `68836dd` (2026-08-28), compared 2026-08-29. See the
  entry below this one for that comparison's own findings and baseline.

Findings from that comparison (10 commits since `68836dd`, one skipped):

- **Skipped: `2b8ae2e` (feat(grok-voice): add Grok Voice plugin).** A brand-new,
  separate upstream plugin (`add-voice`, `add-dictation`, `add-read-aloud`,
  `debug-voice`), not part of `pstack`. Out of scope for this port.
- **Ported: `disable-model-invocation: true` on four skills** (`73f8be4`).
  Upstream added the field to `how`, `typescript-best-practices`, `unslop`,
  and `why` (plus `make-bot-ui`, not ported, still deferred). This repo's
  copies never had it because they predate that upstream commit. Added
  verbatim to all four here — the field's meaning is unchanged across
  Cursor/Claude Code per `docs/cursor-to-claude.md`.
- **Reverted for `how`, `why`, and `unslop`: `disable-model-invocation`.**
  poteto-mode and its playbooks, `teach`, `architect`, `blast-radius`,
  `technical-writing`, `recall`, and `show-me-your-work` tell the model to run
  them, and the flag made those calls fail. Keep the field off all three on
  future syncs; `typescript-best-practices` and `automate-me` still carry it
  because nothing calls them.
- **New skill, ported: `principle-attack-the-premise`** (from `e8d856f`).
  Generic content, no Cursor-specific references, copied as-is except frontmatter:
  this repo's 21 existing `principle-*` skills all omit
  `disable-model-invocation` (upstream's have it) — a consistent, apparently
  deliberate divergence from the initial 2026-08-22 port, so the field was left
  off here too for consistency rather than re-introduced. Its
  `[text](../principle-x/SKILL.md)`-style cross-links were rewritten to this
  repo's own bold-name-plus-phrase style (see `typescript-best-practices` for
  the pattern), since no other principle skill here uses relative markdown links.
- **New skill, ported: `principle-test-behavior-not-implementation`** (from
  `e8d856f`). Generic, no translation needed, no cross-links to rewrite.
- **Ported: TypeScript schema-over-guards rule** (`23a56e2`, "prefer schemas at
  TypeScript boundaries"). Added a "Schemas before guards" row to
  `typescript-best-practices/SKILL.md`'s table and a matching "Schemas before
  hand-rolled guards" section to `references/patterns.md`, plus the
  "creation" → "the boundary" wording fix on Branded types in both files.
  Added `paths: ["**/*.ts", "**/*.tsx"]` to the skill's frontmatter to match
  upstream.
- **Updated: Fable 5 → Fable 5.1** (`23a56e2`, "route solo defaults to Fable
  5.1"). This repo's `docs/cursor-to-claude.md` and
  `setup-pstack/SKILL.md` still named `claude-fable-5` as the current slug;
  the live session for this comparison confirms `claude-fable-5-1` is what's
  actually available now, so both were updated (the model list in
  `cursor-to-claude.md` is a snapshot to be re-verified per session anyway,
  per its own text).
- **Ported: "every claim carries its evidence or its label"** (`f8abedd`).
  One-line addition to `poteto-mode/SKILL.md`'s Writing the reply list,
  copied verbatim (no translation needed).
- **Ported: status-tick wording fix** (`f5bdd68`, "operator-neutral pronouns +
  in-chat status tick"). Upstream's gendered-pronoun fixes only touch
  `autopilot-full.md`/`autopilot-stack.md` (deferred here, not touched) and
  already-neutral text in `poteto-mode/SKILL.md` (this repo already says "the
  user" and "their", not "she"/"her" — no-op here). The one substantive change,
  "send the operator a status message" → "post a status message to the
  operator in chat" (so a status update posts in the running chat, not to a
  named person or channel), was ported into `multi-phase-plan.md`'s tick
  prompt, translated to "the user" per this repo's convention.
- **Not ported, no action needed: `d7cde2b` and part of `e8d856f`** (partly wrong — see the 2026-09-26 entry: `e8d856f` also removed `how`'s critique mode, which was missed here)
  ("replace semicolons, em dashes, and connector colons..." / "density and
  mannered-prose pass"). Mechanical, wide prose-style passes across ~65
  upstream files. Em-dash and colon-overuse rules are already in this repo's
  own `unslop/SKILL.md` (rules 13-14); a semicolon rule was never actually
  added to upstream's `unslop/SKILL.md` either (checked — it's not there), so
  there's no persistent rule to port, only one-off wording tidied in files
  this repo independently authored. Skipped as noise, not drift.
- **Not ported, doesn't apply: `efa2a53` + `7314f72`** (plugin logo add +
  resize). Cursor's `.cursor-plugin/plugin.json` and marketplace UI support a
  logo asset; Claude Code's plugin.json schema (used by this repo's
  `.claude-plugin/plugin.json`) has no equivalent field today. Revisit if
  Claude Code's plugin manifest gains an icon/logo field.
- **Not ported, out of current scope: rest of `23a56e2`** ("forge-neutral
  playbooks", the `shipping.md`/`opening-a-pr.md` Origin-vs-GitHub rework).
  `shipping.md` doesn't exist in this repo yet (deliberately deferred, see
  `TODO.md`'s Graphite/RemoteTrigger note), and the changed parts of
  `opening-a-pr.md` are almost entirely about dispatching to "Origin" (a
  Cursor-specific forge CLI with no Claude Code analog) rather than the
  gh/glab split this repo already handles via `docs/gitlab-support.md`.
  Worth another look if/when `shipping.md` gets designed: upstream moved
  its merge strategy away from Graphite auto-drain to one-PR-at-a-time
  landing, which lines up with `TODO.md`'s own note that "the merge step can
  sidestep Graphite entirely here by merging one PR at a time."
- **`71ed0d1`** was just upstream's own version bump and doc skill-count sync;
  no content to port. This repo's `plugins/pstack` version is tracked
  independently of upstream's — bumped to `0.4.0` alongside this comparison's
  changes since two new skills were added.

## Prior comparison (2026-08-29, superseded by the entry above)

- **Upstream commit at that comparison:** `68836ddaf5697224520f1847d90cdb90ca8baba` (2026-08-28)
- **Local commit at that comparison:** `d379287` (chore: bump cursor-team-kit plugin.json to 0.1.1)
- **Baseline before that comparison:** the initial port, `568d611` (2026-08-22), which
  re-derived all 44 upstream `pstack` skills current as of that date.

Findings from that comparison:

- **New skill, not yet ported: `make-bot-ui`** (added upstream 2026-08-27,
  `799151d`/`6fecddb`). Builds a UI that wakes a Grok Bot over a Cursor webhook
  routine (`update_state` with `target: routine`) — Cursor-cloud-specific
  (routines, sender keys, Tailscale exposure via Cursor's own mechanism), needs
  a translation pass like the rest of `poteto-mode`'s deferred playbooks before
  it's portable, not a drop-in copy. Still not ported as of the 2026-09-12
  comparison above.
- **`poteto-mode/playbooks/multi-phase-plan.md` — ported.** Upstream reworked
  it on 2026-08-24 (`bdf7aa3`, "make the multi-PR plan a verified checklist")
  from a thin pointer at `references/plan.md` into a full checklist skeleton
  (arm the program, spawn owners, PR mechanics, verdict and merge, boot
  recipe, one section per PR) plus a new linter script `scripts/check-plan.mjs`
  that enforces the skeleton shape and verification wording. Ported into this
  repo on 2026-08-29: `references/plan.md` deleted (matching upstream),
  `check-plan.mjs` ported with the Cursor-only model slug
  (`grok-4.6-fast-xhigh`) generalized to "the swarm skill's worker model" and
  the `operator`/`Bugbot` terms swapped for `user`/"automated review bot" per
  `docs/cursor-to-claude.md`. The skeleton's "Arm the program" and "Boot
  recipe" sub-sections describe the standing-coordinator model (`/goal`, a
  per-lane cloud VM) that `orchestrate.md`/`autopilot-full.md`/
  `autopilot-stack.md`/`shipping.md` implement — those four stay deferred (see
  `TODO.md`), so the ported playbook flags that dependency inline and gives a
  manually-driven fallback (the user runs `/loop` and drives the checklist
  themselves) instead of inventing a design for the missing primitive.
  Self-tested by extracting the skeleton and running `check-plan.mjs` against
  it — 0 problems.
- Everything else in a raw recursive diff of `plugins/pstack/skills/` against
  upstream `pstack/skills/` is expected noise, not new drift:
  - Every ported `SKILL.md` differs byte-for-byte because the port is a
    translation (Cursor MDC frontmatter, tool names, etc.), not a copy — see
    `docs/cursor-to-claude.md`.
  - The four deliberately-deferred `poteto-mode` playbooks
    (`orchestrate.md`, `autopilot-full.md`, `autopilot-stack.md`,
    `shipping.md`) and their supporting scripts (`scripts/orch/`,
    `scripts/check-plan.mjs` prior to the 08-24 rework) are documented in
    `TODO.md`, not new.
  - `scripts/watch-pr/{gitlab.ts,gitlab.test.ts,reader-utils.ts}` are a local
    addition (GitLab support, `c590139`), not something missing from the port.

## How to compare next time

```bash
# 1. Update the upstream clone
git -C ~/Developer/pstack pull

# 2. List what changed upstream in pstack/ (and cursor-team-kit/ if relevant)
#    since the last-compared SHA above
git -C ~/Developer/pstack log --oneline <last-compared-sha>..HEAD -- pstack/ cursor-team-kit/

# 3. For each commit touching a path this repo actually ported, read the diff:
git -C ~/Developer/pstack show <commit> -- <path>

# 4. For every new skill, check it is wired into plugins/pstack/skills/poteto-mode/SKILL.md:
#    a new principle-* skill needs a line in the Principles index, and a new skill that
#    poteto-mode should route to needs a trigger line. Without the line, poteto-mode never
#    reads the skill or names it in its reply. Also add the skill to docs/index.html.

# 5. Update "Last compared" above with the new upstream SHA, date, and findings.

# 6. Update the date and SHA in README.md's 'Last synced' line to match, then check it:
bash tests/upstream-sync.sh

# 7. From this repository, check the Codex port after applying the Claude plugin changes.
python3 ports/codex/codex_port.py check
```

As part of the sync, review any flagged Codex changes and record the reviewed
skill IDs. Update the adaptation rules where needed, then build and test the
result. Follow the [Codex sync checklist](../ports/codex/README.md#review-an-upstream-sync).
To update an installed copy, run `install` with the consuming project's path.

Prefer step 2's commit-range log over a raw recursive `diff` of the skill
directories — every `SKILL.md` differs from upstream by construction (it's a
translation), so a blind directory diff is mostly noise. The commit log
against the last-compared SHA is the actual signal.
