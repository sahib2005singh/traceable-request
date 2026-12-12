import ssl
import pytest
from networking import tls


class FakeSecureSocket:
    def __init__(self, handshake_error=None):
        self.handshake_error = handshake_error
        self.closed = False

    def do_handshake(self):
        if self.handshake_error:
            raise self.handshake_error

    def version(self):
        return "TLSv1.3"

    def cipher(self):
        return ("TLS_AES_128_GCM_SHA256", "TLSv1.3", 128)

    def getpeercert(self):
        return {"subject": ((('commonName', 'example.test'),),), "issuer": (), "notAfter": "Dec 31 23:59:59 2030 GMT"}

    def close(self):
        self.closed = True


class FakeContext:
    def __init__(self, wrapped):
        self.wrapped = wrapped
        self.server_name = None

    def wrap_socket(self, _sock, *, server_hostname, do_handshake_on_connect):
        self.server_name = server_hostname
        assert do_handshake_on_connect is False
        return self.wrapped


def test_establishes_tls_and_returns_certificate_details(monkeypatch):
    secure_sock = FakeSecureSocket()
    context = FakeContext(secure_sock)
    monkeypatch.setattr(tls.ssl, "create_default_context", lambda: context)

    result = tls.establish_tls(object(), "example.test")

    assert result["secure_socket"] is secure_sock
    assert result["tls_version"] == "TLSv1.3"
    assert result["cipher"][0] == "TLS_AES_128_GCM_SHA256"
    assert result["subject"]
    assert result["issuer"] == ()
    assert result["expiry_date"].startswith("Dec 31")
    assert result["handshake_time"] >= 0
    assert context.server_name == "example.test"


def test_tls_handshake_error_becomes_value_error(monkeypatch):
    secure_sock = FakeSecureSocket(ssl.SSLError("bad certificate"))
    monkeypatch.setattr(tls.ssl, "create_default_context", lambda: FakeContext(secure_sock))

    with pytest.raises(ValueError, match="CANT PERFORM HANDSHAKE"):
        tls.establish_tls(object(), "example.test")

    assert secure_sock.closed
