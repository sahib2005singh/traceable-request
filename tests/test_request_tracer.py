import pytest

import request_tracer as tracer


class FakeSocket:
    def __init__(self):
        self.closed = False

    def close(self):
        self.closed = True


def _response(status, status_line, headers=None, body=b"ok", ttfb=8.0):
    return {
        "status_code": status,
        "status_line": status_line,
        "headers": headers or {},
        "body": body,
        "ttfb_ms": ttfb,
    }


def _install_network_mocks(monkeypatch, responses, dns_results=None):
    sockets = []
    dns_results = iter(dns_results or [])

    def fake_dns(_hostname, _port):
        try:
            return next(dns_results)
        except StopIteration:
            return {"ipv4": {"93.184.216.34"}, "ipv6": set(), "ipv4_time": 1.0, "ipv6_time": 0.5}

    def fake_connect(_ipv4, _ipv6, _port):
        sock = FakeSocket()
        sockets.append(sock)
        return {"socket": sock, "ip_address": "93.184.216.34", "address_family": "AF_INET", "connection_time": 3.0}

    monkeypatch.setattr(tracer, "resolve_dns", fake_dns)
    monkeypatch.setattr(tracer, "create_tcp_connection", fake_connect)
    monkeypatch.setattr(tracer, "send_request", lambda *_args: responses.pop(0))
    monkeypatch.setattr(
        tracer,
        "establish_tls",
        lambda sock, _hostname: {
            "secure_socket": sock,
            "handshake_time": 4.0,
            "tls_version": "TLSv1.3",
            "cipher": ("TLS_AES_128_GCM_SHA256", "TLSv1.3", 128),
        },
    )
    return sockets


def test_trace_follows_lowercase_relative_location_and_records_each_hop(monkeypatch):
    dns_results = [
        {"ipv4": {"93.184.216.34"}, "ipv6": set(), "ipv4_time": 1.0, "ipv6_time": 0.5},
        {"ipv4": {"93.184.216.34"}, "ipv6": set(), "ipv4_time": 2.0, "ipv6_time": 0.5},
    ]
    sockets = _install_network_mocks(
        monkeypatch,
        [
            _response(301, "HTTP/1.1 301 Moved Permanently", {"location": "/next?from=redirect"}),
            _response(200, "HTTP/1.1 200 OK"),
        ],
        dns_results,
    )

    result = tracer.trace_url("http://example.test/start")

    assert len(result["hops"]) == 2
    assert result["hops"][0]["redirect_to"] == "http://example.test/next?from=redirect"
    assert result["hops"][1]["url"] == "http://example.test/next?from=redirect"
    assert result["hops"][0]["dns_ms"] == 1.5
    assert result["hops"][1]["dns_ms"] == 2.5
    assert result["redirects"] == 1
    assert result["final_status"] == 200
    assert result["final_url"] == "http://example.test/next?from=redirect"
    assert all(sock.closed for sock in sockets)


def test_redirect_without_location_stops_at_that_response(monkeypatch):
    _install_network_mocks(monkeypatch, [_response(301, "HTTP/1.1 301 Moved Permanently")])

    result = tracer.trace_url("http://example.test/start")

    assert len(result["hops"]) == 1
    assert result["hops"][0]["redirect_to"] is None
    assert result["final_status"] == 301


def test_detects_redirect_loop(monkeypatch):
    _install_network_mocks(
        monkeypatch,
        [_response(302, "HTTP/1.1 302 Found", {"location": "/start"})],
    )

    with pytest.raises(ValueError, match="Redirect loop detected"):
        tracer.trace_url("http://example.test/start")


def test_https_runs_tls_and_returns_tls_metadata(monkeypatch):
    sockets = _install_network_mocks(monkeypatch, [_response(200, "HTTP/1.1 200 OK")])
    tls_calls = []
    original = tracer.establish_tls

    def tracked_tls(sock, hostname):
        tls_calls.append(hostname)
        return original(sock, hostname)

    monkeypatch.setattr(tracer, "establish_tls", tracked_tls)

    result = tracer.trace_url("https://example.test/")

    assert tls_calls == ["example.test"]
    assert result["hops"][0]["tls_ms"] == 4.0
    assert result["hops"][0]["tls_version"] == "TLSv1.3"
    assert result["hops"][0]["cipher"] == "TLS_AES_128_GCM_SHA256"
    assert sockets[0].closed


def test_rejects_private_or_unresolvable_addresses(monkeypatch):
    monkeypatch.setattr(
        tracer,
        "resolve_dns",
        lambda *_args: {"ipv4": {"127.0.0.1"}, "ipv6": set(), "ipv4_time": 1, "ipv6_time": 0},
    )

    with pytest.raises(ValueError, match="public IP address"):
        tracer.trace_url("http://example.test/")
