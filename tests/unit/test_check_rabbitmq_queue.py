# SPDX-FileCopyrightText: 2026 Thomas Vincent <thomasvincent@gmail.com>
# SPDX-License-Identifier: Apache-2.0
"""Tests for the RabbitMQ queue depth plugin."""

import httpx
import pytest

from nagios_plugins.base import Status
from nagios_plugins.plugins.check_rabbitmq_queue import CheckRabbitmqQueue
from tests.fakes import FakeHttpBackend

THRESHOLDS = ["-w", "10", "-c", "20"]
PASSWORD = "s3cr3t-Rabbit"


def _queue(**overrides: object) -> dict[str, object]:
    """A management API document for a healthy queue, with fields replaced."""
    document: dict[str, object] = {
        "messages_ready": 3,
        "messages_unacknowledged": 0,
        "consumers": 2,
    }
    document.update(overrides)
    return document


def _run(backend: FakeHttpBackend, document: object, *args: str) -> int:
    backend.reply(httpx.Response(200, json=document))
    return CheckRabbitmqQueue().run(["--url", "http://rabbit:15672", "--queue", "jobs", *args])


@pytest.mark.parametrize(
    "ready,expected",
    [(0, Status.OK), (10, Status.OK), (11, Status.WARNING), (21, Status.CRITICAL)],
)
def test_ready_messages_are_thresholded(
    http_backend: FakeHttpBackend, ready: int, expected: Status
) -> None:
    """Ready messages are the default measurement, in Nagios range semantics."""
    assert _run(http_backend, _queue(messages_ready=ready), *THRESHOLDS) == expected.value


def test_unacked_messages_are_reported_but_not_thresholded_by_default(
    http_backend: FakeHttpBackend,
) -> None:
    """A worker holding deliveries is not a backlog until --threshold-total is asked for."""
    document = _queue(messages_ready=1, messages_unacknowledged=100)
    assert _run(http_backend, document, *THRESHOLDS) == Status.OK.value


def test_threshold_total_counts_ready_and_unacked(http_backend: FakeHttpBackend) -> None:
    """--threshold-total measures the whole queue rather than its ready part."""
    document = _queue(messages_ready=1, messages_unacknowledged=25)
    code = _run(http_backend, document, "--threshold-total", *THRESHOLDS)
    assert code == Status.CRITICAL.value


def test_perfdata_reports_every_count(http_backend: FakeHttpBackend, capsys) -> None:
    """Backlog, deliveries and consumers are all perfdata, per the issue."""
    _run(http_backend, _queue(messages_ready=4, messages_unacknowledged=1, consumers=3), "-c", "50")
    out = capsys.readouterr().out
    assert "ready=4;" in out
    assert "unacked=1" in out
    assert "consumers=3" in out
    assert "total=5" in out


def test_threshold_appears_on_the_measured_metric(http_backend: FakeHttpBackend, capsys) -> None:
    """Perfdata repeats -w/-c so graphing tools can draw the threshold."""
    _run(http_backend, _queue(), *THRESHOLDS)
    out = capsys.readouterr().out
    assert "ready=3;10;20" in out
    assert "consumers=2" in out


def test_no_consumers_alerts(http_backend: FakeHttpBackend) -> None:
    """A queue nobody consumes grows forever, which is CRITICAL, not a warning."""
    code = _run(http_backend, _queue(consumers=0), "--min-consumers", "1", "-c", "1000")
    assert code == Status.CRITICAL.value


def test_enough_consumers_passes(http_backend: FakeHttpBackend) -> None:
    """--min-consumers is a floor: meeting it changes nothing."""
    assert _run(http_backend, _queue(consumers=2), "--min-consumers", "2") == Status.OK.value


def test_missing_queue_is_unknown(http_backend: FakeHttpBackend, capsys) -> None:
    """A 404 cannot be told apart from a typo, so it is not a queue measurement."""
    http_backend.reply(httpx.Response(404, json={"error": "Object Not Found"}))
    code = CheckRabbitmqQueue().run(["--url", "http://rabbit:15672", "--queue", "nope"])
    assert code == Status.UNKNOWN.value
    assert "not found" in capsys.readouterr().out


def test_auth_failure_is_critical_and_hides_credentials(
    http_backend: FakeHttpBackend, capsys
) -> None:
    """The reason is reported; the password that was sent is not."""
    http_backend.reply(httpx.Response(401, json={"error": "not_authorised"}))
    code = CheckRabbitmqQueue().run(
        [
            "--url",
            "http://rabbit:15672",
            "--queue",
            "jobs",
            "--username",
            "monitor",
            "--password",
            PASSWORD,
        ]
    )
    captured = capsys.readouterr()
    assert code == Status.CRITICAL.value
    assert "rejected the credentials" in captured.out
    assert PASSWORD not in captured.out
    assert PASSWORD not in captured.err


def test_server_error_is_critical(http_backend: FakeHttpBackend) -> None:
    """A broken management API is an outage the check can see."""
    http_backend.reply(httpx.Response(500, text="boom"))
    code = CheckRabbitmqQueue().run(["--url", "http://rabbit:15672", "--queue", "jobs"])
    assert code == Status.CRITICAL.value


@pytest.mark.parametrize(
    "body",
    [b"", b'{"messages_ready": ', b"[]", b'"ok"'],
    ids=["empty", "truncated", "array", "string"],
)
def test_unreadable_document_is_unknown(http_backend: FakeHttpBackend, body: bytes) -> None:
    """Data the check cannot parse is missing data: never OK."""
    http_backend.reply(httpx.Response(200, content=body))
    code = CheckRabbitmqQueue().run(["--url", "http://rabbit:15672", "--queue", "jobs"])
    assert code == Status.UNKNOWN.value


@pytest.mark.parametrize(
    "document",
    [
        {"messages_unacknowledged": 0, "consumers": 1},
        {"messages_ready": "many", "messages_unacknowledged": 0, "consumers": 1},
        {"messages_ready": 1, "messages_unacknowledged": 0},
        {"messages_ready": -1, "messages_unacknowledged": 0, "consumers": 1},
    ],
    ids=["missing", "not-a-number", "missing-consumers", "negative"],
)
def test_incomplete_document_is_unknown(
    http_backend: FakeHttpBackend, document: dict[str, object]
) -> None:
    """Counts are only useful when the document really carries them."""
    assert _run(http_backend, document) == Status.UNKNOWN.value


def test_default_vhost_is_encoded(http_backend: FakeHttpBackend) -> None:
    """The default virtual host is ``/`` in the API path, which URL-encodes to %2F."""
    _run(http_backend, _queue())
    (request,) = http_backend.requests
    assert request.url.raw_path.split(b"?")[0] == b"/api/queues/%2F/jobs"


def test_vhost_and_queue_are_separate_segments(http_backend: FakeHttpBackend) -> None:
    """A queue name with a slash stays one segment instead of rewriting the path."""
    backend_document = _queue()
    http_backend.reply(httpx.Response(200, json=backend_document))
    code = CheckRabbitmqQueue().run(
        ["--url", "http://rabbit:15672/", "--vhost", "prod/payments", "--queue", "orders.v2"]
    )
    assert code == Status.OK.value
    (request,) = http_backend.requests
    assert request.url.raw_path.split(b"?")[0] == b"/api/queues/prod%2Fpayments/orders.v2"


def test_timeout_is_not_ok(http_backend: FakeHttpBackend) -> None:
    """A management API that never answers must not report a healthy queue."""

    def raise_timeout(request: httpx.Request) -> httpx.Response:
        raise httpx.ReadTimeout("timed out", request=request)

    http_backend.respond = raise_timeout
    code = CheckRabbitmqQueue().run(["--url", "http://rabbit:15672", "--queue", "jobs"])
    assert code != Status.OK.value


def test_min_consumers_rejects_negative(http_backend: FakeHttpBackend) -> None:
    """A negative floor is a typo in the monitoring config, so parsing rejects it."""
    http_backend.reply(httpx.Response(200, json=_queue()))
    with pytest.raises(SystemExit) as exited:
        CheckRabbitmqQueue().run(
            ["--url", "http://rabbit:15672", "--queue", "jobs", "--min-consumers", "-1"]
        )
    assert exited.value.code == Status.UNKNOWN.value


def test_bearer_token_from_environment(
    http_backend: FakeHttpBackend, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The shared auth arguments read the token from the documented environment variable."""
    monkeypatch.setenv("CHECK_RABBITMQ_QUEUE_BEARER_TOKEN", "s3cret")
    _run(http_backend, _queue())
    assert http_backend.requests[0].headers["Authorization"] == "Bearer s3cret"
