"""
智能股票分析助手 - 入口文件
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from stock_ai_assistant.config import BASE_DIR

__version__ = "1.0.0"
__author__ = "Stock AI Assistant"

__all__ = ["BASE_DIR", "__version__"]
