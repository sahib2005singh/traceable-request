import socket
import time
import url_parser as up
import sys





def resolve_dns(hostname,port):
    setv4 = set()
    setv6 = set()
    time_before_v4 = time.perf_counter()
    try:
        
        addr_info_v4 = socket.getaddrinfo(hostname,port, flags = socket.AI_CANONNAME, family = socket.AF_INET)
        
        for family, type, proto, c_name, sock_addr in addr_info_v4:
            
            ip_address_v4 = sock_addr[0]
            
            setv4.add(ip_address_v4)
        time_after_v4 = time.perf_counter()


    except socket.gaierror as err:
        print("ERROR OCCURED FOR V4-> "+ str(err))
    

    time_before_v6 = time.perf_counter()
    try:
        addr_info_v6 = socket.getaddrinfo(hostname,port, flags = socket.AI_CANONNAME, family = socket.AF_INET6)
        
        for family, type, proto, c_name, sock_addr in addr_info_v6:
            
            ip_address_v6 = sock_addr[0]
            
            setv6.add(ip_address_v6)
            
    except socket.gaierror as err:
        print("ERROR OCCURED FOR V6 -> "+ str(err))
        
    time_after_v6 = time.perf_counter()


    dns_total_time_v4 = (time_after_v4 - time_before_v4) * 1000
    dns_total_time_v6 = (time_after_v6 - time_before_v6) * 1000
    return {
    "ipv4": setv4,
    "ipv6": setv6,
    "canonical_name": c_name,
    "ipv4_time": dns_total_time_v4,
    "ipv6_time": dns_total_time_v6
}







