import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
CACHE_DIR = BASE_DIR / "cache"

DATA_DIR.mkdir(exist_ok=True)
CACHE_DIR.mkdir(exist_ok=True)

load_dotenv()

DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY", "")
DEEPSEEK_BASE_URL = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
SILICONFLOW_API_KEY = os.getenv("SILICONFLOW_API_KEY", "")

AKSHARE_TOKEN = os.getenv("AKSHARE_TOKEN", "")
TUSHARE_TOKEN = os.getenv("TUSHARE_TOKEN", "")

LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
CACHE_ENABLED = os.getenv("CACHE_ENABLED", "true").lower() == "true"

CACHE_EXPIRE = {
    "stock_realtime": 60,
    "stock_daily": 3600,
    "stock_fundamental": 3600 * 24,
    "llm_analysis": 3600 * 6,
}

MAX_ANALYSIS_PER_DAY = 100
DEFAULT_POSITION_SIZE = 10

RISK_LEVELS = {
    "conservative": {"max_position": 10, "stop_loss": 5},
    "moderate": {"max_position": 20, "stop_loss": 7},
    "aggressive": {"max_position": 30, "stop_loss": 10},
}
