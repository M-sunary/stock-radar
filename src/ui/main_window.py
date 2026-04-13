"""主窗口"""
from PyQt6.QtWidgets import (QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
                              QLabel, QPushButton, QStackedWidget, QFrame,
                              QSplitter, QMessageBox, QApplication)
from PyQt6.QtCore import Qt, QTimer, QPropertyAnimation, QSize
from PyQt6.QtGui import QFont, QColor, QIcon
from src.ui.styles import GLOBAL_STYLE
from src.ui.screener_panel import ScreenerPanel
from src.ui.result_table import ResultTable
from src.ui.chart_widget import ChartWidget
from src.ui.watchlist import WatchlistPanel
from src.ui.history_panel import HistoryPanel
from src.ui.settings_panel import TemplatePanel, PushSettingsPanel, PreferencePanel
from src.core.screener import ScreenerWorker
from src.core.scheduler import Scheduler
from src.core.data_fetcher import DataFetcher
from src.models.database import Database
from src.models.condition import ScreenerCondition
from src.utils.notify import FeishuNotifier
import numpy as np


class StatCard(QFrame):
    """统计卡片 - 紧凑版"""
    def __init__(self, label, value='0', color='#53a8b6'):
        super().__init__()
        self.setObjectName('stat_card')
        self.setFixedHeight(70)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 8, 14, 8)
        layout.setSpacing(2)

        # 顶部渐变装饰线
        deco = QFrame()
        deco.setFixedHeight(2)
        deco.setStyleSheet(f'''
            background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                stop:0 {color}, stop:1 transparent);
            border-radius: 1px;
        ''')
        layout.addWidget(deco)

        self.value_label = QLabel(value)
        self.value_label.setStyleSheet(f'font-size: 20px; font-weight: bold; font-family: Menlo; color: {color};')
        layout.addWidget(self.value_label)

        desc = QLabel(label)
        desc.setStyleSheet('font-size: 10px; color: #666;')
        layout.addWidget(desc)

    def set_value(self, v):
        self.value_label.setText(str(v))


class MainWindow(QMainWindow):
    """主窗口"""

    NAV_ITEMS = [
        ('🎯', '智能选股', 'screener'),
        ('⭐', '自选股', 'watchlist'),
        ('📋', '历史记录', 'history'),
        ('📐', '条件模板', 'template'),
        ('📨', '推送设置', 'push'),
        ('⚙️', '偏好设置', 'preference'),
    ]

    def __init__(self):
        super().__init__()
        self.db = Database()
        self.scheduler = Scheduler()
        self._worker = None
        self._last_results = []
        self._init_ui()
        self._connect_signals()
        self._init_scheduler()

    def _init_ui(self):
        self.setWindowTitle('StockRadar - 智能选股雷达')
        self.resize(1280, 880)
        self.setMinimumSize(960, 640)
        self.setStyleSheet(GLOBAL_STYLE)

        # 主布局
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # 侧边栏
        sidebar = self._build_sidebar()
        main_layout.addWidget(sidebar)

        # 右侧内容区
        right = QVBoxLayout()
        right.setContentsMargins(24, 20, 24, 0)
        right.setSpacing(16)

        # 统计卡片行
        stats_row = QHBoxLayout()
        stats_row.setSpacing(16)
        self.stat_screened = StatCard('今日筛选数', '0', '#53a8b6')
        self.stat_limit_up = StatCard('涨停股数', '0', '#e74c3c')
        self.stat_sentiment = StatCard('市场情绪', '--', '#f1c40f')
        self.stat_watchlist = StatCard('自选涨幅', '--', '#2ecc71')
        for card in [self.stat_screened, self.stat_limit_up, self.stat_sentiment, self.stat_watchlist]:
            stats_row.addWidget(card)
        right.addLayout(stats_row)

        # 内容堆叠
        self.stack = QStackedWidget()
        self.stack.setObjectName('content_area')

        # 页面0: 智能选股（条件+表格+图表）
        screener_page = QWidget()
        sp_layout = QVBoxLayout(screener_page)
        sp_layout.setContentsMargins(0, 0, 0, 0)
        sp_layout.setSpacing(8)

        self.screener_panel = ScreenerPanel()
        sp_layout.addWidget(self.screener_panel)

        # 结果区：左侧表格(占大部分) + 右侧分时图
        result_splitter = QSplitter(Qt.Orientation.Horizontal)
        result_splitter.setChildrenCollapsible(False)
        result_splitter.setStyleSheet('QSplitter::handle { background: rgba(255,255,255,0.04); width: 2px; }')

        # 左：结果表格
        self.result_table = ResultTable()
        result_splitter.addWidget(self.result_table)

        # 右：分时图面板
        chart_panel = QWidget()
        chart_layout = QVBoxLayout(chart_panel)
        chart_layout.setContentsMargins(0, 0, 0, 0)
        self.chart_widget = ChartWidget()
        chart_layout.addWidget(self.chart_widget)
        result_splitter.addWidget(chart_panel)

        # 表格占60%，图表占40%
        result_splitter.setSizes([580, 400])
        result_splitter.setStretchFactor(0, 3)
        result_splitter.setStretchFactor(1, 2)

        sp_layout.addWidget(result_splitter, stretch=1)
        self.stack.addWidget(screener_page)

        # 页面1: 自选股
        self.watchlist_panel = WatchlistPanel()
        self.stack.addWidget(self.watchlist_panel)

        # 页面2: 历史记录
        self.history_panel = HistoryPanel()
        self.stack.addWidget(self.history_panel)

        # 页面3: 条件模板
        self.template_panel = TemplatePanel(self.screener_panel.get_condition)
        self.stack.addWidget(self.template_panel)

        # 页面4: 推送设置
        self.push_panel = PushSettingsPanel()
        self.stack.addWidget(self.push_panel)

        # 页面5: 偏好设置
        self.pref_panel = PreferencePanel()
        self.stack.addWidget(self.pref_panel)

        right.addWidget(self.stack)

        # 状态栏
        status_bar = self._build_status_bar()
        right.addWidget(status_bar)

        right_widget = QWidget()
        right_widget.setLayout(right)
        main_layout.addWidget(right_widget)

        # 默认显示选股页面
        self._switch_page(0)
        # 显示演示分时图
        self.chart_widget.set_demo_data()

    def _build_sidebar(self):
        sidebar = QFrame()
        sidebar.setObjectName('sidebar')
        sidebar.setFixedWidth(220)
        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # 品牌区
        brand = QLabel('📡 StockRadar')
        brand.setObjectName('brand_label')
        layout.addWidget(brand)

        sub = QLabel('智能选股雷达 v1.0')
        sub.setObjectName('brand_sub')
        layout.addWidget(sub)

        # 分隔线
        sep = QFrame()
        sep.setFixedHeight(1)
        sep.setStyleSheet('background: rgba(255,255,255,0.04);')
        layout.addWidget(sep)

        layout.addSpacing(8)

        # 导航按钮
        self.nav_buttons = []
        for i, (icon, text, _) in enumerate(self.NAV_ITEMS):
            btn = QPushButton(f'  {icon}  {text}')
            btn.setObjectName('nav_btn')
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.clicked.connect(lambda checked, idx=i: self._switch_page(idx))
            layout.addWidget(btn)
            self.nav_buttons.append(btn)

        layout.addStretch()

        # 版本信息
        ver = QLabel('v1.0.0 · Data by AKShare')
        ver.setStyleSheet('color: #444; font-size: 10px; padding: 16px;')
        layout.addWidget(ver)

        return sidebar

    def _build_status_bar(self):
        bar = QFrame()
        bar.setObjectName('status_bar')
        layout = QHBoxLayout(bar)
        layout.setContentsMargins(0, 0, 0, 0)

        # 呼吸灯
        self.status_dot = QLabel('●')
        self.status_dot.setStyleSheet('color: #2ecc71; font-size: 8px;')
        layout.addWidget(self.status_dot)

        self.status_text = QLabel('数据源: AKShare · 就绪')
        self.status_text.setObjectName('status_text')
        layout.addWidget(self.status_text)

        layout.addStretch()

        self.next_time_label = QLabel('')
        self.next_time_label.setObjectName('status_text')
        layout.addWidget(self.next_time_label)

        # 呼吸灯动画
        self._breath_timer = QTimer()
        self._breath_timer.timeout.connect(self._breath_animate)
        self._breath_timer.start(1500)
        self._breath_state = True

        return bar

    def _breath_animate(self):
        self._breath_state = not self._breath_state
        opacity = '1.0' if self._breath_state else '0.3'
        self.status_dot.setStyleSheet(f'color: rgba(46,204,113,{opacity}); font-size: 8px;')

    def _switch_page(self, idx):
        self.stack.setCurrentIndex(idx)
        for i, btn in enumerate(self.nav_buttons):
            btn.setProperty('active', i == idx)
            btn.style().unpolish(btn)
            btn.style().polish(btn)

        # 切换时刷新数据
        if idx == 1:
            self.watchlist_panel.refresh()
        elif idx == 2:
            self.history_panel.refresh()
        elif idx == 3:
            self.template_panel.refresh()

    def _connect_signals(self):
        self.screener_panel.start_screening.connect(self._run_screener)
        self.result_table.stock_selected.connect(self._load_chart)
        self.result_table.add_watchlist.connect(self._add_to_watchlist)
        self.template_panel.load_template.connect(self._load_template)

    def _init_scheduler(self):
        config = self.pref_panel.get_scheduler_config()
        if config['enabled']:
            self.scheduler.set_time(config['hour'], config['minute'])
            self.scheduler.set_callback(self._auto_screen)
            self.scheduler.start()
        self._update_next_time()

    def _update_next_time(self):
        self.next_time_label.setText(self.scheduler.get_next_time_str())

    # --- 选股 ---
    def _run_screener(self, condition):
        if self._worker and self._worker.isRunning():
            return
        self.screener_panel.set_screening(True)
        self._worker = ScreenerWorker(condition)
        self._worker.progress.connect(self._on_progress)
        self._worker.finished.connect(self._on_results)
        self._worker.error.connect(self._on_error)
        self._worker.start()

    def _on_progress(self, value, text):
        self.screener_panel.set_progress(value, text)
        self.status_text.setText(text)

    def _on_results(self, results):
        self.screener_panel.set_screening(False)
        self.screener_panel.set_progress(100, '')
        self._last_results = results
        self.result_table.set_results(results)
        self.stat_screened.set_value(len(results))
        self.status_text.setText(f'筛选完成 · {len(results)} 只股票')

        # 保存历史
        condition = self.screener_panel.get_condition()
        self.db.save_history(condition.to_dict(), [s.to_dict() for s in results])

        # 自动推送
        push_config = self.push_panel.get_notifier()
        if push_config['auto_push'] and results:
            try:
                n = FeishuNotifier(push_config['app_id'], push_config['app_secret'], push_config['open_id'])
                n.send('StockRadar选股结果', n.format_results(results))
            except Exception:
                pass

    def _on_error(self, msg):
        self.screener_panel.set_screening(False)
        self.screener_panel.set_progress(0, '')
        self.status_text.setText(f'错误: {msg}')
        QMessageBox.warning(self, '选股失败', f'获取数据时出错：\n\n{msg}\n\n请检查网络连接后重试。')

    def _auto_screen(self):
        condition = self.screener_panel.get_condition()
        self._run_screener(condition)

    # --- 分时图 ---
    def _load_chart(self, code):
        """加载选中股票的分时图数据"""
        stock = self.result_table.get_current_stock()
        name = stock.name if stock else code
        price = stock.price if stock else 10.0
        change_pct = stock.change_pct if stock else 0.0

        self.status_text.setText(f'加载分时图: {name}({code})...')

        try:
            df = DataFetcher.get_intraday_data(code)
            if df is not None and not df.empty:
                price_col = None
                for col in ['成交价', '价格', 'price', '最新价']:
                    if col in df.columns:
                        price_col = col
                        break
                if price_col is None and len(df.columns) > 1:
                    price_col = df.columns[1]

                if price_col:
                    prices = df[price_col].astype(float).tolist()
                    cumsum = np.cumsum(prices)
                    ma = [cumsum[i] / (i + 1) for i in range(len(prices))]
                    prev_close = prices[0]
                    self.chart_widget.set_data(prices, ma, prev_close, code, name)
                    self.status_text.setText(f'分时图: {name}({code}) · 实时数据')
                    return
        except Exception:
            pass

        # 非交易时段：用真实股价生成合理的模拟分时数据
        prev_close = price / (1 + change_pct / 100)  # 反算昨收价
        np.random.seed(hash(code) % 2**31)
        # 模拟从昨收价到现价的走势
        steps = 240
        noise = np.random.randn(steps) * (price * 0.001)  # 小幅波动
        # 线性趋势从昨收到现价 + 随机噪声
        trend = np.linspace(prev_close, price, steps)
        prices = (trend + np.cumsum(noise) * 0.3).tolist()
        # 确保最后一个点接近实际现价
        prices[-1] = price
        # 均线
        cumsum = np.cumsum(prices)
        ma = [cumsum[i] / (i + 1) for i in range(len(prices))]
        self.chart_widget.set_data(prices, ma, prev_close, code, name)
        self.status_text.setText(f'分时图: {name}({code}) · 模拟数据（非交易时段）')

    # --- 自选股 ---
    def _add_to_watchlist(self, code, name):
        if self.db.add_watchlist(code, name):
            self.status_text.setText(f'已将 {name}({code}) 加入自选')

    # --- 模板 ---
    def _load_template(self, cond_dict):
        cond = ScreenerCondition.from_dict(cond_dict)
        self.screener_panel.set_condition(cond)
        self._switch_page(0)
        self.status_text.setText('已加载条件模板')

    # --- 清理资源 ---
    def closeEvent(self, event):
        """窗口关闭事件 - 清理后台线程和定时任务"""
        # 停止定时调度器
        if hasattr(self, 'scheduler') and self.scheduler:
            self.scheduler.stop()

        # 停止筛选线程
        if hasattr(self, '_worker') and self._worker:
            if self._worker.isRunning():
                self._worker.quit()
                self._worker.wait(2000)

        # 关闭数据库连接
        if hasattr(self, 'db') and self.db:
            try:
                self.db.close()
            except:
                pass

        event.accept()
