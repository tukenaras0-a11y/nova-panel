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
            print("TG sendPhoto status:", r.status_code, "body:", r.text[:250])
            if r.ok and r.json().get("ok"):
                return True
        except Exception as exc:
            print("TG sendPhoto exception:", exc)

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
        print("TG sendMessage status:", r.status_code, "body:", r.text[:250])
        if r.ok and r.json().get("ok"):
            return True
    except Exception as exc:
        print("TG sendMessage exception:", exc)
    return False


def main() -> None:
    user = os.getenv("IPTV_USER", "")
    password = os.getenv("IPTV_PASS", "")
    token = os.getenv("TG_BOT_TOKEN", "")

    print(f"ENV kontrol -> IPTV_USER var mi: {bool(user)}, IPTV_PASS var mi: {bool(password)}, TG_BOT_TOKEN var mi: {bool(token)}")
    print(f"SENT_FILE mevcut mu: {SENT_FILE.exists()} (yol: {SENT_FILE.resolve()})")

    sent_list = []
    if SENT_FILE.exists():
        raw_sent = SENT_FILE.read_text(encoding="utf-8").strip()
        print("SENT_FILE icerigi:", raw_sent[:200])
        if raw_sent:
            sent_list = json.loads(raw_sent)

    if not user or not password or not token:
        print("DUR: Eksik ortam degiskeni var! Workflow yaml dosyasindaki env satirlarini ve Secrets isimlerini kontrol et.")
        return

    try:
        vod_r = requests.get(
            f"{SRV}/player_api.php",
            params={"username": user, "password": password, "action": "get_vod_streams"},
            timeout=20,
        )
        print("VOD status:", vod_r.status_code)
        vod_resp = vod_r.json()
    except Exception as exc:
        print("VOD HATA:", exc)
        return

    try:
        ser_r = requests.get(
            f"{SRV}/player_api.php",
            params={"username": user, "password": password, "action": "get_series"},
            timeout=20,
        )
        print("SERIES status:", ser_r.status_code)
        series_resp = ser_r.json()
    except Exception as exc:
        print("SERIES HATA:", exc)
        return

    vod_count = len(vod_resp) if isinstance(vod_resp, list) else -1
    ser_count = len(series_resp) if isinstance(series_resp, list) else -1
    print(f"Gelen kayit sayisi -> VOD: {vod_count}, SERIES: {ser_count}")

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

    print("Kontrol edilen son ID'ler:", [x["id"] for x in items])
    print("Gonderilmis listedeki ID sayisi:", len(sent_list))

    changed = False
    for item in items:
        if item["id"] not in sent_list:
            title = clean_title(item["name"]) or item["name"]
            print(f"Gonderiliyor: {item['id']} -> {title}")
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
        else:
            print(f"Zaten gonderilmis, atlandi: {item['id']}")

    if changed:
        SENT_FILE.write_text(json.dumps(sent_list, ensure_ascii=False, indent=2), encoding="utf-8")
        print("gonderilenler.json guncellendi.")
    else:
        print("gonderilenler.json degismedi.")


if __name__ == "__main__":
    main()
