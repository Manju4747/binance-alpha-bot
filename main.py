import requests
import time
from datetime import datetime, timedelta
from flask import Flask
from threading import Thread

# ================= CONFIG =================
BOT_TOKEN = "8354086793:AAHW3IrIaXqo7PUG1G7coRlZSDepm_RwRN4"
CHAT_ID = "510072634"
CHECK_INTERVAL = 600  # seconds (10 minutes)
ALERT_BEFORE_MIN = 30 # minimum 30 minutes before launch
# =========================================

def send_telegram(message):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    data = {"chat_id": CHAT_ID, "text": message}
    try:
        requests.post(url, data=data)
    except Exception as e:
        print("Error sending Telegram message:", e)

def get_alpha_upcoming():
    # Binance Alpha feed (unofficial example endpoint)
    url = "https://www.binance.com/bapi/composite/v1/public/cms/article/list/query?category=Binance%20Alpha"
    try:
        response = requests.get(url, timeout=10)
        data = response.json()
        upcoming_projects = []
        for article in data.get("data", {}).get("articles", []):
            title = article.get("title")
            start_time_str = article.get("publishTime")  # timestamp in ms
            start_time = datetime.fromtimestamp(start_time_str/1000)
            upcoming_projects.append({"title": title, "start_time": start_time})
        return upcoming_projects
    except Exception as e:
        print("Error fetching Alpha data:", e)
        return []

def alpha_bot():
    alerted_projects = set()
    while True:
        projects = get_alpha_upcoming()
        now = datetime.utcnow()
        for p in projects:
            title = p["title"]
            start_time = p["start_time"]
            if title in alerted_projects:
                continue
            if start_time - now <= timedelta(minutes=ALERT_BEFORE_MIN):
                send_telegram(f"⚡ Binance Alpha Alert: {title}\nLaunch in less than {ALERT_BEFORE_MIN} minutes!")
                alerted_projects.add(title)
            elif start_time - now > timedelta(minutes=ALERT_BEFORE_MIN):
                send_telegram(f"ℹ️ Upcoming Binance Alpha: {title}\nLaunch at {start_time} UTC")
                alerted_projects.add(title)
        time.sleep(CHECK_INTERVAL)

# ------------------ Flask server for 24x7 uptime ------------------
app = Flask('')

@app.route('/')
def home():
    return "Binance Alpha Bot Running!"

def run():
    app.run(host='0.0.0.0', port=8080)

# Start Flask server in background
Thread(target=run).start()

# Start Binance Alpha monitoring bot
send_telegram("✅ Binance Alpha Bot started! Monitoring upcoming listings...")
alpha_bot()
  
