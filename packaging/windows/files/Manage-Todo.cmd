@echo off
setlocal
cd /d "%~dp0"
set "PATH=%~dp0runtime\usr\bin;%SystemRoot%\System32;%SystemRoot%"
set "BASH_ENV="
set "ENV="
set "CYG_SYS_BASHRC=1"
"%~dp0runtime\usr\bin\bash.exe" --noprofile --norc "%~dp0e2e\windows\install-todo.sh" %*
exit /b %errorlevel%
