#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2025 Thomas Vincent <thomasvincent@gmail.com>
# SPDX-License-Identifier: Apache-2.0
"""Monitor MySQL/MariaDB replication lag in seconds."""

from __future__ import annotations

import argparse

from nagios_plugins.base import CheckResult, NagiosPlugin, Status, threshold_check
from nagios_plugins.services.http import add_tls_arguments
from nagios_plugins.services.mysql import ReplicationError, replication_lag_seconds


class CheckMySQLReplicationLag(NagiosPlugin):
    """Monitor MySQL/MariaDB replication lag in seconds."""

    def __init__(self) -> None:
        """Register the monitoring endpoint and TLS arguments."""
        super().__init__()
        self.parser.add_secret_argument(
            "--dsn",
            env="CHECK_MYSQL_DSN",
            help="MySQL DSN (user[:pass]@host[:port][/db]); percent-encode @, / or %% in credentials",
            required=True,
        )
        self.parser.add_argument(
            "--channel",
            metavar="NAME",
            help="Check only this replication channel (default: the worst of every channel)",
        )
        self.parser.add_argument(
            "--tls",
            action="store_true",
            help="Connect with TLS, verified against the default CA store",
        )
        add_tls_arguments(self.parser, insecure=False, client_cert=True)

    def check(self, args: argparse.Namespace) -> CheckResult:
        """Evaluate the configured check and return status and performance data."""
        try:
            replication = replication_lag_seconds(
                args.dsn,
                timeout=args.timeout,
                tls=args.tls,
                ca_file=args.ca_file,
                client_cert=args.client_cert,
                client_key=args.client_key,
                channel=args.channel,
            )
        except ReplicationError as e:
            return CheckResult(Status.CRITICAL, str(e))
        except RuntimeError as e:
            msg = str(e).lower()
            if "not running" in msg:
                return CheckResult(Status.CRITICAL, str(e))
            return CheckResult(Status.UNKNOWN, str(e))
        if replication is None:
            return CheckResult(Status.WARNING, "Server is not a replica")
        status = threshold_check(replication.seconds, args.warning, args.critical)
        text = f"replication_lag={replication.seconds:.1f}s"
        if replication.channel is not None:
            text += f" channel={replication.channel}"
        if replication.channels > 1:
            text += f" channels={replication.channels}"
        return CheckResult(status, text, metrics={"lag_seconds": round(replication.seconds, 1)})


def main() -> int:
    """Run the installed command and return its Nagios status code."""
    return CheckMySQLReplicationLag().run()


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
