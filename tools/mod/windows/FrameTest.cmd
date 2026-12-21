@echo off
setlocal
cd /d "%~dp0"
set "APPDATA=%~dp0profile"
if not exist "%APPDATA%" mkdir "%APPDATA%"
set "FORTYKART_FRAME_TIMING=1"
set "FORTYKART_FRAME_CAP="
"%~dp0supertuxkart.exe" --stdout-dir="%APPDATA%" %*
exit /b %errorlevel%
