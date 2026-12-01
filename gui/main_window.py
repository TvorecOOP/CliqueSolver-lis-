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
from gui.solver_thread import SolverThread

# ===== НАСТРОЙКИ ГЛАВНОГО ОКНА =====
WINDOW_TITLE = "Визуализатор задачи о клике (NP)"

# Параметры генерации графа
GRAPH_VERTEX_COUNT = 8        # Количество вершин при генерации
GRAPH_EDGE_PROB = 0.5         # Вероятность появления связи
POS_X_MIN = 50                # Мин. координата X для случайного разброса вершин
POS_X_MAX = 500               # Макс. координата X
POS_Y_MIN = 50                # Мин. координата Y
POS_Y_MAX = 400               # Макс. координата Y

# Настройки истории и графика
HISTORY_PLOT_LIMIT = 10       # Сколько последних записей брать для графика
CHART_COLOR = '#1E90FF'       # Цвет линии на графике
CHART_LINE_WIDTH = 2
CHART_MARKER_SIZE = 6
CHART_GRID_ALPHA = 0.6

# Ширина колонок в таблице
TABLE_COL_WIDTHS = [140, 70, 100, 150]
# ====================================

class MainWindow(QMainWindow):
    """
    Главное окно приложения.
    Связывает интерфейс пользователя, базу данных и алгоритм.
    """
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle(WINDOW_TITLE)
        
        # Инициализация логики
        self.graph = Graph()
        self.db = HistoryDB()
        self.algorithm = BronKerboschAlgorithm()
        
        self.vertex_items = {}
        self.edge_items = []
        
        self.create_toolbar()
        
        # Настройка главного макета (Layout)
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)
        
        # --- Левая панель: Граф ---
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
        
        left_layout.addWidget(self.view)
        left_layout.addWidget(self.btn_generate)
        left_layout.addWidget(self.btn_solve)
        left_layout.addWidget(self.btn_clear)
        
        # --- Правая панель: Статистика и График ---
        right_layout = QVBoxLayout()
        
        # Таблица истории
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["Время", "Вершин", "Размер клики", "Вершины (клика)"])
        self.table.horizontalHeader().setStretchLastSection(True)
        
        # График Matplotlib
        self.figure = Figure(figsize=(5, 3))
        self.canvas = FigureCanvas(self.figure)
        
        right_layout.addWidget(QLabel("История вычислений (SQLite):"))
        right_layout.addWidget(self.table, stretch=1)
        right_layout.addWidget(QLabel("График активности (размер клики):"))
        right_layout.addWidget(self.canvas, stretch=1)
        
        main_layout.addLayout(left_layout, stretch=3)
        main_layout.addLayout(right_layout, stretch=2)
        
        # Первичная загрузка данных
        self.update_history_table()
        self.plot_activity()
        self.load_saved_graph()

    def create_toolbar(self):
        """Создает верхнее меню с кнопками Справка и Выход."""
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
        """Открывает модальное окно справки."""
        help_win = HelpWindow(self)
        help_win.exec()

    def add_vertex_at(self, x, y):
        """Создает новую вершину в указанных координатах (двойной клик)."""
        new_id = max(self.graph.vertices.keys(), default=0) + 1
        self.graph.add_vertex(new_id)
        v_item = VertexItem(new_id, x, y, self)
        self.scene.addItem(v_item)
        self.vertex_items[new_id] = v_item
        self.btn_solve.setEnabled(True)
        self.db.save_graph_state(self.vertex_items, self.edge_items)

    def remove_vertex(self, v_id):
        """Удаляет вершину и все связанные с ней ребра."""
        if v_id not in self.vertex_items:
            return
        
        v_item = self.vertex_items[v_id]
        # Сначала удаляем все связи этой вершины
        edges_to_remove = list(v_item.edges)
        for edge in edges_to_remove:
            self.remove_edge(edge)
            
        # Затем удаляем саму вершину из сцены и модели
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
        """Удаляет связь между вершинами."""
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
        """Событие закрытия окна. Сохраняет состояние графа перед выходом."""
        self.db.save_graph_state(self.vertex_items, self.edge_items)
        event.accept()

    def load_saved_graph(self):
        """Загружает граф из базы данных при запуске приложения."""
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
        """Полностью очищает граф и историю."""
        self.scene.clear()
        self.graph = Graph()
        self.vertex_items.clear()
        self.edge_items.clear()
        self.btn_solve.setEnabled(False)
        self.db.save_graph_state({}, [])

    def generate_graph(self):
        """Генерирует случайный граф с помощью функций из core.graph_generator."""
        self.clear_graph()
        self.btn_solve.setEnabled(True)

        # Получаем данные из генератора
        vertices, edges = generate_graph_data(n=GRAPH_VERTEX_COUNT, prob=GRAPH_EDGE_PROB)

        # Отрисовываем вершины со случайными координатами
        for v_id in vertices:
            self.graph.add_vertex(v_id)
            x = random.randint(POS_X_MIN, POS_X_MAX)
            y = random.randint(POS_Y_MIN, POS_Y_MAX)
            v_item = VertexItem(v_id, x, y, self)
            self.scene.addItem(v_item)
            self.vertex_items[v_id] = v_item

        # Отрисовываем ребра
        for u, v in edges:
            self.graph.add_edge(u, v)
            edge_item = EdgeItem(self.vertex_items[u], self.vertex_items[v])
            self.scene.addItem(edge_item)
            self.edge_items.append(edge_item)

    def solve_clique(self):
        """Запускает поиск клики в отдельном потоке (QThread)."""
        self.btn_solve.setEnabled(False)
        self.btn_solve.setText("Вычисление...")

        # Создаем поток, передаем ему граф
        self.solver_thread = SolverThread(self.graph, self)
        self.solver_thread.finished.connect(self._on_solver_finished)
        self.solver_thread.error.connect(self._on_solver_error)
        self.solver_thread.start()

    def _on_solver_finished(self, cliques: list[list[int]]):
        """Обработка результата из потока решателя (возврат в главный поток)."""
        self.btn_solve.setEnabled(True)
        self.btn_solve.setText("2. Найти максимальную клику")

        if not cliques:
            return

        max_clique = cliques[0]
        self.db.save_result(len(self.graph.vertices), max_clique)
        self.update_history_table()
        self.plot_activity()

        # Сброс предыдущей подсветки
        for item in self.vertex_items.values():
            item.in_clique = False
            item.update()

        # Подсветка максимальной клики
        for v_id in max_clique:
            if v_id in self.vertex_items:
                self.vertex_items[v_id].in_clique = True
                self.vertex_items[v_id].update()
    
    def _on_solver_error(self, error_msg: str):
        """Обработка ошибки из потока."""
        self.btn_solve.setEnabled(True)
        self.btn_solve.setText("2. Найти максимальную клику")
        print(f"Ошибка в потоке решателя: {error_msg}")

    def update_history_table(self):
        """Обновляет данные в таблице истории из БД."""
        self.table.setRowCount(0)
        cursor = self.db.cursor.execute("SELECT timestamp, vertices_count, max_clique_size, max_clique FROM history ORDER BY id DESC")
        
        for row_idx, row_data in enumerate(cursor.fetchall()):
            self.table.insertRow(row_idx)
            for col_idx, value in enumerate(row_data):
                self.table.setItem(row_idx, col_idx, QTableWidgetItem(str(value)))
                
        # Устанавливаем ширину колонок из настроек
        for i, width in enumerate(TABLE_COL_WIDTHS):
            self.table.setColumnWidth(i, width)

    def plot_activity(self):
        """Строит график активности на основе последних записей из БД."""
        cursor = self.db.cursor.execute(f"SELECT id, max_clique_size FROM history ORDER BY id DESC LIMIT {HISTORY_PLOT_LIMIT}")
        data = cursor.fetchall()
        if not data: 
            return
        
        data.reverse() # Разворачиваем, чтобы график шел от старых к новым
        x_vals = [row[0] for row in data]
        y_vals = [row[1] for row in data]
        
        self.figure.clear()
        ax = self.figure.add_subplot(111)
        
        # Рисуем график с настройками из констант
        ax.plot(x_vals, y_vals, marker='o', color=CHART_COLOR, linewidth=CHART_LINE_WIDTH, markersize=CHART_MARKER_SIZE)
        ax.set_title("Размер найденной клики")
        ax.set_xlabel("Номер попытки")
        ax.set_ylabel("Количество вершин")
        ax.grid(True, linestyle='--', alpha=CHART_GRID_ALPHA)
        
        self.figure.tight_layout()
        self.canvas.draw()