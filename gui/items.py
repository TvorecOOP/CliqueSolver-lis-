from PySide6.QtWidgets import (QGraphicsView, QGraphicsEllipseItem, QGraphicsLineItem, QGraphicsItem)
from PySide6.QtGui import QPen, QBrush, QColor, QPainter
from PySide6.QtCore import Qt

class ZoomableView(QGraphicsView):
    def __init__(self, scene):
        super().__init__(scene)
        self.setRenderHint(QPainter.Antialiasing)
        self.zoom_level = 1.0

    def wheelEvent(self, event):
        if event.modifiers() == Qt.ControlModifier:
            delta = event.angleDelta().y()
            zoom_factor = 1.15 if delta > 0 else 1 / 1.15
            new_zoom = self.zoom_level * zoom_factor
            if 0.5 <= new_zoom <= 2.0:
                self.zoom_level = new_zoom
                self.scale(zoom_factor, zoom_factor)
        else:
            super().wheelEvent(event)

class VertexItem(QGraphicsEllipseItem):
    def __init__(self, v_id, x, y, main_window_ref):
        super().__init__(-20, -20, 40, 40)
        self.v_id = v_id
        self.main_window = main_window_ref
        self.setPos(x, y)
        self.in_clique = False
        self.setBrush(QBrush(QColor("white")))
        self.setPen(QPen(Qt.black, 2))
        self.setFlag(QGraphicsItem.ItemIsMovable)
        self.setFlag(QGraphicsItem.ItemIsSelectable)
        self.setFlag(QGraphicsItem.ItemSendsGeometryChanges)
        self.edges = []

    def paint(self, painter, option, widget=None):
        if self.isSelected():
            brush_color = QColor("#1E90FF")
            text_color = QColor("white")
            pen = QPen(QColor("#000080"), 2)
        elif self.in_clique:
            brush_color = QColor("red")
            text_color = QColor("white")
            pen = QPen(QColor("darkred"), 2)
        else:
            brush_color = QColor("white")
            text_color = QColor("black")
            pen = QPen(Qt.black, 2)
        
        painter.setBrush(QBrush(brush_color))
        painter.setPen(pen)
        painter.drawEllipse(-20, -20, 40, 40)
        
        painter.setPen(QPen(text_color))
        font = painter.font()
        font.setPointSize(12)
        font.setBold(True)
        painter.setFont(font)
        painter.drawText(self.boundingRect(), Qt.AlignCenter, str(self.v_id))

    def itemChange(self, change, value):
        if change == QGraphicsItem.ItemPositionHasChanged:
            for edge in self.edges:
                edge.update_position()
        return super().itemChange(change, value)

class EdgeItem(QGraphicsLineItem):
    def __init__(self, v1_item, v2_item):
        super().__init__()
        self.v1 = v1_item
        self.v2 = v2_item
        self.v1.edges.append(self)
        self.v2.edges.append(self)
        self.setPen(QPen(Qt.gray, 1.5))
        self.setZValue(-1)
        self.update_position()

    def update_position(self):
        p1 = self.v1.pos()
        p2 = self.v2.pos()
        self.setLine(p1.x(), p1.y(), p2.x(), p2.y())
