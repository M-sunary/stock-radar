#!/bin/bash

# StockRadar 运行脚本 - 自动处理代理问题

echo "🚀 启动 StockRadar (带代理修复)"
echo "=================================="
echo ""

cd "$(dirname "$0")" || exit 1

# 方案 1: 尝试禁用代理运行
echo "📍 方案 1: 禁用代理运行"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

# 保存原始代理设置
ORIG_HTTP_PROXY="${HTTP_PROXY}"
ORIG_HTTPS_PROXY="${HTTPS_PROXY}"

# 临时禁用代理
unset HTTP_PROXY HTTPS_PROXY http_proxy https_proxy ALL_PROXY all_proxy

echo "代理已禁用（临时）"
echo ""

# 尝试启动应用
python3 main.py

# 恢复代理设置
export HTTP_PROXY="${ORIG_HTTP_PROXY}"
export HTTPS_PROXY="${ORIG_HTTPS_PROXY}"
