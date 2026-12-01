# main.py
import os
import sys
from PySide6.QtWidgets import QApplication
from gui.app import MainWindow

def apply_dark_theme(app):
    """Применяет глобальную темную тему к приложению."""
    from PySide6.QtGui import QPalette, QColor
    
    app.setStyle("Fusion") 
    palette = QPalette()
    
    # Основные цвета фона и текста
    palette.setColor(QPalette.Window, QColor(53, 53, 53))
    palette.setColor(QPalette.WindowText, QColor(255, 255, 255))
    palette.setColor(QPalette.Base, QColor(25, 25, 25))
    palette.setColor(QPalette.AlternateBase, QColor(53, 53, 53))
    palette.setColor(QPalette.ToolTipBase, QColor(255, 255, 255))
    palette.setColor(QPalette.ToolTipText, QColor(255, 255, 255))
    palette.setColor(QPalette.Text, QColor(255, 255, 255))
    
    # Цвета элементов управления
    palette.setColor(QPalette.Button, QColor(53, 53, 53))
    palette.setColor(QPalette.ButtonText, QColor(255, 255, 255))
    palette.setColor(QPalette.Highlight, QColor(42, 130, 218))
    palette.setColor(QPalette.HighlightedText, QColor(255, 255, 255))
    
    app.setPalette(palette)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    
    # Проверяем, запущены ли мы в Docker
    is_docker = os.environ.get('RUNNING_IN_DOCKER', 'false').lower() == 'true'
    
    if is_docker:
        apply_dark_theme(app)
    
    window = MainWindow()
    
    if is_docker:
        # Получаем доступную область экрана виртуальной машины
        screen = app.primaryScreen().availableGeometry()
        # Отнимаем по 30 пикселей с каждой стороны, чтобы окно гарантированно влезло
        window.setGeometry(0, 0, screen.width() - 30, screen.height() - 80)
        window.show()
    else:
        window.showMaximized()
        
    sys.exit(app.exec())