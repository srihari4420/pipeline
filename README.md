# TFL Tube Status Pipeline

An hourly pipeline that pulls live London Underground status from the TFL API, dumps it into PostgreSQL, and shows disruption trends in a Metabase dashboard.

My first data engineering project. Built it from scratch with no prior experience.

---

## What it actually does

Every hour a Python script calls the TFL API and records which lines are running normally and which aren't. That data gets cleaned up and written to a database. Airflow handles the scheduling — once it's running, nothing needs touching manually.

After a few days of data you can start asking useful questions:

- Which tube line breaks down most often?
- Are delays worse on weekday mornings or evenings?
- How long do disruptions typically last before they're resolved?

---

## Stack

| Layer | Tool |
|---|---|
| Data source | TFL Unified API |
| Ingestion | Python + Requests |
| Transformation | Pandas |
| Storage | PostgreSQL |
| Orchestration | Apache Airflow |
| Visualisation | Metabase |
| Infrastructure | Docker + Docker Compose |

---

## Project structure

```
tfl-pipeline/
├── dags/
│   └── tfl_pipeline_dag.py     # Airflow DAG — schedules transform and load hourly
├── scripts/
│   ├── fetch_tfl.py            # Calls TFL API, saves raw CSV
│   ├── transform.py            # Cleans data, adds hour/day/disruption columns
│   └── load.py                 # Writes cleaned data to PostgreSQL
├── data/
│   ├── raw/                    # Raw API output
│   └── processed/              # Cleaned data, ready to load
├── .env                        # Credentials — not committed to git
├── docker-compose.yml          # Runs Postgres, Airflow, and Metabase
└── requirements.txt
```

---

## How to run it

### 1. Clone the repo

```bash
git clone https://github.com/your-username/tfl-tube-status-pipeline.git
cd tfl-tube-status-pipeline
```

### 2. Get a TFL API key

Register at https://api-portal.tfl.gov.uk and subscribe to the "500 Requests per min" product. Free and instant — no approval needed.

### 3. Create your .env file

```
TFL_API_KEY=your_key_here
AIRFLOW_UID=50000
FERNET_KEY=ZmDfcTF7_60GrrY167zsiPd67pEvs0aGOv2oasOM1Pg=
DB_HOST=tfl-postgres
DB_NAME=tfl_db
DB_USER=postgres
DB_PASSWORD=postgres
DB_PORT=5432
```

### 4. Start the containers

```bash
docker-compose up -d
```

Give it about 90 seconds. Airflow is slow to boot on first run.

### 5. Fetch data and run the pipeline

The fetch script runs on Windows rather than inside Docker — see the Notes section for why.

```bash
python scripts/fetch_tfl.py
```

Open Airflow at http://localhost:8080 (login: `airflow` / `airflow`), find `tfl_pipeline`, and trigger it. The two tasks — transform and load — should both go green within a minute.

To automate the fetch step hourly on Windows:

```powershell
schtasks /create /tn "TFL Fetch" /tr "python C:\path\to\scripts\fetch_tfl.py" /sc hourly /f
```

### 6. Open Metabase

Go to http://localhost:3000. On first load it'll ask you to connect a database:

- Host: `tfl-postgres`
- Port: `5432`
- Database: `tfl_db`
- Username: `postgres`
- Password: `postgres`

Browse to the `tube_status` table and start building charts.

---

## What the data looks like

One row per tube line per fetch:

| Column | Example |
|---|---|
| line_name | Northern |
| status | Severe Delays |
| disruption_reason | Signal failure at Finchley Central |
| timestamp | 2026-05-09 16:00:00 |
| date | 2026-05-09 |
| hour | 16 |
| day_of_week | Saturday |
| is_disrupted | 1 |

---

## What I'd improve

- Fix the Docker networking so Airflow fetches directly from TFL — that removes the Windows Task Scheduler workaround entirely
- Add a dbt layer for data modelling between raw and processed
- Email alerts when a line has been disrupted for more than two hours
- Deploy to AWS or GCP so it runs without needing my laptop on

---

## Notes

Built on Windows with Docker Desktop. The biggest problem was Docker containers not being able to reach external URLs — a DNS issue inside the Airflow worker containers that I couldn't fully resolve. The workaround is running the fetch script on the host machine and letting Airflow handle only the transform and load steps. It works, but it's not how you'd do it properly.

TFL data is published under the Open Government Licence v3.0.
