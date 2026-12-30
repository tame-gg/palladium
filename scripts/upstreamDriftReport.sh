#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."
paper_commit=$(sed -n 's/^paperCommit[[:space:]]*=[[:space:]]*//p' gradle.properties)
mc_version=$(sed -n 's/^mcVersion[[:space:]]*=[[:space:]]*//p' gradle.properties)
test -n "$paper_commit" && test -n "$mc_version"

printf 'Palladium upstream drift report\nMinecraft target: %s\nPinned Paper: %s\nPalladium HEAD: %s\n\n' "$mc_version" "$paper_commit" "$(git rev-parse --short HEAD)"
branch="refs/heads/ver/$mc_version"
report() {
  local name=$1 url=$2 result
  printf '\n%s (%s)\n' "$name" "$branch"
  if result=$(git ls-remote --exit-code "$url" "$branch" 2>&1); then
    printf '%s\n' "$result"
  else
    printf 'Compatible branch could not be resolved: %s\n' "$result" >&2
    return 1
  fi
}

fail=0
report Paper https://github.com/PaperMC/Paper.git || fail=1
report Purpur https://github.com/PurpurMC/Purpur.git || fail=1
report Leaf https://github.com/Winds-Studio/Leaf.git || fail=1

printf '\nRefs are investigative only. Do not upgrade Minecraft or the pinned Paper revision without applying the entire patch stack and testing.\n'
exit "$fail"
