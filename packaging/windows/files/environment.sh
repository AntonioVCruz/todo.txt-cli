# Shared initialization for the interactive terminal and verification script.
TODO_PACKAGE_ROOT=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P) || return 1
export TODO_PACKAGE_ROOT
for todo_setting in ${!TODOTXT_@} ${!TODO_@} ${!HIDE_@}; do
    case "$todo_setting" in TODO_PACKAGE_ROOT) ;; *) unset "$todo_setting" ;; esac
done
unset todo_setting
export PATH="$TODO_PACKAGE_ROOT/runtime/usr/bin:$PATH"
export LC_ALL=C LANG=C TERM=dumb PAGER=cat
export TMPDIR="$TODO_PACKAGE_ROOT/tmp"
export TODO_ACTIONS_DIR="$TODO_PACKAGE_ROOT/actions"
for todo_directory in "$TMPDIR" "$TODO_PACKAGE_ROOT/data" "$TODO_ACTIONS_DIR"; do
    [[ -d "$todo_directory" ]] || mkdir -- "$todo_directory" || return 1
done
unset todo_directory
TODO_PACKAGE_CLI="$TODO_PACKAGE_ROOT/app/todo.sh"
if [[ -f "$TODO_PACKAGE_ROOT/.source-built" ]]; then
    source "$TODO_PACKAGE_ROOT/app/VERSION-FILE"
    TODO_PACKAGE_CLI="$TODO_PACKAGE_ROOT/app/todo.txt_cli-$VERSION/todo.sh"
fi
export TODO_PACKAGE_CLI
todo() {
    command bash "$TODO_PACKAGE_CLI" -d "$TODO_PACKAGE_ROOT/package.cfg" "$@"
}
todo-reset() {
    # Only these three files inside this test package are reset.
    local file
    for file in todo.txt done.txt report.txt; do
        : > "$TODO_PACKAGE_ROOT/data/$file" || return 1
    done
    printf 'Test data reset.\n'
}
todo-self-check() {
    command bash "$TODO_PACKAGE_ROOT/self-check.sh"
}
todo-status() {
    command bash "$TODO_PACKAGE_ROOT/e2e/windows/install-todo.sh" status
}
todo-logs() {
    command bash "$TODO_PACKAGE_ROOT/e2e/windows/install-todo.sh" logs
}
todo-restart() {
    export CYG_SYS_BASHRC=1
    exec bash --noprofile --rcfile "$TODO_PACKAGE_ROOT/shell.rc" -i
}
