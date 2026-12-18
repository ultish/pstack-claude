# Codex worker handoff

The parent owns the playbook, user updates, and the decision to accept a result. Use Codex's native subagent tools for read-only investigation, design and review when available. Use a fresh agent for each independent brief. Ask for a result with evidence, wait on its ID, and inspect the evidence before accepting the result. Close finished agents when the client exposes that control. Keep the inherited model unless a different available model serves the role. Use the effort options exposed by the client. If it rejects an override, use the inherited setting.

Read `pstack-models.md` in the active Codex configuration directory (usually `~/.codex`) when present. Match single-worker roles to the current playbook (`feature, refactoring`, `bug-fix`, `perf-issue`, `hillclimb`, or `judgment and prose`). For panel work use the role named by the calling skill. Omit each field set to `inherit`. With no matching sheet entry, use the client's defaults. Use the installed [setup skill](../setup-pstack/SKILL.md) when the user wants to change these options.

## Brief and result

Keep briefs and results outside tracked source. Record the goal, allowed paths, base SHA, assigned working directory, completion check and expected artifact. Begin an ordinary worker prompt with `Read <absolute-skill-dir>/worker.md before anything else.` Give it the absolute path to the installed `SKILL.md` for the principles. A blinded candidate gets only its organic task and the context its arm is meant to see. Keep orchestration and grading files outside its checkout.

Give each concurrent writer a separate checkout and a single owner. A Codex-managed worktree is suitable when the client can attach the worker to it. For a local CLI run, create the worktree yourself and pass it explicitly to `codex exec`. A spawn tool that only changes the prompt or role does not isolate the filesystem. Example for a committed base with a unique path per worker:

```bash
git worktree add --detach "$worker_tree" "$base_sha"
codex exec -C "$worker_tree" --sandbox workspace-write --ephemeral --json \
  -o "$result" - < "$brief" > "$events"
```

Use absolute paths to the worktree, brief, result and event log. Use a shell background process with a captured process handle when running several CLI workers, and wait for each exit before opening its result. Use `--sandbox read-only` for CLI reviewers. Run CLI workers only if allowed by the session's permissions. Keep the parent's approval and network boundaries in force. If this path is unavailable, do bounded reversible work in the parent. Report any required independent verdict or blinded result that could not run.

A writer returns its worktree, base and result SHAs or uncommitted diff, verification commands and output, and open issues. Check the process or agent's terminal status, inspect the actual diff at those SHAs and run the acceptance check. Adopt only the reviewed changes, preserving concurrent edits. Keep failed or dirty worktrees until their evidence and any work to retain are saved. Remove only clean task-owned worktrees with `git worktree remove` after collecting results. If a task calls for review separation, a parent can review a worker's change, but cannot provide an independent verdict for its own change.

## Design and unattended work

For an architecture checkpoint, write the proposed data shape, invariants, ownership, and affected callers before implementation. Trace enough code to name how the design changes each caller. Use isolated comparative trials for genuine bakeoffs. Give each candidate the same brief and base in a distinct checkout. Set the decision criteria first, compare actual artifacts, and have an independent reviewer judge anonymized outputs when available. For a contested design, ask independent readers to attack different assumptions, then resolve disagreements against source or a prototype. Stay explicit about which checks ran.

For long runs, keep an operator-readable log with the exit condition, owner or process ID, checkout, head SHA, last progress time, verification, decision and next action. Where Codex exposes a native wait or background process, wait for status or use a bounded timer at the interval the signal warrants, then re-check in the current turn. A PR watcher can supply the event. Record a checkpoint before any pause and stop all task-owned processes on cancellation. Use a scheduled Codex task only if the operator authorized an unattended continuation and that integration is available. A checkpoint alone does not schedule a wake-up.

## PR watcher

Run the packaged watcher with Bun from the repository whose PRs you are checking. Its first run installs pinned dependencies beside the script. When the skill directory is read-only, stage the runtime files in a writable scratch directory outside the repository first:

```bash
watcher_dir=$(mktemp -d)
cp "$POTETO_DIR/scripts/"{bootstrap.ts,package.json,bun.lock} "$watcher_dir/"
cp -R "$POTETO_DIR/scripts/watch-pr" "$watcher_dir/"
bun "$watcher_dir/watch-pr/watch-pr" --status-only
```

Use the same staged path with the required arguments for subsequent checks in the run. Keep the repository as the working directory. Check the watcher process has exited before discarding its scratch directory. If dependencies cannot be installed, report that and use the authenticated host CLI to collect the checks it exposes.
