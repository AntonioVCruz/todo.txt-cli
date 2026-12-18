#!/usr/bin/env bash
# Package-local lifecycle for the Windows terminal testing environment.
set -euo pipefail
script_path=${BASH_SOURCE[0]//\\//}
package_root=$(cd -- "$(dirname -- "$script_path")/../.." && pwd -P)
source "$package_root/environment.sh"
log_dir="$TODO_PACKAGE_ROOT/logs"
[[ -d "$log_dir" ]] || mkdir -- "$log_dir"

status() {
    [[ -f "$TODO_PACKAGE_ROOT/.source-built" ]] || {
        printf 'Not installed. Run Manage-Todo.cmd install.\n'
        return 1
    }
    [[ -f "$TODO_PACKAGE_CLI" ]] || return 1
    todo -V
    todo ls >/dev/null
    printf 'Ready: source-built Windows CLI; no server or listening port.\n'
    printf 'Executable: %s\nData: %s/data\n' "$TODO_PACKAGE_CLI" "$TODO_PACKAGE_ROOT"
}

case "${1:-install}" in
    install)
        log="$log_dir/install-$(date -u +%Y%m%dT%H%M%SZ)-$$.log"
        # The archive has no .git; retain the builder's recorded snapshot version.
        if (cd -- "$TODO_PACKAGE_ROOT/app" && make -o VERSION-FILE build) >"$log" 2>&1; then
            printf 'source-built\n' > "$TODO_PACKAGE_ROOT/.source-built"
        else
            cat -- "$log" >&2
            exit 1
        fi
        source "$TODO_PACKAGE_ROOT/environment.sh"
        status
        printf 'Build log: %s\n' "$log"
        ;;
    status) status ;;
    logs)
        shopt -s nullglob
        logs=("$log_dir"/install-*.log)
        if ((${#logs[@]})); then
            for log in "${logs[@]}"; do
                printf '\n--- %s ---\n' "${log##*/}"
                cat -- "$log"
            done
        else
            printf 'No installation logs yet.\n'
        fi
        ;;
    reset) todo-reset ;;
    restart)
        status >/dev/null
        export CYG_SYS_BASHRC=1
        exec bash --noprofile --rcfile "$TODO_PACKAGE_ROOT/shell.rc" -i
        ;;
    verify) bash "$TODO_PACKAGE_ROOT/self-check.sh" ;;
    *) printf 'Usage: %s {install|status|logs|reset|restart|verify}\n' "$0" >&2; exit 2 ;;
esac
