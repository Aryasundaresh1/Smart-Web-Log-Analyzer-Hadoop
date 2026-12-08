$ErrorActionPreference = "Stop"
Write-Host "Smart Web Log Analyzer - automatic setup" -ForegroundColor Cyan
Write-Host "Keep Docker Desktop running. First startup may take several minutes." -ForegroundColor Yellow
docker compose up -d namenode datanode hive-metastore-postgresql hive-metastore hive-server
Start-Sleep -Seconds 30
Write-Host "Parsing sample logs..." -ForegroundColor Yellow
docker compose --profile tools run --rm parser /data/web_activity.log /data/web_activity.tsv

docker compose exec -T namenode hdfs dfs -mkdir -p /weblog/raw
docker compose exec -T namenode hdfs dfs -put -f /project-data/web_activity.tsv /weblog/raw/web_activity.tsv
Write-Host "Waiting for Hive..." -ForegroundColor Yellow
$ready = $false
for ($i=0; $i -lt 24; $i++) {
  docker compose exec -T hive-server /opt/hive/bin/beeline -u jdbc:hive2://localhost:10000/default -e "SHOW DATABASES;" *> $null
  if ($LASTEXITCODE -eq 0) { $ready = $true; break }
  Start-Sleep -Seconds 10
}
if (-not $ready) { throw "Hive is not ready. Run: docker compose logs --tail=100 hive-server" }
Write-Host "Creating Hive table and running analysis..." -ForegroundColor Yellow
$ErrorActionPreference = "Continue"
docker compose exec -T hive-server /opt/hive/bin/beeline -u jdbc:hive2://localhost:10000/default -f /project-hive/analysis.hql 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Host "Hive query failed. Check the error above." -ForegroundColor Red
    exit 1
}
if ($LASTEXITCODE -ne 0) { throw "Hive SQL failed. Check docker compose logs hive-server" }
Write-Host "Building visual dashboard..." -ForegroundColor Yellow
docker compose up -d --build dashboard
Write-Host "DONE! Open http://localhost:8502" -ForegroundColor Green
Write-Host "Hadoop HDFS page: http://localhost:9871" -ForegroundColor Green
