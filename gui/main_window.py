import random
from PySide6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                               QPushButton, QTableWidget, QTableWidgetItem, QLabel, QToolBar)
from PySide6.QtGui import QAction
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

from core.graph_generator import generate_graph_data
from core.models import Graph
from core.algorithm import BronKerboschAlgorithm
from core.database import HistoryDB
from gui.items import VertexItem, EdgeItem, ZoomableView
from gui.scene import GraphScene
from gui.help import HelpWindow
from gui.solver_thread import SolverThread, ApiSolverThread  # <-- Добавили ApiSolverThread

# ===== НАСТРОЙКИ ГЛАВНОГО ОКНА =====
WINDOW_TITLE = "Визуализатор задачи о клике (NP)"

# Параметры генерации графа
GRAPH_VERTEX_COUNT = 8
GRAPH_EDGE_PROB = 0.5
POS_X_MIN = 50
POS_X_MAX = 500
POS_Y_MIN = 50
POS_Y_MAX = 400

# Настройки истории и графика
HISTORY_PLOT_LIMIT = 10
CHART_COLOR = '#1E90FF'
CHART_LINE_WIDTH = 2
CHART_MARKER_SIZE = 6
CHART_GRID_ALPHA = 0.6

# Ширина колонок в таблице
TABLE_COL_WIDTHS = [140, 70, 100, 150]
# ====================================

class MainWindow(QMainWindow):
    """
    Главное окно приложения.
    """
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle(WINDOW_TITLE)
        
        self.graph = Graph()
        self.db = HistoryDB()
        self.algorithm = BronKerboschAlgorithm()
        
        self.vertex_items = {}
        self.edge_items = []
        
        self.create_toolbar()
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)
        
        # --- Левая панель: Граф ---
        left_layout = QVBoxLayout()
        self.scene = GraphScene(self)
        self.view = ZoomableView(self.scene)
        
        self.btn_generate = QPushButton("1. Сгенерировать случайный граф")
        self.btn_generate.clicked.connect(self.generate_graph)
        
        self.btn_solve = QPushButton("2. Найти максимальную клику (через API)")
        self.btn_solve.clicked.connect(self.solve_clique)
        self.btn_solve.setEnabled(False)
        
        self.btn_clear = QPushButton("Очистить")
        self.btn_clear.clicked.connect(self.clear_graph)
        
        left_layout.addWidget(self.view)
        left_layout.addWidget(self.btn_generate)
        left_layout.addWidget(self.btn_solve)
        left_layout.addWidget(self.btn_clear)
        
        # --- Правая панель: Статистика и График ---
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

    def create_toolbar(self):
        toolbar = QToolBar("Главное меню")
        toolbar.setMovable(False)
        self.addToolBar(toolbar)

        help_action = QAction("Справка", self)
        help_action.triggered.connect(self.show_help)
        toolbar.addAction(help_action)

        exit_action = QAction("Выход", self)
        exit_action.triggered.connect(self.close)
        toolbar.addAction(exit_action)

    def show_help(self):
        help_win = HelpWindow(self)
        help_win.exec()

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

        vertices, edges = generate_graph_data(n=GRAPH_VERTEX_COUNT, prob=GRAPH_EDGE_PROB)

        for v_id in vertices:
            self.graph.add_vertex(v_id)
            x = random.randint(POS_X_MIN, POS_X_MAX)
            y = random.randint(POS_Y_MIN, POS_Y_MAX)
            v_item = VertexItem(v_id, x, y, self)
            self.scene.addItem(v_item)
            self.vertex_items[v_id] = v_item

        for u, v in edges:
            self.graph.add_edge(u, v)
            edge_item = EdgeItem(self.vertex_items[u], self.vertex_items[v])
            self.scene.addItem(edge_item)
            self.edge_items.append(edge_item)

    def solve_clique(self):
        """Отправляет граф на сервер (FastAPI) для поиска клики."""
        self.btn_solve.setEnabled(False)
        self.btn_solve.setText("Запрос к серверу...")

        # Запускаем именно ApiSolverThread!
        self.api_thread = ApiSolverThread(self.graph, self)
        self.api_thread.finished.connect(self._on_solver_finished)
        self.api_thread.error.connect(self._on_solver_error)
        self.api_thread.start()

    def _on_solver_finished(self, cliques: list[list[int]]):
        self.btn_solve.setEnabled(True)
        self.btn_solve.setText("2. Найти максимальную клику (через API)")

        if not cliques or not cliques[0]:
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
    
    def _on_solver_error(self, error_msg: str):
        self.btn_solve.setEnabled(True)
        self.btn_solve.setText("2. Найти максимальную клику (через API)")
        print(f"Ошибка API: {error_msg}")

    def update_history_table(self):
        self.table.setRowCount(0)
        cursor = self.db.cursor.execute("SELECT timestamp, vertices_count, max_clique_size, max_clique FROM history ORDER BY id DESC")
        
        for row_idx, row_data in enumerate(cursor.fetchall()):
            self.table.insertRow(row_idx)
            for col_idx, value in enumerate(row_data):
                self.table.setItem(row_idx, col_idx, QTableWidgetItem(str(value)))
                
        for i, width in enumerate(TABLE_COL_WIDTHS):
            self.table.setColumnWidth(i, width)

    def plot_activity(self):
        cursor = self.db.cursor.execute(f"SELECT id, max_clique_size FROM history ORDER BY id DESC LIMIT {HISTORY_PLOT_LIMIT}")
        data = cursor.fetchall()
        if not data: 
            return
        
        data.reverse()
        x_vals = [row[0] for row in data]
        y_vals = [row[1] for row in data]
        
        self.figure.clear()
        ax = self.figure.add_subplot(111)
        
        ax.plot(x_vals, y_vals, marker='o', color=CHART_COLOR, linewidth=CHART_LINE_WIDTH, markersize=CHART_MARKER_SIZE)
        ax.set_title("Размер найденной клики")
        ax.set_xlabel("Номер попытки")
        ax.set_ylabel("Количество вершин")
        ax.grid(True, linestyle='--', alpha=CHART_GRID_ALPHA)
        
        self.figure.tight_layout()
        self.canvas.draw()