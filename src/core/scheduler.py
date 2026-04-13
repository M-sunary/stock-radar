"""定时任务调度器"""
from PyQt6.QtCore import QTimer, QTime
from datetime import datetime


class Scheduler:
    """选股定时调度器"""

    def __init__(self):
        self.timer = QTimer()
        self.timer.setInterval(60000)  # 每分钟检查一次
        self.enabled = False
        self.target_time = QTime(14, 50)  # 默认14:50
        self._callback = None

    def set_time(self, hour, minute):
        self.target_time = QTime(hour, minute)

    def set_callback(self, callback):
        self._callback = callback

    def start(self):
        self.enabled = True
        self.timer.timeout.connect(self._check)
        self.timer.start()

    def stop(self):
        self.enabled = False
        self.timer.stop()

    def _check(self):
        if not self.enabled or not self._callback:
            return
        now = QTime.currentTime()
        # 在目标时间的1分钟内触发
        if (now.hour() == self.target_time.hour() and
                now.minute() == self.target_time.minute()):
            self._callback()

    def get_next_time_str(self):
        if not self.enabled:
            return '未启用'
        return f'下次: {self.target_time.toString("HH:mm")}'
