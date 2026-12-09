import socket
import time
import ssl

def establish_tls(sock, hostname):
    ssl_version = None
    cipher = None
    peercert = None

    hostname_ssl = hostname
    context = ssl.create_default_context()

    try:
        secure_sock_ssl= context.wrap_socket(sock,server_hostname = hostname_ssl, do_handshake_on_connect = False)
        time_before_ssl = time.perf_counter()
        secure_sock_ssl.do_handshake()
        time_after_ssl = time.perf_counter()
        
    except ssl.SSLError as e:
        secure_sock_ssl.close()
        raise ValueError(f"CANT PERFORM HANDSHAKE AS -> {e}")
       
        
    except OSError as e:
        secure_sock_ssl.close()
        raise ValueError(f"CANT PERFORM HANDSHAKE AS -> {e}")
        
        
    else:
        total_handshake_time = (time_after_ssl - time_before_ssl) * 1000

    ssl_version = secure_sock_ssl.version()
    cipher = secure_sock_ssl.cipher()
    peercert = secure_sock_ssl.getpeercert()

    subject = peercert.get('subject')
    issuer = peercert.get('issuer')
    expiry_date = peercert.get('notAfter')
    return {
    "secure_socket": secure_sock_ssl,
    "tls_version": ssl_version,
    "cipher": cipher,
    "handshake_time": total_handshake_time,
    "subject": subject,
    "issuer": issuer,
    "expiry_date": expiry_date
}
        
        
   


