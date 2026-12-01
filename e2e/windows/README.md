# Windows terminal environment

This harness packages the Bash CLI for keyboard and terminal text testing on a
Windows x86_64 desktop. The application revision is recorded separately from
the uncommitted harness file hashes.

Build the upload ZIP with `python packaging/windows/build.py`. The builder
checks the pinned runtime and build tool downloads before running the upstream
`make build` target against a clean, LF checkout snapshot. See the builder's
constants for official download URLs and expected hashes. No system
installation or user configuration changes are required.

Extract the ZIP into a writable folder, then run:

```text
Manage-Todo.cmd install
Manage-Todo.cmd status
Manage-Todo.cmd logs
Start-Todo.cmd
```

`install` runs the supported Makefile target and readiness probes. Repeat
installation preserves `data`, `actions`, configuration and logs. Installation
logs have unique filenames. This interpreted application has no server,
database, HTTP endpoint, deployment container or listening port. `status`
checks the built CLI version and listing with the package configuration. No
account or seed service is required.

Inside the terminal, use `todo` for application commands. `todo-restart`
replaces only that terminal's Bash process and reloads configuration,
preserving task files. `todo-status` and `todo-logs` provide readiness and
build information. `exit` closes that terminal; `Start-Todo.cmd` opens another
session. The command `Manage-Todo.cmd restart` starts a fresh interactive
shell in its console.

`todo-reset` or `Manage-Todo.cmd reset` empties exactly `data/todo.txt`,
`data/done.txt` and `data/report.txt`. It preserves configuration, actions,
source, runtime and logs. Create fixtures through ordinary `todo` commands.

`Verify-Package.cmd` checks a CLI lifecycle using a unique temporary directory
and cleans its own fixtures, preserving main task files. `app` contains the
pinned repository snapshot. The version-substituted Makefile output is the
executable used by the interactive `todo` function after install.

Local checks do not establish testRigor terminal recognition, cloud startup,
keyboard interaction, screenshots or reliability. Those require a separately
approved cloud smoke run. This harness alone does not demonstrate a coverage
gap beyond the existing native shell tests.
