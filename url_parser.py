import argparse
import sys
from urllib.parse import urlsplit
parser = argparse.ArgumentParser(description = "HTTP REQUEST LIFECYCLE TRACER",
                                 epilog = "Great? Hell YeAhhhhh",
                                 allow_abbrev = False)


_ = parser.add_argument("--url" , help = "Send a url")
args = parser.parse_args()
url_input = args.url.strip()
if url_input is None:
    print("### Url Not Provided. Please Enter a Url Below ###")
    url_input = input("ENTER URL: ").strip()
    if not url_input:
        print("No Input Given My Friend. Exitting")
        sys.exit(1) 


if url_input.startswith("//"):
    url_input = f"http:{url_input}"
elif "://" not in url_input:
    url_input = f"http://{url_input}"

split_url = urlsplit(url_input)
allowed_protocol = {"http", "https"}

if split_url.scheme.lower() not in allowed_protocol:
    print("NOT A VALID URL SCHEME, EXITTING")
    sys.exit(1)


print(split_url.scheme)

if not split_url.hostname:
    print("NO HOSTNAME PROVIDED, EXITTING")
    sys.exit(1)
scheme = split_url.scheme.lower()
hostname = split_url.hostname

path = split_url.path
if path == '':
    path = '/'
    split_url = split_url._replace(path = '/')
    
    
netloc = split_url.netloc
query = split_url.query
try:
    port = split_url.port

    if port is None:
        if split_url.scheme.lower() == "https":
            port = 443
        else:
            port = 80  
    
    if type(port) is int and 1<=port<=65535:
        pass
    else:
        raise ValueError
            
except ValueError:
    print("PORT NUMBER NOT VALID")
    sys.exit(1)

print(split_url)


