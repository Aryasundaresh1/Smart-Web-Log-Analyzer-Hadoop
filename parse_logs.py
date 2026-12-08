#!/usr/bin/env python3
"""Parse IP-grouped web_activity.log into a tab-separated file for HDFS/Hive."""
import csv
import re
import sys
from pathlib import Path

if len(sys.argv) != 3:
    print("Usage: parse_logs.py INPUT.log OUTPUT.tsv")
    sys.exit(2)

source, destination = Path(sys.argv[1]), Path(sys.argv[2])
if not source.exists():
    print(f"ERROR: input file not found: {source}")
    sys.exit(1)
destination.parent.mkdir(parents=True, exist_ok=True)

line_re = re.compile(
    r'^\s*(?P<time>\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?Z)\s+'
    r'(?P<method>[A-Z]+)\s+"(?P<request>(?:\\.|[^"\\])*)"\s*'
    r'(?:\{authorizedUserId:\s*"(?P<user>[^"]*)"\}\s*)?'
    r'(?P<status>\d{3})\s+\((?P<status_text>[^)]+)\)\s*$'
)
ip_re = re.compile(r'^\s*(?P<ip>\d{1,3}(?:\.\d{1,3}){3}):\s*$')

current_ip = ""
parsed = skipped = 0
with source.open("r", encoding="utf-8", errors="replace") as fin, \
     destination.open("w", encoding="utf-8", newline="") as fout:
    writer = csv.writer(fout, delimiter="\t", lineterminator="\n")
    writer.writerow(["ip", "event_time", "method", "request", "status_code", "status_text", "authorized_user_id"])
    for line in fin:
        ip_match = ip_re.match(line)
        if ip_match:
            current_ip = ip_match.group("ip")
            continue
        m = line_re.match(line)
        if m and current_ip:
            request = m.group("request").replace(r'\"', '"').replace(r'\\', '\\')
            writer.writerow([
                current_ip, m.group("time"), m.group("method"), request,
                m.group("status"), m.group("status_text").strip(), m.group("user") or ""
            ])
            parsed += 1
        elif re.match(r'^\s*\d{4}-\d{2}-\d{2}T', line):
            skipped += 1

print(f"Parsed request rows: {parsed}")
print(f"Timestamped lines skipped: {skipped}")
print(f"Created: {destination}")
if parsed == 0:
    print("ERROR: no requests parsed; confirm this is the expected log format.")
    sys.exit(1)
