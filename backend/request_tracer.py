"""Structured browser adapter for the repository's existing socket tracer."""

import ipaddress
import time
from urllib.parse import urljoin

from networking.dns import resolve_dns
from networking.http_parser import send_request
from networking.tcp import create_tcp_connection
from networking.tls import establish_tls
from networking.url_parser import parse_url


REDIRECT_CODES = {301, 302, 303, 307, 308}
MAX_REDIRECTS = 10
MAX_BODY_PREVIEW = 4096


def _public_addresses(addresses):
    """Keep the public web endpoint from reaching private or local networks."""
    public = set()
    for address in addresses:
        try:
            if ipaddress.ip_address(address).is_global:
                public.add(address)
        except ValueError:
            continue
    return public


def trace_url(url):
    """Run the existing raw-socket request flow and return browser-ready data."""
    current_url = url.strip()
    visited_urls = set()
    hops = []
    total_start = time.perf_counter()

    for hop_index in range(MAX_REDIRECTS + 1):
        if current_url in visited_urls:
            raise ValueError("Redirect loop detected.")
        visited_urls.add(current_url)
        parsed = parse_url(current_url)

        try:
            dns_result = resolve_dns(parsed["hostname"], parsed["port"])
        except (UnboundLocalError, OSError) as error:
            raise ValueError(
                f"Could not resolve '{parsed['hostname']}'. Check the URL spelling and try again."
            ) from error
        ipv4 = _public_addresses(dns_result["ipv4"])
        ipv6 = _public_addresses(dns_result["ipv6"])
        if not ipv4 and not ipv6:
            raise ValueError("The hostname did not resolve to a public IP address.")

        tcp_result = create_tcp_connection(ipv4, ipv6, parsed["port"])
        sock = tcp_result["socket"]
        tls_result = None
        try:
            if parsed["scheme"] == "https":
                tls_result = establish_tls(sock, parsed["hostname"])
                sock = tls_result["secure_socket"]
                tls_ms = tls_result["handshake_time"]
                tls_version = tls_result["tls_version"]
                cipher = tls_result["cipher"]
            else:
                tls_ms = 0.0
                tls_version = None
                cipher = None

            response = send_request(
                sock,
                parsed["hostname"],
                parsed["path"],
                parsed["query"],
            )
        finally:
            try:
                sock.close()
            except OSError:
                pass

        next_url = None
        location = response["headers"].get("location")
        if response["status_code"] in REDIRECT_CODES and location:
            next_url = urljoin(current_url, location)

        hops.append({
            "url": current_url,
            "scheme": parsed["scheme"],
            "hostname": parsed["hostname"],
            "port": parsed["port"],
            "path": parsed["path"],
            "query": parsed["query"],
            "status_code": response["status_code"],
            "status_line": response["status_line"],
            "headers": response["headers"],
            "body_preview": response["body"][:MAX_BODY_PREVIEW].decode("utf-8", "replace"),
            "request": _request_text(parsed),
            "ip_address": tcp_result["ip_address"],
            "address_family": tcp_result["address_family"],
            "dns_ms": round(dns_result["ipv4_time"] + dns_result["ipv6_time"], 2),
            "tcp_ms": round(tcp_result["connection_time"], 2),
            "tls_ms": round(tls_ms, 2),
            "ttfb_ms": round(response["ttfb_ms"] or 0, 2),
            "tls_version": tls_version,
            "cipher": cipher[0] if cipher else None,
            "redirect_to": next_url,
        })

        if not next_url:
            break
        current_url = next_url
    else:
        raise ValueError(f"Redirect limit reached ({MAX_REDIRECTS}).")

    return {
        "hops": hops,
        "total_ms": round((time.perf_counter() - total_start) * 1000, 2),
        "redirects": max(0, len(hops) - 1),
        "final_status": hops[-1]["status_code"],
        "final_url": hops[-1]["url"],
    }


def _request_text(parsed):
    """Mirror the request line and headers sent by http_parser.send_request."""
    target = f"{parsed['path']}?{parsed['query']}"
    return (
        f"GET {target} HTTP/1.1\r\n"
        f"Host: {parsed['hostname']}\r\n"
        "User-Agent: TraceableRequest/1.0\r\n"
        "Accept: */*\r\n"
        "Connection: close\r\n"
    )
