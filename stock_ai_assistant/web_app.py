"""
智能股票分析助手 - 美化版Web界面
"""

import streamlit as st
import pandas as pd
from datetime import datetime
import time

from stock_ai_assistant.agents import AIAnalysisEngine
from stock_ai_assistant.data.stock_data import DataAggregator
from stock_ai_assistant.portfolio import PortfolioManager, SimulatedTrader


st.set_page_config(
    page_title="智能股票分析助手",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="collapsed"
)


st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Noto+Sans+SC:wght@300;400;500;700&display=swap');
    
    * {
        font-family: 'Noto Sans SC', 'Microsoft YaHei', sans-serif !important;
    }
    
    .stApp {
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
        min-height: 100vh;
    }
    
    .main-header {
        text-align: center;
        padding: 30px 0;
        margin-bottom: 30px;
    }
    
    .main-title {
        font-size: 42px !important;
        font-weight: 700 !important;
        background: linear-gradient(90deg, #00d4ff, #7c3aed, #ff6b9d);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        margin-bottom: 10px !important;
    }
    
    .main-subtitle {
        color: #a0aec0 !important;
        font-size: 16px !important;
    }
    
    .search-box {
        background: rgba(255, 255, 255, 0.05);
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 20px;
        padding: 25px;
        margin-bottom: 30px;
    }
    
    .stock-input input {
        background: rgba(255, 255, 255, 0.1) !important;
        border: 1px solid rgba(255, 255, 255, 0.2) !important;
        border-radius: 12px !important;
        color: white !important;
        font-size: 18px !important;
        padding: 15px 20px !important;
    }
    
    .stock-input input::placeholder {
        color: rgba(255, 255, 255, 0.5) !important;
    }
    
    .analyze-btn button {
        background: linear-gradient(90deg, #00d4ff, #7c3aed) !important;
        border: none !important;
        border-radius: 12px !important;
        font-size: 18px !important;
        font-weight: 600 !important;
        padding: 15px 40px !important;
        height: auto !important;
        width: 100% !important;
    }
    
    .analyze-btn button:hover {
        transform: translateY(-2px);
        box-shadow: 0 10px 30px rgba(0, 212, 255, 0.3) !important;
    }
    
    .result-card {
        background: rgba(255, 255, 255, 0.08);
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 20px;
        padding: 25px;
        margin-bottom: 20px;
    }
    
    .stock-title {
        font-size: 28px !important;
        font-weight: 700 !important;
        color: white !important;
        margin-bottom: 5px !important;
    }
    
    .stock-code {
        color: #00d4ff !important;
        font-size: 16px !important;
        font-weight: 500 !important;
    }
    
    .price-display {
        font-size: 36px !important;
        font-weight: 700 !important;
        color: white !important;
    }
    
    .price-up {
        color: #10b981 !important;
    }
    
    .price-down {
        color: #ef4444 !important;
    }
    
    .rating-badge {
        display: inline-block;
        padding: 8px 20px;
        border-radius: 20px;
        font-weight: 600;
        font-size: 16px;
    }
    
    .rating-buy {
        background: linear-gradient(90deg, #10b981, #059669);
        color: white;
    }
    
    .rating-hold {
        background: linear-gradient(90deg, #f59e0b, #d97706);
        color: white;
    }
    
    .rating-sell {
        background: linear-gradient(90deg, #ef4444, #dc2626);
        color: white;
    }
    
    .analysis-section {
        background: rgba(255, 255, 255, 0.05);
        border-radius: 15px;
        padding: 20px;
        margin-top: 15px;
    }
    
    .section-title {
        color: #00d4ff !important;
        font-size: 16px !important;
        font-weight: 600 !important;
        margin-bottom: 15px !important;
        display: flex;
        align-items: center;
        gap: 8px;
    }
    
    .analysis-text {
        color: #e2e8f0 !important;
        line-height: 1.8 !important;
        font-size: 14px !important;
    }
    
    .signal-tag {
        display: inline-block;
        padding: 4px 12px;
        border-radius: 8px;
        font-size: 12px;
        margin-right: 8px;
        margin-bottom: 8px;
    }
    
    .signal-bullish {
        background: rgba(16, 185, 129, 0.2);
        color: #10b981;
    }
    
    .signal-bearish {
        background: rgba(239, 68, 68, 0.2);
        color: #ef4444;
    }
    
    .risk-high {
        background: rgba(239, 68, 68, 0.2);
        color: #ef4444;
    }
    
    .risk-medium {
        background: rgba(245, 158, 11, 0.2);
        color: #f59e0b;
    }
    
    .risk-low {
        background: rgba(16, 185, 129, 0.2);
        color: #10b981;
    }
    
    .sidebar-content {
        background: rgba(0, 0, 0, 0.3) !important;
    }
    
    .feature-card {
        background: rgba(255, 255, 255, 0.08);
        border-radius: 15px;
        padding: 20px;
        text-align: center;
        transition: all 0.3s ease;
    }
    
    .feature-card:hover {
        transform: translateY(-5px);
        background: rgba(255, 255, 255, 0.12);
    }
    
    .feature-icon {
        font-size: 40px;
        margin-bottom: 10px;
    }
    
    .feature-title {
        color: white !important;
        font-weight: 600 !important;
        margin-bottom: 5px !important;
    }
    
    .feature-desc {
        color: #a0aec0 !important;
        font-size: 12px !important;
    }
    
    div[data-testid="stMetric"] {
        background: rgba(255, 255, 255, 0.05);
        border-radius: 12px;
        padding: 15px;
    }
    
    div[data-testid="stMetricLabel"] {
        color: #a0aec0 !important;
    }
    
    div[data-testid="stMetricValue"] {
        color: white !important;
    }
    
    .trade-btn button {
        border-radius: 10px !important;
        font-weight: 600 !important;
    }
    
    .buy-btn button {
        background: linear-gradient(90deg, #10b981, #059669) !important;
        border: none !important;
    }
    
    .watchlist-btn button {
        background: linear-gradient(90deg, #6366f1, #8b5cf6) !important;
        border: none !important;
    }
    
    .stTabs [data-baseweb="tab-list"] {
        gap: 10px;
    }
    
    .stTabs [data-baseweb="tab"] {
        background: rgba(255, 255, 255, 0.05);
        border-radius: 10px 10px 0 0;
        padding: 10px 20px;
    }
    
    .stTabs [aria-selected="true"] {
        background: rgba(0, 212, 255, 0.2) !important;
    }
    
    .footer {
        text-align: center;
        padding: 20px;
        color: #64748b;
        font-size: 12px;
    }
    
    .data-source {
        background: rgba(255, 255, 255, 0.05);
        border-radius: 10px;
        padding: 15px;
        margin-top: 20px;
    }
    
    .source-tag {
        display: inline-block;
        background: rgba(0, 212, 255, 0.2);
        color: #00d4ff;
        padding: 4px 10px;
        border-radius: 6px;
        font-size: 12px;
        margin-right: 8px;
    }
</style>
""", unsafe_allow_html=True)


def init_session_state():
    if 'trader' not in st.session_state:
        st.session_state.trader = SimulatedTrader(100000)
    if 'analyzed_stocks' not in st.session_state:
        st.session_state.analyzed_stocks = []
    if 'current_result' not in st.session_state:
        st.session_state.current_result = None


def render_header():
    st.markdown("""
    <div class="main-header">
        <h1 class="main-title">📈 智能股票分析助手</h1>
        <p class="main-subtitle">基于AI多智能体的智能投资分析系统 | 专为散户打造</p>
    </div>
    """, unsafe_allow_html=True)


def render_features():
    cols = st.columns(4)
    features = [
        ("🤖", "AI多智能体", "4位AI专家实时辩论"),
        ("📊", "技术分析", "K线/指标/趋势"),
        ("📋", "基本面", "财报/估值"),
        ("⚠️", "风险评估", "仓位/止损"),
    ]
    
    for col, (icon, title, desc) in zip(cols, features):
        with col:
            st.markdown(f"""
            <div class="feature-card">
                <div class="feature-icon">{icon}</div>
                <div class="feature-title">{title}</div>
                <div class="feature-desc">{desc}</div>
            </div>
            """, unsafe_allow_html=True)


def render_search_box():
    col1, col2 = st.columns([3, 1])
    
    with col1:
        stock_code = st.text_input(
            "", 
            placeholder="输入股票代码（如：600519、000001）",
            key="stock_input",
            label_visibility="collapsed"
        )
    
    with col2:
        analyze_btn = st.button("🔍 开始分析", use_container_width=True)
    
    return stock_code, analyze_btn


def analyze_stock(stock_code: str):
    with st.spinner('🤖 AI正在分析中，请稍候...'):
        aggregator = DataAggregator()
        engine = AIAnalysisEngine()
        
        stock_data = aggregator.prepare_analysis_data(stock_code)
        
        if "error" in stock_data:
            return {"error": stock_data.get("error")}
        
        result = engine.analyze(stock_code, stock_data)
        
        if stock_code not in st.session_state.analyzed_stocks:
            st.session_state.analyzed_stocks.append(stock_code)
        
        return result


def render_result_card(result: dict):
    summary = result.get("summary", {})
    
    price = result.get("current_price", 0)
    change = result.get("price_change", 0)
    price_color = "price-up" if change >= 0 else "price-down"
    change_symbol = "+" if change >= 0 else ""
    
    rating = summary.get("rating", "")
    recommendation = summary.get("recommendation", "")
    
    if "买入" in recommendation:
        rating_class = "rating-buy"
    elif "持有" in recommendation:
        rating_class = "rating-hold"
    else:
        rating_class = "rating-sell"
    
    st.markdown(f"""
    <div class="result-card">
        <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 20px;">
            <div>
                <div class="stock-title">{result.get('stock_name', '')}</div>
                <div class="stock-code">{result.get('stock_code', '')}</div>
            </div>
            <div style="text-align: right;">
                <div class="price-display {price_color}">¥{price:.2f}</div>
                <div class="{price_color}" style="font-size: 18px;">{change_symbol}{change:.2f}%</div>
            </div>
        </div>
        
        <div style="text-align: center; margin-bottom: 25px;">
            <span class="rating-badge {rating_class}">{rating} {recommendation}</span>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    debate = result.get("debate", {})
    
    tab1, tab2, tab3, tab4, tab5 = st.tabs(["🎯 最终决策", "💬 辩论过程", "📈 技术面", "📋 基本面", "⚠️ 风险评估"])
    
    with tab1:
        st.markdown(f"""
        <div class="analysis-section">
            <div class="section-title">📋 投资决策委员会最终意见</div>
            <div class="analysis-text">{debate.get('final_summary', summary.get('highlights', ''))}</div>
        </div>
        """, unsafe_allow_html=True)
    
    with tab2:
        stages = debate.get("stages", [])
        for i, stage in enumerate(stages):
            stage_name = stage.get("stage", f"阶段{i+1}")
            st.markdown(f"""
            <div class="analysis-section">
                <div class="section-title">{stage_name}</div>
            """, unsafe_allow_html=True)
            
            content = stage.get("content", {})
            if isinstance(content, dict):
                for key, value in content.items():
                    if value and len(value) > 10:
                        st.markdown(f"**{key}**")
                        st.markdown(f"<div class='analysis-text'>{value}</div>", unsafe_allow_html=True)
                        st.markdown("---")
            else:
                st.markdown(f"<div class='analysis-text'>{content}</div>", unsafe_allow_html=True)
            
            st.markdown("</div>", unsafe_allow_html=True)
    
    with tab3:
        stages = debate.get("stages", [])
        if stages and len(stages) > 0:
            stage1 = stages[0].get("content", {})
            tech_analysis = stage1.get("技术分析", "暂无分析")
            st.markdown(f"""
            <div class="analysis-section">
                <div class="analysis-text">{tech_analysis}</div>
            </div>
            """, unsafe_allow_html=True)
    
    with tab4:
        stages = debate.get("stages", [])
        if stages and len(stages) > 0:
            stage1 = stages[0].get("content", {})
            fund_analysis = stage1.get("基本面分析", "暂无分析")
            st.markdown(f"""
            <div class="analysis-section">
                <div class="analysis-text">{fund_analysis}</div>
            </div>
            """, unsafe_allow_html=True)
    
    with tab5:
        stages = debate.get("stages", [])
        if stages and len(stages) > 0:
            stage1 = stages[0].get("content", {})
            risk_analysis = stage1.get("风险评估", "暂无分析")
            st.markdown(f"""
            <div class="analysis-section">
                <div class="analysis-text">{risk_analysis}</div>
            </div>
            """, unsafe_allow_html=True)
        
        risk_html = f'<span class="signal-tag risk-{risk_level}">风险等级: {risk_level.upper()}</span>'
        
        st.markdown(f"""
        <div class="analysis-section">
            {risk_html}
            <div class="analysis-text" style="margin-top: 15px;">{risk.get('analysis', '')}</div>
        </div>
        """, unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button(f"🛒 买入 {result.get('stock_code', '')}", use_container_width=True):
            st.session_state.trader.buy(
                result.get("stock_code", ""),
                result.get("stock_name", ""),
                price,
                100,
                "AI推荐买入"
            )
            st.success("✅ 买入成功！可在模拟交易中查看")
    
    with col2:
        if st.button(f"⭐ 加入自选", use_container_width=True):
            st.success("✅ 已加入自选！")
    
    with col3:
        if st.button(f"📊 深度分析", use_container_width=True):
            st.info("🚀 深度分析功能开发中...")


def render_portfolio():
    st.markdown("### 💼 模拟交易账户")
    
    trader = st.session_state.trader
    summary = trader.get_account_summary()
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("初始资金", f"¥{summary['initial_capital']:,.0f}")
    with col2:
        st.metric("可用现金", f"¥{summary['current_cash']:,.0f}")
    with col3:
        st.metric("持仓市值", f"¥{summary['total_market_value']:,.0f}")
    with col4:
        profit = summary['total_profit']
        st.metric("总盈亏", f"¥{profit:,.0f}", delta=f"{summary['profit_percent']:.2f}%")
    
    st.markdown("#### 📋 当前持仓")
    
    positions = summary.get("positions", [])
    if positions:
        df = pd.DataFrame(positions)
        df['盈亏'] = df.apply(lambda x: f"¥{x['profit']:.2f}", axis=1)
        df['盈亏率'] = df.apply(lambda x: f"{x['profit_percent']:.2f}%", axis=1)
        df['市值'] = df.apply(lambda x: f"¥{x['market_value']:.2f}", axis=1)
        
        st.dataframe(
            df[['stock_code', 'stock_name', 'quantity', 'avg_cost', 'current_price', '市值', '盈亏', '盈亏率']],
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("📝 暂无持仓，快去分析股票买入吧！")
    
    col1, col2 = st.columns(2)
    with col1:
        if st.button("🔄 刷新数据"):
            st.rerun()
    
    with col2:
        if st.button("🔙 重置账户"):
            trader.reset()
            st.success("✅ 账户已重置！")
            st.rerun()
    
    st.markdown("#### 📜 最近交易记录")
    trades = trader.get_trade_history(10)
    if trades:
        df = pd.DataFrame(trades)
        st.dataframe(df[['trade_date', 'stock_code', 'stock_name', 'trade_type', 'price', 'quantity']], 
                    use_container_width=True, hide_index=True)
    else:
        st.info("暂无交易记录")


def render_settings():
    st.markdown("### ⚙️ 系统设置")
    
    st.markdown("#### 🔑 API配置")
    api_key = st.text_input("DeepSeek API Key", type="password", help="获取地址: https://platform.deepseek.com")
    if api_key:
        st.success("✅ API Key 已配置")
    else:
        st.warning("⚠️ 请配置API Key以使用AI分析功能")
    
    st.markdown("#### 📊 分析设置")
    analysis_depth = st.select_slider("分析深度", ["快速诊断", "标准分析", "深度分析"], value="标准分析")
    
    st.markdown("#### ℹ️ 关于")
    st.markdown("""
    - **版本**: 1.0.0
    - **技术栈**: DeepSeek + Streamlit + PyQt5
    - **数据源**: 东方财富 (免费实时行情)
    - **AI框架**: 基于 TradingAgents-CN 多智能体架构
    """)
    
    st.markdown(f"""
    <div class="data-source">
        <div style="color: white; margin-bottom: 10px;">📡 数据来源</div>
        <span class="source-tag">东方财富</span>
        <span class="source-tag">实时行情</span>
        <span class="source-tag">免费使用</span>
    </div>
    """, unsafe_allow_html=True)


def main():
    init_session_state()
    
    render_header()
    render_features()
    
    st.markdown('<div class="search-box">', unsafe_allow_html=True)
    stock_code, analyze_btn = render_search_box()
    st.markdown('</div>', unsafe_allow_html=True)
    
    if analyze_btn and stock_code:
        code = stock_code.strip().split()[0]
        
        if len(code) != 6 or not code.isdigit():
            st.error("❌ 请输入正确的6位股票代码")
        else:
            result = analyze_stock(code)
            
            if "error" in result:
                st.error(f"❌ 分析失败: {result.get('error')}")
            else:
                st.session_state.current_result = result
                render_result_card(result)
    
    if st.session_state.current_result:
        pass
    
    with st.expander("💼 模拟交易账户", expanded=False):
        render_portfolio()
    
    with st.expander("⚙️ 系统设置", expanded=False):
        render_settings()
    
    st.markdown("""
    <div class="footer">
        <p>💡 投资有风险，入市需谨慎。本软件仅供学习和研究使用，不构成投资建议。</p>
        <p>© 2024 智能股票分析助手 | 基于 TradingAgents-CN</p>
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
