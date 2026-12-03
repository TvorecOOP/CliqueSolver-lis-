from PySide6.QtCore import QThread, Signal
from core.models import Graph
from core.algorithm import BronKerboschAlgorithm
from gui.api_client import ApiClient


class SolverThread(QThread):
    """
    Отдельный поток (QThread) для выполнения алгоритма поиска клик локально.
    """
    finished = Signal(list)
    error = Signal(str)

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


class ApiSolverThread(QThread):
    """
    Поток для отправки запроса к удаленному серверу (FastAPI).
    """
    finished = Signal(list)
    error = Signal(str)

    def __init__(self, graph: Graph, parent=None):
        super().__init__(parent)
        self.graph = graph

    def run(self):
        try:
            # Вызываем клиент API
            max_clique = ApiClient.solve_clique_remote(self.graph)
            # Возвращаем в виде списка списков, как ждет MainWindow
            self.finished.emit([max_clique])
        except Exception as e:
            self.error.emit(str(e))