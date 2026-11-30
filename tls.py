import socket
import url_parser as up
import tcp
import dns
import time
import ssl
import sys

ssl_version = None
cipher = None
peercert = None

hostname_ssl = up.hostname
context = ssl.create_default_context()
secure_sock_ssl= context.wrap_socket(tcp.sock,server_hostname = hostname_ssl, do_handshake_on_connect = False)

try:
    time_before_ssl = time.perf_counter()
    secure_sock_ssl.do_handshake()
    time_after_ssl = time.perf_counter()
    
except ssl.SSLError as e:
    print(f"CANT PERFORM HANDSHAKE AS -> {e}")
    secure_sock_ssl.close()
    sys.exit()
except OSError as e:
    print(f"CANT PERFORM HANDSHAKE AS -> {e}")
    secure_sock_ssl.close()
    sys.exit()
else:
    total_handshake_time = (time_after_ssl - time_before_ssl) * 1000

ssl_version = secure_sock_ssl.version()
cipher = secure_sock_ssl.cipher()
peercert = secure_sock_ssl.getpeercert()

subject = peercert.get('subject')
issuer = peercert.get('issuer')
expiry_date = peercert.get('notAfter')
    
    
    
print("TOTAL SSL/TLS HANDSHAKE TIME -> ",total_handshake_time,"ms",end = "\n\n")
print("SSL/TLS VERSION -> ", ssl_version,end = "\n\n")
print("CIPHER -> ",cipher,end = "\n\n")
print("PEER CERTIFICATE SUBJECT -> ",subject,end = "\n\n")
print("PEER CERTIFICATE ISSUER -> ",issuer,end = "\n\n")
print("PEER CERTIFICATE EXPIRY DATE -> ",expiry_date,end = "\n\n")


