---
name: setup-pstack
description: Configure which models pstack uses per role and at what reasoning budget. Detects your available Claude models and writes a per-role override file that the user includes from their CLAUDE.md. Use for /setup-pstack, "configure pstack models", "pstack budget", or changing pstack's model choices.
---

# Setup pstack

Write `~/.claude/pstack-models.md`, a per-role model override sheet that pstack's skills read. Each pstack skill names a default model inline in its own SKILL.md; the override sheet is a layer on top that lets a role's model be changed without editing skill files, and skills fall back to their inline default when a role's line is absent or the sheet doesn't exist yet.

The sheet is plain Markdown that no tool loads by itself, so the override sheet is not auto-loaded on its own. Step 6 below wires it in with an explicit `@`-include line in the user's `CLAUDE.md`.

## Steps

### 1. Detect available models

Enumerate the model slugs available to this session's `Agent` tool `model` parameter — that is the dependable source. Claude family currently known: Fable 5.2 (`claude-fable-5-2`), Opus 5.5 (`claude-opus-5-5`), Sonnet 5.5 (`claude-sonnet-5-5`), Haiku 5.5 (`claude-haiku-5-5`). Treat that list as a starting point to confirm, not a guarantee — model availability changes over time and by account. If detection surfaces additional or different slugs, prefer what the session actually reports. Some sessions expose the `Agent` tool's `model` parameter as family aliases only (`opus`, `sonnet`, `haiku`, `fable`) rather than full slugs. When that is what the session reports, those aliases are the detected set. If nothing can be detected, ask the user to paste the slugs they have access to. Never write a slug that hasn't been confirmed available.

Omitting the `model` parameter on an `Agent` call is itself a valid choice: the agent then runs on its own agent-definition default, or the parent session's model if the definition doesn't set one. There's no alias slug for this — write the value `no model override` in the sheet instead. Every pstack skill that reads the sheet leaves `model` unset for that value.

### 2. Load current state

The default role-to-model mapping is the shape shown in step 5. If `~/.claude/pstack-models.md` already exists, read it and treat its `# budget` line and its role values as the current choices. Otherwise start from those defaults. A line whose role is not in step 5, such as `hardest tasks`, `architect runners`, `how explorer`, `reflect tooling`, or `why investigators`, is from a retired role. Drop it.

A sheet without the `# defaults: 3` line comes from an older setup, which wrote a line for every role, so some values are old defaults, not choices. A panel list of exactly `claude-opus-5-5, claude-fable-5-1, claude-sonnet-5` takes the role's step 5 list. Every other value is the user's choice and stays. Tell the user which values you replaced and which lines you dropped.

### 3. Budget, map, and confirm

**(a) Ask for a budget.** Prefer `AskUserQuestion`. Offer these three options with these exact labels, and name the current budget when the sheet records one. With no sheet, say that `large` matches the skill defaults.

- `large — xhigh reasoning`
- `medium — high reasoning`
- `small — medium reasoning`

**(b) Apply it.** Each role has a target effort, which is its default's effort moved by the budget. `large` keeps it, `medium` lowers it one step, and `small` lowers it two steps, on the ladder `xhigh` > `high` > `medium` > `low`. No role runs above `xhigh`. The effort is the word after each model, panel entries included. On a re-run keep any role you changed by model, list, or `no model override`. `no model override` takes no effort.

**(c) Show the roles and confirm.** Show every role with its model and effort, marking any model not in the detected set as needing a choice. Ask whether to accept as-is or change specific roles, offering the detected models plus `no model override`.

For panel roles (arena runners, interrogate reviewers) the value is a list, and one subagent runs per entry, so the list length sets the panel size. `arena cross-judge pool` is also a list, but arena runs one judge, the first entry from a model family other than the parent's, so order it by preference. `swarm workers` is the default model for every worker unless a race or comparison assigns another model per arm.

### 4. Validate

Every slug written must be in the detected set. `no model override` is not a slug and is always valid. If a chosen slug isn't available, stop and ask again. An override sheet pointing at a model the user can't use breaks every delegation that reads it.

### 5. Write the override sheet

Write `~/.claude/pstack-models.md` with the shape below. Overwrite the whole file so re-runs stay idempotent.

```markdown
# pstack model configuration

One line per role: a model, then the reasoning effort to pass to the `Agent` tool.
Delete a line to fall back to the skill default. `no model override` runs the role on
the parent session's model.

# defaults: 3
# budget: large (xhigh)
feature, refactoring: claude-opus-5-5 xhigh
bug-fix: claude-opus-5-5 xhigh
perf-issue: claude-opus-5-5 xhigh
hillclimb: claude-opus-5-5 xhigh
judgment and prose: claude-opus-5-5 xhigh
arena runners: claude-fable-5-2 high, claude-opus-5-5 high, claude-sonnet-5-5 high
arena cross-judge pool: claude-opus-5-5 high, claude-sonnet-5-5 high
swarm workers: claude-opus-5-5 high
interrogate reviewers: claude-fable-5-2 high, claude-opus-5-5 high, claude-sonnet-5-5 high
```

### 6. Wire it in

Check whether `~/.claude/CLAUDE.md` already includes the line `@~/.claude/pstack-models.md`. If not, append it, so the sheet loads as context for every session. If the user prefers project scope instead of user scope, add the same include line to the project's `CLAUDE.md` and write the sheet at a project-relative path they confirm, instead of `~/.claude/pstack-models.md`.

### 7. Confirm

Tell the user where the override sheet was written and how it loads (the `@` include in CLAUDE.md). Re-running this skill updates the sheet in place.

### 8. Offer a verification skill (optional)

Check whether the project has a way to drive the real app for proof (a `verify-*` skill, or an existing harness). If not, offer once: "want a project-local verification skill, so agents can drive the app the way a user does and prove changes work? I can generate one with /create-verification-skill." On yes, invoke `/create-verification-skill`. On no, move on without pushing.

### 9. Offer a formal verification skill (optional)

Check whether the project already has a formal verification skill (a project skill that runs a model checker, a proof, or another verifier against the code). If not, offer once: "want a formal verification skill, so agents can prove a key property of your code holds in every case in scope, not only the cases tests reach? I can generate one with /create-formal-verification-skill." On yes, invoke `/create-formal-verification-skill`. On no, move on without pushing.
