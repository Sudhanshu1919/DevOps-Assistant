# Database connection pool exhausted

**Signals:** too many clients already, remaining connection slots are reserved, connection pool exhausted, timeout acquiring connection, postgres

## Check
- `SELECT state, count(*) FROM pg_stat_activity GROUP BY state;`
- Pool size multiplied by replicas, against `max_connections`

## Fix
- Close leaked sessions, lower the pool size per replica, or add PgBouncer.
