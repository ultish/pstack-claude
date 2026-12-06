#!/usr/bin/env bash
set -u
root=$(cd "$(dirname "$0")/.." && pwd)
recorded=$(sed -n 's/^- \*\*Upstream commit:\*\* `\([0-9a-f]*\)`.*/\1/p' "$root/docs/upstream-sync.md" | head -1)
readme=$(sed -n 's/^Last synced through upstream commit \[`\([0-9a-f]*\)`\](.*\/commit\/\([0-9a-f]*\)).*/\1 \2/p' "$root/README.md")
read -r label link <<<"$readme"
if [ -n "$recorded" ] && [ -n "${label:-}" ] && [[ "$link" == "$recorded"* || "$recorded" == "$link"* ]] && [[ "$link" == "$label"* ]]; then
  echo "ok   README 'Last synced' matches docs/upstream-sync.md ($recorded)"
else
  echo "FAIL README says '${readme:-nothing}', docs/upstream-sync.md says '${recorded:-nothing}'"
  exit 1
fi
