import socket

import time

def create_tcp_connection(ipv4_addresses, ipv6_addresses, port):
    connected = False
    ip_address = None
    address_family = None
    connection_duration = None
    sock = None
    for ip in ipv4_addresses:
        
        try:
            sv4 = socket.socket(socket.AF_INET,socket.SOCK_STREAM)
            sv4.settimeout(5)
            time_before_v4_tcp = time.perf_counter()
            sv4.connect((ip,port))
            time_after_v4_tcp = time.perf_counter()
                
        except Exception as e:
            sv4.close()
            
        else:
            total_tcp_time_v4 = (time_after_v4_tcp - time_before_v4_tcp) * 1000
            
            sock = sv4
            ip_address = ip
            connection_duration = total_tcp_time_v4
            address_family = 'AF_INET'
            connected = True
            
            break
    if not connected:
        
        for ip in ipv6_addresses:
            try:
                sv6 = socket.socket(socket.AF_INET6,socket.SOCK_STREAM)
                sv6.settimeout(5)
                time_before_v6_tcp = time.perf_counter()
                sv6.connect((ip,port))
                time_after_v6_tcp = time.perf_counter()
                    
            except Exception as e:
                sv6.close()
               
            else:
                total_tcp_time_v6 = (time_after_v6_tcp - time_before_v6_tcp) * 1000
            
                sock = sv6
                ip_address = ip
                connection_duration = total_tcp_time_v6
                address_family = 'AF_INET6'
                connected = True

                break
    if not connected:
        raise ConnectionError("Could not connect to any resolved IP")

    return {
    "socket": sock,
    "ip_address": ip_address,
    "address_family": address_family,
    "connection_time": connection_duration
}











        

            
