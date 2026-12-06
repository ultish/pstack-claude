#!/usr/bin/env bash
set -u
root=$(cd "$(dirname "$0")/.." && pwd)
export CLAUDE_PLUGIN_ROOT="$root/plugins/pstack"
cmd=$(jq -r '.hooks.SessionStart[0].hooks[0].command' "$CLAUDE_PLUGIN_ROOT/hooks/hooks.json")
run() { env -u PSTACK_DISABLE_SESSION_HOOK -u PSTACK_ENABLE_ARENA -u PSTACK_DISABLE_WORKTREES -u PSTACK_SESSION_HOOK_FILE "$@" bash -c "$cmd"; }
fail=0
check() { if [ "$2" = ok ]; then echo "ok   $1"; else echo "FAIL $1"; fail=1; fi; }

base=$(run)
wt=$(run PSTACK_DISABLE_WORKTREES=1)
case "$wt" in *'Do not create git worktrees'*'isolation "worktree"'*'on your own initiative'*'current checkout and branch'*'user explicitly asks for a worktree'*'honor'*'overrides any playbook or skill'*) r=ok;; *) r=no;; esac
check "DISABLE_WORKTREES=1 prints the override line" $r
case "$base" in *worktree*isolation*) r=no;; *) r=ok;; esac
check "unset: no worktree line" $r
[ "$(run PSTACK_DISABLE_WORKTREES=0)" = "$base" ] && r=ok || r=no
check "=0 leaves output unchanged" $r
[ "${wt#"$base"}" != "$wt" ] && r=ok || r=no
check "override only appends to default output" $r
[ -z "$(run PSTACK_DISABLE_SESSION_HOOK=1 PSTACK_DISABLE_WORKTREES=1)" ] && r=ok || r=no
check "DISABLE_SESSION_HOOK=1 silences everything" $r
case "$(run PSTACK_ENABLE_ARENA=1 PSTACK_DISABLE_WORKTREES=1)" in *'Do not start the arena'*) r=no;; *'Do not create git worktrees'*) r=ok;; *) r=no;; esac
check "composes with ENABLE_ARENA=1" $r
arena_line=$(printf '%s\n' "$base" | grep 'Do not start the arena skill')
borrowers=$(grep -rlE 'Phases? [A-F]\b.*\*\*arena\*\*|\*\*arena\*\* skill.s Phase' "$CLAUDE_PLUGIN_ROOT/skills" --include='*.md' | grep -v '/skills/arena/')
[ -n "$borrowers" ] && r=ok || r=no
check "found skills that borrow arena's steps" $r
for f in $borrowers; do
  case $f in */SKILL.md) n=$(basename "$(dirname "$f")");; */playbooks/*) n="the $(basename "$f" .md) playbook";; *) n=$f;; esac
  case "$arena_line" in *'does not cover'*"$n"*'spawn'*) r=ok;; *) r=no;; esac
  check "arena line leaves $n its own fan-out" $r
done
case "$arena_line" in *'Run it only when the user explicitly asks'*) r=ok;; *) r=no;; esac
check "unset: arena itself still needs an explicit ask" $r
exit $fail
