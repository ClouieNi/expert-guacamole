from PyQt6.QtCore import QObject, pyqtSignal

class AppSignals(QObject):
    """Central signal bus for app-wide notifications"""
    stock_changed = pyqtSignal()
    transactions_changed = pyqtSignal()

# Global singleton instance
app_signals = AppSignals()

