"""设置面板（条件模板 + 推送设置 + 偏好设置）"""
import json
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
                              QPushButton, QListWidget, QListWidgetItem, QTabWidget,
                              QMessageBox, QSpinBox, QCheckBox, QGroupBox, QFormLayout,
                              QFrame)
from PyQt6.QtCore import pyqtSignal, Qt
from src.models.database import Database


class TemplatePanel(QWidget):
    """条件模板面板"""
    load_template = pyqtSignal(dict)

    def __init__(self, get_condition_func=None):
        super().__init__()
        self.db = Database()
        self._get_condition = get_condition_func
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 16)
        layout.setSpacing(8)

        title = QLabel('条件模板')
        title.setObjectName('filter_title')
        layout.addWidget(title)

        save_row = QHBoxLayout()
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText('输入模板名称...')
        save_row.addWidget(self.name_input)
        btn_save = QPushButton('保存当前条件')
        btn_save.setObjectName('primary_btn')
        btn_save.clicked.connect(self._save)
        save_row.addWidget(btn_save)
        layout.addLayout(save_row)

        self.list_widget = QListWidget()
        self.list_widget.setStyleSheet('''
            QListWidget { background: transparent; border: none; }
            QListWidget::item { padding: 12px; border-bottom: 1px solid rgba(255,255,255,0.04); color: #e0e0e0; }
            QListWidget::item:selected { background: rgba(83,168,182,0.15); }
        ''')
        layout.addWidget(self.list_widget)

        btn_row = QHBoxLayout()
        btn_load = QPushButton('加载')
        btn_load.setObjectName('primary_btn')
        btn_load.clicked.connect(self._load)
        btn_row.addWidget(btn_load)
        btn_del = QPushButton('删除')
        btn_del.setObjectName('ghost_btn')
        btn_del.clicked.connect(self._delete)
        btn_row.addWidget(btn_del)
        btn_row.addStretch()
        layout.addLayout(btn_row)

    def refresh(self):
        self.list_widget.clear()
        for t in self.db.get_templates():
            self.list_widget.addItem(t['name'])

    def _save(self):
        name = self.name_input.text().strip()
        if not name:
            return
        if self._get_condition:
            cond = self._get_condition()
            self.db.save_template(name, cond.to_dict())
            self.name_input.clear()
            self.refresh()

    def _load(self):
        item = self.list_widget.currentItem()
        if not item:
            return
        templates = self.db.get_templates()
        for t in templates:
            if t['name'] == item.text():
                self.load_template.emit(json.loads(t['conditions']))
                break

    def _delete(self):
        item = self.list_widget.currentItem()
        if item:
            self.db.delete_template(item.text())
            self.refresh()


class PushSettingsPanel(QWidget):
    """推送设置面板"""

    def __init__(self):
        super().__init__()
        self.db = Database()
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 16)
        layout.setSpacing(12)

        title = QLabel('飞书推送设置')
        title.setObjectName('filter_title')
        layout.addWidget(title)

        card = QFrame()
        card.setObjectName('filter_card')
        form = QFormLayout(card)
        form.setSpacing(12)

        self.app_id = QLineEdit()
        self.app_id.setPlaceholderText('App ID')
        self.app_id.setText(self.db.get_setting('feishu_app_id', 'cli_a922fb034e79dbde'))
        form.addRow('App ID:', self.app_id)

        self.app_secret = QLineEdit()
        self.app_secret.setPlaceholderText('App Secret')
        self.app_secret.setEchoMode(QLineEdit.EchoMode.Password)
        self.app_secret.setText(self.db.get_setting('feishu_app_secret', 'EGuw17Yyci5eNJAQNVCbI0CFGqdbS6e3'))
        form.addRow('App Secret:', self.app_secret)

        self.open_id = QLineEdit()
        self.open_id.setPlaceholderText('Open ID')
        self.open_id.setText(self.db.get_setting('feishu_open_id', 'ou_46b9d9b10ca14444a90c4a36da676eef'))
        form.addRow('Open ID:', self.open_id)

        self.chk_auto_push = QCheckBox('选股完成后自动推送')
        self.chk_auto_push.setChecked(self.db.get_setting('auto_push', '0') == '1')
        form.addRow(self.chk_auto_push)

        layout.addWidget(card)

        btn_save = QPushButton('保存设置')
        btn_save.setObjectName('primary_btn')
        btn_save.clicked.connect(self._save)
        layout.addWidget(btn_save)

        btn_test = QPushButton('发送测试消息')
        btn_test.setObjectName('ghost_btn')
        btn_test.clicked.connect(self._test)
        layout.addWidget(btn_test)
        layout.addStretch()

    def _save(self):
        self.db.set_setting('feishu_app_id', self.app_id.text())
        self.db.set_setting('feishu_app_secret', self.app_secret.text())
        self.db.set_setting('feishu_open_id', self.open_id.text())
        self.db.set_setting('auto_push', '1' if self.chk_auto_push.isChecked() else '0')
        QMessageBox.information(self, '提示', '设置已保存')

    def _test(self):
        from src.utils.notify import FeishuNotifier
        try:
            n = FeishuNotifier(self.app_id.text(), self.app_secret.text(), self.open_id.text())
            n.send('StockRadar测试', '✅ 推送测试成功！')
            QMessageBox.information(self, '成功', '测试消息已发送')
        except Exception as e:
            QMessageBox.warning(self, '失败', str(e))

    def get_notifier(self):
        return {
            'app_id': self.app_id.text(),
            'app_secret': self.app_secret.text(),
            'open_id': self.open_id.text(),
            'auto_push': self.chk_auto_push.isChecked(),
        }


class PreferencePanel(QWidget):
    """偏好设置面板"""

    def __init__(self):
        super().__init__()
        self.db = Database()
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 16)
        layout.setSpacing(12)

        title = QLabel('偏好设置')
        title.setObjectName('filter_title')
        layout.addWidget(title)

        card = QFrame()
        card.setObjectName('filter_card')
        form = QFormLayout(card)
        form.setSpacing(12)

        # 定时选股
        self.chk_scheduler = QCheckBox('启用定时选股')
        self.chk_scheduler.setChecked(self.db.get_setting('scheduler_enabled', '0') == '1')
        form.addRow(self.chk_scheduler)

        time_row = QHBoxLayout()
        self.hour_spin = QSpinBox()
        self.hour_spin.setRange(0, 23)
        self.hour_spin.setValue(int(self.db.get_setting('scheduler_hour', '14')))
        time_row.addWidget(QLabel('时'))
        time_row.addWidget(self.hour_spin)

        self.minute_spin = QSpinBox()
        self.minute_spin.setRange(0, 59)
        self.minute_spin.setValue(int(self.db.get_setting('scheduler_minute', '50')))
        time_row.addWidget(QLabel('分'))
        time_row.addWidget(self.minute_spin)
        time_row.addStretch()

        form.addRow('定时时间:', time_row)
        layout.addWidget(card)

        btn_save = QPushButton('保存偏好')
        btn_save.setObjectName('primary_btn')
        btn_save.clicked.connect(self._save)
        layout.addWidget(btn_save)
        layout.addStretch()

    def _save(self):
        self.db.set_setting('scheduler_enabled', '1' if self.chk_scheduler.isChecked() else '0')
        self.db.set_setting('scheduler_hour', str(self.hour_spin.value()))
        self.db.set_setting('scheduler_minute', str(self.minute_spin.value()))
        QMessageBox.information(self, '提示', '偏好已保存')

    def get_scheduler_config(self):
        return {
            'enabled': self.chk_scheduler.isChecked(),
            'hour': self.hour_spin.value(),
            'minute': self.minute_spin.value(),
        }
