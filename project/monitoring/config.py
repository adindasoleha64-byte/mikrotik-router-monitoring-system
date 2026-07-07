"""
=============================================================
  config.py — Konfigurasi Monitoring System
=============================================================
"""

import os


ROUTERS = [
    {
        "name": "Router Lab A",
        "host": "YOUR_ROUTER_IP",
        "username": "YOUR_USERNAME",
        "password": "YOUR_PASSWORD",
        "port": 8728,
    }
]

CHECK_INTERVAL = 10
ALERT_DELAY = 10

LOG_FILE = os.path.join(
    os.path.dirname(__file__),
    "logs",
    "monitoring_log.csv"
)

TELEGRAM_TOKEN = "YOUR_TELEGRAM_BOT_TOKEN"
TELEGRAM_CHAT_ID = "YOUR_CHAT_ID"