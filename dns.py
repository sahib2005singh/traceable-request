import socket
import url_parser as up

addr_info = socket.getaddrinfo(up.hostname,up.port, flags = socket.AI_CANONNAME)
family, type, proto, c_name, sock_addr = addr_info[0]
print("ADDRESS -> ", sock_addr)
print("CANON NAME -> ", c_name)

