from PySide6.QtWidgets import QGraphicsScene, QGraphicsLineItem
from PySide6.QtGui import QPen
from PySide6.QtCore import Qt
from gui.items import VertexItem, EdgeItem

# ===== НАСТРОЙКИ СЦЕНЫ =====
TEMP_LINE_COLOR = Qt.white    # Цвет пунктирной линии при создании связи
TEMP_LINE_WIDTH = 2           # Толщина временной линии
TEMP_LINE_ZVALUE = 10         # Слой отрисовки (чтобы линия была поверх графа)
# ===========================

class GraphScene(QGraphicsScene):
    """
    Кастомная графическая сцена, которая обрабатывает клики мыши.
    Отвечает за создание/удаление вершин и связей (через взаимодействие с MainWindow).
    """
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.main_window = parent
        self.start_vertex = None  # Вершина, с которой начали тянуть связь
        self.temp_line = None     # Временная пунктирная линия

    def mousePressEvent(self, event):
        """
        Обработка нажатия кнопки мыши.
        Если нажата ПКМ на вершине — начинаем создание новой связи.
        """
        if event.button() == Qt.RightButton:
            # Получаем все объекты в точке клика (сверху вниз)
            items_at_pos = self.items(event.scenePos())
            clicked_item = items_at_pos[0] if items_at_pos else None
            
            # Если попали в вершину
            if isinstance(clicked_item, VertexItem):
                self.start_vertex = clicked_item
                
                # Создаем временную линию (резинку)
                self.temp_line = QGraphicsLineItem()
                self.temp_line.setPen(QPen(TEMP_LINE_COLOR, TEMP_LINE_WIDTH, Qt.DashLine))
                self.temp_line.setZValue(TEMP_LINE_ZVALUE)
                self.addItem(self.temp_line)
                return
                
        # Для всех остальных кнопок (например, ЛКМ для перемещения) вызываем стандартную логику
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        """
        Обработка движения мыши.
        Если мы тянем связь, временная линия должна следовать за курсором.
        """
        if self.start_vertex and self.temp_line:
            start_pos = self.start_vertex.pos()
            end_pos = event.scenePos()
            self.temp_line.setLine(start_pos.x(), start_pos.y(), end_pos.x(), end_pos.y())
            return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        """
        Обработка отпускания кнопки мыши.
        Если отпустили ПКМ над другой вершиной — создаем связь.
        """
        if event.button() == Qt.RightButton and self.start_vertex and self.temp_line:
            # Удаляем временную линию
            self.removeItem(self.temp_line)
            self.temp_line = None
            
            # Проверяем, куда отпустили мышь
            items_at_pos = self.items(event.scenePos())
            end_item = None
            for item in items_at_pos:
                if isinstance(item, VertexItem):
                    end_item = item
                    break
            
            # Если попали в другую вершину — создаем ребро
            if isinstance(end_item, VertexItem) and end_item != self.start_vertex:
                v1_id = self.start_vertex.v_id
                v2_id = end_item.v_id
                
                # Проверяем, нет ли уже такой связи
                if v2_id not in self.main_window.graph.adj_matrix.get(v1_id, set()):
                    # Добавляем в модель
                    self.main_window.graph.add_edge(v1_id, v2_id)
                    # Создаем визуальное ребро
                    edge_item = EdgeItem(self.start_vertex, end_item)
                    self.addItem(edge_item)
                    self.main_window.edge_items.append(edge_item)
                    # Сохраняем в БД
                    self.main_window.db.save_graph_state(self.main_window.vertex_items, self.main_window.edge_items)
            
            self.start_vertex = None
            return
        super().mouseReleaseEvent(event)

    def mouseDoubleClickEvent(self, event):
        """
        Обработка двойного клика ЛКМ.
        - По пустому месту: создание новой вершины.
        - По вершине/ребру: удаление объекта.
        """
        if event.button() == Qt.LeftButton:
            pos = event.scenePos()
            items_at_pos = self.items(pos)
            
            # Двойной клик по пустому месту -> создаем вершину
            if not items_at_pos:
                self.main_window.add_vertex_at(pos.x(), pos.y())
                return

            # Двойной клик по объекту -> удаляем
            clicked_item = items_at_pos[0]
            if isinstance(clicked_item, VertexItem):
                self.main_window.remove_vertex(clicked_item.v_id)
            elif isinstance(clicked_item, EdgeItem):
                self.main_window.remove_edge(clicked_item)
                
        super().mouseDoubleClickEvent(event)