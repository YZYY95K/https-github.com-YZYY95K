"""
快速测试脚本 - 验证项目基础功能
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

print("=" * 60)
print("🧪 智能股票分析助手 - 功能测试")
print("=" * 60)

print("\n[1/4] 测试配置加载...")
from stock_ai_assistant.config import DEEPSEEK_API_KEY, CACHE_ENABLED
print(f"  ✓ CACHE_ENABLED: {CACHE_ENABLED}")
print(f"  ✓ API Key已配置: {'是' if DEEPSEEK_API_KEY else '否 (需要配置才能使用AI分析)'}")

print("\n[2/4] 测试数据获取...")
try:
    from stock_ai_assistant.data.stock_data import StockDataFetcher
    fetcher = StockDataFetcher()
    
    print("  正在获取贵州茅台(600519)数据...")
    data = fetcher.get_realtime_data("600519")
    
    if "error" not in data:
        print(f"  ✓ 当前价格: ¥{data.get('current_price', 0):.2f}")
        print(f"  ✓ 涨跌: {data.get('change', 0):.2f}%")
    else:
        print(f"  ✗ 获取失败: {data.get('error')}")
except Exception as e:
    print(f"  ✗ 错误: {e}")

print("\n[3/4] 测试持仓管理...")
try:
    from stock_ai_assistant.portfolio import SimulatedTrader
    trader = SimulatedTrader(100000)
    summary = trader.get_account_summary()
    print(f"  ✓ 初始资金: ¥{summary['initial_capital']:,.0f}")
    print(f"  ✓ 模拟交易模块正常")
except Exception as e:
    print(f"  ✗ 错误: {e}")

print("\n[4/4] 测试AI分析引擎...")
try:
    from stock_ai_assistant.agents import AIAnalysisEngine
    print("  ✓ AI分析引擎导入成功")
    
    if not DEEPSEEK_API_KEY:
        print("  ⚠️ 请在.env文件中配置DEEPSEEK_API_KEY后再使用AI分析功能")
except Exception as e:
    print(f"  ✗ 错误: {e}")

print("\n" + "=" * 60)
print("测试完成!")
print("=" * 60)

print("\n📋 下一步操作:")
print("1. 在 .env 文件中配置 DeepSeek API Key")
print("2. 运行 Web 版本: streamlit run stock_ai_assistant/web_app.py")
print("3. 运行桌面版: python stock_ai_assistant/desktop_app.py")
print("\n获取API Key: https://platform.deepseek.com")
