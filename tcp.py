import socket
import sys
import url_parser as up
import dns
import time

connected = False
ip_address = None
address_family = None
connection_duration = None
sock = None
for ip in dns.setv4:
    
    try:
        sv4 = socket.socket(socket.AF_INET,socket.SOCK_STREAM)
        sv4.settimeout(5)
        time_before_v4_tcp = time.perf_counter()
        sv4.connect((ip,up.port))
        time_after_v4_tcp = time.perf_counter()
            
    except Exception as e:
        sv4.close()
        print(f"COULDN'T ESTABLISH CONNECTION WITH {ip} BECAUSE {e}, TRYING NEXT...")
    else:
        total_tcp_time_v4 = (time_after_v4_tcp - time_before_v4_tcp) * 1000
        print(f"CONNECTED TO -> {ip}")
        print("TOTAL TIME FOR IPV4 TCP CONNECTION -> ", total_tcp_time_v4,"ms")
        sock = sv4
        ip_address = ip
        connection_duration = total_tcp_time_v4
        address_family = 'AF_INET'
        connected = True
        
        break
if not connected:
    print(f"COULDN'T CONNECT TO ANY IPV4 BECAUSE, TRYING IPV6 IF ANY ......")
    for ip in dns.setv6:
        try:
            sv6 = socket.socket(socket.AF_INET6,socket.SOCK_STREAM)
            sv6.settimeout(5)
            time_before_v6_tcp = time.perf_counter()
            sv6.connect((ip,up.port))
            time_after_v6_tcp = time.perf_counter()
                
        except Exception as e:
            sv6.close()
            print(f"COULDN'T CONNECT TO {ip} BECAUSE {e}, TRYING NEXT...")
        else:
            total_tcp_time_v6 = (time_after_v6_tcp - time_before_v6_tcp) * 1000
            print(f"CONNECTED TO -> {ip}")
            print("TOTAL TIME FOR IPV6 TCP CONNECTION -> ", total_tcp_time_v6,"ms")
            sock = sv6
            ip_address = ip
            connection_duration = total_tcp_time_v6
            address_family = 'AF_INET6'
            connected = True

            break

            











    

        
