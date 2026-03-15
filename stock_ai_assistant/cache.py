"""
缓存管理模块
"""

import json
import time
from pathlib import Path
from typing import Optional, Any


class CacheManager:
    """本地缓存管理器"""
    
    def __init__(self, cache_dir: str = None):
        if cache_dir is None:
            cache_dir = Path(__file__).parent.parent / "cache"
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(exist_ok=True)
        self.memory_cache = {}
        self.memory_time = {}
    
    def get(self, key: str) -> Optional[Any]:
        """获取缓存"""
        if key in self.memory_cache:
            expire = self.memory_time.get(key, {}).get("expire", 0)
            if time.time() < expire:
                return self.memory_cache[key]
            else:
                del self.memory_cache[key]
        
        cache_file = self.cache_dir / f"{key}.json"
        if cache_file.exists():
            try:
                with open(cache_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                
                if time.time() < data.get("expire", 0):
                    self.memory_cache[key] = data.get("value")
                    return data.get("value")
                else:
                    cache_file.unlink()
            except:
                pass
        
        return None
    
    def set(self, key: str, value: Any, expire_seconds: int = 3600):
        """设置缓存"""
        expire_time = time.time() + expire_seconds
        
        self.memory_cache[key] = value
        self.memory_time[key] = {"expire": expire_time}
        
        cache_file = self.cache_dir / f"{key}.json"
        try:
            with open(cache_file, "w", encoding="utf-8") as f:
                json.dump({
                    "value": value,
                    "expire": expire_time,
                    "created": time.time()
                }, f, ensure_ascii=False, indent=2)
        except:
            pass
    
    def delete(self, key: str):
        """删除缓存"""
        if key in self.memory_cache:
            del self.memory_cache[key]
        
        cache_file = self.cache_dir / f"{key}.json"
        if cache_file.exists():
            cache_file.unlink()
    
    def clear(self):
        """清空所有缓存"""
        self.memory_cache.clear()
        self.memory_time.clear()
        
        for cache_file in self.cache_dir.glob("*.json"):
            try:
                cache_file.unlink()
            except:
                pass
    
    def clear_expired(self):
        """清理过期缓存"""
        current_time = time.time()
        
        expired_keys = [
            key for key, meta in self.memory_time.items()
            if current_time >= meta.get("expire", 0)
        ]
        for key in expired_keys:
            self.delete(key)
