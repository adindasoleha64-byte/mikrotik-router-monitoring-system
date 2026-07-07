"""
=============================================================
  MikroTik Network Monitoring System
=============================================================
  Cara pakai:
  1. pip install librouteros
  2. Isi config di config.py 
  3. Jalankan: python monitor.py
=============================================================
"""

import time
import csv
import os
from datetime import datetime
from config import ROUTERS, CHECK_INTERVAL, ALERT_DELAY, LOG_FILE

# Coba import librouteros, kalau belum install kasih info
try:
    import librouteros
    from librouteros import connect
except ImportError:
    print("[ERROR] Library belum diinstall. Jalankan:")
    print("        pip install librouteros")
    exit(1)


# ─────────────────────────────────────────────
#  STATUS TRACKER (ingat kondisi tiap router)
# ─────────────────────────────────────────────
router_status = {}   # { "router_lab_a": "UP" / "DOWN" }
down_since    = {}   # { "router_lab_a": timestamp saat mulai down }


# ─────────────────────────────────────────────
#  KONEKSI KE MIKROTIK
# ─────────────────────────────────────────────
def connect_router(router: dict):
    try:
        api = connect(
            host     = router["host"],
            username = router["username"],
            password = router["password"],
            port     = router.get("port", 8728),
            timeout  = 5,
        )
        return api
    except Exception as e:
        # Koneksi gagal = router kemungkinan DOWN / tidak reachable
        return None


# ─────────────────────────────────────────────
#  CEK STATUS ROUTER
# ─────────────────────────────────────────────
def cek_status_router(router: dict) -> str:
    """
    Coba konek dan ambil info identity router.
    Return: "UP" atau "DOWN"
    """
    api = connect_router(router)
    if api is None:
        return "DOWN"

    try:
        # Ambil identity router sebagai bukti koneksi berhasil
        identity = list(api("/system/identity/print"))
        api.close()
        return "UP"
    except Exception:
        return "DOWN"


# ─────────────────────────────────────────────
#  LOGGING KE CSV
# ─────────────────────────────────────────────
def log_csv(nama_router: str, status: str):
    """
    Tulis event UP/DOWN ke file CSV.
    Format: Waktu, Router, Status
    """
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
    file_baru = not os.path.exists(LOG_FILE)

    with open(LOG_FILE, mode="a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)

        # Tulis header kalau file baru
        if file_baru:
            writer.writerow(["Waktu", "Router", "Status"])

        waktu = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        writer.writerow([waktu, nama_router, status])
        print(f"  [LOG] {waktu} | {nama_router} | {status}")


# ─────────────────────────────────────────────
#  KIRIM NOTIFIKASI (dipanggil dari sini,
#  fungsi Telegram ada di telegram_bot.py
# ─────────────────────────────────────────────
def kirim_notif(nama_router: str, status: str):
    """
    Panggil fungsi notif Telegram.
    Kalau Orang 2 belum selesai, pakai print dulu.
    """
    pesan = f"{'' if status == 'DOWN' else '✅'} Router {nama_router} {status}"
    print(f"  [NOTIF] {pesan}")

    from telegram_bot import send_notif
    send_notif(pesan)


# ─────────────────────────────────────────────
#  LOGIC MONITORING UTAMA
# ─────────────────────────────────────────────
def proses_router(router: dict):
    """
    Logic lengkap untuk satu router:
    - Cek status
    - Deteksi perubahan UP/DOWN
    - Delay alert 10 detik sebelum notif DOWN
    - Log ke CSV
    """
    nama   = router["name"]
    status = cek_status_router(router)

    status_sebelumnya = router_status.get(nama, None)

    # ── KASUS: Router baru DOWN ──
    if status == "DOWN":
        if status_sebelumnya != "DOWN":
            # Catat kapan mulai down
            down_since[nama] = time.time()
            router_status[nama] = "DOWN"
            print(f"  [{nama}] Terdeteksi DOWN — menunggu {ALERT_DELAY}s sebelum notif...")

        else:
            # Sudah down sebelumnya — cek apakah sudah lewat delay
            if down_since.get(nama) is not None:
                durasi_down = time.time() - down_since[nama]
                if durasi_down >= ALERT_DELAY:
                    log_csv(nama, "DOWN")
                    kirim_notif(nama, "DOWN")
                    down_since[nama] = None   # reset supaya tidak spam

    # ── KASUS: Router UP ──
    elif status == "UP":
        if status_sebelumnya == "DOWN":
            # Baru recovery — kirim notif UP
            log_csv(nama, "UP")
            kirim_notif(nama, "UP")
            down_since[nama] = None

        router_status[nama] = "UP"

    # ── KASUS: Pertama kali di-check ──
    elif status_sebelumnya is None:
        router_status[nama] = status
        log_csv(nama, status)


# ─────────────────────────────────────────────
#  LOOP UTAMA
# ─────────────────────────────────────────────
def main():
    print("=" * 55)
    print("  MikroTik Monitoring System — AKTIF")
    print(f"  Memantau {len(ROUTERS)} router | interval {CHECK_INTERVAL}s")
    print("=" * 55)

    # Nyalain bot Telegram di background
    from telegram_bot import start_bot
    start_bot()

    while True:
        print(f"\n[{datetime.now().strftime('%H:%M:%S')}] Mengecek semua router...")

        for router in ROUTERS:
            print(f"  → Cek {router['name']} ({router['host']})...")
            proses_router(router)

        print(f"  Selesai. Tunggu {CHECK_INTERVAL} detik...\n")
        time.sleep(CHECK_INTERVAL)


if __name__ == "__main__":
    main()