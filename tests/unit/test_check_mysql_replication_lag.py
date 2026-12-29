# SPDX-FileCopyrightText: 2025 Thomas Vincent <thomasvincent@gmail.com>
# SPDX-License-Identifier: Apache-2.0
"""Tests for MySQL replication lag plugin."""

from unittest.mock import MagicMock, patch

import pytest

from nagios_plugins.base import Status
from nagios_plugins.plugins.check_mysql_replication_lag import CheckMySQLReplicationLag


def test_mysql_ok_threshold() -> None:
    plugin = CheckMySQLReplicationLag()
    with patch(
        "nagios_plugins.plugins.check_mysql_replication_lag.replication_lag_seconds",
        return_value=3.7,
    ):
        code = plugin.run(["--dsn", "root@localhost", "-w", "10", "-c", "20"])
    assert code == Status.OK.value


def test_mysql_warning_threshold() -> None:
    plugin = CheckMySQLReplicationLag()
    with patch(
        "nagios_plugins.plugins.check_mysql_replication_lag.replication_lag_seconds",
        return_value=15.0,
    ):
        code = plugin.run(["--dsn", "root@localhost", "-w", "10", "-c", "20"])
    assert code == Status.WARNING.value


def test_mysql_critical_threshold() -> None:
    plugin = CheckMySQLReplicationLag()
    with patch(
        "nagios_plugins.plugins.check_mysql_replication_lag.replication_lag_seconds",
        return_value=30.0,
    ):
        code = plugin.run(["--dsn", "root@localhost", "-w", "10", "-c", "20"])
    assert code == Status.CRITICAL.value


def test_mysql_not_a_replica_is_warning(capsys: pytest.CaptureFixture[str]) -> None:
    with patch(
        "nagios_plugins.plugins.check_mysql_replication_lag.replication_lag_seconds",
        return_value=None,
    ):
        code = CheckMySQLReplicationLag().run(["--dsn", "root@localhost", "-w", "10"])
    assert code == Status.WARNING.value
    out = capsys.readouterr().out
    assert out.startswith("WARNING - Server is not a replica")


def test_mysql_not_running_threads_is_critical(capsys: pytest.CaptureFixture[str]) -> None:
    with patch(
        "nagios_plugins.plugins.check_mysql_replication_lag.replication_lag_seconds",
        side_effect=RuntimeError("replication not running (IO thread: No, SQL thread: Yes)"),
    ):
        code = CheckMySQLReplicationLag().run(["--dsn", "root@localhost"])
    assert code == Status.CRITICAL.value


def test_connection_error_returns_unknown(capsys: pytest.CaptureFixture[str]) -> None:
    with patch(
        "nagios_plugins.plugins.check_mysql_replication_lag.replication_lag_seconds",
        side_effect=RuntimeError("mysql connection error: Connection refused"),
    ):
        code = CheckMySQLReplicationLag().run(["--dsn", "root@localhost"])
    assert code == Status.UNKNOWN.value
    assert capsys.readouterr().out.startswith("UNKNOWN - mysql connection error")
