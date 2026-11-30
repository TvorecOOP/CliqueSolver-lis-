import sys
import random
from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                               QHBoxLayout, QPushButton, QGraphicsScene, QGraphicsView,
                               QTableWidget, QTableWidgetItem, QLabel, QGraphicsItem,
                               QGraphicsEllipseItem, QGraphicsLineItem, QDialog, QTextEdit,
                               QToolBar)
from PySide6.QtGui import QPen, QBrush, QColor, QPainter, QAction # QAction перенесен сюда
from PySide6.QtCore import Qt, QPointF
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

from core.models import Graph
from core.algorithm import BronKerboschAlgorithm
from core.database import HistoryDB


class HelpDialog(QDialog):
    """Кастомное окно справки."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Справка по управлению")
        self.resize(400, 300)
        
        layout = QVBoxLayout(self)
        
        text = QTextEdit()
        text.setReadOnly(True)
        help_content = """
        <h3>Управление графом:</h3>
        <ul>
            <li><b>Создать связь (ребро):</b> Нажмите <u>Правую Кнопку Мыши (ПКМ)</u> на вершине, удерживайте и тяните до другой вершины.</li>
            <li><b>Создать вершину:</b> Двойной клик <u>Левой Кнопкой Мыши (ЛКМ)</u> по пустому месту.</li>
            <li><b>Удалить вершину:</b> Двойной клик <u>ЛКМ</u> по вершине (удаляет также все связанные ребра).</li>
            <li><b>Удалить ребро:</b> Двойной клик <u>ЛКМ</u> по линии связи.</li>
            <li><b>Перемещение:</b> Зажмите ЛКМ на вершине и тяните.</li>
            <li><b>Масштаб:</b> Колесико мыши (с зажатым Ctrl).</li>
        </ul>
        <p><i>Алгоритм Брона-Кербоша используется для поиска всех максимальных клик.</i></p>
        """
        text.setHtml(help_content)
        layout.addWidget(text)
        
        close_btn = QPushButton("Закрыть")
        close_btn.clicked.connect(self.accept)
        layout.addWidget(close_btn)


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
            
            self.start_vertex = None
            return
        
        super().mouseReleaseEvent(event)

    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.LeftButton:
            pos = event.scenePos()
            items_at_pos = self.items(pos)
            
            # Если кликнули по пустому месту -> создаем вершину
            if not items_at_pos:
                self.main_window.add_vertex_at(pos.x(), pos.y())
                return

            # Если кликнули по объектам -> удаляем их
            clicked_item = items_at_pos[0]
            
            if isinstance(clicked_item, VertexItem):
                self.main_window.remove_vertex(clicked_item.v_id)
            elif isinstance(clicked_item, EdgeItem):
                self.main_window.remove_edge(clicked_item)
                
        super().mouseDoubleClickEvent(event)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Визуализатор задачи о клике (NP)")
        self.showFullScreen() # Запуск в полноэкранном режиме
        
        self.graph = Graph()
        self.db = HistoryDB()
        self.algorithm = BronKerboschAlgorithm()
        
        self.vertex_items = {}
        self.edge_items = []
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)
        
        # --- Панель инструментов с кнопками слева сверху ---
        toolbar = QToolBar("Main Toolbar")
        self.addToolBar(toolbar)
        
        btn_exit = QAction("Выход", self)
        btn_exit.triggered.connect(self.close)
        toolbar.addAction(btn_exit)
        
        btn_help = QAction("Справка", self)
        btn_help.triggered.connect(self.show_help)
        toolbar.addAction(btn_help)
        
        # Left Layout (Graph View)
        left_layout = QVBoxLayout()
        self.scene = GraphScene(self)
        self.view = ZoomableView(self.scene)
        
        self.btn_generate = QPushButton("1. Сгенерировать случайный граф")
        self.btn_generate.clicked.connect(self.generate_graph)
        
        self.btn_solve = QPushButton("2. Найти максимальную клику")
        self.btn_solve.clicked.connect(self.solve_clique)
        self.btn_solve.setEnabled(False)
        
        self.btn_clear = QPushButton("Очистить")
        self.btn_clear.clicked.connect(self.clear_graph)
        
        hint = QLabel("Граф: ПКМ - создать связь | Двойной ЛКМ - удалить объект/создать вершину")
        hint.setStyleSheet("color: gray; font-style: italic;")
        
        left_layout.addWidget(hint)
        left_layout.addWidget(self.view)
        left_layout.addWidget(self.btn_generate)
        left_layout.addWidget(self.btn_solve)
        left_layout.addWidget(self.btn_clear)
        
        # Right Layout (Stats & History)
        right_layout = QVBoxLayout()
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["Время", "Вершин", "Размер клики", "Вершины (клика)"])
        self.table.horizontalHeader().setStretchLastSection(True)
        
        self.figure = Figure(figsize=(5, 3))
        self.canvas = FigureCanvas(self.figure)
        
        right_layout.addWidget(QLabel("История вычислений (SQLite):"))
        right_layout.addWidget(self.table, stretch=1)
        right_layout.addWidget(QLabel("График активности (размер клики):"))
        right_layout.addWidget(self.canvas, stretch=1)
        
        main_layout.addLayout(left_layout, stretch=3)
        main_layout.addLayout(right_layout, stretch=2)
        
        self.update_history_table()
        self.plot_activity()
        self.load_saved_graph()

    def show_help(self):
        """Открывает кастомное окно справки."""
        dialog = HelpDialog(self)
        dialog.exec()

    def add_vertex_at(self, x, y):
        new_id = max(self.graph.vertices.keys(), default=0) + 1
        self.graph.add_vertex(new_id)
        v_item = VertexItem(new_id, x, y, self)
        self.scene.addItem(v_item)
        self.vertex_items[new_id] = v_item
        self.btn_solve.setEnabled(True)
        self.db.save_graph_state(self.vertex_items, self.edge_items)

    def remove_vertex(self, v_id):
        if v_id not in self.vertex_items:
            return
        
        v_item = self.vertex_items[v_id]
        edges_to_remove = list(v_item.edges)
        for edge in edges_to_remove:
            self.remove_edge(edge)
            
        self.scene.removeItem(v_item)
        del self.vertex_items[v_id]
        
        if v_id in self.graph.vertices:
            del self.graph.vertices[v_id]
        if v_id in self.graph.adj_matrix:
            for neighbor in list(self.graph.adj_matrix[v_id]):
                if neighbor in self.graph.adj_matrix:
                    self.graph.adj_matrix[neighbor].discard(v_id)
            del self.graph.adj_matrix[v_id]
            
        if not self.graph.vertices:
            self.btn_solve.setEnabled(False)
            
        self.db.save_graph_state(self.vertex_items, self.edge_items)

    def remove_edge(self, edge_item):
        if edge_item not in self.edge_items:
            return
            
        v1 = edge_item.v1
        v2 = edge_item.v2
        
        if edge_item in v1.edges:
            v1.edges.remove(edge_item)
        if edge_item in v2.edges:
            v2.edges.remove(edge_item)
            
        self.scene.removeItem(edge_item)
        if edge_item in self.edge_items:
            self.edge_items.remove(edge_item)
            
        u, v = v1.v_id, v2.v_id
        if u in self.graph.adj_matrix and v in self.graph.adj_matrix[u]:
            self.graph.adj_matrix[u].discard(v)
        if v in self.graph.adj_matrix and u in self.graph.adj_matrix[v]:
            self.graph.adj_matrix[v].discard(u)
            
        self.db.save_graph_state(self.vertex_items, self.edge_items)

    def closeEvent(self, event):
        self.db.save_graph_state(self.vertex_items, self.edge_items)
        event.accept()

    def load_saved_graph(self):
        v_data, e_data = self.db.load_graph_state()
        if not v_data:
            return
        for v_id, x, y in v_data:
            self.graph.add_vertex(v_id)
            v_item = VertexItem(v_id, x, y, self)
            self.scene.addItem(v_item)
            self.vertex_items[v_id] = v_item
        
        for u, v in e_data:
            if u in self.vertex_items and v in self.vertex_items:
                self.graph.add_edge(u, v)
                edge_item = EdgeItem(self.vertex_items[u], self.vertex_items[v])
                self.scene.addItem(edge_item)
                self.edge_items.append(edge_item)
        
        if self.vertex_items:
            self.btn_solve.setEnabled(True)

    def clear_graph(self):
        self.scene.clear()
        self.graph = Graph()
        self.vertex_items.clear()
        self.edge_items.clear()
        self.btn_solve.setEnabled(False)
        self.db.save_graph_state({}, [])

    def generate_graph(self):
        self.clear_graph()
        self.btn_solve.setEnabled(True)
        n = 8
        for i in range(1, n + 1):
            self.graph.add_vertex(i)
            x = random.randint(50, 500)
            y = random.randint(50, 400)
            v_item = VertexItem(i, x, y, self)
            self.scene.addItem(v_item)
            self.vertex_items[i] = v_item
        
        for i in range(1, n + 1):
            for j in range(i + 1, n + 1):
                if random.random() < 0.5:
                    self.graph.add_edge(i, j)
                    edge_item = EdgeItem(self.vertex_items[i], self.vertex_items[j])
                    self.scene.addItem(edge_item)
                    self.edge_items.append(edge_item)

    def solve_clique(self):
        try:
            cliques = self.algorithm.find_cliques(self.graph)
            if not cliques:
                return
            
            max_clique = cliques[0]
            self.db.save_result(len(self.graph.vertices), max_clique)
            self.update_history_table()
            self.plot_activity()
            
            for item in self.vertex_items.values():
                item.in_clique = False
                item.update()
            
            for v_id in max_clique:
                if v_id in self.vertex_items:
                    self.vertex_items[v_id].in_clique = True
                    self.vertex_items[v_id].update()
                    
        except Exception as e:
            print(f"Ошибка: {e}")

    def update_history_table(self):
        self.table.setRowCount(0)
        cursor = self.db.cursor.execute("SELECT timestamp, vertices_count, max_clique_size, max_clique FROM history ORDER BY id DESC")
        for row_idx, row_data in enumerate(cursor.fetchall()):
            self.table.insertRow(row_idx)
            for col_idx, value in enumerate(row_data):
                self.table.setItem(row_idx, col_idx, QTableWidgetItem(str(value)))

    def plot_activity(self):
        cursor = self.db.cursor.execute("SELECT id, max_clique_size FROM history ORDER BY id DESC LIMIT 10")
        data = cursor.fetchall()
        if not data: 
            return
        
        data.reverse()
        x_vals = [row[0] for row in data]
        y_vals = [row[1] for row in data]
        
        self.figure.clear()
        ax = self.figure.add_subplot(111)
        ax.plot(x_vals, y_vals, marker='o', color='#1E90FF', linewidth=2, markersize=6)
        ax.set_title("Размер найденной клики")
        ax.set_xlabel("Номер попытки")
        ax.set_ylabel("Количество вершин")
        ax.grid(True, linestyle='--', alpha=0.6)
        self.figure.tight_layout()
        self.canvas.draw()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    sys.exit(app.exec())