import os, requests, telebot, traceback, threading, uuid
from flask import Flask, request
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

TOKEN = os.getenv("BOT_TOKEN")
CHANNEL = "@BotKanal24"
bot = telebot.TeleBot(TOKEN, threaded=True) if TOKEN else None
app = Flask(__name__)

@app.route('/')
def home():
    return "Bot Live - OK - with channel @BotKanal24", 200

@app.route('/' + TOKEN, methods=['POST'])
def webhook():
    try:
        update = telebot.types.Update.de_json(request.get_data().decode('utf-8'))
        threading.Thread(target=bot.process_new_updates, args=([update],), daemon=True).start()
    except Exception:
        pass
    return "ok", 200

def is_subscribed(user_id):
    try:
        member = bot.get_chat_member(CHANNEL, user_id)
        return member.status in ['creator', 'administrator', 'member']
    except Exception as e:
        print(f"check sub error: {e}")
        return True

def get_yt_cobalt(url):
    apis = ["https://co.wuk.sh/api/json", "https://api.cobalt.tools/api/json"]
    for api in apis:
        try:
            r = requests.post(api, json={"url": url, "vCodec": "h264", "vQuality": "720", "filenamePattern": "basic"}, headers={"Accept": "application/json", "Content-Type": "application/json"}, timeout=15)
            j = r.json()
            direct = j.get("url")
            if not direct and j.get("picker"):
                direct = j["picker"][0].get("url")
            if direct:
                path = f"/tmp/{uuid.uuid4().hex}.mp4"
                with requests.get(direct, headers={"User-Agent": "Mozilla/5.0"}, stream=True, timeout=60) as resp:
                    resp.raise_for_status()
                    with open(path, "wb") as f:
                        for chunk in resp.iter_content(1024 * 1024):
                            if chunk:
                                f.write(chunk)
               
