import tls
import tcp
import dns
import url_parser as up
import sys
from email.parser import BytesParser as bp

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
    raw_data = b""
    while True:
        chunk = sock_http.recv(4096)
        if not chunk:
            break
        raw_data+=chunk
    header , response = raw_data.split(b"\r\n\r\n",1)
    status_line , remaining_header = header.split(b"\r\n",1)
  
    data_dict = dict(bp().parsebytes(remaining_header))
    status = status_line.decode().split(" ",2)
    print("------HTTP RESPONSE------",end = "\n\n\n")
    print("HTTP VERSION -> ",status[0])
    print("STATUS CODE -> ",status[1])
    print("REASON -> ",status[2])

elif up.scheme == "https":
    sock_https.sendall(request.encode('utf-8'))
    raw_data = b""
    while True:
        chunk = sock_https.recv(4096)
        if not chunk:
            break
        raw_data+=chunk
    header , response = raw_data.split(b"\r\n\r\n",1)
    status_line , remaining_header = header.split(b"\r\n",1)
  
    data_dict = dict(bp().parsebytes(remaining_header))
    status = status_line.decode().split(" ",2)
    print("------HTTP RESPONSE------",end = "\n\n\n")
    print("HTTP VERSION -> ",status[0])
    print("STATUS CODE -> ",int(status[1]))
    print("REASON -> ",status[2],end = "\n\n")
    print("RESPONSE: \n",response.decode())

  



        
            

            
           


