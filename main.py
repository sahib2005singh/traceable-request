import dns
import tcp
import url_parser as up

if up.scheme == 'https':
    import tls
