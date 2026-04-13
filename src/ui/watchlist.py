"""自选股面板"""
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QTableWidget, QTableWidgetItem,
                              QHeaderView, QLabel, QHBoxLayout, QPushButton, QMessageBox)
from PyQt6.QtCore import pyqtSignal, Qt
from PyQt6.QtGui import QColor
from src.models.database import Database


class WatchlistPanel(QWidget):
    """自选股面板"""
    stock_selected = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.db = Database()
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        header = QHBoxLayout()
        self.title = QLabel('自选股')
        self.title.setObjectName('filter_title')
        header.addWidget(self.title)
        header.addStretch()

        btn_remove = QPushButton('移出自选')
        btn_remove.setObjectName('ghost_btn')
        btn_remove.clicked.connect(self._remove_selected)
        header.addWidget(btn_remove)

        btn_refresh = QPushButton('刷新行情')
        btn_refresh.setObjectName('ghost_btn')
        btn_refresh.clicked.connect(self.refresh)
        header.addWidget(btn_refresh)

        layout.addLayout(header)

        self.table = QTableWidget()
        cols = ['代码', '名称', '添加时间']
        self.table.setColumnCount(len(cols))
        self.table.setHorizontalHeaderLabels(cols)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.verticalHeader().setVisible(False)
        self.table.setShowGrid(False)
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.currentCellChanged.connect(self._on_select)
        layout.addWidget(self.table)

    def refresh(self):
        """刷新自选股列表"""
        items = self.db.get_watchlist()
        self.table.setRowCount(len(items))
        self.title.setText(f'自选股 ({len(items)})')

        for i, item in enumerate(items):
            for j, key in enumerate(['code', 'name', 'added_at']):
                cell = QTableWidgetItem(str(item.get(key, '')))
                cell.setFlags(cell.flags() & ~Qt.ItemFlag.ItemIsEditable)
                self.table.setItem(i, j, cell)
            self.table.setRowHeight(i, 36)

    def _on_select(self, row, *_):
        item = self.table.item(row, 0)
        if item:
            self.stock_selected.emit(item.text())

    def _remove_selected(self):
        row = self.table.currentRow()
        item = self.table.item(row, 0)
        if item:
            self.db.remove_watchlist(item.text())
            self.refresh()
