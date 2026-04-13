"""历史记录面板"""
import json
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QTableWidget, QTableWidgetItem,
                              QHeaderView, QLabel, QHBoxLayout, QPushButton)
from PyQt6.QtCore import Qt
from src.models.database import Database


class HistoryPanel(QWidget):
    """历史记录面板"""

    def __init__(self):
        super().__init__()
        self.db = Database()
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        header = QHBoxLayout()
        title = QLabel('选股历史')
        title.setObjectName('filter_title')
        header.addWidget(title)
        header.addStretch()

        btn_refresh = QPushButton('刷新')
        btn_refresh.setObjectName('ghost_btn')
        btn_refresh.clicked.connect(self.refresh)
        header.addWidget(btn_refresh)
        layout.addLayout(header)

        self.table = QTableWidget()
        cols = ['时间', '筛选数量', '条件摘要']
        self.table.setColumnCount(len(cols))
        self.table.setHorizontalHeaderLabels(cols)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.verticalHeader().setVisible(False)
        self.table.setShowGrid(False)
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setColumnWidth(0, 150)
        self.table.setColumnWidth(1, 80)
        layout.addWidget(self.table)

    def refresh(self):
        records = self.db.get_history()
        self.table.setRowCount(len(records))
        for i, r in enumerate(records):
            self.table.setItem(i, 0, QTableWidgetItem(r.get('date', '')))
            self.table.setItem(i, 1, QTableWidgetItem(str(r.get('count', 0))))
            try:
                conds = json.loads(r.get('conditions', '{}'))
                summary = f"市值{conds.get('market_cap_min','-')}-{conds.get('market_cap_max','-')}亿, 涨幅{conds.get('change_pct_min','-')}-{conds.get('change_pct_max','-')}%"
            except Exception:
                summary = ''
            self.table.setItem(i, 2, QTableWidgetItem(summary))
            self.table.setRowHeight(i, 36)
