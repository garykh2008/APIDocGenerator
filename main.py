import sys
import signal
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QTimer
from ui.windows.main_window import APIDocGeneratorWindow

if __name__ == "__main__":
    app = QApplication(sys.argv)
    t = QTimer()
    t.start(500)
    t.timeout.connect(lambda: None)
    w = APIDocGeneratorWindow()
    w.show()
    signal.signal(signal.SIGINT, lambda s, f: w.close())
    sys.exit(app.exec())
