from PySide6.QtWidgets import QApplication, QMainWindow
from PySide6.QtGui import QAction

app = QApplication([])
window = QMainWindow()
action = QAction("Test", window)
window.show()
app.exec()
print("QAction works!")