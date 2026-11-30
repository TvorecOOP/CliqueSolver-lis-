from PySide6.QtWidgets import QGraphicsScene, QGraphicsLineItem
from PySide6.QtGui import QPen
from PySide6.QtCore import Qt
from gui.items import VertexItem, EdgeItem

class GraphScene(QGraphicsScene):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.main_window = parent
        self.start_vertex = None
        self.temp_line = None

    def mousePressEvent(self, event):
        if event.button() == Qt.RightButton:
            items_at_pos = self.items(event.scenePos())
            clicked_item = items_at_pos[0] if items_at_pos else None
            
            if isinstance(clicked_item, VertexItem):
                self.start_vertex = clicked_item
                self.temp_line = QGraphicsLineItem()
                self.temp_line.setPen(QPen(Qt.white, 2, Qt.DashLine))
                self.temp_line.setZValue(10)
                self.addItem(self.temp_line)
                return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self.start_vertex and self.temp_line:
            start_pos = self.start_vertex.pos()
            end_pos = event.scenePos()
            self.temp_line.setLine(start_pos.x(), start_pos.y(), end_pos.x(), end_pos.y())
            return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.RightButton and self.start_vertex and self.temp_line:
            self.removeItem(self.temp_line)
            self.temp_line = None
            
            items_at_pos = self.items(event.scenePos())
            end_item = None
            for item in items_at_pos:
                if isinstance(item, VertexItem):
                    end_item = item
                    break
            
            if isinstance(end_item, VertexItem) and end_item != self.start_vertex:
                v1_id = self.start_vertex.v_id
                v2_id = end_item.v_id
                
                if v2_id not in self.main_window.graph.adj_matrix.get(v1_id, set()):
                    self.main_window.graph.add_edge(v1_id, v2_id)
                    edge_item = EdgeItem(self.start_vertex, end_item)
                    self.addItem(edge_item)
                    self.main_window.edge_items.append(edge_item)
                    self.main_window.db.save_graph_state(self.main_window.vertex_items, self.main_window.edge_items)
            
            self.start_vertex = None
            return
        super().mouseReleaseEvent(event)

    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.LeftButton:
            pos = event.scenePos()
            items_at_pos = self.items(pos)
            
            if not items_at_pos:
                self.main_window.add_vertex_at(pos.x(), pos.y())
                return

            clicked_item = items_at_pos[0]
            if isinstance(clicked_item, VertexItem):
                self.main_window.remove_vertex(clicked_item.v_id)
            elif isinstance(clicked_item, EdgeItem):
                self.main_window.remove_edge(clicked_item)
                
        super().mouseDoubleClickEvent(event)
