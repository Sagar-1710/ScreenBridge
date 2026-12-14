@echo off
rem Build dist\ScreenBridge\ScreenBridge.exe and installer_output\ScreenBridge_Portable.zip.
setlocal
cd /d "%~dp0"

set "PY=py"
where py >nul 2>nul || set "PY=python"
%PY% --version >nul 2>nul
if errorlevel 1 (
    echo Python was not found. Install Python 3.11 or later.
    pause
    exit /b 1
)

echo Installing dependencies ...
%PY% -m pip install --disable-pip-version-check --quiet -r requirements.txt
if errorlevel 1 goto :error
%PY% -m pip install --disable-pip-version-check --quiet pyinstaller==6.22.3
if errorlevel 1 goto :error

echo Cleaning old output ...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
if exist installer_output rmdir /s /q installer_output

rem Write the build date and time into ui\build_info.py for the About card.
echo Stamping the build ...
%PY% tools\stamp_build.py
if errorlevel 1 goto :error

echo Building the app folder ...
%PY% -m PyInstaller build.spec --noconfirm --clean
if errorlevel 1 goto :error

echo Copying license files ...
copy /y LICENSE.txt "dist\ScreenBridge\LICENSE.txt" >nul
copy /y THIRD_PARTY_NOTICES.txt "dist\ScreenBridge\THIRD_PARTY_NOTICES.txt" >nul
copy /y README.md "dist\ScreenBridge\README.md" >nul

if not exist dist\ScreenBridge\ScreenBridge.exe (
    echo The build did not make dist\ScreenBridge\ScreenBridge.exe
    goto :error
)

echo Making the portable ZIP ...
if not exist installer_output mkdir installer_output
powershell -NoProfile -ExecutionPolicy Bypass -Command ^
  "Compress-Archive -Path 'dist\ScreenBridge' -DestinationPath 'installer_output\ScreenBridge_Portable.zip' -Force"
if errorlevel 1 goto :error

echo.
echo Done.
echo App folder:     dist\ScreenBridge\ScreenBridge.exe
echo Portable ZIP:   installer_output\ScreenBridge_Portable.zip
exit /b 0

:error
echo.
echo Build failed. Read the messages above.
pause
exit /b 1
