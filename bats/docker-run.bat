@echo off
setlocal EnableDelayedExpansion

set "DOCKER_PATH=C:\Users\Admin\AppData\Local\Programs\DockerDesktop\Docker Desktop.exe"
set "IMAGE_NAME=clique-solver"

:: Переходим в корневую папку проекта
cd /d "%~dp0.."
set "PROJECT_DIR=%CD%"

echo [INFO] Project path: "%PROJECT_DIR%"
echo [INFO] Checking Docker Desktop...

docker info >nul 2>&1
if %ERRORLEVEL% equ 0 goto docker_ready

echo [WARN] Starting Docker Desktop...
if not exist "%DOCKER_PATH%" (
    echo [ERROR] Docker Desktop not found at: "%DOCKER_PATH%"
    pause
    exit /b 1
)

start "" "%DOCKER_PATH%"
echo [INFO] Waiting for Docker API (up to 60 sec)...

set /a COUNT=0
:wait_docker
timeout /t 3 /nobreak >nul
docker info >nul 2>&1
if %ERRORLEVEL% equ 0 goto docker_ready

set /a COUNT+=3
if !COUNT! geq 60 (
    echo [ERROR] Docker API timeout.
    pause
    exit /b 1
)
goto wait_docker

:docker_ready
echo [OK] Docker API is ready.

echo [INFO] Removing old container if exists...
docker rm -f clique-solver >nul 2>&1

:: Проверка флага --build
if /I "%~1"=="--build" goto build_image

:: Проверка наличия образа
set "IMAGE_ID="
for /f "tokens=*" %%i in ('docker images -q %IMAGE_NAME% 2^>nul') do set "IMAGE_ID=%%i"
if "%IMAGE_ID%"=="" goto build_image

echo [OK] Image %IMAGE_NAME% exists. Skipping build.
goto run_container

:build_image
echo [INFO] Building image %IMAGE_NAME%...
docker build -t %IMAGE_NAME% .
if %ERRORLEVEL% neq 0 (
    echo [ERROR] Docker build failed!
    pause
    exit /b 1
)

:run_container
echo [INFO] Starting container and TightVNC Viewer...

:: Запускаем VNC-клиент в фоне с задержкой 3 сек, чтобы x11vnc внутри контейнера успел подняться
if exist "%PROJECT_DIR%\tvnviewer.exe" (
    start "" cmd /c "timeout /t 3 /nobreak >nul & start "" "%PROJECT_DIR%\tvnviewer.exe" localhost::5901"
) else (
    echo [WARN] tvnviewer.exe not found in "%PROJECT_DIR%". Connect manually to localhost:5901.
)

docker run --rm -it --name clique-solver -p 5901:5901 -v "%PROJECT_DIR%":/app %IMAGE_NAME%

pause
