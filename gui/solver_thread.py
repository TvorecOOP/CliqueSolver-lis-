from PySide6.QtCore import QThread, Signal
from core.models import Graph
from core.algorithm import BronKerboschAlgorithm


class SolverThread(QThread):
    """Поток для поиска клик без блокировки GUI."""

    finished = Signal(list)   # Сигнал успеха: список клик
    error = Signal(str)       # Сигнал ошибки: текст ошибки

    def __init__(self, graph: Graph, parent=None):
        super().__init__(parent)
        self.graph = graph
        self.algorithm = BronKerboschAlgorithm()

    def run(self):
        try:
            cliques = self.algorithm.find_cliques(self.graph)
            self.finished.emit(cliques)
        except Exception as e:
            self.error.emit(str(e))