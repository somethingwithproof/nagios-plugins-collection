#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2025 Thomas Vincent <thomasvincent@gmail.com>
# SPDX-License-Identifier: Apache-2.0
"""Monitor MySQL/MariaDB replication lag in seconds."""

from __future__ import annotations

import argparse

from nagios_plugins.base import CheckResult, NagiosPlugin, Status, threshold_check
from nagios_plugins.services.mysql import ReplicationError, replication_lag_seconds


class CheckMySQLReplicationLag(NagiosPlugin):
    """Monitor MySQL/MariaDB replication lag in seconds."""

    def __init__(self) -> None:
        super().__init__()
        self.parser.add_secret_argument(
            "--dsn", env="CHECK_MYSQL_DSN", help="MySQL DSN (user[:pass]@host)", required=True
        )

    def check(self, args: argparse.Namespace) -> CheckResult:
        try:
            lag = replication_lag_seconds(args.dsn, timeout=args.timeout)
        except ReplicationError as e:
            return CheckResult(Status.CRITICAL, str(e))
        except RuntimeError as e:
            msg = str(e).lower()
            if "not running" in msg:
                return CheckResult(Status.CRITICAL, str(e))
            return CheckResult(Status.UNKNOWN, str(e))
        if lag is None:
            return CheckResult(Status.WARNING, "Server is not a replica")
        status = threshold_check(lag, args.warning, args.critical)
        return CheckResult(
            status, f"replication_lag={lag:.1f}s", metrics={"lag_seconds": round(lag, 1)}
        )


def main() -> int:
    return CheckMySQLReplicationLag().run()


if __name__ == "__main__":
    raise SystemExit(main())
