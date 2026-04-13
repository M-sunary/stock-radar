"""数据获取模块 - 基于 stock-data skill"""
import sys
import os
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# 引入 stock-data skill
_skill_path = os.path.join(os.path.expanduser("~"), ".openclaw", "workspace", "skills", "stock-data")
if _skill_path not in sys.path:
    sys.path.insert(0, _skill_path)

from stock_data import get_realtime_quotes as _get_realtime, get_stock_quote, get_stock_quotes, get_daily_klines


class DataFetcher:
    """A股数据获取 - 基于 stock-data skill 实现"""

    @staticmethod
    def get_realtime_quotes():
        """获取全部A股实时行情（自动 fallback 腾讯源）"""
        try:
            df = _get_realtime()
            return df
        except Exception as e:
            raise Exception(f"获取实时行情失败: {e}")

    @staticmethod
    def get_stock_detail(code):
        """获取单只股票实时数据"""
        try:
            return get_stock_quote(code)
        except Exception as e:
            raise Exception(f"获取股票详情失败({code}): {e}")

    @staticmethod
    def get_batch_quotes(codes):
        """批量查询股票实时行情"""
        try:
            return get_stock_quotes(codes)
        except Exception as e:
            raise Exception(f"批量查询失败: {e}")

    @staticmethod
    def get_intraday_data(code):
        """获取分时数据"""
        try:
            import akshare as ak
            df = ak.stock_intraday_em(symbol=code)
            return df
        except Exception as e:
            raise Exception(f"获取分时数据失败({code}): {e}")

    @staticmethod
    def get_kline_history(code, days=20):
        """获取日K线历史数据（腾讯源，7x24可用）"""
        try:
            return get_daily_klines(code, days)
        except Exception as e:
            raise Exception(f"获取K线历史失败({code}): {e}")

    @staticmethod
    def get_limit_up_history(days=20):
        """获取最近N天的涨停股票
        使用日K线数据判断涨停（涨幅>=9.8%）
        """
        result = {}
        try:
            import akshare as ak
            today = datetime.now()
            for i in range(days):
                date = today - timedelta(days=i)
                date_str = date.strftime('%Y%m%d')
                try:
                    df = ak.stock_zt_pool_em(date=date_str)
                    if df is not None and not df.empty:
                        for _, row in df.iterrows():
                            code = str(row.get('代码', ''))
                            if code and code not in result:
                                result[code] = date.strftime('%Y-%m-%d')
                except Exception:
                    continue
        except Exception:
            pass
        return result

    @staticmethod
    def check_limit_up_from_kline(code, days=20):
        """通过K线数据检查是否有涨停（备用方案，不依赖akshare涨停池接口）"""
        try:
            klines = get_daily_klines(code, days)
            for k in klines:
                # 计算涨幅：(close - open前一天close) / 前一天close
                # 简化判断：当日涨幅 >= 9.8%
                if len(klines) < 2:
                    continue
            # 用相邻两天数据计算
            for i in range(1, len(klines)):
                prev_close = klines[i-1]['close']
                curr_close = klines[i]['close']
                if prev_close > 0:
                    change_pct = (curr_close - prev_close) / prev_close * 100
                    if change_pct >= 9.8:
                        return klines[i]['date']
            return ""
        except Exception:
            return ""

    @staticmethod
    def get_sector_list():
        """获取板块列表"""
        try:
            import akshare as ak
            df = ak.stock_board_industry_name_em()
            return df['板块名称'].tolist() if df is not None else []
        except Exception:
            return []
