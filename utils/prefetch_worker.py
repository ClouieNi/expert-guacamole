from PyQt6.QtCore import QThread, pyqtSignal


class OrdersPrefetchWorker(QThread):
    finished = pyqtSignal(list)

    def __init__(self, fetch_fn):
        super().__init__()
        self.fetch_fn = fetch_fn

    def run(self):
        success, data = self.fetch_fn()
        if success:
            self.finished.emit(data)
        else:
            self.finished.emit([])

