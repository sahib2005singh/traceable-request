import pytest
from networking.url_parser import parse_url


@pytest.mark.parametrize(
    ("url", "expected"),
    [
        ("http://example.com", {"scheme": "http", "hostname": "example.com", "port": 80, "path": "/", "query": ""}),
        ("https://example.com/path?q=one", {"scheme": "https", "hostname": "example.com", "port": 443, "path": "/path", "query": "q=one"}),
        ("http://example.com:8080/a", {"scheme": "http", "hostname": "example.com", "port": 8080, "path": "/a", "query": ""}),
        ("example.com/a", {"scheme": "http", "hostname": "example.com", "port": 80, "path": "/a", "query": ""}),
        ("//example.com/a", {"scheme": "http", "hostname": "example.com", "port": 80, "path": "/a", "query": ""}),
    ],
)
def test_parse_valid_urls(url, expected):
    assert parse_url(url) == expected


@pytest.mark.parametrize("url", ["ftp://example.com", "https:///path"])
def test_rejects_invalid_scheme_or_missing_hostname(url):
    with pytest.raises(ValueError):
        parse_url(url)


@pytest.mark.parametrize("url", ["http://example.com:0", "http://example.com:65536", "http://example.com:bad"])
def test_rejects_invalid_ports(url):
    with pytest.raises(ValueError, match="PORT NUMBER NOT VALID"):
        parse_url(url)
