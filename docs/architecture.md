# Architecture

`mailpeek serve` starts FastAPI through an application factory. SQLAlchemy
creates the three tables on startup. Email records own zero or more links and
events. Random UUIDs identify the public endpoints. Event timestamps are Unix
milliseconds stored as big integers and presented as UTC ISO 8601.

The admin's signed session contains authorization and CSRF state. JSON writes
use an X-CSRF-Token header. The separately configured extension bearer token
authorizes only the email creation endpoint. Tracking requests are untrusted
signals. Rate-limit counters live in memory and reset on restart. Uvicorn ignores
forwarded IP headers, so requests behind a reverse proxy share the proxy's limit
unless you deploy a trusted-edge design. Run one instance for SQLite.

The HTML dashboard consumes the same aggregate function as the API. A tracked
copy has one declared recipient, so unique opens are 0 or 1 per copy. Repeat
fetches are retained in the timeline. Notification delivery is best effort
after the response and has no retry queue. The dashboard shows up to 250 recent
events per copy and CSV includes all recorded events.

Back up the database and keep the same PUBLIC_URL to preserve old links.
SQLite volume snapshots should use a consistent backup. PostgreSQL uses the
psycopg driver from the optional postgres dependency.
