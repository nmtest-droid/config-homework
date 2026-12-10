@echo off
setlocal
chcp 65001 >nul
cd /d "%~dp0"

if not exist "src\main.py" (
    echo ERROR: Put this run.bat file into the project root folder.
    echo The folder must contain the src directory.
    pause
    exit /b 1
)

set "INPUT=%~1"
set "OUTPUT=%~2"

if not defined INPUT set "INPUT=examples\shop.conf"
if not defined OUTPUT set "OUTPUT=output.toml"

where python >nul 2>nul
if errorlevel 1 (
    echo ERROR: Python was not found. Install Python and add it to PATH.
    pause
    exit /b 1
)

python -m src.main "%INPUT%" "%OUTPUT%"
if errorlevel 1 (
    echo.
    echo ERROR: Conversion failed.
    pause
    exit /b 1
)

echo.
echo SUCCESS: TOML file created: "%OUTPUT%"
pause
exit /b 0
