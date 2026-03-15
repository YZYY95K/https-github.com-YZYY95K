# 智能股票分析助手

基于 AI 多智能体的股票分析桌面应用，专为散户投资者打造。

## 功能特点

- 🤖 **AI 智能分析**: 基于 DeepSeek 大模型，多维度分析股票
- 📊 **技术分析**: K线形态、技术指标、趋势判断
- 📋 **基本面分析**: 财报解读、估值分析、盈利预测
- ⚠️ **风险评估**: 仓位建议、止损位提醒
- 💼 **模拟交易**: 虚拟账户练习买卖
- 📈 **持仓监控**: 实时监控持仓盈亏

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置 API Key

在项目根目录创建 `.env` 文件：

```bash
# 方案一：DeepSeek API
DEEPSEEK_API_KEY=your_deepseek_api_key

# 方案二：硅基流动 (更低价)
SILICONFLOW_API_KEY=your_siliconflow_api_key
```

获取 API Key:
- [DeepSeek](https://platform.deepseek.com)
- [硅基流动](https://siliconflow.cn)

### 3. 运行程序

#### Web 版本 (推荐先测试)

```bash
streamlit run stock_ai_assistant/web_app.py
```

#### 桌面版本 (PyQt5)

```bash
python stock_ai_assistant/desktop_app.py
```

#### 命令行版本

```bash
# 交互模式
python -m stock_ai_assistant.cli

# 分析单只股票
python -m stock_ai_assistant.cli 600519

# 批量分析
python -m stock_ai_assistant.cli 600519 000001 300750
```

## 目录结构

```
stock_ai_assistant/
├── agents/              # AI 智能体模块
│   └── __init__.py      # 多智能体分析引擎
├── data/                # 数据获取模块
│   └── stock_data.py    # 股票数据获取
├── cache.py             # 缓存管理
├── portfolio.py         # 持仓管理与模拟交易
├── config.py            # 配置文件
├── cli.py               # 命令行工具
├── web_app.py           # Web界面 (Streamlit)
└── desktop_app.py       # 桌面应用 (PyQt5)
```

## 版本说明

| 版本 | 价格 | 功能 |
|------|------|------|
| 基础版 | ¥149 | AI分析 + 技术面 + 基本面 |
| 高级版 | ¥299 | +持仓监控 + 微信提醒 |
| 旗舰版 | ¥499 | +模拟交易 + 终身更新 |

## 技术栈

- **AI 引擎**: DeepSeek / 硅基流动
- **数据源**: 东方财富 (免费)
- **Web 框架**: Streamlit
- **桌面框架**: PyQt5 / Tauri
- **多智能体**: TradingAgents-CN 架构

## 免责声明

本软件仅供学习和研究使用，不构成投资建议。投资有风险，入市需谨慎。
