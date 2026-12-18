TODO.TXT CLI - PORTABLE WINDOWS TEST PACKAGE

Requires a Windows x86_64 desktop. Bash and command-line tools are bundled;
no separate Git installation, WSL or administrator access is required.

Extract the complete ZIP, then open Start-Todo.cmd. At the todo> prompt:
    todo add "Buy milk +shopping @home"
    todo ls
    todo pri 1 A
    todo do 1
Use "todo help" for CLI commands and "exit" to close the terminal.

Tasks persist in data/todo.txt, data/done.txt and data/report.txt.
"todo-reset" empties only those three package-local files.
Normal user configuration is not loaded. No credentials are included.

Verify-Package.cmd checks bundled tools and CLI behavior with temporary data.
For unattended checks, run Verify-Package.cmd --no-pause.
Manage-Todo.cmd supports install, status, logs, reset, restart and verify.
Installation preserves data; todo-status and todo-logs show diagnostics.

app/ contains the source snapshot, LICENSE and original tests. The upstream
Makefile generates the executable. VERSION-FILE retains the snapshot version
because the archive has no Git metadata. BUILD-INFO.json records the source,
runtime and build-tool hashes. FILES.sha256 records initial package hashes;
task files and logs change during use.

runtime/ contains the official MinGit distribution with its notices,
licenses and component versions retained. Its sh.exe is copied unchanged
as bash.exe to enable Bash's regular interactive mode. GNU Make and chmod
come from the pinned Git for Windows SDK recorded in BUILD-INFO.json.

Runtime and component source information:
https://github.com/git-for-windows/git
https://github.com/git-for-windows/MSYS2-packages
https://github.com/git-for-windows/MINGW-packages
See runtime/etc/package-versions.txt for bundled component versions.
Packaging scripts and configuration use the project's GPL-3.0 license.
