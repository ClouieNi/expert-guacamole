import sys
from PyQt6.QtWidgets import QApplication
from views.login_view import LoginView

if __name__ == "__main__":
    app = QApplication(sys.argv)
    login_window = LoginView()
    login_window.show()
    sys.exit(app.exec())
