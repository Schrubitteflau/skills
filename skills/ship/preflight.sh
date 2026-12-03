#!/usr/bin/env bash
# Deterministic checks run before /ship (and by /ask-ship) in the current repo.
# Always exits 0: the verdict is the last line, PREFLIGHT OK or PREFLIGHT FAIL,
# after one "- <kind>: <reason>: <what to run>" line per failure.
# Kinds: stale (delivery rules older than setup-ship's rules version), missing, tool.

skills_dir=$(dirname "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")")
failures=()
fail() { failures+=("- $1"); }

if ! root=$(git rev-parse --show-toplevel 2>/dev/null); then
  echo "- missing: not inside a git repository: run /ship from the repo"
  echo "PREFLIGHT FAIL"
  exit 0
fi

rules="$root/docs/agents/delivery.md"
expected=$(tr -d '[:space:]' 2>/dev/null < "$skills_dir/setup-ship/rules-version")
if [[ ! -f $rules ]]; then
  fail "missing: docs/agents/delivery.md: run /setup-ship"
elif [[ -z $expected ]]; then
  fail "missing: setup-ship's rules-version in $skills_dir: reinstall the skills (npx skills update -g)"
else
  stamp=$(head -n 1 "$rules" | sed -n 's/^<!-- setup-ship rules-version: \([0-9][0-9]*\) -->$/\1/p')
  if [[ $stamp != "$expected" ]]; then
    fail "stale: delivery rules at rules-version ${stamp:-none}, setup-ship expects $expected: run /setup-ship"
  fi
fi

[[ -f $root/docs/agents/issue-tracker.md ]] ||
  fail "missing: docs/agents/issue-tracker.md: run /setup-matt-pocock-skills"

for skill in tdd codebase-design code-review pr; do
  [[ -f $HOME/.claude/skills/$skill/SKILL.md ]] || fail "missing: skill $skill: install it with npx skills"
done

# Each role runs as its own subagent type (SKILL.md); Claude Code finds them by their name field.
for agent in ship-implementer ship-arbiter ship-reviewer ship-merger ship-branch-reviewer ship-checker ship-pr-opener; do
  grep -Rqsx --include='*.md' "name: $agent" "$HOME/.claude/agents" "$root/.claude/agents" ||
    fail "missing: subagent $agent: link it from the ship skill's agents/ into ~/.claude/agents (see the skills README)"
done

gh auth status >/dev/null 2>&1 || fail "tool: gh is not authenticated: run gh auth login"
git -C "$root" fetch --quiet 2>/dev/null || fail "tool: git fetch failed: check the network and the remote"

if ((${#failures[@]})); then
  printf '%s\n' "${failures[@]}"
  echo "PREFLIGHT FAIL"
else
  echo "PREFLIGHT OK"
fi
exit 0
