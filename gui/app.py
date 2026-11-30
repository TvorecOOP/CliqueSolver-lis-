import sys
import random
from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                               QHBoxLayout, QPushButton, QGraphicsScene, QGraphicsView,
                               QTableWidget, QTableWidgetItem, QLabel)
from PySide6.QtGui import QPen, QBrush, QColor, QPainter
from PySide6.QtCore import Qt

from core.models import Graph
from core.algorithm import BronKerboschAlgorithm
from core.database import HistoryDB

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Визуализатор задачи о клике (NP)")
        self.resize(950, 650)
        
        self.graph = Graph()
        self.db = HistoryDB()
        self.algorithm = BronKerboschAlgorithm()
        self.positions = {}
        self.current_clique = []

        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)

        # --- Левая часть: Граф ---
        left_layout = QVBoxLayout()
        self.scene = QGraphicsScene()
        self.view = QGraphicsView(self.scene)
        self.view.setRenderHint(QPainter.Antialiasing)
        
        self.btn_generate = QPushButton("1. Сгенерировать случайный граф")
        self.btn_generate.clicked.connect(self.generate_graph)
        
        self.btn_solve = QPushButton("2. Найти максимальную клику")
        self.btn_solve.clicked.connect(self.solve_clique)
        self.btn_solve.setEnabled(False)

        left_layout.addWidget(QLabel("Граф (красным выделена максимальная клика):"))
        left_layout.addWidget(self.view)
        left_layout.addWidget(self.btn_generate)
        left_layout.addWidget(self.btn_solve)

        # --- Правая часть: История ---
        right_layout = QVBoxLayout()
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["Время", "Вершин", "Размер клики", "Вершины"])
        self.table.horizontalHeader().setStretchLastSection(True)
        
        right_layout.addWidget(QLabel("История вычислений (SQLite):"))
        right_layout.addWidget(self.table)

        main_layout.addLayout(left_layout, stretch=2)
        main_layout.addLayout(right_layout, stretch=1)

    def generate_graph(self):
        self.scene.clear()
        self.graph = Graph()
        self.current_clique = []
        self.btn_solve.setEnabled(True)
        self.positions = {}

        n = 8 # Количество вершин
        # Генерируем случайный граф
        for i in range(1, n + 1):
            self.graph.add_vertex(i)
            self.positions[i] = (random.randint(50, 450), random.randint(50, 450))

        for i in range(1, n + 1):
            for j in range(i + 1, n + 1):
                if random.random() < 0.5: # 50% вероятность ребра
                    self.graph.add_edge(i, j)

        self.draw_graph()

    def draw_graph(self):
        self.scene.clear()
        
        # 1. Рисуем ребра (сначала, чтобы они были под вершинами)
        for u in self.graph.adj_matrix:
            for v in self.graph.adj_matrix[u]:
                if u < v: 
                    x1, y1 = self.positions[u]
                    x2, y2 = self.positions[v]
                    
                    # Если оба конца в клике - ребро красное
                    if u in self.current_clique and v in self.current_clique:
                        pen = QPen(QColor("red"), 3)
                    else:
                        pen = QPen(QColor("gray"), 1)
                    
                    self.scene.addLine(x1, y1, x2, y2, pen)

        # 2. Рисуем вершины
        for v_id, (x, y) in self.positions.items():
            if v_id in self.current_clique:
                brush = QBrush(QColor("red"))
                text_color = QColor("white")
            else:
                brush = QBrush(QColor("white"))
                text_color = QColor("black")
                
            self.scene.addEllipse(x-20, y-20, 40, 40, QPen(Qt.black), brush)
            
            text = self.scene.addText(str(v_id))
            text.setDefaultTextColor(text_color)
            text.setPos(x-6, y-10)

    def solve_clique(self):
        try:
            cliques = self.algorithm.find_cliques(self.graph)
            if not cliques:
                self.current_clique = []
                return

            # Берем самую большую клику
            self.current_clique = cliques[0]
            
            # Сохраняем в БД
            self.db.save_result(len(self.graph.vertices), self.current_clique)
            self.update_history_table()

            # Перерисовываем
            self.draw_graph()
            
        except Exception as e:
            print(f"Ошибка: {e}")

    def update_history_table(self):
        self.table.setRowCount(0)
        cursor = self.db.cursor.execute("SELECT timestamp, vertices_count, max_clique_size, max_clique FROM history ORDER BY id DESC")
        for row_idx, row_data in enumerate(cursor.fetchall()):
            self.table.insertRow(row_idx)
            for col_idx, value in enumerate(row_data):
                self.table.setItem(row_idx, col_idx, QTableWidgetItem(str(value)))

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
