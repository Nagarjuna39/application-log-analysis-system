# Application Log Analysis & Error Detection System

A beginner-friendly application-support project. It ingests application log files, parses log events, detects repeated errors, provides summary endpoints, and lets a support engineer record a resolution.

## What this project demonstrates
- Log-file investigation and parsing
- ERROR / CRITICAL / WARNING classification
- Repeated-error detection using fingerprints
- REST API development and testing
- SQL-backed querying and filtering
- Incident resolution notes and basic operational reporting

## Requirements
- Python 3.10+
- pip
- Optional: SQL Server + Microsoft ODBC Driver 18 for SQL Server

## Run locally (SQLite default)
1. Open a terminal in this project folder.
2. Create and activate a virtual environment:
   - Windows: `py -m venv .venv` then `.venv\\Scripts\\activate`
   - macOS/Linux: `python3 -m venv .venv` then `source .venv/bin/activate`
3. Install dependencies: `pip install -r requirements.txt`
4. Start the API: `uvicorn app.main:app --reload`
5. Open `http://127.0.0.1:8000/docs`.

SQLite is the default so the project works without a SQL Server installation. The database file `log_analysis.db` is created automatically.

## Try the project
### Upload sample logs
In Swagger (`/docs`), use `POST /logs/upload` and upload `sample.log`.

Expected first upload: 9 valid log events inserted and 1 malformed line reported. (A repeat upload skips duplicate records for the same source filename and timestamp.)

### Explore endpoints
- `GET /health` — service health
- `GET /logs` — list log events
- `GET /logs?level=ERROR` — filter errors
- `GET /logs?service=database` — filter by service
- `GET /logs?resolved=false` — unresolved events
- `GET /logs/summary` — totals by level and service
- `GET /logs/errors` — ERROR and CRITICAL events
- `GET /logs/repeated?min_count=2` — repeated error patterns
- `PATCH /logs/{id}/resolve` — record a resolution

Example resolution request:
```json
{
  "resolution_note": "Verified database service connectivity and confirmed the application can connect successfully."
}
```

## SQL Server configuration (optional)
1. Install SQL Server and Microsoft ODBC Driver 18.
2. Create a database, for example `LogSupportDB`.
3. Set `DATABASE_URL` before starting the API. Example (replace placeholders):
```powershell
$env:DATABASE_URL='mssql+pyodbc://USERNAME:PASSWORD@SERVER/LogSupportDB?driver=ODBC+Driver+18+for+SQL+Server&TrustServerCertificate=yes'
uvicorn app.main:app --reload
```
For production, use environment variables or a secrets manager; do not commit credentials. The SQL Server DDL is in `sqlserver_schema.sql`.

## Log format supported
`YYYY-MM-DD HH:MM:SS LEVEL [service] message`

Levels: DEBUG, INFO, WARNING, ERROR, CRITICAL.

## Investigation workflow (practice scenario)
1. Upload `sample.log`.
2. Open `/logs/errors` and identify the database and authentication failures.
3. Open `/logs/repeated` and identify recurring errors.
4. Query `/logs?service=database` to inspect related events.
5. Reproduce the issue in a safe test environment; do not change production data based only on a log line.
6. After verifying the fix, use the resolve endpoint and write a factual resolution note.
7. Capture evidence, timestamps, impact, and escalation details in your case notes.

## Important limitations
This is a learning simulation. It does not connect to a real production server, restart services, verify actual customer impact, or prove a root cause automatically. A log message is evidence for investigation, not proof of root cause. Never expose secrets or personal data in uploaded logs.
