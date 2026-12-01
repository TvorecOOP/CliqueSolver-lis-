from PySide6.QtCore import QThread, Signal
from core.models import Graph
from core.algorithm import BronKerboschAlgorithm


class SolverThread(QThread):
    """
    Отдельный поток (QThread) для выполнения алгоритма поиска клик.
    Это предотвращает зависание главного окна (GUI) на время расчетов.
    """
    
    # Сигналы Qt для безопасной передачи данных из потока в главное окно.
    # В Qt нельзя напрямую обновлять интерфейс из другого потока, поэтому используются сигналы.
    finished = Signal(list)   # Передает список найденных клик (list[list[int]])
    error = Signal(str)       # Передает текст ошибки, если что-то пошло не так

    def __init__(self, graph: Graph, parent=None):
        super().__init__(parent)
        self.graph = graph
        self.algorithm = BronKerboschAlgorithm()

    def run(self):
        """
        Основной метод, который выполняется в фоновом потоке.
        Здесь вызывается тяжелый алгоритм Брона-Кербоша.
        """
        try:
            # Запускаем алгоритм
            cliques = self.algorithm.find_cliques(self.graph)
            # Если успешно, отправляем сигнал с результатом
            self.finished.emit(cliques)
        except Exception as e:
            # Если возникла ошибка (например, пустой граф), отправляем сигнал ошибки
            self.error.emit(str(e))