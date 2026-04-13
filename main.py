#!/usr/bin/env python3
"""StockRadar - macOS 桌面选股应用入口"""
import sys
import os
import warnings

# ⚠️ 禁用代理环境变量 - 使用 Clash Verge 的 DIRECT 规则
# Clash 已配置东财数据源为直接连接，但 requests 优先使用环境变量
os.environ.pop('http_proxy', None)
os.environ.pop('https_proxy', None)
os.environ.pop('HTTP_PROXY', None)
os.environ.pop('HTTPS_PROXY', None)
os.environ.pop('ALL_PROXY', None)
os.environ.pop('all_proxy', None)

# 抑制 macOS 输入法框架的无害警告
os.environ['QT_MAC_WANTS_LAYER'] = '1'
warnings.filterwarnings('ignore')

# 确保src在路径中
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.app import main

if __name__ == '__main__':
    main()

