@echo off
chcp 65001 >nul
echo [INFO] Запуск приложения локально...

if not exist "%~dp0..\env\Scripts\activate.bat" (
    echo [ERROR] Виртуальное окружение не найдено!
    echo Создайте его командой: python -m venv env
    pause
    exit /b 1
)

call "%~dp0..\env\Scripts\activate.bat"
cd /d "%~dp0.."
python main.py

pause