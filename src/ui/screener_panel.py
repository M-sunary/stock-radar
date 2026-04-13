"""选股条件面板 - 紧凑布局"""
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
                              QLabel, QDoubleSpinBox, QSpinBox, QCheckBox,
                              QPushButton, QComboBox, QProgressBar, QFrame,
                              QSizePolicy)
from PyQt6.QtCore import pyqtSignal, Qt
from src.models.condition import ScreenerCondition


class ScreenerPanel(QWidget):
    """选股条件面板 - 紧凑版"""
    start_screening = pyqtSignal(ScreenerCondition)

    def __init__(self):
        super().__init__()
        self.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Maximum)
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        # 条件卡片
        card = QFrame()
        card.setObjectName('filter_card')
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(16, 12, 16, 12)
        card_layout.setSpacing(10)

        # 标题行
        title_row = QHBoxLayout()
        title = QLabel('🔍 筛选条件')
        title.setObjectName('filter_title')
        title_row.addWidget(title)
        title_row.addStretch()

        self.btn_reset = QPushButton('重置')
        self.btn_reset.setObjectName('ghost_btn')
        self.btn_reset.clicked.connect(self._reset)
        title_row.addWidget(self.btn_reset)

        self.btn_screen = QPushButton('⚡ 一键选股')
        self.btn_screen.setObjectName('primary_btn')
        self.btn_screen.clicked.connect(self._on_screen)
        title_row.addWidget(self.btn_screen)
        card_layout.addLayout(title_row)

        # 条件区 - 使用紧凑的行内布局
        # 第一行：市值 | 涨幅 | 换手率
        row1 = QHBoxLayout()
        row1.setSpacing(20)
        row1.addLayout(self._range_field('市值(亿)', 50, 300, 0, 99999, 10, ''))
        row1.addLayout(self._range_field('涨幅(%)', 3.0, 5.0, -10, 20, 0.5, ''))
        row1.addLayout(self._range_field('换手率(%)', 8.0, 15.0, 0, 100, 1, ''))
        card_layout.addLayout(row1)

        # 第二行：量比 | 涨停天数 | 板块 | 选项
        row2 = QHBoxLayout()
        row2.setSpacing(20)
        row2.addLayout(self._range_field('量比', 2.0, 5.0, 0, 50, 0.5, ''))

        # 涨停回溯
        limit_box = QVBoxLayout()
        limit_box.setSpacing(4)
        limit_box.addWidget(self._label('涨停回溯(天)'))
        self.limit_days = QSpinBox()
        self.limit_days.setRange(1, 60)
        self.limit_days.setValue(20)
        self.limit_days.setFixedHeight(32)
        limit_box.addWidget(self.limit_days)
        row2.addLayout(limit_box)

        # 板块
        sector_box = QVBoxLayout()
        sector_box.setSpacing(4)
        sector_box.addWidget(self._label('板块'))
        self.sector_combo = QComboBox()
        self.sector_combo.addItem('仅主板')
        self.sector_combo.addItem('全部')
        self.sector_combo.setFixedHeight(32)
        sector_box.addWidget(self.sector_combo)
        row2.addLayout(sector_box)

        # 复选框
        chk_box = QVBoxLayout()
        chk_box.setSpacing(4)
        chk_box.addWidget(self._label('筛选选项'))
        chk_row = QHBoxLayout()
        self.chk_above_ma = QCheckBox('分时高于均线')
        self.chk_above_ma.setChecked(True)
        chk_row.addWidget(self.chk_above_ma)
        self.chk_exclude_st = QCheckBox('排除ST')
        self.chk_exclude_st.setChecked(True)
        chk_row.addWidget(self.chk_exclude_st)
        chk_box.addLayout(chk_row)
        row2.addLayout(chk_box)

        card_layout.addLayout(row2)
        layout.addWidget(card)

        # 进度条
        self.progress = QProgressBar()
        self.progress.setVisible(False)
        self.progress.setTextVisible(False)
        self.progress.setFixedHeight(3)
        layout.addWidget(self.progress)

        self.status_label = QLabel('')
        self.status_label.setObjectName('status_text')
        self.status_label.setVisible(False)
        layout.addWidget(self.status_label)

    def _label(self, text):
        label = QLabel(text)
        label.setObjectName('field_label')
        return label

    def _range_field(self, title, default_min, default_max, min_v, max_v, step, suffix):
        """创建一个范围输入组件（标签 + min ~ max 横向排列）"""
        box = QVBoxLayout()
        box.setSpacing(4)
        box.addWidget(self._label(title))

        row = QHBoxLayout()
        row.setSpacing(6)
        spin_min = QDoubleSpinBox()
        spin_min.setRange(min_v, max_v)
        spin_min.setValue(default_min)
        spin_min.setSingleStep(step)
        spin_min.setDecimals(1)
        spin_min.setFixedHeight(32)
        if suffix:
            spin_min.setSuffix(f' {suffix}')
        row.addWidget(spin_min)

        sep = QLabel('~')
        sep.setStyleSheet('color: #555; font-size: 13px;')
        sep.setFixedWidth(12)
        sep.setAlignment(Qt.AlignmentFlag.AlignCenter)
        row.addWidget(sep)

        spin_max = QDoubleSpinBox()
        spin_max.setRange(min_v, max_v)
        spin_max.setValue(default_max)
        spin_max.setSingleStep(step)
        spin_max.setDecimals(1)
        spin_max.setFixedHeight(32)
        if suffix:
            spin_max.setSuffix(f' {suffix}')
        row.addWidget(spin_max)

        box.addLayout(row)

        # 保存引用
        attr_name = title.split('(')[0].strip()
        attr_map = {
            '市值': ('market_cap_min', 'market_cap_max'),
            '涨幅': ('change_min', 'change_max'),
            '换手率': ('turnover_min', 'turnover_max'),
            '量比': ('vol_ratio_min', 'vol_ratio_max'),
        }
        if attr_name in attr_map:
            setattr(self, attr_map[attr_name][0], spin_min)
            setattr(self, attr_map[attr_name][1], spin_max)

        return box

    def _spin(self, default, min_v, max_v, step, suffix):
        spin = QDoubleSpinBox()
        spin.setRange(min_v, max_v)
        spin.setValue(default)
        spin.setSingleStep(step)
        if suffix:
            spin.setSuffix(f' {suffix}')
        spin.setDecimals(1)
        spin.setFixedHeight(32)
        return spin

    def get_condition(self):
        """获取当前条件"""
        return ScreenerCondition(
            market_cap_min=self.market_cap_min.value(),
            market_cap_max=self.market_cap_max.value(),
            change_pct_min=self.change_min.value(),
            change_pct_max=self.change_max.value(),
            turnover_min=self.turnover_min.value(),
            turnover_max=self.turnover_max.value(),
            volume_ratio_min=self.vol_ratio_min.value(),
            volume_ratio_max=self.vol_ratio_max.value(),
            limit_up_days=self.limit_days.value(),
            above_ma=self.chk_above_ma.isChecked(),
            exclude_st=self.chk_exclude_st.isChecked(),
            sector=self.sector_combo.currentText(),
        )

    def set_condition(self, c: ScreenerCondition):
        """设置条件值"""
        self.market_cap_min.setValue(c.market_cap_min)
        self.market_cap_max.setValue(c.market_cap_max)
        self.change_min.setValue(c.change_pct_min)
        self.change_max.setValue(c.change_pct_max)
        self.turnover_min.setValue(c.turnover_min)
        self.turnover_max.setValue(c.turnover_max)
        self.vol_ratio_min.setValue(c.volume_ratio_min)
        self.vol_ratio_max.setValue(c.volume_ratio_max)
        self.limit_days.setValue(c.limit_up_days)
        self.chk_above_ma.setChecked(c.above_ma)
        self.chk_exclude_st.setChecked(c.exclude_st)

    def _reset(self):
        self.set_condition(ScreenerCondition())

    def _on_screen(self):
        self.start_screening.emit(self.get_condition())

    def set_progress(self, value, text=''):
        self.progress.setVisible(value < 100)
        self.progress.setValue(value)
        self.status_label.setVisible(bool(text))
        self.status_label.setText(text)

    def set_screening(self, active):
        """设置正在筛选状态"""
        self.btn_screen.setEnabled(not active)
        self.btn_screen.setText('筛选中...' if active else '⚡ 一键选股')
