"""
数据获取模块
使用东方财富API获取A股市场数据（免费）
"""

import json
import time
from datetime import datetime, timedelta
from typing import Optional
import httpx

from stock_ai_assistant.config import CACHE_EXPIRE, DATA_DIR


class StockDataFetcher:
    """股票数据获取器"""
    
    def __init__(self):
        self.cache = {}
        self.cache_time = {}
    
    def get_realtime_data(self, stock_code: str) -> dict:
        """获取实时行情数据"""
        cache_key = f"realtime_{stock_code}"
        
        if self._is_cache_valid(cache_key, CACHE_EXPIRE["stock_realtime"]):
            return self.cache[cache_key]
        
        try:
            url = f"https://push2.eastmoney.com/api/qt/stock/get"
            params = {
                "secid": self._get_secid(stock_code),
                "fields": "f43,f44,f45,f46,f47,f48,f50,f51,f52,f55,f57,f58,f59,f60,f116,f117,f162,f167,f168,f169,f170,f171,f173,f177",
                "_": int(time.time() * 1000)
            }
            
            with httpx.Client(timeout=10.0) as client:
                response = client.get(url, params=params)
                data = response.json()
            
            if data.get("data"):
                result = self._parse_realtime_data(stock_code, data["data"])
                self._set_cache(cache_key, result)
                return result
                
        except Exception as e:
            return {"error": str(e), "stock_code": stock_code}
        
        return {"error": "无法获取数据", "stock_code": stock_code}
    
    def get_daily_data(self, stock_code: str, days: int = 30) -> dict:
        """获取日K线数据"""
        cache_key = f"daily_{stock_code}_{days}"
        
        if self._is_cache_valid(cache_key, CACHE_EXPIRE["stock_daily"]):
            return self.cache[cache_key]
        
        try:
            url = "https://push2his.eastmoney.com/api/qt/stock/kline/get"
            params = {
                "secid": self._get_secid(stock_code),
                "fields1": "f1,f2,f3,f4,f5,f6",
                "fields2": "f51,f52,f53,f54,f55,f56,f57,f58,f59,f60,f61",
                "klt": "101",
                "fqt": "1",
                "end": "20500101",
                "lmt": days,
                "_": int(time.time() * 1000)
            }
            
            with httpx.Client(timeout=10.0) as client:
                response = client.get(url, params=params)
                data = response.json()
            
            if data.get("data"):
                result = self._parse_daily_data(stock_code, data["data"])
                self._set_cache(cache_key, result)
                return result
                
        except Exception as e:
            return {"error": str(e), "stock_code": stock_code}
        
        return {"error": "无法获取数据", "stock_code": stock_code}
    
    def get_stock_info(self, stock_code: str) -> dict:
        """获取股票基本信息"""
        cache_key = f"info_{stock_code}"
        
        if self._is_cache_valid(cache_key, CACHE_EXPIRE["stock_fundamental"]):
            return self.cache[cache_key]
        
        try:
            url = "https://push2.eastmoney.com/api/qt/stock/get"
            params = {
                "secid": self._get_secid(stock_code),
                "fields": "f57,f58,f84,f85,f116,f117,f127,f128,f162,f163,f164,f167,f168,f169,f170,f171,f173,f177,f187,f188,f189,f190,f191,f192",
                "_": int(time.time() * 1000)
            }
            
            with httpx.Client(timeout=10.0) as client:
                response = client.get(url, params=params)
                data = response.json()
            
            if data.get("data"):
                result = self._parse_stock_info(stock_code, data["data"])
                self._set_cache(cache_key, result)
                return result
                
        except Exception as e:
            return {"error": str(e), "stock_code": stock_code}
        
        return {"error": "无法获取数据", "stock_code": stock_code}
    
    def get_industry(self, stock_code: str) -> str:
        """获取所属行业"""
        info = self.get_stock_info(stock_code)
        return info.get("industry", "未知")
    
    def _get_secid(self, stock_code: str) -> str:
        """获取市场ID"""
        if stock_code.startswith("6"):
            return f"1.{stock_code}"
        elif stock_code.startswith(("0", "3")):
            return f"0.{stock_code}"
        elif stock_code.startswith("8", "4"):
            return f"0.{stock_code}"
        else:
            return f"1.{stock_code}"
    
    def _parse_realtime_data(self, stock_code: str, data: dict) -> dict:
        return {
            "stock_code": stock_code,
            "current_price": data.get("f43", 0) / 100,
            "change": data.get("f44", 0) / 100,
            "change_percent": data.get("f45", 0) / 100,
            "volume": data.get("f50", 0),
            "amount": data.get("f52", 0),
            "high": data.get("f44", 0) / 100,
            "low": data.get("f45", 0) / 100,
            "open": data.get("f46", 0) / 100,
            "pre_close": data.get("f47", 0) / 100,
            "timestamp": datetime.now().isoformat()
        }
    
    def _parse_daily_data(self, stock_code: str, data: dict) -> dict:
        klines = data.get("klines", [])
        records = []
        
        for kline in klines:
            parts = kline.split(",")
            records.append({
                "date": parts[0],
                "open": float(parts[1]),
                "close": float(parts[2]),
                "high": float(parts[3]),
                "low": float(parts[4]),
                "volume": float(parts[5]),
                "amount": float(parts[6])
            })
        
        return {
            "stock_code": stock_code,
            "records": records,
            "timestamp": datetime.now().isoformat()
        }
    
    def _parse_stock_info(self, stock_code: str, data: dict) -> dict:
        return {
            "stock_code": stock_code,
            "stock_name": data.get("f57", ""),
            "industry": data.get("f170", ""),
            "total_market_cap": data.get("f116", 0),
            "float_market_cap": data.get("f117", 0),
            "pe": data.get("f162", 0),
            "pb": data.get("f167", 0),
            "timestamp": datetime.now().isoformat()
        }
    
    def _is_cache_valid(self, key: str, expire_seconds: int) -> bool:
        if key not in self.cache:
            return False
        return time.time() - self.cache_time.get(key, 0) < expire_seconds
    
    def _set_cache(self, key: str, value: dict):
        self.cache[key] = value
        self.cache_time[key] = time.time()
    
    def clear_cache(self):
        """清空缓存"""
        self.cache.clear()
        self.cache_time.clear()


class DataAggregator:
    """数据聚合器 - 为AI分析准备数据"""
    
    def __init__(self):
        self.fetcher = StockDataFetcher()
    
    def prepare_analysis_data(self, stock_code: str) -> dict:
        """准备AI分析所需的完整数据"""
        
        realtime = self.fetcher.get_realtime_data(stock_code)
        daily = self.fetcher.get_daily_data(stock_code, days=30)
        info = self.fetcher.get_stock_info(stock_code)
        
        if "error" in realtime:
            return {"error": realtime.get("error")}
        
        technical_indicators = self._calculate_indicators(daily.get("records", []))
        
        kline_summary = ""
        if daily.get("records"):
            recent = daily["records"][-5:]
            kline_summary = "\n".join([
                f"{r['date']}: 开盘{r['open']:.2f} 收盘{r['close']:.2f} 涨跌{r['close']-r['open']:.2f}"
                for r in recent
            ])
        
        return {
            "stock_code": stock_code,
            "stock_name": info.get("stock_name", ""),
            "current_price": realtime.get("current_price", 0),
            "industry": info.get("industry", ""),
            "price_change": realtime.get("change_percent", 0),
            "volume": realtime.get("volume", 0),
            "kline_data": kline_summary,
            **technical_indicators,
            "net_profit": "请查看财报",
            "revenue_growth": "请查看财报",
            "gross_margin": "请查看财报",
            "roe": "请查看财报",
            "debt_ratio": "请查看财报",
            "market_trend": "震荡整理",
            "industry_performance": "一般",
            "market_sentiment": "中性",
            "volatility": "中等",
            "turnover_rate": "正常"
        }
    
    def _calculate_indicators(self, records: list) -> dict:
        if not records:
            return {
                "ma5": 0, "ma10": 0, "ma20": 0,
                "macd": "", "rsi": 50
            }
        
        closes = [r["close"] for r in records]
        
        def ma(n):
            if len(closes) < n:
                return 0
            return sum(closes[-n:]) / n
        
        ma5 = ma(5)
        ma10 = ma(10)
        ma20 = ma(20)
        
        rsi = self._calculate_rsi(closes)
        macd = self._calculate_macd(closes)
        
        return {
            "ma5": round(ma5, 2) if ma5 else 0,
            "ma10": round(ma10, 2) if ma10 else 0,
            "ma20": round(ma20, 2) if ma20 else 0,
            "macd": macd,
            "rsi": round(rsi, 2)
        }
    
    def _calculate_rsi(self, closes: list, period: int = 14) -> float:
        if len(closes) < period + 1:
            return 50
        
        gains = []
        losses = []
        
        for i in range(1, len(closes)):
            change = closes[i] - closes[i-1]
            if change > 0:
                gains.append(change)
                losses.append(0)
            else:
                gains.append(0)
                losses.append(abs(change))
        
        if len(gains) < period:
            return 50
        
        avg_gain = sum(gains[-period:]) / period
        avg_loss = sum(losses[-period:]) / period
        
        if avg_loss == 0:
            return 100
        
        rs = avg_gain / avg_loss
        rsi = 100 - (100 / (1 + rs))
        
        return rsi
    
    def _calculate_macd(self, closes: list) -> str:
        if len(closes) < 26:
            return "数据不足"
        
        def ema(data, period):
            ema_value = data[0]
            multiplier = 2 / (period + 1)
            for price in data[1:]:
                ema_value = (price - ema_value) * multiplier + ema_value
            return ema_value
        
        ema12 = ema(closes, 12)
        ema26 = ema(closes, 26)
        macd = ema12 - ema26
        
        if macd > 0:
            return f"MACD金叉({macd:.2f})"
        else:
            return f"MACD死叉({macd:.2f})"
