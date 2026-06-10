# -*- coding: utf-8 -*-
"""DeepSeek monitor fetcher — fetches balance from API and real token
   usage from platform.deepseek.com. Writes to balance.json every INTERVAL seconds.
"""
import json, time, os, datetime
from urllib.request import Request, urlopen

INTERVAL = 30
DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT = os.path.join(DIR, "balance.json")
STATE  = os.path.join(DIR, ".fetcher_state.json")
BUDGET = 1_000_000

def load_api_key():
    env_path = os.path.join(DIR, ".env")
    if os.path.exists(env_path):
        with open(env_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line.startswith("DEEPSEEK_API_KEY=") or line.startswith("api_key="):
                    return line.split("=", 1)[1].strip()
    return "sk-e9928a9ba57f4e0bba57046aa2b256ee"

API_KEY = load_api_key()

def load_config():
    env_path = os.path.join(DIR, ".env")
    config = {"session_token": "", "cookie": ""}
    if os.path.exists(env_path):
        with open(env_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line.startswith("#"):
                    continue
                if line.startswith("session_token="):
                    config["session_token"] = line.split("=", 1)[1].strip()
                elif line.startswith("cookie="):
                    config["cookie"] = line.split("=", 1)[1].strip()
    return config

CONFIG = load_config()

def load_state():
    if os.path.exists(STATE):
        with open(STATE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

def save_state(s):
    with open(STATE, "w", encoding="utf-8") as f:
        json.dump(s, f)

def fetch_balance():
    req = Request("https://api.deepseek.com/user/balance",
                  headers={"Authorization": f"Bearer {API_KEY}"})
    with urlopen(req, timeout=10) as resp:
        return json.loads(resp.read().decode())

def fetch_usage(month=None, year=None):
    if not CONFIG["session_token"]:
        return None
    now = datetime.datetime.now()
    month = month or now.month
    year = year or now.year
    url = f"https://platform.deepseek.com/api/v0/usage/amount?month={month}&year={year}"
    headers = {
        "Authorization": f"Bearer {CONFIG['session_token']}",
        "accept": "*/*",
        "referer": "https://platform.deepseek.com/usage",
        "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "x-app-version": "1.0.0",
    }
    if CONFIG["cookie"]:
        headers["Cookie"] = CONFIG["cookie"]
    try:
        req = Request(url, headers=headers)
        with urlopen(req, timeout=15) as resp:
            d = json.loads(resp.read().decode())
        if d.get("code") == 0:
            return d["data"]["biz_data"]
        return None
    except Exception as e:
        print(f"[usage] Error: {e}")
        return None

def compute_usage_stats(usage_data):
    if not usage_data:
        return None
    today = datetime.date.today().isoformat()

    total_tokens = 0
    model_breakdown = {}
    usage_types = {}
    for model in usage_data.get("total", []):
        model_total = sum(int(u["amount"]) for u in model["usage"])
        total_tokens += model_total
        model_breakdown[model["model"]] = model_total
        ut = {}
        for u in model["usage"]:
            ut[u["type"]] = int(u["amount"])
        usage_types[model["model"]] = ut

    today_tokens = 0
    today_models = {}
    for day in usage_data.get("days", []):
        if day["date"] == today:
            for m in day["data"]:
                t = sum(int(u["amount"]) for u in m["usage"])
                today_tokens += t
                today_models[m["model"]] = t
            break

    seven_days = []
    for day in usage_data.get("days", []):
        d = day["date"]
        if d <= today:
            total = sum(sum(int(u["amount"]) for u in m["usage"]) for m in day["data"])
            seven_days.append({"date": d, "tokens": total})
    seven_days.sort(key=lambda x: x["date"])

    return {
        "total_tokens": total_tokens,
        "today_tokens": today_tokens,
        "model_breakdown": model_breakdown,
        "usage_types": usage_types,
        "today_models": today_models,
        "seven_days": seven_days,
    }

def fetch():
    try:
        data = fetch_balance()
        balance_infos = data.get("balance_infos", [])
        current_balance = sum(float(i.get("total_balance", 0)) for i in balance_infos)
        topped_now = sum(float(i.get("topped_up_balance", 0)) for i in balance_infos)
        granted_now = sum(float(i.get("granted_balance", 0)) for i in balance_infos)

        state = load_state()
        if "peak_topped" not in state or topped_now > state["peak_topped"]:
            state["peak_topped"] = topped_now
            state["peak_granted"] = granted_now

        usage_data = fetch_usage()
        usage_stats = compute_usage_stats(usage_data) if usage_data else None

        if usage_stats:
            if "session_start_total_tokens" not in state:
                state["session_start_total_tokens"] = usage_stats["total_tokens"]
            session_start_total = state.get("session_start_total_tokens", 0)
            session_tokens = max(usage_stats["total_tokens"] - session_start_total, 0)
            used_tokens = usage_stats["total_tokens"]
            today_tokens = usage_stats["today_tokens"]
            model_breakdown = usage_stats["model_breakdown"]
            usage_types = usage_stats["usage_types"]
            today_models = usage_stats["today_models"]
            seven_days = usage_stats["seven_days"]
        else:
            session_tokens = 0
            used_tokens = 0
            today_tokens = 0
            model_breakdown = {}
            usage_types = {}
            today_models = {}
            seven_days = []

        save_state(state)

        payload = {
            "balance": current_balance,
            "total_topup": state.get("peak_topped", topped_now),
            "granted": granted_now,
            "used_tokens": int(used_tokens),
            "today_tokens": int(today_tokens),
            "session_tokens": session_tokens,
            "budget": BUDGET,
            "balance_infos": balance_infos,
            "usage_types": usage_types,
            "model_breakdown": model_breakdown,
            "today_models": today_models,
            "seven_days": seven_days,
            "updated_at": datetime.datetime.now().isoformat(),
            "error": None
        }
        with open(OUTPUT, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False)

        ts = datetime.datetime.now().strftime("%H:%M:%S")
        source = "api" if usage_stats else "est"
        print(f"[{ts}] OK [{source}]  bal=CNY{current_balance:.2f}  total={int(used_tokens):,}tk  today={int(today_tokens):,}tk  session={session_tokens:,}tk")

    except Exception as e:
        payload = {"error": str(e)[:100], "updated_at": datetime.datetime.now().isoformat()}
        if os.path.exists(OUTPUT):
            with open(OUTPUT, "r", encoding="utf-8") as f:
                old = json.load(f)
            old["error"] = payload["error"]
            old["updated_at"] = payload["updated_at"]
            payload = old
        with open(OUTPUT, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False)
        print(f"[{datetime.datetime.now().strftime('%H:%M:%S')}] ERR {e}")

if __name__ == "__main__":
    print(f"DeepSeek fetcher started (key: ...{API_KEY[-8:]}, interval: {INTERVAL}s)")
    while True:
        fetch()
        time.sleep(INTERVAL)
