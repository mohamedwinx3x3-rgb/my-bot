import urllib.request, json, time, threading
from flask import Flask
TOKEN ="9145414482:AAGInCSr3yl9K_o4cm_heB0jZww6jw6iXkc" 
CHAT_ID = None
OFFSET = 0
app = Flask(__name__)
@app.route('/')
def home():
    return "Bot is running!"
PAIRS = {
    "EUR/USD": "EURUSD=X",
    "GBP/USD": "GBPUSD=X",
    "USD/JPY": "USDJPY=X",
    "AUD/USD": "AUDUSD=X",
    "USD/CAD": "USDCAD=X",
    "USD/CHF": "USDCHF=X",
    "NZD/USD": "NZDUSD=X",
    "EUR/JPY": "EURJPY=X",
    "GBP/JPY": "GBPJPY=X",
    "EUR/GBP": "EURGBP=X",
    "GOLD": "GC=F",
    "BTC/USD": "BTC-USD",
}
def api(method, data=None):
    url = f"https://api.telegram.org/bot{TOKEN}/{method}"
    try:
        if data:
            req = urllib.request.Request(url, data=json.dumps(data).encode(), headers={"Content-Type": "application/json"})
        else:
            req = urllib.request.Request(url)
        with urllib.request.urlopen(req, timeout=15) as r:
            return json.loads(r.read().decode())
    except:
        return {}
def send_msg(text):
    global CHAT_ID
    if CHAT_ID:
        api("sendMessage", {"chat_id": CHAT_ID, "text": text})
def get_price(ticker):
    try:
        url = f"https://query1.finance.yahoo.com/v8/finance/chart/{ticker}?range=5d&interval=15m"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=15) as r:
            data = json.loads(r.read().decode())
        closes = data['chart']['result'][0]['indicators']['quote'][0]['close']
        return [c for c in closes if c is not None]
    except:
        return []
def calc_rsi(closes):
    if len(closes) < 15: return 50
    diffs = [closes[i]-closes[i-1] for i in range(1, len(closes))]
    gains = [d if d>0 else 0 for d in diffs[-14:]]
    losses = [-d if d<0 else 0 for d in diffs[-14:]]
    ag = sum(gains)/14
    al = sum(losses)/14
    if al == 0: return 100
    return 100 - (100/(1+ag/al))
def run_bot():
    global CHAT_ID, OFFSET
    last_signals = {}
    while True:
        try:
            upd = api(f"getUpdates?offset={OFFSET}&timeout=10")
            for u in upd.get("result", []):
                OFFSET = u['update_id'] + 1
                msg = u.get("message", {})
                text = msg.get("text", "")
                chat = msg.get("chat", {}).get("id")
                if chat: CHAT_ID = chat
                if text == "/start":
                    send_msg("أهلا بيك! البوت شغال ✅\nبتابع 12 زوج عالمي")
            for name, ticker in PAIRS.items():
                closes = get_price(ticker)
                if len(closes) > 20:
                    price = closes[-1]
                    rsi = calc_rsi(closes)
                    ema20 = sum(closes[-20:])/20
                    signal = ""
                    if rsi < 30 and price > ema20:
                        signal = f"🟢 شراء {name}\nالسعر: {price:.5f}\nRSI: {rsi:.1f}"
                    elif rsi > 70 and price < ema20:
                        signal = f"🔴 بيع {name}\nالسعر: {price:.5f}\nRSI: {rsi:.1f}"
                    if signal and last_signals.get(name) != signal:
                        send_msg(signal)
                        last_signals[name] = signal
                time.sleep(1)
            time.sleep(30)
        except:
            time.sleep(5)
if __name__ == "__main__":
    threading.Thread(target=run_bot, daemon=True).start()
    import os
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
