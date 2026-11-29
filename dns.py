import socket
import time
import url_parser as up
import sys

setv4 = set()
setv6 = set()

print("------ DNS RESOLUTION ------- \n\n\n")
print("HOSTNAME -> ", up.hostname)

time_before_v4 = time.perf_counter()
try:
    
    addr_info_v4 = socket.getaddrinfo(up.hostname,up.port, flags = socket.AI_CANONNAME, family = socket.AF_INET)
    print("V4 ADDRESS: ")
    for family, type, proto, c_name, sock_addr in addr_info_v4:
        
        ip_address_v4 = sock_addr[0]
        print(ip_address_v4)
        setv4.add(ip_address_v4)
    time_after_v4 = time.perf_counter()


except socket.gaierror as err:
    print("ERROR OCCURED FOR V4-> "+ str(err))
    sys.exit()

time_before_v6 = time.perf_counter()
try:
    addr_info_v6 = socket.getaddrinfo(up.hostname,up.port, flags = socket.AI_CANONNAME, family = socket.AF_INET6)
    print("V6 ADDRESS: ")
    for family, type, proto, c_name, sock_addr in addr_info_v6:
        
        ip_address_v6 = sock_addr[0]
        print(ip_address_v6)
        setv6.add(ip_address_v6)
        
except socket.gaierror as err:
    print("ERROR OCCURED FOR V6 -> "+ str(err))
    
time_after_v6 = time.perf_counter()


dns_total_time_v4 = (time_after_v4 - time_before_v4) * 1000
dns_total_time_v6 = (time_after_v6 - time_before_v6) * 1000
print("CANON NAME -> ", c_name)
print("TOTAL V4 UNIQUE ADDRESS: ",len(setv4))
print("TOTAL V6 UNIQUE ADDRESS: ",len(setv6))
print("DNS LOOKUP TIME FOR V4 -> ",dns_total_time_v4,"ms" )
print("DNS LOOKUP TIME FOR V6 -> ",dns_total_time_v6,"ms" )







