# 📡 MikroTik Router Monitoring System

A Python-based network monitoring system that monitors MikroTik router status using the RouterOS API. The system automatically sends notifications via Telegram Bot and provides a real-time monitoring dashboard using Streamlit.

---

##  Features

-  Monitor MikroTik router connectivity
-  Send Telegram notifications when the router status changes
-  Real-time monitoring dashboard using Streamlit
-  Automatically log monitoring results
-  Periodically check router status

---

##  Tech Stack

- Python
- MikroTik RouterOS API
- Telegram Bot API
- Streamlit

---

##  Run Locally

Clone this repository:

```bash
git clone https://github.com/adindasoleha64-byte/mikrotik-router-monitoring-system.git
cd mikrotik-router-monitoring-system

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the monitoring system:

```bash
python monitoring.py
```

Launch the dashboard:

```bash
streamlit run dashboard.py
```

> **Note:** This project requires access to a MikroTik router and a configured Telegram Bot to function properly.

---

##  Contribution

This project was developed as a team project.

My contributions include:

- Developing the Python monitoring application
- Implementing communication with the MikroTik RouterOS API
- Implementing Telegram Bot notifications
- Building and testing the monitoring workflow

---

##  Author

**Adinda Soleha**

GitHub: https://github.com/adindasoleha64-byte