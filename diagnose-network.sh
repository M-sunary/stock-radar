#!/bin/bash

# StockRadar 网络诊断和配置脚本

echo "🔍 StockRadar 网络诊断工具"
echo "=================================="
echo ""

# 1. 测试基本网络连接
echo "📡 1. 基本网络连接测试"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

if ping -c 1 8.8.8.8 > /dev/null 2>&1; then
    echo "✓ 互联网连接: 正常"
else
    echo "✗ 互联网连接: 失败"
    echo "  → 检查网络连接或防火墙设置"
fi

echo ""

# 2. 测试特定域名解析
echo "🌐 2. DNS 解析测试"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

DOMAINS=(
    "82.push2.eastmoney.com"
    "api.github.com"
    "www.baidu.com"
)

for domain in "${DOMAINS[@]}"; do
    if nslookup "$domain" > /dev/null 2>&1; then
        echo "✓ $domain: 可解析"
    else
        echo "✗ $domain: 无法解析"
    fi
done

echo ""

# 3. 测试代理设置
echo "🔧 3. 代理配置检查"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

if [ -z "$http_proxy" ] && [ -z "$HTTP_PROXY" ]; then
    echo "✓ 无 HTTP 代理设置"
else
    echo "⚠ 检测到代理:"
    echo "  HTTP_PROXY: ${HTTP_PROXY:-${http_proxy:-未设置}}"
    echo "  HTTPS_PROXY: ${HTTPS_PROXY:-${https_proxy:-未设置}}"
fi

echo ""

# 4. Python 连接测试
echo "🐍 4. Python 网络测试"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

python3 << 'PYTHON'
import sys
import os

# 禁用代理
os.environ.pop('http_proxy', None)
os.environ.pop('https_proxy', None)
os.environ.pop('HTTP_PROXY', None)
os.environ.pop('HTTPS_PROXY', None)

print("测试 akshare 连接...")
try:
    import akshare as ak
    print("✓ akshare 库加载成功")

    # 测试实际数据获取（带超时）
    print("  尝试获取数据... (可能需要 30-60 秒)")
    import warnings
    warnings.filterwarnings('ignore')

    # 设置超时
    import socket
    socket.setdefaulttimeout(30)

    try:
        df = ak.stock_zh_a_spot_em()
        if df is not None and not df.empty:
            print(f"✓ 成功获取数据! ({len(df)} 只股票)")
        else:
            print("⚠ 获得空数据")
    except socket.timeout:
        print("✗ 连接超时 (30秒)")
    except Exception as e:
        print(f"✗ 数据获取失败: {str(e)[:100]}")

except ImportError as e:
    print(f"✗ akshare 库加载失败: {e}")
PYTHON

echo ""

# 5. 解决方案菜单
echo "💡 5. 解决方案建议"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "如果数据获取失败，请尝试以下方法："
echo ""
echo "方案 A: 清除代理环境变量"
echo "  unset http_proxy https_proxy HTTP_PROXY HTTPS_PROXY"
echo "  python3 main.py"
echo ""
echo "方案 B: 使用代理运行（如果在公司网络）"
echo "  export http_proxy=http://proxy.company.com:8080"
echo "  export https_proxy=http://proxy.company.com:8080"
echo "  python3 main.py"
echo ""
echo "方案 C: 使用 VPN"
echo "  连接到 VPN 后重新运行应用"
echo ""
echo "方案 D: 更新 akshare 库"
echo "  pip3 install --upgrade akshare"
echo ""
echo "方案 E: 使用缓存模式（不需要网络）"
echo "  应用现在支持离线缓存模式，自动使用上次获取的数据"
echo ""
echo "方案 F: 使用国内加速源"
echo "  pip3 install -i https://pypi.tsinghua.edu.cn/simple akshare"
echo ""

# 6. 显示当前环境信息
echo "📋 6. 环境信息"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Python 版本: $(python3 --version)"
echo "akshare 版本: $(python3 -c 'import akshare; print(akshare.__version__)' 2>/dev/null || echo '未安装')"
echo "macOS 版本: $(sw_vers -productVersion)"
echo ""

echo "✨ 诊断完成！"
echo ""
echo "如需帮助，请查看日志: ~/Documents/workspace/python-workspace/stock-radar/"
