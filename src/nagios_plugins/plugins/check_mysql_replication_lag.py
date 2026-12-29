#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2025 Thomas Vincent <thomasvincent@gmail.com>
# SPDX-License-Identifier: Apache-2.0
"""Monitor MySQL replication lag in seconds."""

from __future__ import annotations

import argparse

from nagios_plugins.base import CheckResult, NagiosPlugin, Status, threshold_check
from nagios_plugins.services.mysql import replication_lag_seconds


class CheckMySQLReplicationLag(NagiosPlugin):
    """Monitor MySQL replication lag in seconds."""

    def __init__(self) -> None:
        """Register the monitoring endpoint and alert arguments."""
        super().__init__()
        self.parser.add_secret_argument(
            "--dsn", env="CHECK_MYSQL_DSN", help="MySQL DSN (user@host/db)", required=True
        )

    def check(self, args: argparse.Namespace) -> CheckResult:
        """Evaluate the configured check and return status and performance data."""
        try:
            lag = replication_lag_seconds(args.dsn, timeout=args.timeout)
        except RuntimeError as e:
            msg = str(e)
            status = Status.UNKNOWN if "error" in msg.lower() else Status.CRITICAL
            return CheckResult(status, msg)
        if lag is None:
            return CheckResult(Status.CRITICAL, "Server is not a replica")
        status = threshold_check(lag, args.warning, args.critical)
        return CheckResult(
            status, f"replication_lag={lag:.1f}s", metrics={"lag_seconds": round(lag, 1)}
        )


def main() -> int:
    """Run the installed command and return its Nagios status code."""
    return CheckMySQLReplicationLag().run()


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
