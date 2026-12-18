@echo off
setlocal
cd /d "%~dp0"
set "PATH=%~dp0runtime\usr\bin;%SystemRoot%\System32;%SystemRoot%"
set "BASH_ENV="
set "ENV="
set "CYG_SYS_BASHRC=1"
if not exist "%~dp0runtime\usr\bin\bash.exe" (
  echo Extract the complete ZIP before starting the application.
  pause
  exit /b 1
)
"%~dp0runtime\usr\bin\bash.exe" --noprofile --norc "%~dp0e2e\windows\install-todo.sh" install
if errorlevel 1 (
  pause
  exit /b 1
)
start "todo.txt CLI" "%SystemRoot%\System32\conhost.exe" "%~dp0runtime\usr\bin\bash.exe" --noprofile --rcfile "%~dp0shell.rc" -i
