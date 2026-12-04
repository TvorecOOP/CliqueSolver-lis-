FROM python:3.10-slim

# Системные зависимости для Qt/PySide6 + инфраструктура для VNC
RUN apt-get update && apt-get install -y --no-install-recommends \
    libgl1 libegl1 libglib2.0-0 libfontconfig1 libxrender1 \
    libxcb-cursor0 libxkbcommon-x11-0 libxcb-icccm4 libxcb-image0 \
    libxcb-keysyms1 libxcb-randr0 libxcb-render-util0 libxcb-shape0 \
    libxcb-xfixes0 libxcb-xinerama0 libxcb-xkb1 libx11-xcb1 \
    libsm6 libice6 libdbus-1-3 \
    xvfb x11vnc \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

ENV PYTHONUNBUFFERED=1
# Переменная-маркер для определения запуска в Docker
ENV RUNNING_IN_DOCKER=true
# Переменная для указания виртуального дисплея
ENV DISPLAY=:99

# Разбиваем запуск на несколько шагов для читаемости:
# 1. Запускаем виртуальный экран (Xvfb)
# 2. Запускаем VNC-сервер
# 3. Запускаем FastAPI сервер в фоне
# 4. Ждем пару секунд и запускаем само приложение
CMD Xvfb :99 -screen 0 1920x1080x24 & \
    sleep 2 && \
    x11vnc -display :99 -forever -nopw -shared -rfbport 5901 & \
    sleep 1 && \
    uvicorn web.main:app --host 127.0.0.1 --port 8000 & \
    sleep 2 && \
    python main.py