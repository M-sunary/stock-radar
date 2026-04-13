"""分析模块 - 计算强度评分等"""


class Analyzer:
    """股票分析器"""

    @staticmethod
    def calc_strength(change_pct, turnover_rate, volume_ratio):
        """计算强度评分
        根据涨幅、换手率、量比综合评分
        """
        score = 0
        # 涨幅贡献 (0-40分)
        if change_pct >= 7:
            score += 40
        elif change_pct >= 5:
            score += 30
        elif change_pct >= 3:
            score += 20
        else:
            score += 10

        # 换手率贡献 (0-30分)
        if 8 <= turnover_rate <= 15:
            score += 30
        elif 5 <= turnover_rate <= 20:
            score += 20
        else:
            score += 10

        # 量比贡献 (0-30分)
        if volume_ratio >= 3:
            score += 30
        elif volume_ratio >= 2:
            score += 20
        else:
            score += 10

        # 转换为等级
        if score >= 90:
            return 'A+'
        elif score >= 75:
            return 'A'
        elif score >= 60:
            return 'B+'
        elif score >= 45:
            return 'B'
        else:
            return 'C'

    @staticmethod
    def strength_to_progress(strength):
        """强度评分转进度条百分比"""
        mapping = {'A+': 100, 'A': 85, 'B+': 70, 'B': 50, 'C': 30}
        return mapping.get(strength, 30)
