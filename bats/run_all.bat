@echo off
chcp 65001 >nul
setlocal EnableDelayedExpansion

echo [INFO] Запуск полного стека (API + GUI)...

:: Проверяем наличие venv
if not exist "%~dp0..\env\Scripts\activate.bat" (
    echo [ERROR] Виртуальное окружение не найдено!
    pause
    exit /b 1
)

:: Активируем окружение в ТЕКУЩЕМ процессе
call "%~dp0..\env\Scripts\activate.bat"
cd /d "%~dp0.."

echo [INFO] Запуск FastAPI сервера в фоне...
:: Запускаем API в новом окне, но с тем же активированным env
start "CliqueSolver API" cmd /c "uvicorn web.main:app --reload --app-dir ."

:: Даем API 3 секунды на старт
timeout /t 3 /nobreak >nul

echo [INFO] Запуск графического интерфейса...
:: Запускаем GUI прямо здесь, без start, чтобы он использовал текущий env
python main.py

pause