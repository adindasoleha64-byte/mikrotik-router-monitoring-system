import streamlit as st
import pandas as pd
import os

# =============================================
# CONFIG PAGE
# =============================================
st.set_page_config(
    page_title="MikroTik Monitoring Dashboard",
    page_icon="📡",
    layout="wide"
)

# =============================================
# PATH FILE CSV
# =============================================
LOG_FILE = "logs/monitoring_log.csv"

# =============================================
# TITLE
# =============================================
st.title("📡 MikroTik Monitoring Dashboard")
st.markdown("Monitoring status router secara realtime")

# =============================================
# CHECK FILE
# =============================================
if not os.path.exists(LOG_FILE):
    st.error("File monitoring_log.csv tidak ditemukan")
    st.stop()

# =============================================
# LOAD CSV
# =============================================
try:
    df = pd.read_csv(LOG_FILE)
except Exception as e:
    st.error(f"Gagal membaca CSV: {e}")
    st.stop()

# =============================================
# CHECK EMPTY
# =============================================
if df.empty:
    st.warning("Belum ada data monitoring")
    st.stop()

# =============================================
# SHOW RAW DATA
# =============================================
st.subheader("📄 Data Monitoring")

st.dataframe(df, use_container_width=True)

# =============================================
# TOTAL STATUS
# =============================================
total_router = df["Router"].nunique()

router_up = (df["Status"] == "UP").sum()
router_down = (df["Status"] == "DOWN").sum()

col1, col2, col3 = st.columns(3)

col1.metric("Total Router", total_router)
col2.metric("Jumlah UP", router_up)
col3.metric("Jumlah DOWN", router_down)

# =============================================
# STATUS TERAKHIR
# =============================================
st.subheader("📡 Status Router")

latest = df.iloc[-1]

if latest["Status"] == "UP":
    st.success(f"🟢 {latest['Router']} sedang UP")
else:
    st.error(f"🔴 {latest['Router']} sedang DOWN")

# =============================================
# CHART
# =============================================
st.subheader("📈 Statistik Monitoring")

status_count = df["Status"].value_counts()

st.line_chart(status_count)

# =============================================
# FOOTER
# =============================================
st.markdown("---")
st.caption("MikroTik Monitoring System")