@echo off
rem Downloads the latest Sunshine OS ISO straight from GitHub (no Cloudflare), joins its parts and checks it.
rem Needs Windows 10 or newer. Run it again after a broken connection: it continues where it stopped.
setlocal enabledelayedexpansion
cd /d "%~dp0"
curl -fsSL -o latest.txt https://tak0dan.github.io/sunshineos-site/download/latest.txt || goto :fail
set "parts="
for /f "tokens=1,2" %%a in (latest.txt) do (
  if "%%a"=="file" set "file=%%b"
  if "%%a"=="sha256" set "want=%%b"
  if "%%a"=="part" (
    for %%n in ("%%b") do set "part=%%~nxn"
    echo Downloading !part!
    curl -fL --retry 5 -C - -o "!part!" "%%b" || if not exist "!part!" goto :fail
    if defined parts (set "parts=!parts!+"!part!"") else set "parts="!part!""
  )
)
echo Joining and checking...
copy /b !parts! "%file%" >nul || goto :fail
certutil -hashfile "%file%" SHA256 | findstr /i /x "%want%" >nul || (del "%file%" & echo The checksum does not match. Delete the .part files and run this again. & pause & exit /b 1)
for /f "tokens=1,2" %%a in (latest.txt) do if "%%a"=="part" for %%n in ("%%b") do del "%%~nxn"
del latest.txt
echo Done: %~dp0%file%
pause
exit /b 0
:fail
echo The download failed. Check the connection and run this again.
pause
exit /b 1
