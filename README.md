# StockRadar - 智能选股雷达

macOS 桌面选股应用，基于 Python3 + PyQt6 开发。

## 功能
- 智能选股：多维度条件筛选A股
- 分时图：pyqtgraph实时渲染
- 自选股管理
- 历史记录
- 条件模板
- 飞书推送
- 定时任务

## 安装
```bash
pip3 install -r requirements.txt --break-system-packages
```

## 运行
```bash
python3 main.py
```

## 技术栈
- PyQt6（GUI框架）
- pyqtgraph（图表绘制）
- akshare（A股数据源）
- SQLite（本地存储）
