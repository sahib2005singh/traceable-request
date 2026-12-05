import argparse
from url_parser import parse_url
from dns import resolve_dns
from tcp import create_tcp_connection
from tls import establish_tls
from http_parser import send_request
import sys
from urllib.parse import urljoin,urlsplit
import time



parser = argparse.ArgumentParser(description = "HTTP REQUEST LIFECYCLE TRACER",
                                 epilog = "Great? Hell YeAhhhhh",
                                 allow_abbrev = False)


_ = parser.add_argument("--url" , help = "Send a url")
args = parser.parse_args()
url_input = args.url
if url_input is None:
    print("### Url Not Provided. Please Enter a Url Below ###")
    url_input = input("ENTER URL: ").strip()
    if not url_input:
        print("No Input Given My Friend. Exitting")
        sys.exit(1) 
else:
    url_input = url_input.strip()

current_url = url_input
visited_urls = {current_url}
redirect_count = 0
while True:

    parsed_url= parse_url(current_url)
    dns_result = resolve_dns(parsed_url['hostname'],parsed_url["port"])
    tcp_result = create_tcp_connection(dns_result['ipv4'],dns_result['ipv6'],  parsed_url['port'])

    sock = tcp_result["socket"]
    if parsed_url['scheme'] == 'https':
        tls_result = establish_tls(sock, parsed_url['hostname'])    
        sock = tls_result["secure_socket"]
        https_result = send_request(sock, parsed_url['hostname'], parsed_url['path'], parsed_url['query'])
        header = https_result["headers"]
        print(header)
        print(https_result["body"])
        status_code = https_result['status_code']
        print(status_code)
        
    else:
        http_result = send_request(sock, parsed_url['hostname'], parsed_url['path'], parsed_url['query'])
        header = http_result["headers"]
        print(header)
        print(http_result["body"])
        status_code = http_result['status_code']
        print(status_code)

    """current_url = url_input
    visited_urls = {current_url}
    redirect_count = 0"""
    if status_code not in {301, 302, 303, 307, 308}:
        break
    if redirect_count == 10:
        print("REDIRECT COUNT REACHED 10, EXITTING")
        sys.exit()
    
    
    loc = header.get('Location')
    if loc == None:
        print("NO LOCATION, EXITTING")
        sys.exit()
            
    current_url = urljoin(current_url,loc)
    if current_url in visited_urls:
        raise ValueError("Redirect loop detected")

    visited_urls.add(current_url)
    parsed_url = parse_url(current_url)
    
    redirect_count+=1
    

        
            