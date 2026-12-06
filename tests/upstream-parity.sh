#!/usr/bin/env bash
# What an agent reading the plugin can trip over: a path or skill that does not
# resolve, or an instruction naming a Cursor-only tool, path or model.
set -u
cd "$(dirname "$0")/.."
p=plugins/pstack
fail=0
report() { if [ -z "$2" ]; then echo "ok   $1"; else echo "FAIL $1"; printf '%s\n' "$2" | sed 's/^/       /'; fail=1; fi; }

ported="$p/agents $p/skills/poteto-mode $p/skills/how $p/skills/why $p/skills/architect $p/skills/arena
$p/skills/interrogate $p/skills/reflect $p/skills/swarm $p/skills/figure-it-out $p/skills/setup-pstack $p/skills/poteto-help $p/skills/no-prose"

# bugbot-triage keeps the bot's own name; "Cursor" as a product name stays only in setup-pstack and poteto-help prose.
cursor='\.cursor/|\.mdc\b|\bTask (call|tool|subagent)|`Task`|AskQuestion|generalPurpose|gemini|grok-|composer-|claude-[a-z]+(-[0-9]+)+-(xhigh|high|medium|low|fast)|cloud-agent|Cursor (cloud|built-in|Projects?|restart)|Project worker|origin (pr|CLI)|\bOrigin\b|agent-transcripts|cursor-agent|is_background|readonly: true'
report "no Cursor-only tool, path or model in ported files" "$(grep -rnE --include='*.md' "$cursor" $ported 2>/dev/null)"

missing=$(
  find $p/skills $p/agents -name '*.md' -not -path '*/node_modules/*' -not -path '*/test/*' | while read -r f; do
    d=$(dirname "$f")
    s=$(printf '%s' "$f" | sed -E "s#^($p/skills/[^/]+)/.*#\1#")
    case $s in ("$p"/skills/*) ;; (*) s=$d ;; esac
    { grep -oE '`(\.\./)*(playbooks|references|scripts)/[A-Za-z0-9_./-]+\.(md|sh|ts|mjs)`' "$f" | tr -d '`'
      grep -oE '\]\([^)#: ]+(#[^)]*)?\)' "$f" | sed -E 's/^\]\(//; s/\)$//; s/#.*//'
    } | while read -r ref; do
      [ -e "$d/$ref" ] || [ -e "$s/$ref" ] || [ -e "$p/skills/poteto-mode/$ref" ] || echo "$f -> $ref"
    done
  done)
report "every referenced file exists" "$missing"

skills=$(grep -rhoE '\*\*[a-z][a-z0-9-]+\*\*( principle)? skill' $p/skills $p/agents --include='*.md' | sed -E 's/^\*\*([a-z0-9-]+)\*\*.*/\1/' | sort -u | while read -r n; do
  [ -f "$p/skills/$n/SKILL.md" ] || [ -f "$p/skills/principle-$n/SKILL.md" ] || [ -d "plugins/cursor-team-kit/skills/$n" ] || [ "$n" = skill-development ] || echo "$n"; done)
report "every named skill exists" "$skills"

slash=$(grep -ohE '\]\(\.\./[a-z0-9-]+/SKILL\.md\)|`/(pstack:)?no-prose`' $p/skills/poteto-help/SKILL.md | grep -q no-prose && [ ! -f $p/skills/no-prose/SKILL.md ] && echo no-prose)
report "poteto-help lists only skills that exist" "$slash"

# Upstream behaviour: the one-file skills carry no reference prompts, workers read
# worker.md, and the upstream playbook set is present.
stale=$(for f in how why architect interrogate reflect; do [ -d $p/skills/$f/references ] && echo "$f/references still present"; done
  [ -e $p/skills/poteto-mode/scripts/check-plan.mjs ] && echo "check-plan.mjs still present"
  [ -f $p/skills/poteto-mode/worker.md ] || echo "worker.md missing"
  for b in shipping autopilot-full autopilot-stack; do [ -f $p/skills/poteto-mode/playbooks/$b.md ] || echo "$b.md missing"; done)
report "upstream file layout" "$stale"

report "no Graphite command to run" "$(grep -rnE --include='*.md' '`gt [a-z]' $p/skills $p/agents)"

help=$p/skills/poteto-help/SKILL.md
budget=$(if grep -q 'Ask for a budget' $p/skills/setup-pstack/SKILL.md; then
  grep -E '^2\. Run \[`/setup-pstack`\]' $help | grep -q budget || echo "setup step does not mention the budget"
  grep -F '[`/setup-pstack`](../setup-pstack/SKILL.md) |' $help | grep -q budget || echo "table row does not mention the budget"
  grep -E '^If cost is the worry' $help | grep -q budget || echo "cost advice does not mention the budget"
fi)
report "poteto-help describes the budget setup-pstack asks for" "$budget"

typed=$(row=$(grep -F "| A skill didn't load on its own |" $help)
  for f in $p/skills/*/SKILL.md; do n=$(basename "$(dirname "$f")")
    if grep -q '^disable-model-invocation: true' "$f"; then
      case $row in (*"\`/$n\`"*) ;; (*) echo "$n loads only when typed, not listed" ;; esac
    else
      case $row in (*"\`/$n\`"*) echo "$n listed as typed-only, but loads on its own" ;; esac
    fi
  done)
report "poteto-help names the skills that load only when typed" "$typed"

reply=$(grep '^\*\*Reply:\*\*' $p/skills/poteto-mode/playbooks/feature.md | grep -q 'throughput checkpoint' || echo "feature.md Reply omits the throughput checkpoint it has the agent write")
report "feature reply reports the checkpoint" "$reply"

stray=$(for f in $p/agents/*.md; do awk 'FNR==1&&/^---$/{f=1;next} f==1&&/^---$/{f=2;next} f==2&&/^(model|color|effort|tools):/{print FILENAME": "$0" is outside the frontmatter"}' "$f"; done)
report "agent settings sit in the frontmatter" "$stray"

# docs/index.html is the published map. A description is whole or cut at 220 characters.
map=$(sed -n '/<script id="graph-data"/,/<\/script>/p' docs/index.html | sed '1d;$d')
drift=$(for f in $p/agents/*.md $(for d in $ported; do [ -f "$d/SKILL.md" ] && echo "$d/SKILL.md"; done); do
  case $f in (*/SKILL.md) n=$(basename "$(dirname "$f")");; (*) n=$(basename "$f" .md);; esac
  full=$(sed -n 's/^description: //p' "$f" | head -1)
  case $full in (\"*) full=$(printf '%s' "$full" | jq -r .);; esac
  printf '%s' "$map" | jq -r --arg n "$n" --arg full "$full" '.nodes[$n] // empty | select(.desc != $full and .desc != $full[0:220]) | $n'
done)
report "published map describes ported skills and agents as they are" "$drift"

if command -v claude >/dev/null; then
  out=$(for t in . plugins/*; do r=$(claude plugin validate "$t" 2>&1) || printf '%s\n%s\n' "$t" "$r"; done)
  report "claude plugin validate" "$out"
else
  echo "FAIL claude CLI not found"; fail=1
fi
exit $fail
