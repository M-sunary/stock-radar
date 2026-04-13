"""选股引擎"""
from PyQt6.QtCore import QThread, pyqtSignal
from src.models.stock import Stock
from src.models.condition import ScreenerCondition
from src.core.data_fetcher import DataFetcher
from src.core.analyzer import Analyzer


class ScreenerWorker(QThread):
    """选股工作线程"""
    progress = pyqtSignal(int, str)  # 进度百分比, 状态文本
    finished = pyqtSignal(list)       # 结果列表
    error = pyqtSignal(str)           # 错误信息

    def __init__(self, condition: ScreenerCondition):
        super().__init__()
        self.condition = condition

    def run(self):
        try:
            self.progress.emit(10, '正在获取实时行情...')
            df = DataFetcher.get_realtime_quotes()

            if df is None or df.empty:
                self.error.emit('未获取到行情数据')
                return

            self.progress.emit(30, '正在筛选...')

            # 标准化列名
            col_map = {
                '代码': 'code', '名称': 'name', '最新价': 'price',
                '涨跌幅': 'change_pct', '总市值': 'market_cap',
                '换手率': 'turnover_rate', '量比': 'volume_ratio',
            }
            df = df.rename(columns={k: v for k, v in col_map.items() if k in df.columns})

            # 数值转换
            for col in ['price', 'change_pct', 'market_cap', 'turnover_rate', 'volume_ratio']:
                if col in df.columns:
                    df[col] = pd.to_numeric(df[col], errors='coerce')

            # 市值转亿
            if 'market_cap' in df.columns:
                df['market_cap'] = df['market_cap'] / 1e8

            # 排除ST
            if self.condition.exclude_st:
                df = df[~df['name'].str.contains('ST|\\*ST', na=False)]

            # 排除主板以外（只保留沪深主板：60/00开头）
            df = df[df['code'].str.match(r'^(60|00)')]

            self.progress.emit(50, '正在应用筛选条件...')

            c = self.condition
            # 市值筛选
            if 'market_cap' in df.columns:
                df = df[(df['market_cap'] >= c.market_cap_min) & (df['market_cap'] <= c.market_cap_max)]

            # 涨幅筛选
            if 'change_pct' in df.columns:
                df = df[(df['change_pct'] >= c.change_pct_min) & (df['change_pct'] <= c.change_pct_max)]

            # 换手率筛选
            if 'turnover_rate' in df.columns:
                df = df[(df['turnover_rate'] >= c.turnover_min) & (df['turnover_rate'] <= c.turnover_max)]

            # 量比筛选
            if 'volume_ratio' in df.columns:
                df = df[(df['volume_ratio'] >= c.volume_ratio_min) & (df['volume_ratio'] <= c.volume_ratio_max)]

            self.progress.emit(70, '正在获取涨停历史...')

            # 获取涨停历史
            limit_up_map = {}
            try:
                limit_up_map = DataFetcher.get_limit_up_history(c.limit_up_days)
            except Exception:
                pass

            self.progress.emit(90, '正在生成结果...')

            results = []
            for _, row in df.iterrows():
                code = str(row.get('code', ''))
                stock = Stock(
                    code=code,
                    name=str(row.get('name', '')),
                    price=float(row.get('price', 0) or 0),
                    change_pct=float(row.get('change_pct', 0) or 0),
                    market_cap=round(float(row.get('market_cap', 0) or 0), 2),
                    turnover_rate=float(row.get('turnover_rate', 0) or 0),
                    volume_ratio=float(row.get('volume_ratio', 0) or 0),
                    strength=Analyzer.calc_strength(
                        float(row.get('change_pct', 0) or 0),
                        float(row.get('turnover_rate', 0) or 0),
                        float(row.get('volume_ratio', 0) or 0),
                    ),
                    limit_up_date=limit_up_map.get(code, ''),
                )
                results.append(stock)

            # 按涨幅排序
            results.sort(key=lambda s: s.change_pct, reverse=True)
            self.progress.emit(100, f'筛选完成，共 {len(results)} 只')
            self.finished.emit(results)

        except Exception as e:
            self.error.emit(str(e))


import pandas as pd
