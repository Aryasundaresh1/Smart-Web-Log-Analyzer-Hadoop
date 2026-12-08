# Smart Web Log Analyzer Using Hadoop

A web log analysis project built with the Hadoop ecosystem. It converts web server log entries into a structured tab-separated file, stores that file in HDFS, analyses it with Apache Hive, and presents the results in a Streamlit dashboard.

The dashboard helps inspect HTTP response codes, request methods, popular endpoints, and IP addresses with repeated unauthorized responses.

## How it works

1. `data/web_activity.log` contains the raw log input.
2. `parse_logs.py` extracts the fields and generates `data/web_activity.tsv`.
3. Hadoop HDFS stores the structured data.
4. Apache Hive uses the table/view definitions and queries in `hive/analysis.hql` to analyse the records.
5. The Streamlit application in `dashboard/app.py` retrieves Hive query results.
6. Plotly displays the results as interactive charts.

Docker Compose starts the Hadoop, Hive, metadata database, and dashboard services.

## Technologies

- Apache Hadoop HDFS — distributed file storage.
- Apache Hive — SQL-style querying and aggregation.
- PostgreSQL — backing database for Hive Metastore metadata.
- Python — log parsing and dashboard logic.
- Streamlit — browser-based dashboard.
- Plotly — interactive charts.
- Docker Compose — service orchestration.

## Project structure

```text
.
├── dashboard/
│   ├── app.py
│   ├── Dockerfile
│   └── requirements.txt
├── data/
│   ├── web_activity.log
│   └── web_activity.tsv
├── hive/
│   └── analysis.hql
├── compose.yaml
├── hadoop-hive.env
├── parse_logs.py
├── START-HERE.ps1
├── README.md
└── .gitignore
```

## Requirements

- Docker Desktop on Windows/macOS, or Docker Engine and the Docker Compose plugin on Linux.
- Git, if cloning the repository.
- PowerShell on Windows.

## Setup and run

### 1. Clone the repository

```powershell
git clone <YOUR-GITHUB-REPOSITORY-URL>
cd <REPOSITORY-FOLDER>
```

Or open PowerShell in your existing project directory.

### 2. Prepare the environment file

The real `hadoop-hive.env` should not be committed if it contains credentials or private settings. If the repository includes `hadoop-hive.env.example`, copy it:

```powershell
Copy-Item .\hadoop-hive.env.example .\hadoop-hive.env
```

Then edit `hadoop-hive.env`. Make sure its variable names match the ones referenced in `compose.yaml`. The example is a template; do not assume placeholder variables are sufficient without checking your Compose configuration.

### 3. Start Docker Desktop

Open Docker Desktop and wait until its engine is running.

### 4. Start the services

Run this from the directory containing `compose.yaml`:

```powershell
docker compose up -d --build
```

The first startup may take several minutes while Docker downloads images and initializes services.

Check the containers:

```powershell
docker compose ps
```

### 5. Open the application

With the port mappings used by the current project setup:

- Dashboard: http://localhost:8502
- Hadoop NameNode web interface: http://localhost:9871

If you change the host-port mappings in `compose.yaml`, use the ports shown by `docker compose ps`.

### 6. Verify Hive

The current project setup uses the Hive view `weblog_analyzer.web_logs`. Check the record count with:

```powershell
docker compose exec -T hive-server /opt/hive/bin/beeline -u jdbc:hive2://localhost:10000/default -e "SELECT COUNT(*) FROM weblog_analyzer.web_logs;"
```

If the table or view has not been initialized, run the project's setup script or follow the SQL setup in `hive/analysis.hql`.

## Updating the dataset

1. Add records to the raw input using the same format as the existing log sample.
2. Regenerate the structured file:

   ```powershell
   python .\parse_logs.py
   ```

3. Copy the updated TSV file into the NameNode container:

   ```powershell
   docker compose cp .\data\web_activity.tsv namenode:/tmp/web_activity.tsv
   ```

4. Replace the file in HDFS. The path below is the path used by the current project configuration:

   ```powershell
   docker compose exec -T namenode hdfs dfs -put -f /tmp/web_activity.tsv /weblog/raw/web_activity.tsv
   ```

5. Verify the new count using the Hive query above, then refresh the dashboard.

Use synthetic or anonymized data when sharing the repository. Web logs can contain personal information, IP addresses, user IDs, session identifiers, private URLs, or internal network details.

## Stop the project

Stop containers without deleting persisted data:

```powershell
docker compose stop
```

Start them again later:

```powershell
docker compose up -d
```

To remove this Compose project's containers and network while retaining named volumes:

```powershell
docker compose down
```

Avoid `docker compose down -v` unless you deliberately want to delete the project's persisted volumes and data.

## Before publishing to GitHub

Review these files carefully:

- `.venv/` — local Python environment; do not commit it.
- `hadoop-hive.env` — inspect for passwords, database credentials, tokens, and private settings. Keep the real file local.
- `data/web_activity.log` and `data/web_activity.tsv` — inspect for real IP addresses, user IDs, session IDs, personal information, private URLs, and internal infrastructure details. Publish only synthetic or approved samples.
- `cmd.txt` — inspect for terminal history, local paths, credentials, or machine-specific information. Remove it if it is not needed.
- `compose.yaml` and `dashboard/Dockerfile` — check for hard-coded secrets, private registry details, and machine-specific paths.

Do not just rename a secrets file and push it. Remove actual secrets from the repository and put placeholders in an example file. If a credential was already pushed publicly, rotate it; deleting it in a later commit does not remove it from Git history.

The `.gitignore` in this project excludes local environment files, virtual environments, command transcripts, and data files by default. If you want to publish a synthetic sample dataset, review it and explicitly allowlist only that sample.

## Notes and limitations

- The demonstration results depend on the input data and parser format.
- A high number of HTTP 401 responses can be a reason to investigate an IP address, but it does not prove an attack.
- This project analyses available logs; it does not automatically block IP addresses or provide continuous real-time intrusion prevention.
- Docker Compose runs the services as containers on one host. This demonstrates the Hadoop ecosystem but is not the same as a multi-machine production cluster.

## Troubleshooting

Check services:

```powershell
docker compose ps
```

View dashboard logs:

```powershell
docker compose logs --tail 100 dashboard
```

View Hive Server logs:

```powershell
docker compose logs --tail 100 hive-server
```

Check the HDFS input directory:

```powershell
docker compose exec -T namenode hdfs dfs -ls /weblog/raw
```

If you share an error for help, remove passwords, tokens, and private data first.

## Project information

**Project:** Smart Web Log Analyzer Using Hadoop  
**Author:** ARYA G. SUNDARESH  