# SPDX-FileCopyrightText: 2025 Thomas Vincent <thomasvincent@gmail.com>
# SPDX-License-Identifier: Apache-2.0
"""Read MySQL/MariaDB replication lag from a replica server."""

from __future__ import annotations

import re

from nagios_plugins.redaction import register_secret

_DSN_RE = re.compile(
    r"^(?:(?P<user>[^:@/]+)(?::(?P<password>[^@/]*))?@)?"
    r"(?P<host>[^:/@]+)(?::(?P<port>\d+))?(?:/(?P<database>[^/]*))?$"
)


class ReplicationError(RuntimeError):
    """The server is a replica, but its replication threads are not running."""


def _connect_kwargs(dsn: str) -> dict:
    """Parse ``user[:password]@host[:port][/db]`` into pymysql connect kwargs."""
    match = _DSN_RE.match(dsn)
    if not match:
        raise RuntimeError(f"invalid MySQL DSN: {dsn!r}")
    parts = match.groupdict()
    kwargs: dict = {"user": parts["user"], "host": parts["host"]}
    if parts["password"] is not None:
        kwargs["password"] = parts["password"]
    if parts["port"]:
        kwargs["port"] = int(parts["port"])
    if parts["database"]:
        kwargs["database"] = parts["database"]
    return kwargs


def replication_lag_seconds(dsn: str, timeout: int = 10) -> float | None:
    """Return Seconds_Behind_Source for the replica, or None when the server is not a replica.

    Raises:
        ReplicationError: The server is a replica but its IO/SQL threads are
            not running.
        RuntimeError: Connection or configuration problems (pymysql missing,
            invalid DSN, connection refused, unknown status columns).
    """
    register_secret(dsn)
    try:
        import pymysql  # type: ignore
    except Exception as e:  # pragma: no cover
        raise RuntimeError("pymysql extra not installed") from e

    try:
        conn = pymysql.connect(connect_timeout=timeout, **_connect_kwargs(dsn))
    except Exception as e:
        raise RuntimeError(f"mysql connection error: {e}") from e
    try:
        with conn.cursor() as cur:
            # MySQL 8.0.22+/MariaDB 10.5+ renamed the statement; older
            # servers still accept SHOW SLAVE STATUS.
            try:
                cur.execute("SHOW REPLICA STATUS")
            except Exception:
                cur.execute("SHOW SLAVE STATUS")
            row = cur.fetchone()
            if row is None:
                return None
            columns = [column[0] for column in cur.description]

            def _column(*names: str) -> int | None:
                for name in names:
                    if name in columns:
                        return columns.index(name)
                return None

            index_io = _column("Replica_IO_Running", "Slave_IO_Running")
            index_sql = _column("Replica_SQL_Running", "Slave_SQL_Running")
            index_behind = _column("Seconds_Behind_Source", "Seconds_Behind_Master")

            io = str(row[index_io]).lower() if index_io is not None else "yes"
            sql = str(row[index_sql]).lower() if index_sql is not None else "yes"
            if io != "yes" or sql != "yes":
                raise ReplicationError(
                    f"replication not running (IO thread: {io}, SQL thread: {sql})"
                )
            if index_behind is None:
                raise RuntimeError("replication status has no Seconds_Behind column")
            behind = row[index_behind]
            return 0.0 if behind is None else float(behind)
    finally:
        conn.close()
