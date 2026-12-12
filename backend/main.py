
import argparse
from networking.url_parser import parse_url
from networking.dns import resolve_dns
from networking.tcp import create_tcp_connection
from networking.tls import establish_tls
from networking.http_parser import send_request
import sys
from urllib.parse import urljoin, urlsplit
import time


parser = argparse.ArgumentParser(
    description="HTTP REQUEST LIFECYCLE TRACER",
    epilog="FINISH",
    allow_abbrev=False
)

_ = parser.add_argument("--url", help="Send a url")
args = parser.parse_args()
url_input = args.url

if url_input is None:
    print("### URL NOT PROVIDED. PLEASE ENTER A URL BELOW ###")
    url_input = input("ENTER URL: ").strip()

    if not url_input:
        print("No Input Given. Exiting")
        sys.exit(1)
else:
    url_input = url_input.strip()


current_url = url_input
visited_urls = {current_url}
redirect_count = 0

total_start = time.perf_counter()

while True:

    parsed_url = parse_url(current_url)

    dns_result = resolve_dns(
        parsed_url['hostname'],
        parsed_url["port"]
    )

    dns_time = dns_result["ipv4_time"] + dns_result["ipv6_time"]

    tcp_result = create_tcp_connection(
        dns_result['ipv4'],
        dns_result['ipv6'],
        parsed_url['port']
    )

    tcp_time = tcp_result["connection_time"]
    tls_time = 0

    sock = tcp_result["socket"]

    if parsed_url['scheme'] == 'https':

        tls_result = establish_tls(sock, parsed_url['hostname'])

        tls_time = tls_result["handshake_time"]
        sock = tls_result["secure_socket"]

        https_result = send_request(
            sock,
            parsed_url['hostname'],
            parsed_url['path'],
            parsed_url['query']
        )

        header = https_result["headers"]
        status_code = https_result['status_code']

        print("\n" + "=" * 65)
        print(f"                    REQUEST HOP {redirect_count + 1}")
        print("=" * 65)

        print(f"URL               : {current_url}")
        print("Protocol          : HTTPS")
        print(f"DNS Resolved      : {bool(dns_result['ipv4'] or dns_result['ipv6'])}")
        print(f"Connected IP      : {tcp_result['ip_address']}")

        print("-" * 65)
        print("RESPONSE")
        print("-" * 65)

        print(f"Status            : {status_code}")
        print(f"Status Line       : {https_result['status_line']}")

        print("-" * 65)
        print("TIMING BREAKDOWN")
        print("-" * 65)

        print(f"DNS Lookup        : {dns_time:.2f} ms")
        print(f"TCP Connection    : {tcp_time:.2f} ms")
        print(f"TLS Handshake     : {tls_time:.2f} ms")
        print(f"Time to First Byte: {https_result['ttfb_ms']:.2f} ms")

        print("=" * 65)

    else:

        http_result = send_request(
            sock,
            parsed_url['hostname'],
            parsed_url['path'],
            parsed_url['query']
        )

        header = http_result["headers"]
        status_code = http_result['status_code']

        print("\n" + "=" * 65)
        print(f"                    REQUEST HOP {redirect_count + 1}")
        print("=" * 65)

        print(f"URL               : {current_url}")
        print("Protocol          : HTTP")
        print(f"DNS Resolved      : {bool(dns_result['ipv4'] or dns_result['ipv6'])}")
        print(f"Connected IP      : {tcp_result['ip_address']}")

        print("-" * 65)
        print("RESPONSE")
        print("-" * 65)

        print(f"Status            : {status_code}")
        print(f"Status Line       : {http_result['status_line']}")

        print("-" * 65)
        print("TIMING BREAKDOWN")
        print("-" * 65)

        print(f"DNS Lookup        : {dns_time:.2f} ms")
        print(f"TCP Connection    : {tcp_time:.2f} ms")
        print("TLS Handshake     : N/A")
        print(f"Time to First Byte: {http_result['ttfb_ms']:.2f} ms")

        print("=" * 65)


    if status_code not in {301, 302, 303, 307, 308}:
        break

    if redirect_count == 10:
        print("REDIRECT COUNT REACHED 10, EXITING")
        sys.exit()

    loc = header.get('location')

    if loc is None:
        print("NO LOCATION HEADER, EXITING")
        sys.exit()

    current_url = urljoin(current_url, loc)

    if current_url in visited_urls:
        raise ValueError("Redirect loop detected")

    visited_urls.add(current_url)

    redirect_count += 1


total_time = (time.perf_counter() - total_start) * 1000

print("\n" + "#" * 65)
print("                 TRACEABLE REQUEST SUMMARY")
print("#" * 65)

print(f"Total Requests    : {redirect_count + 1}")
print(f"Total Redirects   : {redirect_count}")
print(f"Final Status      : {status_code}")
print(f"Final URL         : {current_url}")
print(f"Total Time        : {total_time:.2f} ms")

print("#" * 65)
print("              REQUEST COMPLETED SUCCESSFULLY")
print("#" * 65)
