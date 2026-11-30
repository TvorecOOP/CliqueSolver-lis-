@echo off
chcp 65001 >nul
echo [INFO] Запуск автоматических тестов...

if not exist "%~dp0..\env\Scripts\activate.bat" (
    echo [ERROR] Виртуальное окружение не найдено!
    pause
    exit /b 1
)

call "%~dp0..\env\Scripts\activate.bat"
cd /d "%~dp0.."
python -m pytest tests/ -v --tb=short

pause