import socket
from networking import dns

def _addr(family, address, canonical="example.test"):
    return (family, socket.SOCK_STREAM, socket.IPPROTO_TCP, canonical, (address, 443))

def test_resolves_ipv4_and_ipv6(monkeypatch):
    calls = []

    def fake_getaddrinfo(hostname, port, *, flags, family):
        calls.append((hostname, port, flags, family))
        if family == socket.AF_INET:
            return [_addr(family, "93.184.216.34")]
        return [_addr(family, "2001:4860:4860::8888")]

    monkeypatch.setattr(dns.socket, "getaddrinfo", fake_getaddrinfo)
    result = dns.resolve_dns("example.test", 443)

    assert result["ipv4"] == {"93.184.216.34"}
    assert result["ipv6"] == {"2001:4860:4860::8888"}
    assert result["canonical_name"] == "example.test"
    assert result["ipv4_time"] >= 0
    assert result["ipv6_time"] >= 0
    assert len(calls) == 2


def test_ipv6_lookup_failure_keeps_ipv4_result(monkeypatch, capsys):
    def fake_getaddrinfo(_hostname, _port, *, flags, family):
        if family == socket.AF_INET:
            return [_addr(family, "93.184.216.34")]
        raise socket.gaierror("no IPv6 record")

    monkeypatch.setattr(dns.socket, "getaddrinfo", fake_getaddrinfo)
    result = dns.resolve_dns("example.test", 443)

    assert result["ipv4"] == {"93.184.216.34"}
    assert result["ipv6"] == set()
    assert "no IPv6 record" in capsys.readouterr().out
