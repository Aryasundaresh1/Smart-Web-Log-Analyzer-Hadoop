import pandas as pd
import plotly.express as px
import streamlit as st
from pyhive import hive

st.set_page_config(page_title="Smart Web Log Analyzer", layout="wide")
st.title("Smart Web Log Analyzer")
st.caption("Real Hadoop HDFS + Apache Hive data with interactive charts")

@st.cache_resource
def connection():
    return hive.Connection(host="hive-server", port=10000, username="hadoop", database="weblog_analyzer", auth="NONE")

def query(sql):
    cur = connection().cursor()
    cur.execute(sql)
    rows = cur.fetchall()
    cols = [x[0] for x in cur.description]
    cur.close()
    return pd.DataFrame(rows, columns=cols)

try:
    with st.spinner("Loading results from Hive..."):
        status = query("SELECT status_code, status_text, COUNT(*) AS requests FROM web_logs GROUP BY status_code, status_text ORDER BY requests DESC")
        methods = query("SELECT method, COUNT(*) AS requests FROM web_logs GROUP BY method ORDER BY requests DESC")
        endpoints = query("SELECT request AS endpoint, COUNT(*) AS requests FROM web_logs GROUP BY request ORDER BY requests DESC LIMIT 10")
        bad_ips = query("SELECT ip, COUNT(*) AS unauthorized FROM web_logs WHERE status_code=401 GROUP BY ip ORDER BY unauthorized DESC LIMIT 10")
    total = int(status.requests.sum()) if not status.empty else 0
    success = int(status.loc[status.status_code.astype(str)=="200", "requests"].sum()) if total else 0
    denied = int(status.loc[status.status_code.astype(str)=="401", "requests"].sum()) if total else 0
    a,b,c,d = st.columns(4)
    a.metric("Total requests", f"{total:,}")
    b.metric("Successful (200)", f"{success:,}")
    c.metric("Unauthorized (401)", f"{denied:,}")
    d.metric("Endpoints analyzed", str(len(endpoints)))
    left,right = st.columns(2)
    with left:
        st.subheader("HTTP status distribution")
        if not status.empty:
            status["status"] = status.status_code.astype(str) + " - " + status.status_text.astype(str)
            st.plotly_chart(px.pie(status, names="status", values="requests", hole=.35), use_container_width=True)
    with right:
        st.subheader("Requests by HTTP method")
        st.plotly_chart(px.bar(methods, x="method", y="requests", text="requests"), use_container_width=True)
    left,right = st.columns(2)
    with left:
        st.subheader("Top 10 endpoints")
        st.plotly_chart(px.bar(endpoints.sort_values("requests"), x="requests", y="endpoint", orientation="h"), use_container_width=True)
        st.dataframe(endpoints, use_container_width=True, hide_index=True)
    with right:
        st.subheader("IPs with most unauthorized requests")
        st.plotly_chart(px.bar(bad_ips.sort_values("unauthorized"), x="unauthorized", y="ip", orientation="h"), use_container_width=True)
        st.dataframe(bad_ips, use_container_width=True, hide_index=True)
    with st.expander("View HTTP status table"):
        st.dataframe(status.drop(columns=["status"], errors="ignore"), use_container_width=True, hide_index=True)
    st.download_button("Download status CSV", status.drop(columns=["status"], errors="ignore").to_csv(index=False), "status_summary.csv", "text/csv")
    st.success("Dashboard loaded successfully from Hive.")
except Exception as e:
    st.error("Hive is not ready or the table is not initialized.")
    st.write("Wait for START-HERE.ps1 to finish, then refresh this page.")
    st.code(str(e))
