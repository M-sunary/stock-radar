"""全局QSS样式定义 - 深色科技风"""

# 配色常量
COLORS = {
    'bg': '#1a1a2e',
    'sidebar': '#0c0c1c',
    'card': 'rgba(32,32,64,0.5)',
    'card_border': 'rgba(255,255,255,0.04)',
    'primary_start': '#0f3460',
    'primary_end': '#53a8b6',
    'highlight': '#53a8b6',
    'up': '#e74c3c',
    'down': '#2ecc71',
    'ma_line': '#f1c40f',
    'text': '#e0e0e0',
    'text_secondary': '#888888',
    'text_dim': '#666666',
    'border': '#555555',
    'dark_border': '#444444',
}

GLOBAL_STYLE = """
* {
    font-family: 'PingFang SC', 'Helvetica Neue', 'SF Pro Display', sans-serif;
    color: #e0e0e0;
}

QMainWindow {
    background-color: #1a1a2e;
}

/* 侧边栏 */
#sidebar {
    background-color: rgba(12,12,28,0.98);
    border-right: 1px solid rgba(255,255,255,0.04);
    min-width: 220px;
    max-width: 220px;
}

#brand_label {
    font-size: 18px;
    font-weight: bold;
    color: #53a8b6;
    padding: 20px 16px 8px 16px;
}

#brand_sub {
    font-size: 11px;
    color: #666;
    padding: 0px 16px 20px 16px;
}

/* 导航按钮 */
QPushButton#nav_btn {
    text-align: left;
    padding: 12px 16px 12px 20px;
    border: none;
    border-radius: 0px;
    font-size: 13px;
    color: #888;
    background: transparent;
}

QPushButton#nav_btn:hover {
    color: #e0e0e0;
    background: rgba(83,168,182,0.08);
}

QPushButton#nav_btn[active="true"] {
    color: #e0e0e0;
    background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
        stop:0 rgba(83,168,182,0.15), stop:1 transparent);
    border-left: 3px solid qlineargradient(x1:0,y1:0,x2:0,y2:1,
        stop:0 #0f3460, stop:1 #53a8b6);
}

/* 内容区 */
#content_area {
    background-color: #1a1a2e;
}

/* 统计卡片 */
#stat_card {
    background: rgba(32,32,64,0.5);
    border: 1px solid rgba(255,255,255,0.04);
    border-radius: 12px;
    padding: 16px;
    min-height: 80px;
}

#stat_value {
    font-size: 24px;
    font-weight: bold;
    font-family: 'Menlo', 'Monaco', monospace;
    color: #e0e0e0;
}

#stat_label {
    font-size: 11px;
    color: #666;
}

/* 筛选条件卡片 */
#filter_card {
    background: rgba(32,32,64,0.5);
    border: 1px solid rgba(255,255,255,0.04);
    border-radius: 12px;
    padding: 16px;
}

#filter_title {
    font-size: 14px;
    font-weight: 600;
    color: #e0e0e0;
    padding-bottom: 12px;
}

QLineEdit, QSpinBox, QDoubleSpinBox, QComboBox {
    background: rgba(20,20,40,0.8);
    border: 1px solid #444;
    border-radius: 8px;
    padding: 8px 12px;
    font-family: 'Menlo', 'Monaco', monospace;
    font-size: 13px;
    color: #e0e0e0;
    min-height: 20px;
}

QLineEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus, QComboBox:focus {
    border-color: #53a8b6;
}

QComboBox::drop-down {
    border: none;
    width: 24px;
}

QComboBox QAbstractItemView {
    background: #1a1a2e;
    border: 1px solid #444;
    color: #e0e0e0;
    selection-background-color: rgba(83,168,182,0.3);
}

QLabel#field_label {
    font-size: 11px;
    color: #888;
    padding-bottom: 4px;
}

/* 主按钮 */
QPushButton#primary_btn {
    background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
        stop:0 #0f3460, stop:1 #53a8b6);
    border: none;
    border-radius: 8px;
    padding: 10px 24px;
    font-size: 14px;
    font-weight: bold;
    color: white;
    min-height: 20px;
}

QPushButton#primary_btn:hover {
    background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
        stop:0 #134a80, stop:1 #5fbfcd);
}

QPushButton#primary_btn:pressed {
    background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
        stop:0 #0a2540, stop:1 #4090a0);
}

/* 次按钮 */
QPushButton#ghost_btn {
    background: transparent;
    border: 1px solid #53a8b6;
    border-radius: 8px;
    padding: 8px 16px;
    font-size: 13px;
    color: #53a8b6;
}

QPushButton#ghost_btn:hover {
    background: rgba(83,168,182,0.1);
}

/* 结果表格 */
QTableWidget {
    background-color: transparent;
    border: none;
    gridline-color: rgba(255,255,255,0.04);
    font-size: 13px;
    selection-background-color: rgba(83,168,182,0.15);
}

QTableWidget::item {
    padding: 8px;
    border-bottom: 1px solid rgba(255,255,255,0.04);
}

QTableWidget::item:selected {
    background: rgba(83,168,182,0.08);
    border-left: 3px solid #53a8b6;
}

QTableWidget::item:hover {
    background: rgba(83,168,182,0.05);
}

QHeaderView::section {
    background: rgba(20,20,40,0.8);
    color: #888;
    font-size: 11px;
    font-weight: 600;
    padding: 8px;
    border: none;
    border-bottom: 1px solid rgba(255,255,255,0.08);
}

/* 滚动条 */
QScrollBar:vertical {
    background: transparent;
    width: 6px;
    margin: 0;
}

QScrollBar::handle:vertical {
    background: #444;
    border-radius: 3px;
    min-height: 30px;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0;
}

QScrollBar:horizontal {
    height: 6px;
}

QScrollBar::handle:horizontal {
    background: #444;
    border-radius: 3px;
}

/* 状态栏 */
#status_bar {
    background: rgba(12,12,28,0.98);
    border-top: 1px solid rgba(255,255,255,0.04);
    min-height: 30px;
    max-height: 30px;
    padding: 0 16px;
}

#status_text {
    font-size: 11px;
    color: #666;
}

/* 进度条 */
QProgressBar {
    background: rgba(20,20,40,0.8);
    border: none;
    border-radius: 4px;
    height: 4px;
    text-align: center;
}

QProgressBar::chunk {
    background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
        stop:0 #0f3460, stop:1 #53a8b6);
    border-radius: 4px;
}

/* 复选框 */
QCheckBox {
    font-size: 13px;
    color: #e0e0e0;
    spacing: 8px;
}

QCheckBox::indicator {
    width: 16px;
    height: 16px;
    border-radius: 4px;
    border: 1px solid #555;
    background: rgba(20,20,40,0.8);
}

QCheckBox::indicator:checked {
    background: #53a8b6;
    border-color: #53a8b6;
}

/* 弹框/对话框 */
QMessageBox {
    background-color: #1a1a2e;
}

QMessageBox QLabel {
    color: #e0e0e0;
    font-size: 14px;
    padding: 8px;
}

QMessageBox QPushButton {
    background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
        stop:0 #0f3460, stop:1 #53a8b6);
    border: none;
    border-radius: 6px;
    padding: 8px 24px;
    font-size: 13px;
    color: white;
    min-width: 80px;
}

QMessageBox QPushButton:hover {
    background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
        stop:0 #134a80, stop:1 #5fbfcd);
}

QDialog {
    background-color: #1a1a2e;
    color: #e0e0e0;
}

QDialog QLabel {
    color: #e0e0e0;
}

QDialog QPushButton {
    background: rgba(32,32,64,0.5);
    border: 1px solid #444;
    border-radius: 6px;
    padding: 8px 20px;
    color: #e0e0e0;
    font-size: 13px;
}

QDialog QPushButton:hover {
    border-color: #53a8b6;
    background: rgba(83,168,182,0.1);
}

QToolTip {
    background-color: #202040;
    color: #e0e0e0;
    border: 1px solid #444;
    border-radius: 4px;
    padding: 6px 10px;
    font-size: 12px;
}

QInputDialog {
    background-color: #1a1a2e;
}

QInputDialog QLabel {
    color: #e0e0e0;
}

/* Tab样式用于设置面板 */
QTabWidget::pane {
    border: none;
    background: transparent;
}

QTabBar::tab {
    background: transparent;
    color: #888;
    padding: 8px 16px;
    font-size: 13px;
    border-bottom: 2px solid transparent;
}

QTabBar::tab:selected {
    color: #53a8b6;
    border-bottom-color: #53a8b6;
}
"""
