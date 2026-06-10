# DeepSeek Monitor Widget

> 钉在 Windows 桌面上的 DeepSeek API 余额 & 用量实时监看小组件

![screenshot](https://github.com/user-attachments/assets/placeholder)

## 功能

- 💰 **实时余额** — 显示 DeepSeek API 账户余额和累计充值
- 📊 **Token 用量** — 总用量 + 进度条，直观了解消耗占比
- 📈 **会话 / 今日统计** — 本次打开以来的用量和今日用量
- 🎯 **缓存命中率** — Prompt Cache 命中 / 未命中 / 命中率 / 请求总数
- 🗂️ **模型分解** — 各模型的 Token 用量占比
- 📅 **近 7 天图表** — 每日用量柱状图
- 🪟 **桌面小组件** — 无边框、置顶、可拖动、暗色玻璃拟态风格
- 🔄 **自动刷新** — 每 5 秒更新数据（fetcher 每 30 秒请求 API）

## 快速开始

### 1. 环境要求

- Windows 10/11
- Python 3.10+
- Edge WebView2 Runtime（Windows 11 自带，Windows 10 需安装）

### 2. 安装依赖

```bash
pip install pywebview pythonnet
```

### 3. 配置 API Key

复制 `env_example` 并重命名为 `.env`，填入你的 DeepSeek API 信息：

```env
api_key=sk-your-deepseek-api-key
```

> `.env` 文件不会被提交到 Git。

### 4. 启动

双击 `start-monitor.bat`，或命令行运行：

```bash
python fetch_balance.py    # 先启动数据采集器（后台运行）
python widget_test.py      # 再启动桌面小组件
```

> 小组件会出现在桌面右上角。可拖动、可最小化、可关闭。

## 文件结构

```
├── fetch_balance.py      # 数据采集器（每 30s 请求 DeepSeek API）
├── widget_test.py        # 桌面小组件（pywebview 窗口壳）
├── widget.html           # 小组件 UI（HTML/CSS/JS）
├── start-monitor.bat     # 一键启动脚本
├── env_example           # .env 模板
├── .gitignore
├── README.md
└── README_EN.md
```

### 数据流

```
DeepSeek API ──(30s)──> fetch_balance.py ──> balance.json ──(5s)──> widget.html (JS bridge)
```

## 自定义

| 变量 | 位置 | 说明 |
|------|------|------|
| 刷新间隔 | `widget.html` 末尾 `setInterval` | 默认 5000ms |
| fetcher 间隔 | `fetch_balance.py` | 默认 30s |
| 窗口大小 | `widget_test.py` `W, H` | 默认 366×562 |
| 颜色主题 | `widget.html` `:root` CSS 变量 | 暗色主题 |

## 故障排除

**窗口不出现？**
- 确保已安装 Edge WebView2：[下载 WebView2 Runtime](https://go.microsoft.com/fwlink/p/?LinkId=2124703)
- 尝试命令行运行 `python widget_test.py` 查看错误

**数据不更新？**
- 确保 `fetch_balance.py` 在后台运行（检查任务管理器是否有 python 进程）
- 检查 `.env` 中的 `api_key` 是否正确

**提示端口占用？**
- 运行 `taskkill /f /im python.exe` 杀掉所有 Python 进程后重试

## License

MIT
