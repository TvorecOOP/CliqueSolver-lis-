from PySide6.QtWidgets import (QGraphicsView, QGraphicsEllipseItem, QGraphicsLineItem, QGraphicsItem)
from PySide6.QtGui import QPen, QBrush, QColor, QPainter
from PySide6.QtCore import Qt

# ===== НАСТРОЙКИ ВНЕШНЕГО ВИДА ГРАФА =====

# Настройки зума (ZoomableView)
ZOOM_MIN = 0.5           # Минимальный масштаб (50%)
ZOOM_MAX = 2.0           # Максимальный масштаб (200%)
ZOOM_STEP = 1.15         # Шаг изменения масштаба (чем больше, тем быстрее зум)

# Настройки вершины (VertexItem)
VERTEX_RADIUS = 20               # Радиус круга вершины в пикселях
VERTEX_FONT_SIZE = 12            # Размер шрифта для ID вершины
COLOR_VERTEX_DEFAULT = "white"   # Цвет вершины по умолчанию
COLOR_VERTEX_SELECTED = "#1E90FF" # Синий (когда пользователь тащит мышкой)
COLOR_VERTEX_CLIQUE = "red"      # Красный (когда вершина входит в клику)
COLOR_TEXT_DEFAULT = "black"     # Цвет текста обычной вершины
COLOR_TEXT_ACTIVE = "white"      # Цвет текста выделенной вершины

# Настройки ребра (EdgeItem)
EDGE_WIDTH = 1.5                 # Толщина линии связи
COLOR_EDGE_DEFAULT = "gray"      # Цвет связи по умолчанию
# ==========================================

class ZoomableView(QGraphicsView):
    """
    Кастомный QGraphicsView, который поддерживает масштабирование (зум) 
    при зажатии клавиши Ctrl и прокрутке колесика мыши.
    """
    def __init__(self, scene):
        super().__init__(scene)
        self.setRenderHint(QPainter.Antialiasing) # Сглаживание линий
        self.zoom_level = 1.0

    def wheelEvent(self, event):
        # Проверяем, зажат ли Ctrl
        if event.modifiers() == Qt.ControlModifier:
            delta = event.angleDelta().y()
            # Вычисляем множитель (увеличиваем или уменьшаем)
            zoom_factor = ZOOM_STEP if delta > 0 else 1 / ZOOM_STEP
            new_zoom = self.zoom_level * zoom_factor
            
            # Ограничиваем зум (чтобы не улететь в бесконечность)
            if ZOOM_MIN <= new_zoom <= ZOOM_MAX:
                self.zoom_level = new_zoom
                self.scale(zoom_factor, zoom_factor)
        else:
            # Если Ctrl не зажат, работает обычная прокрутка
            super().wheelEvent(event)


class VertexItem(QGraphicsEllipseItem):
    """
    Графическое представление вершины графа (круг с цифрой внутри).
    Поддерживает перемещение мышью.
    """
    def __init__(self, v_id, x, y, main_window_ref):
        super().__init__(-VERTEX_RADIUS, -VERTEX_RADIUS, VERTEX_RADIUS * 2, VERTEX_RADIUS * 2)
        self.v_id = v_id
        self.main_window = main_window_ref
        self.setPos(x, y)
        self.in_clique = False
        
        self.setBrush(QBrush(QColor(COLOR_VERTEX_DEFAULT)))
        self.setPen(QPen(Qt.black, 2))
        
        # Флаги: разрешаем двигать мышкой и отслеживать изменения позиции
        self.setFlag(QGraphicsItem.ItemIsMovable)
        self.setFlag(QGraphicsItem.ItemIsSelectable)
        self.setFlag(QGraphicsItem.ItemSendsGeometryChanges)
        
        self.edges = [] # Список привязанных к этой вершине ребер

    def paint(self, painter, option, widget=None):
        """Переопределяем отрисовку, чтобы менять цвет в зависимости от состояния."""
        if self.isSelected():
            # Пользователь тащит вершину (синяя)
            brush_color = QColor(COLOR_VERTEX_SELECTED)
            text_color = QColor(COLOR_TEXT_ACTIVE)
            pen = QPen(QColor("#000080"), 2)
        elif self.in_clique:
            # Вершина входит в максимальную клику (красная)
            brush_color = QColor(COLOR_VERTEX_CLIQUE)
            text_color = QColor(COLOR_TEXT_ACTIVE)
            pen = QPen(QColor("darkred"), 2)
        else:
            # Обычная вершина (белая)
            brush_color = QColor(COLOR_VERTEX_DEFAULT)
            text_color = QColor(COLOR_TEXT_DEFAULT)
            pen = QPen(Qt.black, 2)
        
        painter.setBrush(QBrush(brush_color))
        painter.setPen(pen)
        painter.drawEllipse(-VERTEX_RADIUS, -VERTEX_RADIUS, VERTEX_RADIUS * 2, VERTEX_RADIUS * 2)
        
        # Рисуем текст (ID вершины) по центру
        painter.setPen(QPen(text_color))
        font = painter.font()
        font.setPointSize(VERTEX_FONT_SIZE)
        font.setBold(True)
        painter.setFont(font)
        painter.drawText(self.boundingRect(), Qt.AlignCenter, str(self.v_id))

    def itemChange(self, change, value):
        """Вызывается при перемещении вершины. Обновляет положение ребер."""
        if change == QGraphicsItem.ItemPositionHasChanged:
            for edge in self.edges:
                edge.update_position()
        return super().itemChange(change, value)


class EdgeItem(QGraphicsLineItem):
    """
    Графическое представление связи (линии) между двумя вершинами.
    """
    def __init__(self, v1_item, v2_item):
        super().__init__()
        self.v1 = v1_item
        self.v2 = v2_item
        
        # Сообщаем вершинам, что у них появилось новое ребро
        self.v1.edges.append(self)
        self.v2.edges.append(self)
        
        self.setPen(QPen(QColor(COLOR_EDGE_DEFAULT), EDGE_WIDTH))
        self.setZValue(-1) # Отправляем линии на задний план (под вершины)
        self.update_position()

    def update_position(self):
        """Обновляет координаты линии, чтобы она соединяла центры вершин."""
        p1 = self.v1.pos()
        p2 = self.v2.pos()
        self.setLine(p1.x(), p1.y(), p2.x(), p2.y())