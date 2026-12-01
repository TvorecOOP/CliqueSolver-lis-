@echo off
chcp 65001 >nul
setlocal EnableDelayedExpansion

set "DOCKER_PATH=C:\Users\Admin\AppData\Local\Programs\DockerDesktop\Docker Desktop.exe"

echo [INFO] Проверка Docker Desktop...
tasklist /FI "IMAGENAME eq Docker Desktop.exe" 2>NUL | find /I /N "Docker Desktop.exe">NUL
if "%ERRORLEVEL%"=="0" (
    echo [OK] Docker Desktop запущен.
) else (
    echo [WARN] Запуск Docker Desktop...
    start "" "%DOCKER_PATH%"
    timeout /t 15 /nobreak >nul
)

docker info >nul 2>&1
if %ERRORLEVEL% neq 0 (
    echo [ERROR] Docker API недоступен. Дождитесь зеленой надписи внизу экрана Docker Desktop.
    pause & exit /b 1
)

echo [INFO] Очистка старого контейнера (если он завис в фоне)...
docker rm -f clique-solver >nul 2>&1

echo [INFO] Сборка образа clique-solver...
docker build -t clique-solver "%~dp0.."
if %ERRORLEVEL% neq 0 ( pause & exit /b 1 )

echo [INFO] Запуск контейнера с встроенным VNC-сервером...
echo [INFO] Подключитесь через любой VNC-клиент к адресу: localhost:5901
docker run --rm -it ^
    --name clique-solver ^
    -p 5901:5901 ^
    -v "%~dp0..":/app ^
    clique-solver

pause