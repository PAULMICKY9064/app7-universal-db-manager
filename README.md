# APP 7: Universal Database Manager, Analyst, Repair & Reminder System

Local-first personal database control centre for MySQL, MariaDB, and PostgreSQL.

## Features (Prototype)
- Connect to local or remote MySQL / MariaDB / PostgreSQL
- Browse tables and run SELECT queries
- Basic data quality checks (duplicates, missing values, orphans)
- Safe change workflow: preview → backup reminder → confirm → execute in transaction → log
- Local SQLite store for connection profiles and audit log
- Export results to CSV

## Safety Principles
- No automatic destructive changes
- Explicit user approval required
- Audit log of every approved action
- Designed to work alongside DBeaver / HeidiSQL

## Quick Start

1. Install Python 3.10+
2. Clone this repo
3. `pip install -r requirements.txt`
4. `streamlit run app.py`
5. Open the local URL shown in the terminal

## Recommended Companion Tools
- DBeaver Community (full GUI client)
- Native `mysqldump` / `pg_dump` for real backups
- Windows Task Scheduler for scheduled backups

## Next Steps
- Add more quality checks
- Integrate file export with APP 6
- Optional PowerSync / ElectricSQL local-first sync layer
