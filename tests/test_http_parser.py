from networking.http_parser import send_request

class FakeSocket:
    def __init__(self, response):
        self.chunks = [response[:17], response[17:], b""]
        self.sent = b""

    def sendall(self, data):
        self.sent += data

    def recv(self, _size):
        return self.chunks.pop(0)


def test_parses_status_body_and_normalizes_header_names():
    response = (
        b"HTTP/1.1 301 Moved Permanently\r\n"
        b"lOcAtIoN: https://example.com/new\r\n"
        b"Content-Length: 0\r\n\r\n"
    )
    sock = FakeSocket(response)

    result = send_request(sock, "example.com", "/", "")

    assert result["status_code"] == 301
    assert result["headers"]["location"] == "https://example.com/new"
    assert result["headers"]["content-length"] == "0"
    assert result["body"] == b""
    assert result["ttfb_ms"] >= 0
    assert sock.sent.startswith(b"GET /? HTTP/1.1\r\n")


def test_parses_response_body():
    sock = FakeSocket(b"HTTP/1.1 200 OK\r\nContent-Type: text/plain\r\n\r\nhello")

    result = send_request(sock, "example.com", "/", "")

    assert result["status_code"] == 200
    assert result["body"] == b"hello"
