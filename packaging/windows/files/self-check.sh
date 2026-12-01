#!/usr/bin/env bash
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]//\\//}")/environment.sh"
for tool in bash awk basename cat cmp cp cut date diff dirname env grep head ls mkdir mktemp mv printf rm sed sort tail touch tr uniq wc; do
    command -v "$tool" >/dev/null || { printf 'Missing tool: %s\n' "$tool"; exit 1; }
done
scratch=$(mktemp -d "$TMPDIR/verify.XXXXXXXX")
# This directory was created by this invocation, underneath the package's tmp.
trap 'rm -f -- "$scratch/todo.txt" "$scratch/todo.txt.bak" "$scratch/done.txt" "$scratch/report.txt"; rmdir -- "$scratch"' EXIT
export TODO_DIR="$scratch" TODO_FILE="$scratch/todo.txt" DONE_FILE="$scratch/done.txt" REPORT_FILE="$scratch/report.txt"
check_todo() {
    # Explicit fixture configuration overrides only the data directory.
    command bash "$TODO_PACKAGE_CLI" -d "$scratch/config" "$@"
}
cat > "$scratch/config" <<'CONFIG'
export TODO_DIR="$scratch"
export TODO_FILE="$TODO_DIR/todo.txt"
export DONE_FILE="$TODO_DIR/done.txt"
export REPORT_FILE="$TODO_DIR/report.txt"
export TODOTXT_PLAIN=1 TODOTXT_VERBOSE=1 TODOTXT_AUTO_ARCHIVE=1 TODOTXT_DATE_ON_ADD=0 TODOTXT_FORCE=0 TODOTXT_SED_COMMAND=sed
CONFIG
export scratch
trap 'rm -f -- "$scratch/config" "$scratch/todo.txt" "$scratch/todo.txt.bak" "$scratch/done.txt" "$scratch/report.txt"; rmdir -- "$scratch"' EXIT
check_todo -V | grep -F 'TODO.TXT Command Line Interface v'
check_todo add 'Buy milk +shopping @home' | grep -F 'added'
check_todo add 'Write report +work @office' | grep -F 'added'
check_todo pri 1 A >/dev/null
check_todo ls | grep -F '(A) Buy milk +shopping @home'
check_todo ls @office | grep -F 'Write report'
if check_todo ls @office | grep -F 'Buy milk'; then exit 1; fi
check_todo listproj | grep -F '+shopping'
check_todo listcon | grep -F '@office'
check_todo append 1 'today' >/dev/null
check_todo ls | grep -F 'Buy milk +shopping @home today'
check_todo replace 2 'Updated report +work @office' >/dev/null
check_todo ls | grep -F 'Updated report'
check_todo do 1 >/dev/null
grep -E '^x [0-9]{4}-[0-9]{2}-[0-9]{2} Buy milk' "$scratch/done.txt"
if grep -F 'Buy milk' "$scratch/todo.txt"; then exit 1; fi
check_todo report >/dev/null
grep -E ' 1 1$' "$scratch/report.txt"
check_todo add 'Duplicate task' >/dev/null
check_todo add 'Duplicate task' >/dev/null
check_todo deduplicate >/dev/null
[[ $(grep -c '^Duplicate task$' "$scratch/todo.txt") == 1 ]]
check_todo -f del 2 >/dev/null
[[ $(grep -c . "$scratch/todo.txt") -eq 1 ]]
if grep -F 'Duplicate task' "$scratch/todo.txt"; then exit 1; fi
printf '\nPASS: bundled runtime, add, list, filters, projects, contexts, priority, append, replace, completion, archive, report, deduplicate and delete.\n'
