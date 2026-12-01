from PySide6.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QFrame
from PySide6.QtCore import Qt

# ===== НАСТРОЙКИ ОКНА СПРАВКИ =====
WINDOW_TITLE = "Справка"
WINDOW_WIDTH = 540
WINDOW_HEIGHT = 620

# Цвета (в формате HEX)
COLOR_BG_DIALOG = "#1e1e1e"      # Фон самого окна
COLOR_BG_CARD = "#282828"        # Фон карточек
COLOR_BORDER_CARD = "#383838"    # Обводка карточек
COLOR_TEXT_MAIN = "#ffffff"      # Основной белый текст
COLOR_TEXT_SUB = "#9e9e9e"       # Серый текст (подзаголовок)
COLOR_TEXT_TITLE = "#4da6ff"     # Синий заголовок секций
COLOR_BTN_PRIMARY = "#1E90FF"    # Цвет кнопки "Понятно"
COLOR_BTN_HOVER = "#3aa0ff"      # Цвет кнопки при наведении

# Размеры
BTN_CLOSE_WIDTH = 160
BTN_CLOSE_HEIGHT = 38
BADGE_WIDTH = 165                # Ширина плашки для клавиш (ЛКМ, ПКМ и т.д.)
# ==================================

class HelpWindow(QDialog):
    """
    Модальное окно со справкой (руководством пользователя).
    Открывается поверх главного окна.
    """
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle(WINDOW_TITLE)
        self.setFixedSize(WINDOW_WIDTH, WINDOW_HEIGHT)
        
        # Применяем стили (CSS-подобный синтаксис Qt Style Sheets)
        self.setStyleSheet(f"""
            QDialog {{
                background-color: {COLOR_BG_DIALOG};
                color: #f0f0f0;
                font-family: 'Segoe UI', sans-serif;
            }}
            QFrame#card {{
                background-color: {COLOR_BG_CARD};
                border: 1px solid {COLOR_BORDER_CARD};
                border-radius: 10px;
            }}
            QLabel#sectionTitle {{
                font-size: 15px;
                font-weight: bold;
                color: {COLOR_TEXT_TITLE};
            }}
            QLabel#badge {{
                background-color: #363636;
                border: 1px solid #4d4d4d;
                border-radius: 5px;
                padding: 3px 8px;
                font-size: 12px;
                font-weight: bold;
                color: #ffffff;
            }}
            QLabel#descText {{
                font-size: 13px;
                color: #d0d0d0;
            }}
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(14)

        # --- Заголовок окна ---
        title = QLabel("Руководство пользователя")
        title.setStyleSheet(f"font-size: 22px; font-weight: bold; color: {COLOR_TEXT_MAIN};")
        layout.addWidget(title)

        subtitle = QLabel(
            "Визуализатор поиска максимальной клики в неориентированном графе "
            "с помощью алгоритма Брона — Кербоша."
        )
        subtitle.setWordWrap(True)
        subtitle.setStyleSheet(f"font-size: 13px; color: {COLOR_TEXT_SUB}; margin-bottom: 4px;")
        layout.addWidget(subtitle)

        # --- Карточка 1: Управление мышью ---
        controls = [
            ("ЛКМ на вершине", "Перетащить вершину по холсту"),
            ("ПКМ по вершине", "Потянуть до другой вершины для создания ребра"),
            ("Двойной ЛКМ (пусто)", "Создать новую вершину"),
            ("Двойной ЛКМ (объект)", "Удалить вершину или ребро"),
            ("Ctrl + Колёсико", "Изменить масштаб графа"),
        ]
        layout.addWidget(self._create_card("Управление на холсте", controls))

        # --- Карточка 2: Кнопки интерфейса ---
        buttons = [
            ("Сгенерировать граф", "Создаёт случайный граф из 8 вершин"),
            ("Найти клику", "Подсвечивает максимальную клику красным и пишет в БД"),
            ("Очистить", "Полностью очищает холст и текущее состояние в БД"),
        ]
        layout.addWidget(self._create_card("Панель действий", buttons))

        layout.addStretch()

        # --- Кнопка закрытия ---
        btn_close = QPushButton("Понятно")
        btn_close.setCursor(Qt.PointingHandCursor)
        btn_close.setFixedSize(BTN_CLOSE_WIDTH, BTN_CLOSE_HEIGHT)
        btn_close.setStyleSheet(f"""
            QPushButton {{
                background-color: {COLOR_BTN_PRIMARY};
                color: #ffffff;
                border: none;
                border-radius: 8px;
                font-weight: bold;
                font-size: 14px;
            }}
            QPushButton:hover {{
                background-color: {COLOR_BTN_HOVER};
            }}
            QPushButton:pressed {{
                background-color: #187bcd;
            }}
        """)
        btn_close.clicked.connect(self.accept)
        layout.addWidget(btn_close, alignment=Qt.AlignCenter)

    def _create_card(self, header_text: str, items: list) -> QFrame:
        """
        Вспомогательный метод для создания красивой карточки (рамки) с заголовком и списком.
        """
        card = QFrame()
        card.setObjectName("card") # Привязка к стилю QFrame#card
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(16, 14, 16, 14)
        card_layout.setSpacing(10)

        header = QLabel(header_text)
        header.setObjectName("sectionTitle")
        card_layout.addWidget(header)

        # Проходимся по списку элементов (управление или кнопки)
        for key, desc in items:
            row = QHBoxLayout()
            row.setSpacing(10)

            # Плашка с названием (например, ЛКМ на вершине)
            badge = QLabel(key)
            badge.setObjectName("badge")
            badge.setFixedWidth(BADGE_WIDTH)
            badge.setAlignment(Qt.AlignCenter)

            # Текст описания
            text = QLabel(desc)
            text.setObjectName("descText")
            text.setWordWrap(True)

            row.addWidget(badge)
            row.addWidget(text, stretch=1)
            card_layout.addLayout(row)

        return card