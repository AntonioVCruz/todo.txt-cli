TODO.TXT CLI - WINDOWS DESKTOP TEST PACKAGE

Requires a 64-bit x86 Windows desktop (Windows 10/11 or compatible Server).
Bash and command-line tools are bundled. No installation, administrator
rights, WSL, existing Git installation, or runtime download is required.

UPLOAD AND START
1. Upload todo-cli-desktop-win64-phase2.zip to the Native Desktop suite.
2. testRigor extracts ZIP uploads on the desktop. Open the extracted
   todo-cli-desktop-win64 folder and double-click Start-Todo.cmd.
3. Wait for the terminal window titled "todo.txt CLI" and the "todo> " prompt.
   The ZIP is extracted, not automatically launched. Each test must arrange
   to open the launcher or reuse the terminal deliberately.
4. Type commands, pressing Enter after each:
      todo-reset
      todo add "Buy milk +shopping @home"
      todo ls
      todo pri 1 A
      todo do 1
      todo ls
5. Use "exit" to close the terminal. Reopen Start-Todo.cmd for another session.

TEST DATA
The data folder contains todo.txt, done.txt and report.txt. Tasks persist
between launches. Start each independent test with "todo-reset" to empty
these three package-local files. This is a testing command and discards
the tasks created in this package. Use "todo help" for the real CLI commands.
No login or credentials are included. User profile configuration is not loaded.
Color output is disabled for readable terminal assertions.

LOCAL VERIFICATION
Double-click Verify-Package.cmd, or type "todo-self-check" in the terminal.
It checks the bundled dependencies and a CLI lifecycle using separate
temporary data. It does not reset or overwrite the main data folder.
For unattended checks: Verify-Package.cmd --no-pause

PROVENANCE
app/ contains the repository snapshot with its LICENSE and original tests.
app/VERSION-FILE supplies the version for this snapshot. The CLI source is
unmodified. BUILD-INFO.json records the exact project commit and runtime
download with its upstream SHA256. FILES.sha256 records initial file hashes;
the data files change during testing.
The source-built script is generated with upstream "make build". The launcher
rechecks installation without resetting data. Manage-Todo.cmd supports install,
status, logs, reset, restart and verify. See e2e/windows/README.md.

runtime/ contains the official MinGit distribution, with its notices,
licenses and package versions retained. Its GNU Bash executable is shipped
as usr/bin/sh.exe; a byte-identical usr/bin/bash.exe copy is added so Bash
uses its regular interactive mode. No credential files or user Git config
are copied from the build computer.
The launcher skips MinGit's Git-specific global interactive shell setup.

Upstream runtime release and corresponding project/source information:
https://github.com/git-for-windows/git/releases/tag/v2.56.1.windows.2
https://github.com/git-for-windows/git
https://github.com/git-for-windows/MSYS2-packages
https://github.com/git-for-windows/MINGW-packages
See runtime/etc/package-versions.txt for the bundled component versions.
Packaging scripts and configuration use the project's GPL-3.0 license.
GNU Make and chmod build tools come from a pinned official Git for Windows SDK
revision recorded in BUILD-INFO.json. Their upstream sources are in the same
MSYS2-packages project linked above. Existing runtime notices remain included.

This package enables a terminal on a Windows desktop. Recognition of terminal
text and keyboard interactions in the target testRigor suite still needs a
cloud smoke test; a local check cannot establish cloud automation reliability.
