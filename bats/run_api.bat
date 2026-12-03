@echo off
chcp 65001 >nul
call "%~dp0..\env\Scripts\activate.bat"
cd /d "%~dp0.."

echo [INFO] Запуск Uvicorn с указанием директории...
uvicorn web.main:app --reload --app-dir .

pause