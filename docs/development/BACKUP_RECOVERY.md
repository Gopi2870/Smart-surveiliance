# Backup and Recovery Procedures

## Database Backup
- **SQLite**: Copy `backend/sql_app.db` using `sqlite3 sql_app.db ".backup 'backup.db'"` while the service is idle or in WAL mode.
- **Schedule**: Daily automated snapshots stored off-host.

## Media & Reports
- Archive `backend/uploads/` and `backend/reports/` to object storage with lifecycle retention rules.

## Recovery
1. Stop the backend service.
2. Restore `sql_app.db` from the latest verified backup.
3. Restart the service and verify `/health`.
