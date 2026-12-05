
from urllib.parse import urlsplit


def parse_url(url_input):

    if url_input.startswith("//"):
        url_input = f"http:{url_input}"
    elif "://" not in url_input:
        url_input = f"http://{url_input}"

    split_url = urlsplit(url_input)
    allowed_protocol = {"http", "https"}

    if split_url.scheme.lower() not in allowed_protocol:
        
        raise ValueError("NOT A VALID URL SCHEME, EXITTING")

    if not split_url.hostname:
        raise ValueError("NO HOSTNAME PROVIDED, EXITTING")
        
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
        raise ValueError("PORT NUMBER NOT VALID")
    return {
    "scheme": scheme,
    "hostname": hostname,
    "port": port,
    "path": path,
    "query": query
}
print(parse_url("https://google.com"))



