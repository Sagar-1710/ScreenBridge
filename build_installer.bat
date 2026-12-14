@echo off
rem Compile installer.iss into installer_output\ScreenBridge_Setup.exe with Inno Setup 6.
setlocal
cd /d "%~dp0"

if not exist "dist\ScreenBridge\ScreenBridge.exe" (
    echo The app folder is missing. Run build_exe.bat first.
    pause
    exit /b 1
)

rem Use the ISCC path from the environment when it is set.
if defined ISCC if exist "%ISCC%" goto :have_iscc

set "ISCC=%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe"
if not exist "%ISCC%" set "ISCC=%ProgramFiles%\Inno Setup 6\ISCC.exe"
if not exist "%ISCC%" set "ISCC=%LOCALAPPDATA%\Programs\Inno Setup 6\ISCC.exe"
if not exist "%ISCC%" (
    echo Inno Setup 6 was not found.
    echo Install it from https://jrsoftware.org/isdl.php and run this file again.
    pause
    exit /b 1
)

:have_iscc
if not exist installer_output mkdir installer_output

echo Compiling the installer ...
"%ISCC%" installer.iss
if errorlevel 1 (
    echo.
    echo The installer build failed. Read the messages above.
    pause
    exit /b 1
)

echo.
echo Done: installer_output\ScreenBridge_Setup.exe
exit /b 0
