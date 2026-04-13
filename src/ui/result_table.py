"""结果表格组件"""
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QTableWidget, QTableWidgetItem,
                              QHeaderView, QLabel, QHBoxLayout, QPushButton,
                              QProgressBar, QStyledItemDelegate, QStyleOptionViewItem,
                              QStyle)
from PyQt6.QtCore import pyqtSignal, Qt, QRect
from PyQt6.QtGui import QColor, QPainter, QLinearGradient
from src.core.analyzer import Analyzer


class StrengthDelegate(QStyledItemDelegate):
    """强度评分自定义绘制：显示评分文字+可视化进度条"""
    def paint(self, painter, option, index):
        strength = index.data(Qt.ItemDataRole.DisplayRole)
        if not strength:
            return

        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        rect = option.rect
        # 绘制背景
        if option.state & QStyle.StateFlag.State_Selected:
            grad = QLinearGradient(rect.left(), 0, rect.right(), 0)
            grad.setColorAt(0, QColor(83, 168, 182, 50))
            grad.setColorAt(1, QColor(83, 168, 182, 0))
            painter.fillRect(rect, grad)

        # 进度条背景
        bar_rect = QRect(rect.left() + 8, rect.center().y() + 4, rect.width() - 50, 4)
        painter.setBrush(QColor(30, 30, 60))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawRoundedRect(bar_rect, 2, 2)

        # 进度条
        progress = Analyzer.strength_to_progress(strength)
        fill_width = int(bar_rect.width() * progress / 100)
        fill_rect = QRect(bar_rect.left(), bar_rect.top(), fill_width, bar_rect.height())
        grad = QLinearGradient(fill_rect.left(), 0, fill_rect.right(), 0)
        grad.setColorAt(0, QColor(15, 52, 96))
        grad.setColorAt(1, QColor(83, 168, 182))
        painter.setBrush(grad)
        painter.drawRoundedRect(fill_rect, 2, 2)

        # 评分文字
        painter.setPen(QColor(83, 168, 182) if strength in ('A+', 'A') else QColor(224, 224, 224))
        text_rect = QRect(rect.left() + 8, rect.top(), rect.width() - 16, rect.center().y() - rect.top() + 4)
        painter.drawText(text_rect, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, strength)

        painter.restore()


class ResultTable(QWidget):
    """结果表格"""
    stock_selected = pyqtSignal(str)  # 选中股票代码
    add_watchlist = pyqtSignal(str, str)  # 代码, 名称

    COLUMNS = ['代码', '名称', '现价', '涨幅', '市值(亿)', '换手率', '量比', '强度', '涨停日']

    def __init__(self):
        super().__init__()
        self._stocks = []
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        # 标题行
        header = QHBoxLayout()
        self.title = QLabel('筛选结果')
        self.title.setObjectName('filter_title')
        header.addWidget(self.title)
        header.addStretch()

        self.btn_add_watch = QPushButton('+ 加入自选')
        self.btn_add_watch.setObjectName('ghost_btn')
        self.btn_add_watch.clicked.connect(self._add_to_watchlist)
        header.addWidget(self.btn_add_watch)

        layout.addLayout(header)

        # 表格
        self.table = QTableWidget()
        self.table.setColumnCount(len(self.COLUMNS))
        self.table.setHorizontalHeaderLabels(self.COLUMNS)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.table.setAlternatingRowColors(False)
        self.table.verticalHeader().setVisible(False)
        self.table.setShowGrid(False)

        # 列宽
        header_view = self.table.horizontalHeader()
        header_view.setStretchLastSection(True)
        header_view.setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        widths = [80, 80, 80, 80, 90, 80, 60, 120, 100]
        for i, w in enumerate(widths):
            self.table.setColumnWidth(i, w)

        # 强度列使用自定义委托
        self.table.setItemDelegateForColumn(7, StrengthDelegate(self.table))

        self.table.currentCellChanged.connect(self._on_select)
        layout.addWidget(self.table)

    def set_results(self, stocks):
        """设置结果数据"""
        self._stocks = stocks
        self.table.setRowCount(len(stocks))
        self.title.setText(f'筛选结果 ({len(stocks)})')

        for i, s in enumerate(stocks):
            items = [
                s.code, s.name, f'{s.price:.2f}',
                f'{s.change_pct:+.2f}%', f'{s.market_cap:.1f}',
                f'{s.turnover_rate:.1f}%', f'{s.volume_ratio:.1f}',
                s.strength, s.limit_up_date or '-'
            ]
            for j, text in enumerate(items):
                item = QTableWidgetItem(str(text))
                item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)

                # 涨跌颜色
                if j == 3:
                    color = '#e74c3c' if s.change_pct > 0 else '#2ecc71'
                    item.setForeground(QColor(color))
                # 数字列用等宽字体
                if j in (0, 2, 3, 4, 5, 6):
                    font = item.font()
                    font.setFamily('Menlo')
                    item.setFont(font)

                self.table.setItem(i, j, item)
            self.table.setRowHeight(i, 40)

    def _on_select(self, row, *_):
        if 0 <= row < len(self._stocks):
            self.stock_selected.emit(self._stocks[row].code)

    def _add_to_watchlist(self):
        row = self.table.currentRow()
        if 0 <= row < len(self._stocks):
            s = self._stocks[row]
            self.add_watchlist.emit(s.code, s.name)

    def get_current_stock(self):
        row = self.table.currentRow()
        if 0 <= row < len(self._stocks):
            return self._stocks[row]
        return None
