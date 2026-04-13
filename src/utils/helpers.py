"""工具函数"""
from datetime import datetime


def format_market_cap(value):
    """格式化市值显示"""
    if value >= 10000:
        return f'{value/10000:.1f}万亿'
    elif value >= 100:
        return f'{value:.0f}亿'
    else:
        return f'{value:.1f}亿'


def format_change(value):
    """格式化涨跌幅"""
    return f'{value:+.2f}%'


def get_trade_date():
    """获取交易日期"""
    return datetime.now().strftime('%Y-%m-%d')
