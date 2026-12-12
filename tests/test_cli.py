import runpy
import sys
from pathlib import Path

import pytest

from networking import dns, http_parser, tcp


MAIN_PATH = Path(__file__).resolve().parents[1] / "backend" / "main.py"


def _run_cli(monkeypatch, capsys, responses, argv, input_text=""):
    monkeypatch.setattr(sys, "argv", ["main.py", *argv])
    monkeypatch.setattr("builtins.input", lambda _prompt="": input_text)
    monkeypatch.setattr(
        dns,
        "resolve_dns",
        lambda _hostname, _port: {
            "ipv4": {"93.184.216.34"},
            "ipv6": set(),
            "ipv4_time": 1.0,
            "ipv6_time": 0.5,
        },
    )
    monkeypatch.setattr(
        tcp,
        "create_tcp_connection",
        lambda *_args: {
            "socket": object(),
            "ip_address": "93.184.216.34",
            "address_family": "AF_INET",
            "connection_time": 2.0,
        },
    )
    monkeypatch.setattr(http_parser, "send_request", lambda *_args: responses.pop(0))

    runpy.run_path(str(MAIN_PATH), run_name="__main__")
    return capsys.readouterr().out


def _response(status, status_line, headers=None):
    return {
        "status_code": status,
        "status_line": status_line,
        "headers": headers or {},
        "body": b"ok",
        "ttfb_ms": 5.0,
    }


def test_cli_traces_url_and_prints_summary(monkeypatch, capsys):
    output = _run_cli(
        monkeypatch,
        capsys,
        [_response(200, "HTTP/1.1 200 OK")],
        ["--url", "http://example.test/"],
    )

    assert "Status            : 200" in output
    assert "Total Requests    : 1" in output
    assert "Final Status      : 200" in output


def test_cli_follows_lowercase_location_header(monkeypatch, capsys):
    output = _run_cli(
        monkeypatch,
        capsys,
        [
            _response(301, "HTTP/1.1 301 Moved Permanently", {"location": "/final"}),
            _response(200, "HTTP/1.1 200 OK"),
        ],
        ["--url", "http://example.test/start"],
    )

    assert "REQUEST HOP 2" in output
    assert "Total Requests    : 2" in output
    assert "Final URL         : http://example.test/final" in output


def test_cli_exits_for_empty_interactive_url(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["main.py"])
    monkeypatch.setattr("builtins.input", lambda _prompt="": "\n")

    with pytest.raises(SystemExit) as error:
        runpy.run_path(str(MAIN_PATH), run_name="__main__")

    assert error.value.code == 1
    assert "No Input Given. Exiting" in capsys.readouterr().out
