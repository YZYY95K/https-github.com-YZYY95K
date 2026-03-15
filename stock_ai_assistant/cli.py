"""
智能股票分析助手 - CLI命令行版本
快速测试AI分析功能
"""

import sys
import argparse
from datetime import datetime

from stock_ai_assistant.agents import AIAnalysisEngine
from stock_ai_assistant.data.stock_data import DataAggregator


def print_analysis_result(result: dict):
    """格式化打印分析结果"""
    print("\n" + "="*60)
    print(f"📊 {result.get('stock_name', '')} ({result.get('stock_code', '')})")
    print("="*60)
    
    summary = result.get("summary", {})
    print(f"\n🤖 AI综合评级: {summary.get('rating', '')}")
    print(f"💡 投资建议: {summary.get('recommendation', '')}")
    
    print("\n" + "-"*40)
    print("【技术面分析】")
    print("-"*40)
    tech = result.get("technical", {})
    print(tech.get("analysis", ""))
    
    print("\n" + "-"*40)
    print("【基本面分析】")
    print("-"*40)
    fund = result.get("fundamental", {})
    print(fund.get("analysis", ""))
    
    print("\n" + "-"*40)
    print("【风险评估】")
    print("-"*40)
    risk = result.get("risk", {})
    print(risk.get("analysis", ""))
    
    print("\n" + "-"*40)
    print("【最终决策】")
    print("-"*40)
    final = result.get("final", {})
    print(final.get("final_decision", ""))
    
    print("\n" + "="*60)
    print(f"分析时间: {result.get('timestamp', '')}")
    print("="*60 + "\n")


def quick_analysis(stock_code: str):
    """快速分析单只股票"""
    print(f"\n🔍 正在分析股票: {stock_code} ...")
    
    aggregator = DataAggregator()
    engine = AIAnalysisEngine()
    
    stock_data = aggregator.prepare_analysis_data(stock_code)
    
    if "error" in stock_data:
        print(f"❌ 获取数据失败: {stock_data.get('error')}")
        return
    
    result = engine.analyze(stock_code, stock_data)
    print_analysis_result(result)


def batch_analysis(stock_codes: list):
    """批量分析多只股票"""
    aggregator = DataAggregator()
    engine = AIAnalysisEngine()
    
    for code in stock_codes:
        print(f"\n🔍 正在分析股票: {code} ...")
        stock_data = aggregator.prepare_analysis_data(code)
        
        if "error" in stock_data:
            print(f"❌ 获取数据失败: {stock_data.get('error')}")
            continue
        
        result = engine.analyze(code, stock_data)
        print_analysis_result(result)


def interactive_mode():
    """交互模式"""
    print("\n" + "="*60)
    print("🎯 智能股票分析助手 - 交互模式")
    print("="*60)
    print("输入股票代码进行分析，输入 'quit' 或 'q' 退出")
    print("支持批量分析: 输入多个代码用空格分隔")
    print("-"*60)
    
    while True:
        try:
            user_input = input("\n📈 请输入股票代码: ").strip()
            
            if user_input.lower() in ['quit', 'q', 'exit']:
                print("👋 再见!")
                break
            
            if not user_input:
                continue
            
            codes = user_input.split()
            
            if len(codes) == 1:
                quick_analysis(codes[0])
            else:
                batch_analysis(codes)
                
        except KeyboardInterrupt:
            print("\n👋 再见!")
            break
        except Exception as e:
            print(f"❌ 发生错误: {str(e)}")


def main():
    parser = argparse.ArgumentParser(
        description="智能股票分析助手 - 基于AI多智能体的股票分析工具"
    )
    parser.add_argument(
        "stock_codes", 
        nargs="*",
        help="股票代码，支持多个代码"
    )
    parser.add_argument(
        "-i", "--interactive",
        action="store_true",
        help="进入交互模式"
    )
    parser.add_argument(
        "-q", "--quick",
        action="store_true",
        help="快速分析（仅技术面）"
    )
    parser.add_argument(
        "-o", "--output",
        help="输出结果到JSON文件"
    )
    
    args = parser.parse_args()
    
    if args.interactive:
        interactive_mode()
    elif args.stock_codes:
        if args.quick:
            for code in args.stock_codes:
                quick_analysis(code)
        else:
            batch_analysis(args.stock_codes)
    else:
        interactive_mode()


if __name__ == "__main__":
    main()
