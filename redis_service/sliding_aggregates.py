import redis
import json
import time
import os
from dotenv import load_dotenv

load_dotenv()

r = redis.Redis(host=os.getenv("REDIS_HOST", "localhost"),
                port=int(os.getenv("REDIS_PORT", 6379)),
                decode_responses=True)

WINDOWS = {
    "1m": 60,
    "5m": 300,
    "1h": 3600,
}

def record_transaction(user_id: str, amount: float, country: str, success: bool):
    ts = time.time()
    entry = json.dumps({"ts": ts, "amount": amount, "country": country, "success": success})
    key = f"user_tx:{user_id}"
    r.rpush(key, entry)
    r.expire(key, 7200)

def get_aggregates(user_id: str) -> dict:
    key = f"user_tx:{user_id}"
    raw = r.lrange(key, 0, -1)
    now = time.time()
    events = [json.loads(e) for e in raw]
    result = {}
    for label, window in WINDOWS.items():
        filtered = [e for e in events if now - e["ts"] <= window]
        amounts = [e["amount"] for e in filtered]
        countries = set(e["country"] for e in filtered)
        failed = sum(1 for e in filtered if not e["success"])
        result[f"count_{label}"] = len(filtered)
        result[f"sum_amount_{label}"] = round(sum(amounts), 2)
        result[f"avg_amount_{label}"] = round(sum(amounts) / len(amounts), 2) if amounts else 0
        result[f"max_amount_{label}"] = round(max(amounts), 2) if amounts else 0
        result[f"countries_{label}"] = len(countries)
        result[f"fail_ratio_{label}"] = round(failed / len(filtered), 3) if filtered else 0
    return result

def get_last_country(user_id: str) -> str:
    key = f"user_tx:{user_id}"
    raw = r.lrange(key, -10, -1)
    if not raw:
        return None
    events = sorted([json.loads(e) for e in raw], key=lambda x: x["ts"])
    for e in reversed(events):
        if e.get("country"):
            return e["country"]
    return None