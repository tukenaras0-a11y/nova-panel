import json
import os
import re
from pathlib import Path
import requests

SRV = "http://vipxmedia.online:8080"
TG_CHAT = "@novaiptvduyuru"
SENT_FILE = Path("gonderilenler.json")


def clean_title(raw: str) -> str:
    if not raw:
        return ""
    text = re.sub(r"\s*⭐.*$", "", raw)
    text = re.sub(r"\s*\[\s*\d+(?:\.\d+)?\s*\]\s*$", "", text)
    text = re.sub(r"\s{2,}", " ", text)
    return text.strip()


def send_telegram(token: str, caption: str, photo_url: str) -> bool:
    if photo_url and re.match(r"^https?://", photo_url.strip()):
        try:
            r = requests.post(
                f"https://api.telegram.org/bot{token}/sendPhoto",
                data={
                    "chat_id": TG_CHAT,
                    "photo": photo_url.strip(),
                    "caption": caption,
                    "parse_mode": "Markdown",
                },
                timeout=25,
            )
            if r.ok and r.json().get("ok"):
                print(f"Telegram gonderildi (afisli): {TG_CHAT}")
                return True
        except Exception:
            pass

    try:
        r = requests.post(
            f"https://api.telegram.org/bot{token}/sendMessage",
            data={
                "chat_id": TG_CHAT,
                "text": caption,
                "parse_mode": "Markdown",
            },
            timeout=25,
        )
        if r.ok and r.json().get("ok"):
            print(f"Telegram gonderildi (metin): {TG_CHAT}")
            return True
    except Exception as exc:
        print(f"Telegram hatasi: {exc}")
    return False


def main() -> None:
    user = os.environ["IPTV_USER"]
    password = os.environ["IPTV_PASS"]
    token = os.environ["TG_BOT_TOKEN"]

    sent_list = []
    if SENT_FILE.exists():
        sent_list = json.loads(SENT_FILE.read_text(encoding="utf-8"))

    vod_resp = requests.get(
        f"{SRV}/player_api.php",
        params={"username": user, "password": password, "action": "get_vod_streams"},
        timeout=20,
    ).json()
    series_resp = requests.get(
        f"{SRV}/player_api.php",
        params={"username": user, "password": password, "action": "get_series"},
        timeout=20,
    ).json()

    items = []
    if isinstance(vod_resp, list):
        for v in vod_resp[-3:]:
            items.append({
                "id": f"v_{v.get('stream_id')}",
                "name": v.get("name", ""),
                "icon": v.get("stream_icon", ""),
                "type": "YENI FILM",
            })
    if isinstance(series_resp, list):
        for s in series_resp[-3:]:
            items.append({
                "id": f"s_{s.get('series_id')}",
                "name": s.get("name", ""),
                "icon": s.get("cover", ""),
                "type": "YENI DIZI",
            })

    if len(sent_list) == 0 and len(items) > 1:
        for i in range(len(items) - 1):
            sent_list.append(items[i]["id"])
        SENT_FILE.write_text(json.dumps(sent_list, ensure_ascii=False, indent=2), encoding="utf-8")

    changed = False
    for item in items:
        if item["id"] not in sent_list:
            title = clean_title(item["name"]) or item["name"]
            print(f"Gonderiliyor: {title}")
            msg = (
                f"*{item['type']} EKLENDI!*\n"
                f"*{title}*\n\n"
                f"Nova IPTV - Televizyonun Yeni Yildizi\n"
                f"WhatsApp: +1 540 260 7795\n"
                f"Telegram: +6285143872634"
            )
            if send_telegram(token, msg, item["icon"]):
                sent_list.append(item["id"])
                if len(sent_list) > 500:
                    sent_list = sent_list[-500:]
                changed = True

    if changed:
        SENT_FILE.write_text(json.dumps(sent_list, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
