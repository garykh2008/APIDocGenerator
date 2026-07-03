@echo off
setlocal enabledelayedexpansion

echo ==========================================
echo   Building Modern App Executable
echo ==========================================

:: --- [Name Discovery Logic] ---
:: 1. Default to folder name
for %%I in (.) do set "DETECTED_NAME=%%~nxI"
set "APP_NAME=%DETECTED_NAME%"

:: 2. Override if argument provided: build_exe.bat MyCustomName
if not "%~1"=="" (
    set "APP_NAME=%~1"
) else (
    :: 3. Override if app_name.txt exists
    if exist app_name.txt (
        set /p APP_NAME=<app_name.txt
    )
)

:: 4. Extract version from ui/windows/preview_window.py
set "APP_VERSION="
for /f "tokens=2 delims== " %%a in ('findstr /B /C:"VERSION =" ui\windows\preview_window.py') do (
    set "VERSION_RAW=%%a"
    set "VERSION_RAW=!VERSION_RAW:"=!"
    set "APP_VERSION=_v!VERSION_RAW!"
)

echo Target App Name: !APP_NAME!!APP_VERSION!
echo.

echo [1/4] Installing dependencies...
pip install -r requirements.txt

echo [2/4] Cleaning old build files...
if exist build rd /s /q build
if exist dist rd /s /q dist

echo [3/4] Running PyInstaller...
:: Optimization: Excluding modules we definitely don't use to save space.
pyinstaller --noconsole --onefile ^
    --add-data "assets;assets" ^
    --name "!APP_NAME!!APP_VERSION!" ^
    --clean ^
    --exclude-module "PySide6.QtBluetooth" ^
    --exclude-module "PySide6.QtMultimedia" ^
    --exclude-module "PySide6.QtNfc" ^
    --exclude-module "PySide6.QtSensors" ^
    --exclude-module "PySide6.QtPdf" ^
    --exclude-module "PySide6.QtPdfWidgets" ^
    --exclude-module "PySide6.QtQuick" ^
    --exclude-module "PySide6.QtQml" ^
    --exclude-module "PySide6.QtRemoteObjects" ^
    --exclude-module "PySide6.QtSpatialAudio" ^
    --exclude-module "PySide6.QtSql" ^
    --exclude-module "PySide6.QtTest" ^
    --exclude-module "PySide6.QtXml" ^
    --exclude-module "PySide6.QtWebEngineCore" ^
    --exclude-module "PySide6.QtWebEngineWidgets" ^
    main.py

echo.
echo [4/4] Build complete! 
echo Check the 'dist/!APP_NAME!!APP_VERSION!.exe' file.
echo ==========================================
pause
