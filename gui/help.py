from PySide6.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QFrame
from PySide6.QtCore import Qt


class HelpWindow(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Справка")
        self.setFixedSize(540, 620)
        self.setStyleSheet("""
            QDialog {
                background-color: #1e1e1e;
                color: #f0f0f0;
                font-family: 'Segoe UI', sans-serif;
            }
            QFrame#card {
                background-color: #282828;
                border: 1px solid #383838;
                border-radius: 10px;
            }
            QLabel#sectionTitle {
                font-size: 15px;
                font-weight: bold;
                color: #4da6ff;
            }
            QLabel#badge {
                background-color: #363636;
                border: 1px solid #4d4d4d;
                border-radius: 5px;
                padding: 3px 8px;
                font-size: 12px;
                font-weight: bold;
                color: #ffffff;
            }
            QLabel#descText {
                font-size: 13px;
                color: #d0d0d0;
            }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(14)

        # Заголовок
        title = QLabel("Руководство пользователя")
        title.setStyleSheet("font-size: 22px; font-weight: bold; color: #ffffff;")
        layout.addWidget(title)

        subtitle = QLabel(
            "Визуализатор поиска максимальной клики в неориентированном графе "
            "с помощью алгоритма Брона — Кербоша."
        )
        subtitle.setWordWrap(True)
        subtitle.setStyleSheet("font-size: 13px; color: #9e9e9e; margin-bottom: 4px;")
        layout.addWidget(subtitle)

        # Карточка 1: Управление
        controls = [
            ("ЛКМ на вершине", "Перетащить вершину по холсту"),
            ("ПКМ по вершине", "Потянуть до другой вершины для создания ребра"),
            ("Двойной ЛКМ (пусто)", "Создать новую вершину"),
            ("Двойной ЛКМ (объект)", "Удалить вершину или ребро"),
            ("Ctrl + Колёсико", "Изменить масштаб графа"),
        ]
        layout.addWidget(self._create_card("Управление на холсте", controls))

        # Карточка 2: Кнопки
        buttons = [
            ("Сгенерировать граф", "Создаёт случайный граф из 8 вершин"),
            ("Найти клику", "Подсвечивает максимальную клику красным и пишет в БД"),
            ("Очистить", "Полностью очищает холст и текущее состояние в БД"),
        ]
        layout.addWidget(self._create_card("Панель действий", buttons))

        layout.addStretch()

        # Кнопка закрытия
        btn_close = QPushButton("Понятно")
        btn_close.setCursor(Qt.PointingHandCursor)
        btn_close.setFixedSize(160, 38)
        btn_close.setStyleSheet("""
            QPushButton {
                background-color: #1E90FF;
                color: #ffffff;
                border: none;
                border-radius: 8px;
                font-weight: bold;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #3aa0ff;
            }
            QPushButton:pressed {
                background-color: #187bcd;
            }
        """)
        btn_close.clicked.connect(self.accept)
        layout.addWidget(btn_close, alignment=Qt.AlignCenter)

    def _create_card(self, header_text, items):
        card = QFrame()
        card.setObjectName("card")
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(16, 14, 16, 14)
        card_layout.setSpacing(10)

        header = QLabel(header_text)
        header.setObjectName("sectionTitle")
        card_layout.addWidget(header)

        for key, desc in items:
            row = QHBoxLayout()
            row.setSpacing(10)

            badge = QLabel(key)
            badge.setObjectName("badge")
            badge.setFixedWidth(165)
            badge.setAlignment(Qt.AlignCenter)

            text = QLabel(desc)
            text.setObjectName("descText")
            text.setWordWrap(True)

            row.addWidget(badge)
            row.addWidget(text, stretch=1)
            card_layout.addLayout(row)

        return card
