"""飞书推送通知"""
import requests
import json


class FeishuNotifier:
    """飞书消息推送"""

    def __init__(self, app_id='', app_secret='', open_id=''):
        self.app_id = app_id
        self.app_secret = app_secret
        self.open_id = open_id
        self._token = None

    def _get_token(self):
        """获取tenant_access_token"""
        try:
            resp = requests.post(
                'https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal',
                json={'app_id': self.app_id, 'app_secret': self.app_secret},
                timeout=10
            )
            data = resp.json()
            self._token = data.get('tenant_access_token')
            return self._token
        except Exception as e:
            raise Exception(f'获取飞书token失败: {e}')

    def send(self, title, content):
        """发送消息到飞书"""
        if not all([self.app_id, self.app_secret, self.open_id]):
            raise Exception('飞书推送配置不完整')

        token = self._get_token()
        if not token:
            raise Exception('获取飞书token失败')

        # 构建富文本消息
        msg = {
            'receive_id': self.open_id,
            'msg_type': 'interactive',
            'content': json.dumps({
                'config': {'wide_screen_mode': True},
                'header': {
                    'title': {'tag': 'plain_text', 'content': title},
                    'template': 'blue'
                },
                'elements': [{
                    'tag': 'markdown',
                    'content': content
                }]
            })
        }

        try:
            resp = requests.post(
                'https://open.feishu.cn/open-apis/im/v1/messages?receive_id_type=open_id',
                headers={'Authorization': f'Bearer {token}', 'Content-Type': 'application/json'},
                json=msg, timeout=10
            )
            data = resp.json()
            if data.get('code') != 0:
                raise Exception(f"发送失败: {data.get('msg', '未知错误')}")
            return True
        except requests.RequestException as e:
            raise Exception(f'网络错误: {e}')

    def format_results(self, results):
        """将选股结果格式化为飞书消息"""
        if not results:
            return '📊 **StockRadar选股结果**\n\n暂无符合条件的股票'

        lines = ['📊 **StockRadar选股结果**\n']
        lines.append(f'共筛选出 **{len(results)}** 只股票\n')
        for s in results[:20]:  # 最多20只
            emoji = '🔴' if s.change_pct > 0 else '🟢'
            lines.append(
                f"{emoji} **{s.name}**({s.code}) "
                f"涨幅:{s.change_pct:+.2f}% "
                f"市值:{s.market_cap:.0f}亿 "
                f"评级:{s.strength}"
            )
        if len(results) > 20:
            lines.append(f'\n...还有 {len(results) - 20} 只')
        return '\n'.join(lines)
