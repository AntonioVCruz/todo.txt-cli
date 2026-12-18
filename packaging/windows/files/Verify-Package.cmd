@echo off
setlocal
cd /d "%~dp0"
set "PATH=%~dp0runtime\usr\bin;%SystemRoot%\System32;%SystemRoot%"
set "BASH_ENV="
set "ENV="
"%~dp0runtime\usr\bin\bash.exe" --noprofile --norc "%~dp0self-check.sh"
set "check_result=%errorlevel%"
if /i not "%~1"=="--no-pause" pause
exit /b %check_result%
