import tls
import tcp
import dns
import url_parser as up
import sys

sock_http = tcp.sock
sock_https = tls.secure_sock_ssl
data_recieved = []
host = up.hostname
port = up.port
request = (
        f"GET {up.path}?{up.query} HTTP/1.1\r\n"
        f"Host: {up.hostname}\r\n"
        f"User-Agent: TraceableRequest/1.0\r\n"
        f"Accept: */*\r\n"
        f"Connection: close\r\n"
        f"\r\n"
        )

if up.scheme == "http":
    
    
    sock_http.sendall(request.encode('utf-8'))
    data = sock_http.recv(1024)
    print(repr(data))

elif up.scheme == "https":
    sock_https.sendall(request.encode('utf-8'))
    while True:
        data = sock_https.recv(1024)
        if data == b'':
            
            break
        else:
            data_recieved.append(data)

    print(data_recieved)


