# SPDX-FileCopyrightText: 2025 Thomas Vincent <thomasvincent@gmail.com>
# SPDX-License-Identifier: Apache-2.0
"""Tests for MySQL replication lag plugin."""

import ssl
from typing import Any
from unittest.mock import MagicMock, patch

import pytest

from nagios_plugins.base import Status
from nagios_plugins.plugins.check_mysql_replication_lag import CheckMySQLReplicationLag
from nagios_plugins.services.mysql import (
    ReplicationError,
    ReplicationStatus,
    _connect_kwargs,
    _evaluate,
    _status_rows,
    _tls_context,
    replication_lag_seconds,
)

_PLUGIN = "nagios_plugins.plugins.check_mysql_replication_lag.replication_lag_seconds"
_STATUS = "nagios_plugins.services.mysql.replication_lag_seconds"


def _channel(
    name: str | None = "ch1",
    lag: float | None = 0.0,
    io: str = "Yes",
    sql: str = "Yes",
) -> dict[str, Any]:
    status: dict[str, Any] = {
        "Replica_IO_Running": io,
        "Replica_SQL_Running": sql,
        "Seconds_Behind_Source": lag,
    }
    if name is not None:
        status["Channel_Name"] = name
    return status


def _pymysql(rows: list[tuple], columns: tuple[tuple[str, ...], ...]) -> MagicMock:
    module = MagicMock()
    cursor = module.connect.return_value.cursor.return_value.__enter__.return_value
    cursor.description = columns
    cursor.fetchall.return_value = rows
    return module


def test_mysql_ok_threshold() -> None:
    plugin = CheckMySQLReplicationLag()
    with patch(_PLUGIN, return_value=ReplicationStatus(3.7, "ch1", 1)):
        code = plugin.run(["--dsn", "root@localhost", "-w", "10", "-c", "20"])
    assert code == Status.OK.value


def test_mysql_warning_threshold() -> None:
    plugin = CheckMySQLReplicationLag()
    with patch(_PLUGIN, return_value=ReplicationStatus(15.0, "ch1", 1)):
        code = plugin.run(["--dsn", "root@localhost", "-w", "10", "-c", "20"])
    assert code == Status.WARNING.value


def test_mysql_critical_threshold() -> None:
    plugin = CheckMySQLReplicationLag()
    with patch(_PLUGIN, return_value=ReplicationStatus(30.0, "ch1", 1)):
        code = plugin.run(["--dsn", "root@localhost", "-w", "10", "-c", "20"])
    assert code == Status.CRITICAL.value


def test_mysql_worst_channel_drives_status(capsys: pytest.CaptureFixture[str]) -> None:
    # On a multi-source replica the lagging channel decides, and the output
    # names it so the operator knows which channel to inspect.
    with patch(_PLUGIN, return_value=ReplicationStatus(42.0, "ch2", 2)):
        code = CheckMySQLReplicationLag().run(["--dsn", "root@localhost", "-w", "10", "-c", "20"])
    assert code == Status.CRITICAL.value
    out = capsys.readouterr().out
    assert "replication_lag=42.0s" in out
    assert "channel=ch2" in out
    assert "channels=2" in out


def test_mysql_not_a_replica_is_warning(capsys: pytest.CaptureFixture[str]) -> None:
    with patch(_PLUGIN, return_value=None):
        code = CheckMySQLReplicationLag().run(["--dsn", "root@localhost", "-w", "10"])
    assert code == Status.WARNING.value
    out = capsys.readouterr().out
    assert out.startswith("WARNING - Server is not a replica")


def test_mysql_not_running_threads_is_critical(capsys: pytest.CaptureFixture[str]) -> None:
    with patch(
        _PLUGIN,
        side_effect=RuntimeError("replication not running (IO thread: No, SQL thread: Yes)"),
    ):
        code = CheckMySQLReplicationLag().run(["--dsn", "root@localhost"])
    assert code == Status.CRITICAL.value


def test_connection_error_returns_unknown(capsys: pytest.CaptureFixture[str]) -> None:
    with patch(
        _PLUGIN,
        side_effect=RuntimeError("mysql connection error: Connection refused"),
    ):
        code = CheckMySQLReplicationLag().run(["--dsn", "root@localhost"])
    assert code == Status.UNKNOWN.value
    assert capsys.readouterr().out.startswith("UNKNOWN - mysql connection error")


@pytest.mark.parametrize(
    ("dsn", "user", "password", "database"),
    [
        ("root@localhost", "root", None, None),
        ("monitor:p%40ss%2Fword@db.example.com:3307/checks", "monitor", "p@ss/word", "checks"),
        ("us%65r:100%25@localhost/my%20db", "user", "100%", "my db"),
        ("root:p+ss@localhost", "root", "p+ss", None),
    ],
)
def test_connect_kwargs_decodes_dsn_components(
    dsn: str, user: str, password: str | None, database: str | None
) -> None:
    kwargs = _connect_kwargs(dsn)
    assert kwargs["user"] == user
    assert kwargs.get("password") == password
    assert kwargs.get("database") == database


def test_connect_kwargs_rejects_unencoded_at_in_password() -> None:
    with pytest.raises(RuntimeError, match="invalid MySQL DSN"):
        _connect_kwargs("monitor:p@ss@localhost")


def test_connect_kwargs_supports_bracketed_ipv6_hosts() -> None:
    kwargs = _connect_kwargs("monitor@[2001:db8::1]:3306")
    assert kwargs["user"] == "monitor"
    assert kwargs["host"] == "2001:db8::1"
    assert kwargs["port"] == 3306


def test_missing_thread_state_is_unknown() -> None:
    # A partial status row must not be assumed healthy.
    with patch(
        _PLUGIN,
        side_effect=RuntimeError("replication status has no Replica_IO_Running thread state"),
    ):
        code = CheckMySQLReplicationLag().run(["--dsn", "root@localhost"])
    assert code == Status.UNKNOWN.value


def test_null_lag_is_unknown() -> None:
    # A NULL lag is not evidence that the replica is caught up.
    with patch(
        _PLUGIN,
        side_effect=RuntimeError("replication status has null Seconds_Behind_Source"),
    ):
        code = CheckMySQLReplicationLag().run(["--dsn", "root@localhost"])
    assert code == Status.UNKNOWN.value


def test_mysql_tls_arguments_are_forwarded() -> None:
    # The TLS flags must reach the service, otherwise they would silently do nothing.
    with patch(_PLUGIN, return_value=ReplicationStatus(1.0, "ch1", 1)) as lag:
        code = CheckMySQLReplicationLag().run(
            ["--dsn", "root@db", "--tls", "--ca-file", "/etc/ca.pem", "--channel", "ch1"]
        )
    assert code == Status.OK.value
    kwargs = lag.call_args.kwargs
    assert kwargs["tls"] is True
    assert kwargs["ca_file"] == "/etc/ca.pem"
    assert kwargs["channel"] == "ch1"


def test_evaluate_picks_the_worst_channel() -> None:
    status = _evaluate([_channel("ch1", 1.0), _channel("ch2", 30.0), _channel("ch3", 5.0)])
    assert status == ReplicationStatus(seconds=30.0, channel="ch2", channels=3)


def test_evaluate_catches_a_stopped_channel_beside_a_healthy_one() -> None:
    # A healthy channel must not hide the stopped one on a multi-source replica.
    statuses = [_channel("ch1", 1.0), _channel("ch2", 0.0, io="Connecting")]
    with pytest.raises(ReplicationError) as error:
        _evaluate(statuses)
    assert "'ch2'" in str(error.value)
    assert "IO thread: connecting" in str(error.value)


def test_evaluate_reports_every_stopped_channel() -> None:
    statuses = [_channel("ch1", 0.0, sql="No"), _channel("ch2", 0.0, sql="No")]
    with pytest.raises(ReplicationError) as error:
        _evaluate(statuses)
    assert "'ch1'" in str(error.value)
    assert "'ch2'" in str(error.value)


def test_evaluate_filters_by_channel() -> None:
    status = _evaluate([_channel("ch1", 30.0), _channel("ch2", 2.0)], channel="ch2")
    assert status == ReplicationStatus(seconds=2.0, channel="ch2", channels=1)


def test_evaluate_unknown_channel_is_an_error() -> None:
    statuses = [_channel("ch1", 1.0)]
    with pytest.raises(RuntimeError, match="not found"):
        _evaluate(statuses, channel="ch2")


def test_evaluate_handles_unnamed_single_channel() -> None:
    status = _evaluate([_channel(None, 4.0)])
    assert status == ReplicationStatus(seconds=4.0, channel=None, channels=1)


def test_evaluate_rejects_null_lag() -> None:
    with pytest.raises(RuntimeError, match="null Seconds_Behind_Source"):
        _evaluate([_channel("ch1", None)])


@pytest.mark.parametrize("missing", ["Replica_IO_Running", "Replica_SQL_Running"])
def test_evaluate_rejects_missing_thread_state(missing: str) -> None:
    status = {key: value for key, value in _channel("ch1", 1.0).items() if key != missing}
    with pytest.raises(RuntimeError, match="thread state") as error:
        _evaluate([status])
    assert "not running" not in str(error.value)


def test_evaluate_rejects_null_thread_state() -> None:
    status = _channel("ch1", 1.0)
    status["Replica_SQL_Running"] = None
    with pytest.raises(RuntimeError, match="thread state"):
        _evaluate([status])


def test_evaluate_no_rows_is_not_a_replica() -> None:
    assert _evaluate([]) is None


def test_status_rows_falls_back_to_the_legacy_statement() -> None:
    cursor = MagicMock()
    cursor.execute.side_effect = [RuntimeError("syntax error"), None]
    cursor.description = (
        ("Slave_IO_Running",),
        ("Slave_SQL_Running",),
        ("Seconds_Behind_Master",),
    )
    cursor.fetchall.return_value = [("Yes", "Yes", 1.0)]
    rows = _status_rows(cursor)
    assert rows == [
        {"Slave_IO_Running": "Yes", "Slave_SQL_Running": "Yes", "Seconds_Behind_Master": 1.0}
    ]
    assert [call.args[0] for call in cursor.execute.call_args_list] == [
        "SHOW REPLICA STATUS",
        "SHOW SLAVE STATUS",
    ]


def test_tls_context_verifies_by_default() -> None:
    context = _tls_context()
    assert context.check_hostname is True
    assert context.verify_mode == ssl.CERT_REQUIRED


def test_tls_context_uses_the_given_ca_file() -> None:
    with patch("ssl.create_default_context", return_value=MagicMock()) as factory:
        _tls_context(ca_file="/etc/ca.pem")
    factory.assert_called_once_with(cafile="/etc/ca.pem")


def test_tls_context_loads_client_certificate() -> None:
    with patch("ssl.create_default_context") as factory:
        _tls_context(client_cert="/etc/client.pem", client_key="/etc/client.key")
    factory.return_value.load_cert_chain.assert_called_once_with(
        "/etc/client.pem", "/etc/client.key"
    )


def test_tls_context_is_passed_to_pymysql() -> None:
    module = _pymysql(
        [("Yes", "Yes", 2.0)],
        (("Replica_IO_Running",), ("Replica_SQL_Running",), ("Seconds_Behind_Source",)),
    )
    context = MagicMock()
    with (
        patch.dict("sys.modules", {"pymysql": module}),
        patch("nagios_plugins.services.mysql._tls_context", return_value=context),
    ):
        result = replication_lag_seconds("root@db.example.com", tls=True, timeout=5)
    assert result == ReplicationStatus(seconds=2.0, channel=None, channels=1)
    kwargs = module.connect.call_args.kwargs
    assert kwargs["ssl"] is context
    assert kwargs["connect_timeout"] == 5
    assert kwargs["read_timeout"] == 5
    assert kwargs["write_timeout"] == 5


def test_plaintext_connection_sends_no_tls() -> None:
    # Without TLS flags the connection keeps working as before, unencrypted.
    module = _pymysql(
        [("Yes", "Yes", 1.0)],
        (("Replica_IO_Running",), ("Replica_SQL_Running",), ("Seconds_Behind_Source",)),
    )
    with patch.dict("sys.modules", {"pymysql": module}):
        replication_lag_seconds("root@db.example.com")
    assert "ssl" not in module.connect.call_args.kwargs


def test_replication_lag_reads_every_channel() -> None:
    module = _pymysql(
        [("ch1", "Yes", "Yes", 1.0), ("ch2", "Yes", "Yes", 60.0)],
        (
            ("Channel_Name",),
            ("Replica_IO_Running",),
            ("Replica_SQL_Running",),
            ("Seconds_Behind_Source",),
        ),
    )
    with patch.dict("sys.modules", {"pymysql": module}):
        result = replication_lag_seconds("root@db.example.com")
    assert result == ReplicationStatus(seconds=60.0, channel="ch2", channels=2)
