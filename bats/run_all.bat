@echo off
chcp 65001 >nul
echo [INFO] Запуск всего проекта (API + Клиент)...

if not exist "%~dp0..\env\Scripts\activate.bat" (
    echo [ERROR] Виртуальное окружение не найдено!
    pause
    exit /b 1
)

echo [INFO] Запуск FastAPI сервера в отдельном окне...
:: Запускаем отдельный батник в новом окне
start "CliqueSolver API" cmd /c "%~dp0run_api.bat"

timeout /t 3 /nobreak >nul

echo [INFO] Запуск десктопного приложения...
call "%~dp0..\env\Scripts\activate.bat"
cd /d "%~dp0.."
python main.py

pause