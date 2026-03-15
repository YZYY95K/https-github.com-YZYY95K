"""
智能股票分析助手 - PyQt5 桌面客户端
美观易用的GUI界面
"""

import sys
import json
from datetime import datetime
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QTextEdit, QLineEdit, QTabWidget,
    QTableWidget, QTableWidgetItem, QHeaderView, QFrame,
    QMessageBox, QScrollArea, QGroupBox, QGridLayout,
    QProgressDialog
)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QFont, QColor, QPalette

from stock_ai_assistant.agents import AIAnalysisEngine
from stock_ai_assistant.data.stock_data import DataAggregator
from stock_ai_assistant.portfolio import SimulatedTrader


class StockAnalysisWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("智能股票分析助手 v1.0")
        self.setGeometry(100, 100, 1200, 800)
        
        self.aggregator = DataAggregator()
        self.engine = AIAnalysisEngine()
        self.trader = SimulatedTrader(100000)
        
        self.init_ui()
        
    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QVBoxLayout(central_widget)
        
        header = self.create_header()
        main_layout.addLayout(header)
        
        self.tabs = QTabWidget()
        
        self.analysis_tab = self.create_analysis_tab()
        self.portfolio_tab = self.create_portfolio_tab()
        self.settings_tab = self.create_settings_tab()
        
        self.tabs.addTab(self.analysis_tab, "🔍 股票分析")
        self.tabs.addTab(self.portfolio_tab, "💼 模拟交易")
        self.tabs.addTab(self.settings_tab, "⚙️ 设置")
        
        main_layout.addWidget(self.tabs)
        
    def create_header(self):
        header_layout = QHBoxLayout()
        
        title = QLabel("📈 智能股票分析助手")
        title.setFont(QFont("微软雅黑", 18, QFont.Bold))
        header_layout.addWidget(title)
        
        header_layout.addStretch()
        
        version = QLabel("v1.0 | 基于DeepSeek AI")
        version.setStyleSheet("color: gray;")
        header_layout.addWidget(version)
        
        return header_layout
    
    def create_analysis_tab(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)
        
        input_group = QGroupBox("股票查询")
        input_layout = QHBoxLayout()
        
        self.stock_input = QLineEdit()
        self.stock_input.setPlaceholderText("输入股票代码（如：600519）")
        self.stock_input.setFont(QFont("微软雅黑", 12))
        self.stock_input.setMinimumHeight(50)
        
        analyze_btn = QPushButton("🔍 开始分析")
        analyze_btn.setFont(QFont("微软雅黑", 12))
        analyze_btn.setMinimumHeight(50)
        analyze_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: none;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        analyze_btn.clicked.connect(self.analyze_stock)
        
        input_layout.addWidget(QLabel("股票代码:"))
        input_layout.addWidget(self.stock_input, 1)
        input_layout.addWidget(analyze_btn)
        
        input_group.setLayout(input_layout)
        layout.addWidget(input_group)
        
        self.result_area = QScrollArea()
        self.result_area.setWidgetResizable(True)
        self.result_area.setStyleSheet("""
            QScrollArea {
                border: 1px solid #ddd;
                background-color: white;
            }
        """)
        
        self.result_widget = QWidget()
        self.result_layout = QVBoxLayout(self.result_widget)
        
        placeholder = QLabel("👈 请输入股票代码开始分析")
        placeholder.setAlignment(Qt.AlignCenter)
        placeholder.setStyleSheet("color: gray; font-size: 16px; padding: 50px;")
        self.result_layout.addWidget(placeholder)
        
        self.result_area.setWidget(self.result_widget)
        layout.addWidget(self.result_area)
        
        return tab
    
    def create_portfolio_tab(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)
        
        summary_group = QGroupBox("账户概览")
        summary_layout = QGridLayout()
        
        self.cash_label = QLabel("¥100,000")
        self.cash_label.setFont(QFont("微软雅黑", 14, QFont.Bold))
        
        self.market_value_label = QLabel("¥0")
        self.market_value_label.setFont(QFont("微软雅黑", 14, QFont.Bold))
        
        self.total_assets_label = QLabel("¥100,000")
        self.total_assets_label.setFont(QFont("微软雅黑", 14, QFont.Bold))
        
        self.profit_label = QLabel("¥0 (0%)")
        self.profit_label.setFont(QFont("微软雅黑", 14, QFont.Bold))
        
        summary_layout.addWidget(QLabel("可用资金:"), 0, 0)
        summary_layout.addWidget(self.cash_label, 0, 1)
        summary_layout.addWidget(QLabel("持仓市值:"), 0, 2)
        summary_layout.addWidget(self.market_value_label, 0, 3)
        summary_layout.addWidget(QLabel("总资产:"), 1, 0)
        summary_layout.addWidget(self.total_assets_label, 1, 1)
        summary_layout.addWidget(QLabel("总盈亏:"), 1, 2)
        summary_layout.addWidget(self.profit_label, 1, 3)
        
        summary_group.setLayout(summary_layout)
        layout.addWidget(summary_group)
        
        positions_group = QGroupBox("当前持仓")
        positions_layout = QVBoxLayout()
        
        self.positions_table = QTableWidget()
        self.positions_table.setColumnCount(7)
        self.positions_table.setHorizontalHeaderLabels(
            ["代码", "名称", "数量", "成本", "现价", "盈亏", "盈亏率"]
        )
        self.positions_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        
        positions_layout.addWidget(self.positions_table)
        positions_group.setLayout(positions_layout)
        layout.addWidget(positions_group, 1)
        
        button_layout = QHBoxLayout()
        
        refresh_btn = QPushButton("🔄 刷新")
        refresh_btn.clicked.connect(self.refresh_portfolio)
        
        reset_btn = QPushButton("🔙 重置账户")
        reset_btn.clicked.connect(self.reset_account)
        
        button_layout.addStretch()
        button_layout.addWidget(refresh_btn)
        button_layout.addWidget(reset_btn)
        
        layout.addLayout(button_layout)
        
        self.refresh_portfolio()
        
        return tab
    
    def create_settings_tab(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)
        
        api_group = QGroupBox("API配置")
        api_layout = QVBoxLayout()
        
        self.api_key_input = QLineEdit()
        self.api_key_input.setEchoMode(QLineEdit.Password)
        self.api_key_input.setPlaceholderText("输入DeepSeek API Key")
        
        api_layout.addWidget(QLabel("DeepSeek API Key:"))
        api_layout.addWidget(self.api_key_input)
        
        api_note = QLabel("💡 可在 https://platform.deepseek.com 获取API Key")
        api_note.setStyleSheet("color: gray;")
        api_layout.addWidget(api_note)
        
        api_group.setLayout(api_layout)
        layout.addWidget(api_group)
        
        about_group = QGroupBox("关于")
        about_layout = QVBoxLayout()
        
        about_text = QLabel("""
        智能股票分析助手 v1.0
        
        基于AI多智能体的股票分析系统
        专为散户投资者打造
        
        技术栈:
        - DeepSeek 大语言模型
        - AkShare 金融数据
        - PyQt5 桌面客户端
        - TradingAgents-CN 多智能体框架
        """)
        about_layout.addWidget(about_text)
        
        about_group.setLayout(about_layout)
        layout.addWidget(about_group)
        
        layout.addStretch()
        
        return tab
    
    def analyze_stock(self):
        stock_code = self.stock_input.text().strip()
        
        if not stock_code:
            QMessageBox.warning(self, "提示", "请输入股票代码")
            return
        
        if len(stock_code) != 6:
            QMessageBox.warning(self, "提示", "请输入6位股票代码")
            return
        
        progress = QProgressDialog("正在分析股票...", "取消", 0, 0, self)
        progress.setWindowModality(Qt.WindowModal)
        progress.show()
        
        try:
            stock_data = self.aggregator.prepare_analysis_data(stock_code)
            
            if "error" in stock_data:
                QMessageBox.critical(self, "错误", f"获取数据失败: {stock_data.get('error')}")
                progress.close()
                return
            
            result = self.engine.analyze(stock_code, stock_data)
            
            progress.close()
            
            self.display_result(result)
            
        except Exception as e:
            progress.close()
            QMessageBox.critical(self, "错误", f"分析失败: {str(e)}")
    
    def display_result(self, result: dict):
        for i in reversed(range(self.result_layout.count())):
            widget = self.result_layout.itemAt(i).widget()
            if widget:
                widget.deleteLater()
        
        summary = result.get("summary", {})
        
        header = QFrame()
        header.setStyleSheet("background-color: #2196F3; color: white; padding: 20px;")
        header_layout = QVBoxLayout()
        
        stock_info = QLabel(f"{result.get('stock_name', '')} ({result.get('stock_code', '')})")
        stock_info.setFont(QFont("微软雅黑", 16, QFont.Bold))
        
        rating = QLabel(f"AI评级: {summary.get('rating', '')}")
        rating.setFont(QFont("微软雅黑", 14))
        
        recommendation = summary.get("recommendation", "")
        rec_label = QLabel(f"💡 {recommendation}")
        rec_label.setFont(QFont("微软雅黑", 14, QFont.Bold))
        
        if "买入" in recommendation:
            rec_label.setStyleSheet("color: #4CAF50; font-size: 18px;")
        elif "卖出" in recommendation:
            rec_label.setStyleSheet("color: #f44336; font-size: 18px;")
        
        header_layout.addWidget(stock_info)
        header_layout.addWidget(rating)
        header_layout.addWidget(rec_label)
        header.setLayout(header_layout)
        
        self.result_layout.addWidget(header)
        
        tabs = QTabWidget()
        
        tech_content = QLabel(result.get("technical", {}).get("analysis", ""))
        tech_content.setWordWrap(True)
        tech_content.setTextFormat(Qt.RichText)
        tech_tab = QWidget()
        tech_tab_layout = QVBoxLayout()
        tech_tab_layout.addWidget(tech_content)
        tech_tab.setLayout(tech_tab_layout)
        
        fund_content = QLabel(result.get("fundamental", {}).get("analysis", ""))
        fund_content.setWordWrap(True)
        fund_content.setTextFormat(Qt.RichText)
        fund_tab = QWidget()
        fund_tab_layout = QVBoxLayout()
        fund_tab_layout.addWidget(fund_content)
        fund_tab.setLayout(fund_tab_layout)
        
        risk_content = QLabel(result.get("risk", {}).get("analysis", ""))
        risk_content.setWordWrap(True)
        risk_content.setTextFormat(Qt.RichText)
        risk_tab = QWidget()
        risk_tab_layout = QVBoxLayout()
        risk_tab_layout.addWidget(risk_content)
        risk_tab.setLayout(risk_tab_layout)
        
        final_content = QLabel(result.get("final", {}).get("final_decision", ""))
        final_content.setWordWrap(True)
        final_content.setTextFormat(Qt.RichText)
        final_tab = QWidget()
        final_tab_layout = QVBoxLayout()
        final_tab_layout.addWidget(final_content)
        final_tab.setLayout(final_tab_layout)
        
        tabs.addTab(tech_tab, "技术面")
        tabs.addTab(fund_tab, "基本面")
        tabs.addTab(risk_tab, "风险评估")
        tabs.addTab(final_tab, "综合建议")
        
        self.result_layout.addWidget(tabs)
        
        buy_btn = QPushButton(f"🛒 买入 {result.get('stock_code', '')}")
        buy_btn.setFont(QFont("微软雅黑", 12))
        buy_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: none;
                padding: 15px;
                border-radius: 5px;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        buy_btn.clicked.connect(lambda: self.quick_buy(result))
        
        watchlist_btn = QPushButton("⭐ 加入自选")
        watchlist_btn.setFont(QFont("微软雅黑", 12))
        
        btn_layout = QHBoxLayout()
        btn_layout.addWidget(buy_btn)
        btn_layout.addWidget(watchlist_btn)
        
        self.result_layout.addLayout(btn_layout)
    
    def quick_buy(self, result: dict):
        stock_code = result.get("stock_code", "")
        stock_name = result.get("stock_name", "")
        price = result.get("current_price", 0)
        
        if price <= 0:
            QMessageBox.warning(self, "提示", "无法获取当前价格")
            return
        
        reply = QMessageBox.question(
            self, "确认买入",
            f"确认买入 {stock_name} ({stock_code})?\n当前价格: ¥{price}\n数量: 100股",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            result = self.trader.buy(stock_code, stock_name, price, 100, "AI推荐")
            
            if result.get("success"):
                QMessageBox.information(self, "成功", result.get("message"))
                self.refresh_portfolio()
            else:
                QMessageBox.warning(self, "失败", result.get("message"))
    
    def refresh_portfolio(self):
        summary = self.trader.get_account_summary()
        
        self.cash_label.setText(f"¥{summary['current_cash']:,.0f}")
        self.market_value_label.setText(f"¥{summary['total_market_value']:,.0f}")
        self.total_assets_label.setText(f"¥{summary['total_assets']:,.0f}")
        
        profit = summary['total_profit']
        profit_percent = summary['profit_percent']
        self.profit_label.setText(f"¥{profit:,.0f} ({profit_percent:.2f}%)")
        
        if profit >= 0:
            self.profit_label.setStyleSheet("color: #4CAF50; font-weight: bold;")
        else:
            self.profit_label.setStyleSheet("color: #f44336; font-weight: bold;")
        
        positions = summary.get("positions", [])
        self.positions_table.setRowCount(len(positions))
        
        for i, pos in enumerate(positions):
            self.positions_table.setItem(i, 0, QTableWidgetItem(pos['stock_code']))
            self.positions_table.setItem(i, 1, QTableWidgetItem(pos['stock_name']))
            self.positions_table.setItem(i, 2, QTableWidgetItem(str(pos['quantity'])))
            self.positions_table.setItem(i, 3, QTableWidgetItem(f"¥{pos['avg_cost']:.2f}"))
            self.positions_table.setItem(i, 4, QTableWidgetItem(f"¥{pos['current_price']:.2f}"))
            
            profit_item = QTableWidgetItem(f"¥{pos['profit']:.2f}")
            profit_percent_item = QTableWidgetItem(f"{pos['profit_percent']:.2f}%")
            
            if pos['profit'] >= 0:
                profit_item.setForeground(QColor("#4CAF50"))
                profit_percent_item.setForeground(QColor("#4CAF50"))
            else:
                profit_item.setForeground(QColor("#f44336"))
                profit_percent_item.setForeground(QColor("#f44336"))
            
            self.positions_table.setItem(i, 5, profit_item)
            self.positions_table.setItem(i, 6, profit_percent_item)
    
    def reset_account(self):
        reply = QMessageBox.question(
            self, "确认重置",
            "确定要重置模拟账户吗？所有持仓和交易记录将被清空。",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.trader.reset()
            self.refresh_portfolio()
            QMessageBox.information(self, "成功", "账户已重置")


def main():
    app = QApplication(sys.argv)
    
    app.setStyle("Fusion")
    
    palette = QPalette()
    palette.setColor(QPalette.Window, QColor("#f5f5f5"))
    app.setPalette(palette)
    
    window = StockAnalysisWindow()
    window.show()
    
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
