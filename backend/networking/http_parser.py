from email.parser import BytesParser as bp
import time

def send_request(sock, hostname, path, query):
    ttfb_ms = None
    sock_http = sock
    
    request = (
            f"GET {path}?{query} HTTP/1.1\r\n"
            f"Host: {hostname}\r\n"
            f"User-Agent: TraceableRequest/1.0\r\n"
            f"Accept: */*\r\n"
            f"Connection: close\r\n"
            f"\r\n"
            )
    request_start = time.perf_counter()
    sock.sendall(request.encode('utf-8'))
    raw_data = b""
    while True:
        chunk = sock.recv(4096)
        if chunk and ttfb_ms is None:
            ttfb_ms = (time.perf_counter() - request_start) * 1000
        if not chunk:
            break  
        raw_data+=chunk
    header , response = raw_data.split(b"\r\n\r\n",1)
    status_line , remaining_header = header.split(b"\r\n",1)
    
    parsed_headers = bp().parsebytes(remaining_header)
    data_dict = {name.lower(): value for name, value in parsed_headers.items()}
    status = status_line.decode().split(" ",2)
    return {
    "status_code": int(status[1]),
    "status_line": status_line.decode(),
    "headers": data_dict,
    "body": response,
    "ttfb_ms":ttfb_ms
}




