"""
持仓管理与模拟交易模块
"""

import json
from datetime import datetime
from pathlib import Path
from typing import List, Optional
from dataclasses import dataclass, asdict


@dataclass
class Position:
    """持仓记录"""
    stock_code: str
    stock_name: str
    quantity: int
    avg_cost: float
    current_price: float = 0
    open_date: str = ""
    
    @property
    def market_value(self) -> float:
        return self.quantity * self.current_price
    
    @property
    def profit(self) -> float:
        return (self.current_price - self.avg_cost) * self.quantity
    
    @property
    def profit_percent(self) -> float:
        if self.avg_cost == 0:
            return 0
        return (self.current_price - self.avg_cost) / self.avg_cost * 100


@dataclass
class Trade:
    """交易记录"""
    trade_id: str
    stock_code: str
    stock_name: str
    trade_type: str  # BUY or SELL
    price: float
    quantity: int
    trade_date: str
    reason: str = ""
    
    @property
    def amount(self) -> float:
        return self.price * self.quantity


class PortfolioManager:
    """持仓管理器"""
    
    def __init__(self, data_dir: Path = None):
        if data_dir is None:
            data_dir = Path(__file__).parent.parent / "data"
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)
        
        self.positions_file = self.data_dir / "positions.json"
        self.positions: List[Position] = []
        self.load()
    
    def load(self):
        """加载持仓数据"""
        if self.positions_file.exists():
            try:
                with open(self.positions_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self.positions = [Position(**p) for p in data]
            except:
                self.positions = []
    
    def save(self):
        """保存持仓数据"""
        with open(self.positions_file, "w", encoding="utf-8") as f:
            json.dump([asdict(p) for p in self.positions], f, ensure_ascii=False, indent=2)
    
    def add_position(self, stock_code: str, stock_name: str, 
                    quantity: int, avg_cost: float):
        """添加持仓"""
        for pos in self.positions:
            if pos.stock_code == stock_code:
                total_cost = pos.avg_cost * pos.quantity + avg_cost * quantity
                pos.quantity += quantity
                pos.avg_cost = total_cost / pos.quantity
                pos.open_date = datetime.now().strftime("%Y-%m-%d")
                self.save()
                return
        
        self.positions.append(Position(
            stock_code=stock_code,
            stock_name=stock_name,
            quantity=quantity,
            avg_cost=avg_cost,
            open_date=datetime.now().strftime("%Y-%m-%d")
        ))
        self.save()
    
    def remove_position(self, stock_code: str, quantity: int = None):
        """卖出持仓"""
        for pos in self.positions:
            if pos.stock_code == stock_code:
                if quantity is None or quantity >= pos.quantity:
                    self.positions.remove(pos)
                else:
                    pos.quantity -= quantity
                self.save()
                return
    
    def get_position(self, stock_code: str) -> Optional[Position]:
        """获取指定持仓"""
        for pos in self.positions:
            if pos.stock_code == stock_code:
                return pos
        return None
    
    def update_prices(self, price_map: dict):
        """批量更新持仓价格"""
        for pos in self.positions:
            if pos.stock_code in price_map:
                pos.current_price = price_map[pos.stock_code]
    
    def get_total_value(self) -> float:
        """获取总市值"""
        return sum(p.market_value for p in self.positions)
    
    def get_total_profit(self) -> float:
        """获取总盈亏"""
        return sum(p.profit for p in self.positions)
    
    def get_all_positions(self) -> List[Position]:
        """获取所有持仓"""
        return self.positions


class SimulatedTrader:
    """模拟交易员"""
    
    def __init__(self, initial_capital: float = 100000):
        from stock_ai_assistant.config import DATA_DIR
        
        self.initial_capital = initial_capital
        self.cash = initial_capital
        self.portfolio = PortfolioManager()
        self.trades: List[Trade] = []
        
        self.data_dir = DATA_DIR
        self.trades_file = self.data_dir / "trades.json"
        self.load_trades()
    
    def load_trades(self):
        """加载交易记录"""
        if self.trades_file.exists():
            try:
                with open(self.trades_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self.trades = [Trade(**t) for t in data]
            except:
                self.trades = []
    
    def save_trades(self):
        """保存交易记录"""
        with open(self.trades_file, "w", encoding="utf-8") as f:
            json.dump([asdict(t) for t in self.trades], f, ensure_ascii=False, indent=2)
    
    def buy(self, stock_code: str, stock_name: str, 
            price: float, quantity: int, reason: str = "") -> dict:
        """买入股票"""
        required_amount = price * quantity * 1.0003
        
        if required_amount > self.cash:
            return {
                "success": False,
                "message": f"资金不足，需要{required_amount:.2f}元，当前可用{self.cash:.2f}元"
            }
        
        self.cash -= required_amount
        
        self.portfolio.add_position(stock_code, stock_name, quantity, price)
        
        trade = Trade(
            trade_id=f"BUY{datetime.now().strftime('%Y%m%d%H%M%S')}",
            stock_code=stock_code,
            stock_name=stock_name,
            trade_type="BUY",
            price=price,
            quantity=quantity,
            trade_date=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            reason=reason
        )
        self.trades.append(trade)
        self.save_trades()
        
        return {
            "success": True,
            "message": f"买入成功 {stock_name} {quantity}股 @ {price:.2f}",
            "trade": asdict(trade)
        }
    
    def sell(self, stock_code: str, price: float, 
             quantity: int = None, reason: str = "") -> dict:
        """卖出股票"""
        position = self.portfolio.get_position(stock_code)
        
        if not position:
            return {"success": False, "message": "未持有该股票"}
        
        sell_quantity = quantity or position.quantity
        sell_amount = price * sell_quantity * 0.9997
        
        self.cash += sell_amount
        
        self.portfolio.remove_position(stock_code, sell_quantity)
        
        trade = Trade(
            trade_id=f"SELL{datetime.now().strftime('%Y%m%d%H%M%S')}",
            stock_code=stock_code,
            stock_name=position.stock_name,
            trade_type="SELL",
            price=price,
            quantity=sell_quantity,
            trade_date=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            reason=reason
        )
        self.trades.append(trade)
        self.save_trades()
        
        return {
            "success": True,
            "message": f"卖出成功 {position.stock_name} {sell_quantity}股 @ {price:.2f}",
            "trade": asdict(trade)
        }
    
    def get_account_summary(self) -> dict:
        """获取账户摘要"""
        positions = self.portfolio.get_all_positions()
        
        return {
            "initial_capital": self.initial_capital,
            "current_cash": self.cash,
            "total_market_value": self.portfolio.get_total_value(),
            "total_assets": self.cash + self.portfolio.get_total_value(),
            "total_profit": self.cash + self.portfolio.get_total_value() - self.initial_capital,
            "profit_percent": (self.cash + self.portfolio.get_total_value() - self.initial_capital) / self.initial_capital * 100,
            "position_count": len(positions),
            "positions": [asdict(p) for p in positions]
        }
    
    def get_trade_history(self, limit: int = 20) -> List[dict]:
        """获取交易历史"""
        trades = sorted(self.trades, key=lambda x: x.trade_date, reverse=True)
        return [asdict(t) for t in trades[:limit]]
    
    def reset(self):
        """重置模拟账户"""
        self.cash = self.initial_capital
        self.portfolio.positions = []
        self.portfolio.save()
        self.trades = []
        self.save_trades()
