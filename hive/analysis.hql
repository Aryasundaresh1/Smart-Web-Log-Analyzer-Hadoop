CREATE DATABASE IF NOT EXISTS weblog_analyzer;
USE weblog_analyzer;

CREATE EXTERNAL TABLE IF NOT EXISTS web_logs_raw (
  ip STRING,
  event_time STRING,
  method STRING,
  request STRING,
  status_code STRING,
  status_text STRING,
  authorized_user_id STRING
)
ROW FORMAT DELIMITED
FIELDS TERMINATED BY '\t'
STORED AS TEXTFILE
LOCATION '/weblog/raw';

CREATE OR REPLACE VIEW web_logs AS
SELECT ip, event_time, method, request,
       CAST(status_code AS INT) AS status_code,
       status_text, authorized_user_id
FROM web_logs_raw
WHERE ip <> 'ip' AND CAST(status_code AS INT) IS NOT NULL;

-- 1. HTTP status distribution
SELECT status_code, status_text, COUNT(*) AS total_requests
FROM web_logs
GROUP BY status_code, status_text
ORDER BY total_requests DESC;

-- 2. Top IP addresses by HTTP 401 count
SELECT ip, COUNT(*) AS unauthorized_count
FROM web_logs
WHERE status_code = 401
GROUP BY ip
ORDER BY unauthorized_count DESC
LIMIT 10;

-- 3. Most requested endpoints
SELECT request, COUNT(*) AS request_count
FROM web_logs
GROUP BY request
ORDER BY request_count DESC
LIMIT 10;

-- 4. HTTP methods
SELECT method, COUNT(*) AS total_requests
FROM web_logs
GROUP BY method
ORDER BY total_requests DESC;

-- 5. Per-IP 401 percentage, for IPs with at least five requests
SELECT ip,
       COUNT(*) AS total_requests,
       SUM(CASE WHEN status_code = 401 THEN 1 ELSE 0 END) AS unauthorized_requests,
       ROUND(100.0 * SUM(CASE WHEN status_code = 401 THEN 1 ELSE 0 END) / COUNT(*), 2) AS unauthorized_percentage
FROM web_logs
GROUP BY ip
HAVING COUNT(*) >= 5
ORDER BY unauthorized_percentage DESC;
