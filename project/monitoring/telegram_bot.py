"""
=============================================================
  telegram_bot.py — Telegram Bot Lengkap
=============================================================
  Fitur:
  - Kirim notif otomatis DOWN/UP
  - Command /status → cek semua router sekarang
  - Command /log    → lihat 5 log terakhir
  - Command /start  → sambutan bot
=============================================================
"""

import requests
import csv
import os
import threading
import time
from config import TELEGRAM_TOKEN, TELEGRAM_CHAT_ID, ROUTERS, LOG_FILE


BASE_URL = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}"


# ─────────────────────────────────────────────
#  KIRIM PESAN BIASA
# ─────────────────────────────────────────────
def send_notif(pesan: str, chat_id: str = None):
    """
    Kirim pesan ke Telegram.
    Dipanggil otomatis dari monitor.py saat status berubah.
    """
    target = chat_id or TELEGRAM_CHAT_ID
    url = f"{BASE_URL}/sendMessage"
    payload = {
        "chat_id"    : target,
        "text"       : pesan,
        "parse_mode" : "HTML",
    }
    try:
        r = requests.post(url, json=payload, timeout=5)
        if r.status_code == 200:
            print(f"  [TELEGRAM] Terkirim: {pesan}")
        else:
            print(f"  [TELEGRAM ERROR] {r.status_code}: {r.text}")
    except Exception as e:
        print(f"  [TELEGRAM ERROR] {e}")


# ─────────────────────────────────────────────
#  HANDLER COMMAND
# ─────────────────────────────────────────────
def handle_start(chat_id: str):
    pesan = (
        "👋 <b>MikroTik Monitor Bot</b>\n\n"
        "Command yang tersedia:\n"
        "/status — cek status semua router\n"
        "/log    — lihat 5 log terakhir\n"
    )
    send_notif(pesan, chat_id)


def handle_status(chat_id: str):
    """Cek status semua router sekarang dan kirim ke chat."""
    from monitor import cek_status_router

    baris = ["📡 <b>Status Router Sekarang</b>\n"]
    for router in ROUTERS:
        status = cek_status_router(router)
        icon   = "✅" if status == "UP" else "❌"
        baris.append(f"{icon} <b>{router['name']}</b> — {status}")

    send_notif("\n".join(baris), chat_id)


def handle_log(chat_id: str):
    """Kirim 5 baris terakhir dari CSV log."""
    if not os.path.exists(LOG_FILE):
        send_notif("📂 Belum ada log tersimpan.", chat_id)
        return

    with open(LOG_FILE, encoding="utf-8") as f:
        rows = list(csv.reader(f))

    data = rows[-5:] if len(rows) > 1 else []

    if not data:
        send_notif("📂 Log masih kosong.", chat_id)
        return

    baris = ["📋 <b>5 Log Terakhir</b>\n"]
    for row in data:
        if len(row) >= 3:
            waktu, router, status = row[0], row[1], row[2]
            icon = "✅" if status == "UP" else "❌"
            baris.append(f"{icon} {waktu} | {router} | {status}")

    send_notif("\n".join(baris), chat_id)


# ─────────────────────────────────────────────
#  POLLING — DENGERIN COMMAND DARI TELEGRAM
# ─────────────────────────────────────────────
def polling():
    print("  [BOT] Polling aktif — mendengarkan command...")
    offset = None

    while True:
        try:
            params = {"timeout": 30}
            if offset:
                params["offset"] = offset

            r = requests.get(f"{BASE_URL}/getUpdates", params=params, timeout=35)
            updates = r.json().get("result", [])

            for update in updates:
                offset = update["update_id"] + 1
                msg    = update.get("message", {})
                text   = msg.get("text", "")
                chat_id = str(msg.get("chat", {}).get("id", ""))

                if not text or not chat_id:
                    continue

                print(f"  [BOT] Command masuk: {text} dari {chat_id}")

                if text.startswith("/start"):
                    handle_start(chat_id)
                elif text.startswith("/status"):
                    handle_status(chat_id)
                elif text.startswith("/log"):
                    handle_log(chat_id)

        except Exception as e:
            print(f"  [BOT POLLING ERROR] {e}")
            time.sleep(5)


def start_bot():
    """Panggil dari monitor.py agar bot jalan di background."""
    t = threading.Thread(target=polling, daemon=True)
    t.start()


if __name__ == "__main__":
    print("Test kirim pesan...")
    send_notif("🤖 Bot aktif dan siap memantau router!")
    print("Mulai polling command...")
    polling()