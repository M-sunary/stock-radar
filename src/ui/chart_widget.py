"""分时图组件 - pyqtgraph"""
import numpy as np
import pyqtgraph as pg
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QHBoxLayout
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor, QFont


class ChartWidget(QWidget):
    """分时图绘制组件"""

    def __init__(self):
        super().__init__()
        self._current_code = ''
        self._current_name = ''
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(4)

        # 标题行
        header = QHBoxLayout()
        self.title_label = QLabel('分时走势')
        self.title_label.setObjectName('filter_title')
        header.addWidget(self.title_label)

        self.price_label = QLabel('')
        self.price_label.setStyleSheet('font-family: Menlo; font-size: 18px; font-weight: bold;')
        header.addWidget(self.price_label)
        header.addStretch()
        layout.addLayout(header)

        # pyqtgraph 设置
        pg.setConfigOptions(antialias=True, background='#1a1a2e', foreground='#666')

        self.plot_widget = pg.PlotWidget()
        self.plot_widget.setMouseEnabled(x=False, y=False)
        self.plot_widget.hideButtons()
        self.plot_widget.setMinimumHeight(200)  # 确保图表有足够高度

        plot_item = self.plot_widget.getPlotItem()
        plot_item.showGrid(x=False, y=True, alpha=0.1)

        # Y轴样式 - 显示在右侧，留足空间
        left_axis = plot_item.getAxis('left')
        left_axis.setPen(pg.mkPen(color='#333', width=1))
        left_axis.setTextPen(pg.mkPen(color='#888'))
        left_axis.setStyle(tickFont=QFont('Menlo', 10))
        left_axis.setWidth(60)  # 给Y轴标签留足空间

        bottom_axis = plot_item.getAxis('bottom')
        bottom_axis.setPen(pg.mkPen(color='#333', width=1))
        bottom_axis.setTextPen(pg.mkPen(color='#666'))
        bottom_axis.setStyle(tickFont=QFont('Menlo', 9))

        # 设置合理的 padding，防止图表被压缩
        plot_item.setContentsMargins(5, 10, 5, 5)

        layout.addWidget(self.plot_widget, stretch=1)  # 让图表占满剩余空间

        # 图例
        legend = QHBoxLayout()
        legend.addStretch()
        for label_text, color in [('价格', '#e74c3c'), ('均线', '#f1c40f'), ('昨收', '#666')]:
            dot = QLabel('●')
            dot.setStyleSheet(f'color: {color}; font-size: 10px;')
            legend.addWidget(dot)
            lbl = QLabel(label_text)
            lbl.setStyleSheet('color: #888; font-size: 11px; margin-right: 12px;')
            legend.addWidget(lbl)
        legend.addStretch()
        layout.addLayout(legend)

    def get_current_code(self):
        """获取当前显示的股票代码"""
        return self._current_code

    def set_data(self, prices, ma_prices=None, prev_close=None, code='', name=''):
        """设置分时数据"""
        self._current_code = code
        self._current_name = name

        self.plot_widget.clear()
        self.title_label.setText(f'分时走势 · {name}（{code}）')

        if not prices or len(prices) == 0:
            self.price_label.setText('')
            return

        x = np.arange(len(prices))
        y = np.array(prices, dtype=float)

        # 计算合理的Y轴范围 - 留出上下 margin
        y_min = np.min(y)
        y_max = np.max(y)
        if prev_close:
            y_min = min(y_min, prev_close)
            y_max = max(y_max, prev_close)
        y_range = y_max - y_min
        if y_range < 0.01:
            y_range = y_max * 0.02  # 至少留 2% 范围
        margin = y_range * 0.15  # 上下各留15% margin
        self.plot_widget.setYRange(y_min - margin, y_max + margin, padding=0)
        self.plot_widget.setXRange(0, len(prices) - 1, padding=0.02)

        # 昨收灰色虚线
        if prev_close:
            line = pg.InfiniteLine(
                pos=prev_close, angle=0,
                pen=pg.mkPen(color='#555', width=1, style=Qt.PenStyle.DashLine)
            )
            self.plot_widget.addItem(line)
            # 昨收标签
            text = pg.TextItem(f'昨收 {prev_close:.2f}', color='#555', anchor=(0, 1))
            text.setPos(2, prev_close)
            text.setFont(QFont('Menlo', 9))
            self.plot_widget.addItem(text)

        # 价格区域填充
        fill_brush = pg.mkBrush(231, 76, 60, 25)
        fill = pg.FillBetweenItem(
            pg.PlotDataItem(x, y),
            pg.PlotDataItem(x, np.full_like(y, y_min - margin)),
            brush=fill_brush
        )
        self.plot_widget.addItem(fill)

        # 价格线 - 辉光效果
        glow_pen = pg.mkPen(color=(231, 76, 60, 50), width=6)
        self.plot_widget.plot(x, y, pen=glow_pen)
        # 价格线 - 主线
        price_pen = pg.mkPen(color='#e74c3c', width=2)
        self.plot_widget.plot(x, y, pen=price_pen)

        # 均线（黄色虚线）
        if ma_prices and len(ma_prices) == len(prices):
            ma_y = np.array(ma_prices, dtype=float)
            ma_pen = pg.mkPen(color='#f1c40f', width=1.2, style=Qt.PenStyle.DashLine)
            self.plot_widget.plot(x, ma_y, pen=ma_pen)

        # 当前价格标注（右端）
        current = y[-1]
        price_tag = pg.TextItem(f' {current:.2f}', color='#e74c3c', anchor=(0, 0.5))
        price_tag.setPos(len(prices) - 1, current)
        price_tag.setFont(QFont('Menlo', 10))
        self.plot_widget.addItem(price_tag)

        # 更新价格标签
        if prev_close and prev_close > 0:
            change = (current - prev_close) / prev_close * 100
            change_val = current - prev_close
            color = '#e74c3c' if change >= 0 else '#2ecc71'
            arrow = '▲' if change >= 0 else '▼'
            self.price_label.setText(f'{current:.2f}  {change:+.2f}% {arrow}{abs(change_val):.2f}')
            self.price_label.setStyleSheet(
                f'font-family: Menlo; font-size: 18px; font-weight: bold; color: {color};')
        else:
            self.price_label.setText(f'{current:.2f}')
            self.price_label.setStyleSheet(
                'font-family: Menlo; font-size: 18px; font-weight: bold; color: #e0e0e0;')

    def set_demo_data(self, code='000001', name='示例股票'):
        """设置演示数据"""
        np.random.seed(hash(code) % 2**31)
        base = 15.0 + np.random.rand() * 20
        prices = [base]
        for _ in range(239):
            prices.append(prices[-1] + np.random.randn() * 0.08)

        # 计算均线
        ma = []
        for i in range(len(prices)):
            ma.append(np.mean(prices[:i+1]))

        self.set_data(prices, ma, prev_close=base, code=code, name=name)
