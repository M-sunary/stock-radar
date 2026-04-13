"""股票数据模型"""
from dataclasses import dataclass, field
from typing import Optional, List


@dataclass
class Stock:
    """股票基本信息"""
    code: str = ''
    name: str = ''
    price: float = 0.0
    change_pct: float = 0.0
    market_cap: float = 0.0  # 亿
    turnover_rate: float = 0.0  # %
    volume_ratio: float = 0.0
    strength: str = 'B'  # A+/A/B+/B/C
    limit_up_date: str = ''  # 最近涨停日
    industry: str = ''

    def to_dict(self):
        return {
            'code': self.code, 'name': self.name, 'price': self.price,
            'change_pct': self.change_pct, 'market_cap': self.market_cap,
            'turnover_rate': self.turnover_rate, 'volume_ratio': self.volume_ratio,
            'strength': self.strength, 'limit_up_date': self.limit_up_date,
            'industry': self.industry,
        }

    @staticmethod
    def from_dict(d):
        return Stock(**{k: d.get(k, v) for k, v in Stock.__dataclass_fields__.items()
                       if k in d})
