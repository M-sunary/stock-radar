"""筛选条件模型"""
from dataclasses import dataclass


@dataclass
class ScreenerCondition:
    """选股条件"""
    market_cap_min: float = 50.0   # 最小市值（亿）
    market_cap_max: float = 300.0  # 最大市值（亿）
    change_pct_min: float = 3.0    # 最小涨幅(%)
    change_pct_max: float = 5.0    # 最大涨幅(%)
    turnover_min: float = 8.0      # 最小换手率(%)
    turnover_max: float = 15.0     # 最大换手率(%)
    volume_ratio_min: float = 2.0  # 最小量比
    volume_ratio_max: float = 5.0  # 最大量比
    limit_up_days: int = 20        # 涨停回溯天数
    above_ma: bool = True          # 分时高于均线
    exclude_st: bool = True        # 排除ST
    sector: str = '全部'           # 板块

    def to_dict(self):
        return self.__dict__.copy()

    @staticmethod
    def from_dict(d):
        c = ScreenerCondition()
        for k, v in d.items():
            if hasattr(c, k):
                setattr(c, k, type(getattr(c, k))(v))
        return c
