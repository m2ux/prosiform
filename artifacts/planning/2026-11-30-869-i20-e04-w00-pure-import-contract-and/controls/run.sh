#!/usr/bin/env bash
# Runs every frozen control under the installed pf and writes results.txt.
# Run from this folder: bash run.sh
set -u
PF="${PF:-/home/mike1/.local/bin/pf}"
here="$(cd "$(dirname "$0")" && pwd)"
out="$here/results.txt"
: > "$out"

run() {
  local dir="$1"; shift
  local tmp
  tmp="$(mktemp -d)"
  {
    echo "## $dir"
    echo "\$ pf $*"
  } >> "$out"
  (cd "$here/$dir" && "$PF" -o "$tmp" "$@" > "$tmp.stdout" 2> "$tmp.stderr")
  local status=$?
  {
    echo "exit status $status"
    if [ -s "$tmp.stderr" ]; then echo "stderr:"; sed 's/^/  /' "$tmp.stderr"; else echo "stderr: empty"; fi
    if [ -n "$(ls -A "$tmp")" ]; then
      echo "bundles:"
      (cd "$tmp" && find . -type f -name '*.md' | sort | xargs sha256sum | sed 's/^/  /')
    else
      echo "bundles: none"
    fi
    echo
  } >> "$out"
  rm -rf "$tmp" "$tmp.stdout" "$tmp.stderr"
}

"$PF" -v >> "$out"
echo >> "$out"

run inline entry.md
run proposed entry.md
run run-scope/inline '[Run](entry.md "fixture")'
run run-scope/proposed '[Run](entry.md "fixture")'
run stub/inline '[Run](entry.md "recorded")'
run stub/proposed '[Run](entry.md "recorded")'
for f in missing-source missing-preset impure-target cycle-a imported-conflict local-conflict; do
  run refusals "$f.md"
done
