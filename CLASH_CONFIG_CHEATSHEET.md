# Clash Verge 配置快速参考

## 要添加的规则内容

复制这段代码，粘贴到 Clash 配置文件的 `rules:` 部分：

```yaml
rules:
  - DOMAIN,82.push2.eastmoney.com,DIRECT
  - DOMAIN,api.finance.qq.com,DIRECT
  - DOMAIN-SUFFIX,.eastmoney.com,DIRECT
```

## 配置位置示意

```
Clash Verge 配置文件（YAML）
├── port: 7890
├── socks-port: 7891
├── ...其他配置...
└── rules:                          ← 找到这里
    ├── - DOMAIN,82.push2.eastmoney.com,DIRECT    ← 添加这三行
    ├── - DOMAIN,api.finance.qq.com,DIRECT
    ├── - DOMAIN-SUFFIX,.eastmoney.com,DIRECT
    ├── - DOMAIN,google.com,PROXY   ← 原有规则保持不变
    ├── - DOMAIN,github.com,PROXY
    └── - MATCH,DIRECT
```

## 快速操作步骤

1. **打开 Clash Verge**
   - 点击菜单栏图标 → 选择 Dashboard

2. **进入 Profiles**
   - 左侧菜单 → Profiles

3. **编辑配置**
   - 右键当前配置 → Edit（或点击编辑按钮）

4. **查找 rules 部分**
   - 使用 Ctrl+F 搜索 "rules:"

5. **添加规则**
   - 在 `rules:` 之后插入上面的三行

6. **保存**
   - Cmd+S（macOS）或 Ctrl+S

7. **重新加载**
   - 返回 Clash Verge → 点击刷新按钮 ↻

8. **测试**
   ```bash
   python3 main.py
   ```

## 示例完整 rules 配置

```yaml
rules:
  - DOMAIN,82.push2.eastmoney.com,DIRECT
  - DOMAIN,api.finance.qq.com,DIRECT
  - DOMAIN-SUFFIX,.eastmoney.com,DIRECT
  - DOMAIN,google.com,Proxy
  - DOMAIN,github.com,Proxy
  - DOMAIN,twitter.com,Proxy
  - GEOIP,CN,DIRECT
  - MATCH,Proxy
```

## 验证规则是否生效

在 Clash Verge 的 Logs 标签页查看：

```
搜索 "eastmoney" 或 "82.push2"

如果看到：
  eastmoney.com → DIRECT ✓ 成功！

如果看到：
  eastmoney.com → Proxy ✗ 未生效
```

## 常见问题

**Q: 我不确定 DIRECT 还是 PROXY？**
A: 填 `DIRECT` - 这样东财数据源会直接连接，不经过代理

**Q: 规则添加后没有生效？**
A:
1. 确保保存了文件（Cmd+S）
2. 点击 Clash Verge 中的刷新按钮
3. 等待 5-10 秒
4. 如果还是不行，查看是否有缩进错误（YAML 对缩进敏感）

**Q: 我应该添加多少条规则？**
A: 最少需要第一条 `- DOMAIN,82.push2.eastmoney.com,DIRECT`
   其他两条是为了确保所有东财相关流量都直接连接

---

按上面的步骤操作，StockRadar 就能连接到数据源了！
