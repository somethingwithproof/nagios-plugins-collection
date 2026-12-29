# SPDX-FileCopyrightText: 2025 Thomas Vincent <thomasvincent@gmail.com>
# SPDX-License-Identifier: Apache-2.0
"""Read MySQL replication lag from a replica server."""

from __future__ import annotations

from nagios_plugins.redaction import register_secret


def replication_lag_seconds(dsn: str, timeout: int = 10) -> float | None:
    """Return replication lag in seconds, or None when no source is configured.
    
    CRITICAL if replication threads are not running.
    """
    register_secret(dsn)
    try:
        import pymysql  # type: ignore
    except Exception as e:  # pragma: no cover
        raise RuntimeError("pymysql extra not installed") from e

    try:
        conn = pymysql.connect(
            user=dsn.split("@")[0].split(":")[-1] if "@" in dsn else None,
            host=dsn.split("@")[-1].split("/")[0] if "@" in dsn else None,
            connect_timeout=timeout,
        )
        with conn.cursor() as cur:
            # Try SHOW REPLICA STATUS first (MySQL 8.0+), fall back to SHOW SLAVE STATUS
            try:
                cur.execute("SHOW REPLICA STATUS")
            except Exception:
                cur.execute("SHOW SLAVE STATUS")
            row = cur.fetchone()
            if not row:
                return None
            
            # Check if this is actually a replica
            Source_Host = row[0]
            Seconds_Behind_Source = row[9]
            
            if not Source_Host:
                raise RuntimeError("Server is not configured as a replica")
            
            # Check if IO and SQL threads are running
            Slave_IO_Running = row[7]
            Slave_SQL_Running = row[8]
            
            if Slave_IO_Running.lower() != "yes":
                raise RuntimeError(f"IO thread not running ({Slave_IO_Running})")
            if Slave_SQL_Running.lower() != "yes":
                raise RuntimeError(f"SQL thread not running ({Slave_SQL_Running})")
            
            return 0.0 if Seconds_Behind_Source is None else float(Seconds_Behind_Source)
    except Exception as e:  # pragma: no cover
        raise RuntimeError(f"MySQL error: {e}") from e
finally:
    if "conn" in locals():
        conn.close()
