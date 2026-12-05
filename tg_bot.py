import os, json, urllib.request

TOKEN = os.environ.get("TG_BOT_TOKEN", "").strip()
CHAT_ID = "@novaiptvduyuru"
SRV = "http://vipxmedia.online:8080"
USER = "uuPKde6ovq"
PASS = "sXIj1NSEhT"
STATE_FILE = "tg_sent.json"

def get_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode("utf-8", errors="ignore"))

def send_tg(photo_url, caption):
    if photo_url and photo_url.startswith("http"):
        api = f"https://telegram.org{TOKEN}/sendPhoto"
        data = json.dumps({"chat_id": CHAT_ID, "photo": photo_url, "caption": caption, "parse_mode": "HTML"}).encode("utf-8")
    else:
        api = f"https://telegram.org{TOKEN}/sendMessage"
        data = json.dumps({"chat_id": CHAT_ID, "text": caption, "parse_mode": "HTML"}).encode("utf-8")
    req = urllib.request.Request(api, data=data, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=25) as r:
        return r.read()

sent = json.load(open(STATE_FILE, "r", encoding="utf-8")) if os.path.exists(STATE_FILE) else []
vods = get_json(f"{SRV}/player_api.php?username={USER}&password={PASS}&action=get_vod_streams") or []
series = get_json(f"{SRV}/player_api.php?username={USER}&password={PASS}&action=get_series") or []

items = []
for v in vods[-5:]:
    items.append({"id": f"v_{v.get('stream_id')}", "name": v.get("name", ""), "icon": v.get("stream_icon", ""), "type": "YENİ FİLM"})
for s in series[-5:]:
    items.append({"id": f"s_{s.get('series_id')}", "name": s.get("name", ""), "icon": s.get("cover", ""), "type": "YENİ DİZİ"})

if not sent and len(items) > 1:
    sent = [x["id"] for x in items[:-1]]

for it in items:
    if it["id"] not in sent:
        msg = (
            f"🎬 <b>{it['type']} EKLENDİ!</b>\n"
            f"📌 <b>{it['name']}</b>\n\n"
            f"⭐ <b>Nova IPTV — Televizyonun Yeni Yıldızı</b>\n"
            f"🎁 3 • 6 • 12 • 24 Saat Ücretsiz Test Yayını!\n"
            f"📲 WhatsApp: +1 540 260 7795\n"
            f"✈️ Telegram: +6285143872634\n"
            f"🌐 Web & İndirme: https://github.io"
        )
        try:
            send_tg(it["icon"], msg)
            sent.append(it["id"])
        except Exception as e:
            print("Gonderim hatasi:", e)

json.dump(sent[-200:], open(STATE_FILE, "w", encoding="utf-8"))
