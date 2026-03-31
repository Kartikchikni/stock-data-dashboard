"""
In-memory cache with TTL (Time To Live) support.
Reduces database queries and improves API response times.
"""

from cachetools import TTLCache
import hashlib
import json

# Cache configuration
# maxsize: maximum number of entries
# ttl: time-to-live in seconds
_stock_data_cache = TTLCache(maxsize=200, ttl=300)      # 5 minutes
_summary_cache = TTLCache(maxsize=50, ttl=600)           # 10 minutes
_companies_cache = TTLCache(maxsize=1, ttl=3600)         # 1 hour
_insights_cache = TTLCache(maxsize=5, ttl=300)           # 5 minutes
_prediction_cache = TTLCache(maxsize=50, ttl=1800)       # 30 minutes


def _make_key(*args) -> str:
    """Create a hashable cache key from arguments."""
    raw = json.dumps(args, sort_keys=True)
    return hashlib.md5(raw.encode()).hexdigest()


def get_cached(cache_name: str, *key_parts):
    """Get a value from the specified cache."""
    cache = _get_cache(cache_name)
    key = _make_key(*key_parts)
    return cache.get(key)


def set_cached(cache_name: str, value, *key_parts):
    """Set a value in the specified cache."""
    cache = _get_cache(cache_name)
    key = _make_key(*key_parts)
    cache[key] = value


def _get_cache(name: str) -> TTLCache:
    """Return the cache object by name."""
    caches = {
        "stock_data": _stock_data_cache,
        "summary": _summary_cache,
        "companies": _companies_cache,
        "insights": _insights_cache,
        "prediction": _prediction_cache,
    }
    return caches.get(name, _stock_data_cache)


def clear_all_caches():
    """Clear all caches (useful after data refresh)."""
    _stock_data_cache.clear()
    _summary_cache.clear()
    _companies_cache.clear()
    _insights_cache.clear()
    _prediction_cache.clear()
