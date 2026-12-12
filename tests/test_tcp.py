import socket
import pytest
from networking import tcp


class FakeSocket:
    def __init__(self, should_fail=False):
        self.should_fail = should_fail
        self.closed = False
        self.timeout = None
        self.address = None

    def settimeout(self, value):
        self.timeout = value

    def connect(self, address):
        self.address = address
        if self.should_fail:
            raise OSError("connection refused")

    def close(self):
        self.closed = True


def test_connects_over_ipv4(monkeypatch):
    sock = FakeSocket()
    monkeypatch.setattr(tcp.socket, "socket", lambda *_args: sock)

    result = tcp.create_tcp_connection({"93.184.216.34"}, set(), 443)

    assert result["socket"] is sock
    assert result["ip_address"] == "93.184.216.34"
    assert result["address_family"] == "AF_INET"
    assert result["connection_time"] >= 0
    assert sock.timeout == 5


def test_falls_back_to_ipv6_after_ipv4_failure(monkeypatch):
    ipv4_sock = FakeSocket(should_fail=True)
    ipv6_sock = FakeSocket()
    sockets = iter([ipv4_sock, ipv6_sock])
    monkeypatch.setattr(tcp.socket, "socket", lambda *_args: next(sockets))

    result = tcp.create_tcp_connection({"93.184.216.34"}, {"2001:4860:4860::8888"}, 443)

    assert ipv4_sock.closed
    assert result["socket"] is ipv6_sock
    assert result["ip_address"] == "2001:4860:4860::8888"
    assert result["address_family"] == "AF_INET6"


def test_raises_if_no_address_connects(monkeypatch):
    sock = FakeSocket(should_fail=True)
    monkeypatch.setattr(tcp.socket, "socket", lambda *_args: sock)

    with pytest.raises(ConnectionError, match="Could not connect"):
        tcp.create_tcp_connection({"93.184.216.34"}, set(), 443)

    assert sock.closed
