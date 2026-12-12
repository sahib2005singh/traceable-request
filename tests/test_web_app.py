from io import BytesIO
import json
from unittest.mock import Mock

import pytest

import web_app


@pytest.fixture(autouse=True)
def reset_rate_limit_state():
    web_app.request_times.clear()
    yield
    web_app.request_times.clear()


def _handler(path, body=b"", headers=None):
    handler = object.__new__(web_app.Handler)
    handler.path = path
    handler.headers = headers or {}
    handler.rfile = BytesIO(body)
    handler.wfile = BytesIO()
    handler.client_address = ("127.0.0.1", 12345)
    handler.send_response = Mock()
    handler.send_header = Mock()
    handler.end_headers = Mock()
    handler.send_error = Mock()
    return handler


def _response_headers(handler):
    return dict(call.args for call in handler.send_header.call_args_list)


@pytest.mark.parametrize("path,content", [("/", b"Traceable Request"), ("/app", b"Request Workbench")])
def test_serves_frontend_pages(path, content):
    handler = _handler(path)

    handler.do_GET()

    assert handler.send_response.call_args.args[0] == 200
    assert content in handler.wfile.getvalue()
    assert _response_headers(handler)["Content-Type"] == "text/html; charset=utf-8"


def test_health_endpoint_returns_json():
    handler = _handler("/healthz")

    handler.do_GET()

    assert handler.send_response.call_args.args[0] == 200
    assert json.loads(handler.wfile.getvalue()) == {"status": "ok"}


def test_unknown_route_returns_404():
    handler = _handler("/missing")

    handler.do_GET()

    handler.send_error.assert_called_once_with(404, "Not found")


def test_trace_endpoint_returns_json_result(monkeypatch):
    monkeypatch.setattr(web_app, "trace_url", lambda url: {"url": url, "final_status": 200})
    body = json.dumps({"url": "https://example.test"}).encode()
    handler = _handler("/api/trace", body, {"Content-Length": str(len(body))})

    handler.do_POST()

    assert handler.send_response.call_args.args[0] == 200
    assert json.loads(handler.wfile.getvalue()) == {"url": "https://example.test", "final_status": 200}


@pytest.mark.parametrize(
    ("body", "expected_message"),
    [(b"{bad json", "valid JSON"), (b'{"url":"  "}', "Enter a URL")],
)
def test_trace_endpoint_rejects_bad_input(body, expected_message):
    handler = _handler("/api/trace", body, {"Content-Length": str(len(body))})

    handler.do_POST()

    assert handler.send_response.call_args.args[0] == 400
    assert expected_message in json.loads(handler.wfile.getvalue())["error"]


def test_trace_endpoint_maps_trace_errors_to_422(monkeypatch):
    def fail_trace(_url):
        raise ValueError("bad URL")

    monkeypatch.setattr(web_app, "trace_url", fail_trace)
    body = b'{"url":"bad"}'
    handler = _handler("/api/trace", body, {"Content-Length": str(len(body))})

    handler.do_POST()

    assert handler.send_response.call_args.args[0] == 422
    assert json.loads(handler.wfile.getvalue())["error"] == "bad URL"


def test_rate_limit_returns_429(monkeypatch):
    monkeypatch.setattr(web_app, "RATE_LIMIT", 1)
    monkeypatch.setattr(web_app, "trace_url", lambda url: {"url": url})
    first_body = b'{"url":"https://one.test"}'
    first = _handler("/api/trace", first_body, {"Content-Length": str(len(first_body))})
    first.do_POST()
    second_body = b'{"url":"https://two.test"}'
    second = _handler("/api/trace", second_body, {"Content-Length": str(len(second_body))})

    second.do_POST()

    assert second.send_response.call_args.args[0] == 429
    assert "Too many traces" in json.loads(second.wfile.getvalue())["error"]
