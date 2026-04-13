"""应用入口"""
import sys
from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QFont
from src.ui.main_window import MainWindow


def main():
    app = QApplication(sys.argv)

    # 设置默认字体
    font = QFont('-apple-system', 13)
    font.setStyleHint(QFont.StyleHint.SansSerif)
    app.setFont(font)

    # 高DPI支持
    app.setStyle('Fusion')

    window = MainWindow()
    window.show()

    sys.exit(app.exec())
