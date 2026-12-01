# main.py
import os
import sys
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QPalette, QColor
from gui.app import MainWindow

# ===== НАСТРОЙКИ ТЕМЫ =====
# Цвета в формате RGB
COLOR_WINDOW_BG = (53, 53, 53)         # Фон окон
COLOR_WINDOW_TEXT = (255, 255, 255)    # Цвет текста
COLOR_BASE_BG = (25, 25, 25)           # Фон полей ввода и таблиц
COLOR_HIGHLIGHT = (42, 130, 218)       # Цвет выделения (синий)
# =========================

# ===== НАСТРОЙКИ ОКНА В DOCKER (VNC) =====
DOCKER_WINDOW_WIDTH_OFFSET = 30   # Отступ по ширине (чтобы не обрезалось по бокам)
DOCKER_WINDOW_HEIGHT_OFFSET = 80  # Отступ по высоте (чтобы влезли нижние кнопки)
# =========================================

def apply_dark_theme(app: QApplication):
    """
    Применяет глобальную тёмную тему к приложению.
    Устанавливает стиль Fusion и переопределяет палитру цветов.
    """
    app.setStyle("Fusion") 
    palette = QPalette()
    
    # Основные цвета фона и текста
    palette.setColor(QPalette.Window, QColor(*COLOR_WINDOW_BG))
    palette.setColor(QPalette.WindowText, QColor(*COLOR_WINDOW_TEXT))
    palette.setColor(QPalette.Base, QColor(*COLOR_BASE_BG))
    palette.setColor(QPalette.AlternateBase, QColor(*COLOR_WINDOW_BG))
    palette.setColor(QPalette.ToolTipBase, QColor(*COLOR_WINDOW_TEXT))
    palette.setColor(QPalette.ToolTipText, QColor(*COLOR_WINDOW_TEXT))
    palette.setColor(QPalette.Text, QColor(*COLOR_WINDOW_TEXT))
    
    # Цвета элементов управления (кнопки и выделение)
    palette.setColor(QPalette.Button, QColor(*COLOR_WINDOW_BG))
    palette.setColor(QPalette.ButtonText, QColor(*COLOR_WINDOW_TEXT))
    palette.setColor(QPalette.Highlight, QColor(*COLOR_HIGHLIGHT))
    palette.setColor(QPalette.HighlightedText, QColor(*COLOR_WINDOW_TEXT))
    
    app.setPalette(palette)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    
    is_docker = os.environ.get('RUNNING_IN_DOCKER', 'false').lower() == 'true'
    
    if is_docker:
        apply_dark_theme(app)
    
    window = MainWindow()
    
    if is_docker:
        # Получаем доступную область экрана виртуальной машины
        screen = app.primaryScreen().availableGeometry()
        
        # Вычисляем размеры с учетом отступов, чтобы окно не обрезалось рамками VNC
        w = screen.width() - DOCKER_WINDOW_WIDTH_OFFSET
        h = screen.height() - DOCKER_WINDOW_HEIGHT_OFFSET
        
        window.setGeometry(0, 0, w, h)
        window.show()
    else:
        window.showMaximized()
        
    sys.exit(app.exec())