# Smart Web Log Analyzer — Complete Ready-to-Run Project

This beginner-friendly project uses **real Hadoop HDFS** to store web logs, **Apache Hive** to query them, and **Streamlit + Plotly** to show interactive charts. The dashboard runs inside Docker, so you do not need Python, a virtual environment, or PyHive installed on Windows.

```
Set-ExecutionPolicy -Scope Process Bypass
.\START-HERE.ps1
```


## What the dashboard shows
- Total request, HTTP 200 and HTTP 401 KPI cards
- Interactive HTTP status pie chart
- GET/POST bar chart
- Top requested endpoints
- IP addresses with the most HTTP 401 responses
- Data tables and CSV export









## commands 
```powershell
# Check containers
docker compose ps
# Verify file is stored in HDFS
docker compose exec namenode hdfs dfs -ls /weblog/raw
# Verify Hive can read records
docker compose exec -T hive-server /opt/hive/bin/beeline -u jdbc:hive2://localhost:10000/weblog_analyzer -e "SELECT COUNT(*) FROM web_logs;"
# Inspect dashboard logs
docker compose logs --tail=100 dashboard
# Stop containers (keeps HDFS data)
docker compose down
```
























If startup fails, check Docker Desktop is running and rerun ` .\START-HERE.ps1` (without the leading space). For Hive logs use `docker compose logs --tail=100 hive-server`. Avoid `docker compose down -v` unless you intentionally want to erase stored Hadoop data.

This is a local educational demo, not a production deployment. Repeated HTTP 401 responses may warrant investigation but do not alone prove an attack.
