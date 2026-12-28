#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Thomas Vincent <thomasvincent@gmail.com>
# SPDX-License-Identifier: Apache-2.0
"""Monitor the message backlog and consumers of a RabbitMQ queue.

The check reads one queue from the RabbitMQ management API and reports the
backlog as perfdata. By default ``-w``/``-c`` apply to the ready messages, the
count a worker will pick up next; ``--threshold-total`` applies them to ready
plus unacknowledged messages instead. A missing queue is UNKNOWN: the check
cannot tell a typo from a queue that has not been declared yet, and neither is
a measurement of the broker's health.
"""

from __future__ import annotations

import argparse
from typing import Any
from urllib.parse import quote

import httpx

from nagios_plugins.base import (
    CheckResult,
    NagiosPlugin,
    PerfData,
    Status,
    most_severe,
    threshold_check,
)
from nagios_plugins.services import http

#: The management API answers these when the credentials are missing or wrong.
_AUTH_STATUSES = frozenset({401, 403})


class CheckRabbitmqQueue(NagiosPlugin):
    """Report ready, unacknowledged and consumer counts for a RabbitMQ queue."""

    threshold_metric = "ready messages, or ready plus unacked with --threshold-total"

    def __init__(self) -> None:
        """Register the management API target and alert arguments."""
        super().__init__()
        self.parser.add_argument("--url", required=True, help="RabbitMQ management API base URL")
        self.parser.add_argument("--vhost", default="/", help="virtual host (default: /)")
        self.parser.add_argument("--queue", required=True, help="queue name")
        self.parser.add_argument(
            "--min-consumers",
            type=_count,
            help="report CRITICAL when fewer consumers than this are attached",
        )
        self.parser.add_argument(
            "--threshold-total",
            action="store_true",
            help="apply -w/-c to ready plus unacked instead of ready",
        )
        http.add_http_arguments(self.parser, env_prefix="CHECK_RABBITMQ_QUEUE")

    def check(self, args: argparse.Namespace) -> CheckResult:
        """Read one queue and threshold its backlog."""
        try:
            with http.client(args) as client:
                response = client.get(queue_url(args.url, args.vhost, args.queue))
        except httpx.HTTPError as e:
            return CheckResult(Status.CRITICAL, f"HTTP error: {http.describe_error(e)}")
        if response.status_code == 404:
            return CheckResult(
                Status.UNKNOWN, f"queue {args.vhost}/{args.queue} not found (HTTP 404)"
            )
        if response.status_code in _AUTH_STATUSES:
            # The reason, never the credentials that were sent.
            return CheckResult(
                Status.CRITICAL,
                f"management API rejected the credentials (HTTP {response.status_code})",
            )
        if response.status_code >= 400:
            return CheckResult(
                Status.CRITICAL, f"management API returned HTTP {response.status_code}"
            )
        try:
            document = response.json()
        except ValueError:
            return CheckResult(Status.UNKNOWN, "management API returned unreadable JSON")
        if not isinstance(document, dict):
            return CheckResult(Status.UNKNOWN, "management API returned an unexpected document")
        try:
            ready = _count_field(document, "messages_ready")
            unacked = _count_field(document, "messages_unacknowledged")
            consumers = _count_field(document, "consumers")
        except ValueError as e:
            return CheckResult(Status.UNKNOWN, str(e))
        total = ready + unacked
        measured = total if args.threshold_total else ready
        status = threshold_check(measured, args.warning, args.critical)
        shortage = ""
        if args.min_consumers is not None and consumers < args.min_consumers:
            status = most_severe(status, Status.CRITICAL)
            shortage = f" below --min-consumers {args.min_consumers}"
        metrics: dict[str, Any] = {
            "unacked": PerfData(unacked),
            "consumers": PerfData(consumers),
        }
        if args.threshold_total:
            metrics = {"ready": PerfData(ready), **metrics}
            metrics["total"] = PerfData(total, warning=args.warning, critical=args.critical)
        else:
            metrics = {
                "ready": PerfData(ready, warning=args.warning, critical=args.critical),
                **metrics,
            }
        message = f"ready={ready} unacked={unacked} consumers={consumers} total={total}{shortage}"
        return CheckResult(status, message, metrics=metrics)


def queue_url(base: str, vhost: str, queue: str) -> str:
    """Build the management API URL of one queue, encoding each name as a segment.

    The default virtual host is ``/``, which the API expects as ``%2F``.
    """
    return f"{base.rstrip('/')}/api/queues/{quote(vhost, safe='')}/{quote(queue, safe='')}"


def _count_field(document: dict[str, Any], name: str) -> int:
    """Return one non-negative count from the API document.

    Raises:
        ValueError: If the field is absent or is not a whole number.
    """
    value = document.get(name)
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"management API document has no usable {name}")
    if value < 0:
        raise ValueError(f"management API document reports a negative {name}")
    return value


def _count(text: str) -> int:
    """Parse a non-negative whole number for an option.

    Raises:
        argparse.ArgumentTypeError: If ``text`` is not a non-negative integer.
    """
    try:
        value = int(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"expected a whole number, got {text!r}") from None
    if value < 0:
        raise argparse.ArgumentTypeError(f"expected a whole number of at least 0, got {value}")
    return value


def main() -> int:
    """Run the installed command and return its Nagios status code."""
    return CheckRabbitmqQueue().run()


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
