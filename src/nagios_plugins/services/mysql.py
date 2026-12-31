# SPDX-FileCopyrightText: 2025 Thomas Vincent <thomasvincent@gmail.com>
# SPDX-License-Identifier: Apache-2.0
"""Read MySQL/MariaDB replication lag from a replica server."""

from __future__ import annotations

import re
import ssl
from dataclasses import dataclass
from typing import Any
from urllib.parse import unquote

from nagios_plugins.redaction import register_secret

_DSN_RE = re.compile(
    r"^(?:(?P<user>[^:@/]+)(?::(?P<password>[^@/]*))?@)?"
    r"(?P<host>\[[^\]]+\]|[^:/@]+)(?::(?P<port>\d+))?(?:/(?P<database>[^/]*))?$"
)


class ReplicationError(RuntimeError):
    """The server is a replica, but a replication thread is not running."""


@dataclass(frozen=True)
class ReplicationStatus:
    """The worst replication channel of a replica.

    Attributes:
        seconds: Seconds_Behind_Source of the channel that lags the most.
        channel: Name of that channel, None for an unnamed single channel.
        channels: How many replication channels were evaluated.
    """

    seconds: float
    channel: str | None
    channels: int


def _connect_kwargs(dsn: str) -> dict:
    """Parse ``user[:password]@host[:port][/db]`` into pymysql connect kwargs.

    Percent-encoded user, password and database components are decoded, so
    characters such as ``@``, ``/`` and ``%`` can be used in credentials.
    """
    match = _DSN_RE.match(dsn)
    if not match:
        raise RuntimeError(f"invalid MySQL DSN: {dsn!r}")
    parts = match.groupdict()
    user = parts["user"]
    host = parts["host"].removeprefix("[").removesuffix("]")
    kwargs: dict = {
        "user": unquote(user) if user is not None else None,
        "host": host,
    }
    if parts["password"] is not None:
        kwargs["password"] = unquote(parts["password"])
    if parts["port"]:
        kwargs["port"] = int(parts["port"])
    if parts["database"]:
        kwargs["database"] = unquote(parts["database"])
    return kwargs


def _tls_context(
    ca_file: str | None = None,
    client_cert: str | None = None,
    client_key: str | None = None,
) -> ssl.SSLContext:
    """Build the TLS context of the connection, always verifying the server.

    The certificate chain and the host name are verified against ``ca_file``
    or the default CA store, so a remote check is never downgraded to an
    unverified session.
    """
    context = ssl.create_default_context(cafile=ca_file)
    if client_cert:
        context.load_cert_chain(client_cert, client_key)
    return context


def _status_rows(cur: Any) -> list[dict]:
    """Return one mapping per replication channel, using the newer or the older statement."""
    error: Exception | None = None
    # MySQL 8.0.22+/MariaDB 10.5+ renamed the statement; older servers still
    # accept SHOW SLAVE STATUS. An empty result means the server is no replica.
    for statement in ("SHOW REPLICA STATUS", "SHOW SLAVE STATUS"):
        try:
            cur.execute(statement)
        except Exception as e:
            error = e
            continue
        columns = [column[0] for column in cur.description or ()]
        return [dict(zip(columns, row, strict=False)) for row in cur.fetchall() or ()]
    raise RuntimeError(f"replication status is not available: {error}")


def _channel_name(status: dict) -> str | None:
    """Return the channel of a status row, which MariaDB names Connection_name."""
    for name in ("Channel_Name", "Connection_name"):
        if name in status:
            value = status[name]
            return None if value is None else str(value)
    return None


def _thread_state(status: dict, *names: str) -> str:
    """Return the lower-cased state of a replication thread, rejecting missing states."""
    for name in names:
        if name in status:
            value = status[name]
            if value is None or not str(value).strip():
                raise RuntimeError(f"replication status has no {name} thread state")
            return str(value).strip().lower()
    raise RuntimeError(f"replication status has no {names[0]} thread state")


def _lag_seconds(status: dict) -> float:
    """Return Seconds_Behind_Source of a channel, rejecting a NULL measurement."""
    for name in ("Seconds_Behind_Source", "Seconds_Behind_Master"):
        if name in status:
            value = status[name]
            if value is None:
                raise RuntimeError("replication status has null Seconds_Behind_Source")
            return float(value)
    raise RuntimeError("replication status has no Seconds_Behind column")


def _evaluate(statuses: list[dict], channel: str | None = None) -> ReplicationStatus | None:
    """Reduce the status of every channel to the one that lags the most.

    Every channel is evaluated, so a healthy channel cannot hide a stopped or
    lagging one on a multi-source replica.

    Args:
        statuses: One status mapping per replication channel.
        channel: Check only this channel instead of every one.

    Raises:
        ReplicationError: A selected channel has a replication thread that is
            not running.
        RuntimeError: ``channel`` was requested but the replica has no such
            channel, a status row does not report a thread state, or its lag
            sample is NULL.
    """
    if channel is not None:
        statuses = [status for status in statuses if _channel_name(status) == channel]
        if not statuses:
            raise RuntimeError(f"replication channel {channel!r} not found")
    if not statuses:
        return None

    stopped = []
    worst: tuple[float, str | None] | None = None
    for status in statuses:
        name = _channel_name(status)
        io = _thread_state(status, "Replica_IO_Running", "Slave_IO_Running")
        sql = _thread_state(status, "Replica_SQL_Running", "Slave_SQL_Running")
        if io != "yes" or sql != "yes":
            stopped.append(f"channel {name!r}: IO thread: {io}, SQL thread: {sql}")
            continue
        seconds = _lag_seconds(status)
        if worst is None or seconds > worst[0]:
            worst = (seconds, name)
    if stopped:
        raise ReplicationError("replication not running (" + "; ".join(stopped) + ")")
    if worst is None:
        raise ReplicationError("replication not running")
    return ReplicationStatus(seconds=worst[0], channel=worst[1], channels=len(statuses))


def replication_lag_seconds(
    dsn: str,
    timeout: int = 10,
    *,
    tls: bool = False,
    ca_file: str | None = None,
    client_cert: str | None = None,
    client_key: str | None = None,
    channel: str | None = None,
) -> ReplicationStatus | None:
    """Return the worst channel lag of the replica, or None when it is not a replica.

    TLS is used when ``tls``, ``ca_file`` or ``client_cert`` asks for it, and
    the certificate chain and host name are always verified.

    Args:
        dsn: ``user[:password]@host[:port][/database]`` of the replica.
        timeout: Connect, read and write timeout in seconds.
        tls: Connect with TLS and the default CA store.
        ca_file: PEM CA bundle to verify the server against.
        client_cert: PEM client certificate for mutual TLS.
        client_key: PEM private key of ``client_cert``, when it is not in it.
        channel: Check only this replication channel.

    Returns:
        The status of the worst channel, None when the server is not a replica.

    Raises:
        ReplicationError: The server is a replica but a channel's replication
            threads are not running.
        RuntimeError: Connection or configuration problems (pymysql missing,
            invalid DSN, connection refused, unknown status columns, NULL lag).
    """
    register_secret(dsn)
    try:
        import pymysql  # type: ignore
    except Exception as e:  # pragma: no cover
        raise RuntimeError("pymysql extra not installed") from e

    kwargs = _connect_kwargs(dsn)
    if tls or ca_file or client_cert:
        kwargs["ssl"] = _tls_context(ca_file, client_cert, client_key)
    try:
        conn = pymysql.connect(
            connect_timeout=timeout,
            read_timeout=timeout,
            write_timeout=timeout,
            **kwargs,
        )
    except Exception as e:
        raise RuntimeError(f"mysql connection error: {e}") from e
    try:
        with conn.cursor() as cur:
            return _evaluate(_status_rows(cur), channel)
    finally:
        conn.close()
