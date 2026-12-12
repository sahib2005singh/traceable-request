# Traceable Request

**A lightweight HTTP request lifecycle tracer with a command-line tool and browser workbench, built from scratch in Python.**

Ever wondered what actually happens when you enter a URL in your browser?

Traceable Request breaks down the HTTP request lifecycle, from DNS resolution to receiving the server's response. It follows redirects automatically and measures the time spent at different stages of each request. Use it from the command line or enter a URL in the browser workbench.

The project uses Python's built-in networking capabilities and raw sockets instead of high-level HTTP libraries like `requests` or `httpx`.

## Features

- **URL Parsing:** Parses and validates HTTP and HTTPS URLs.
- **DNS Resolution:** Resolves hostnames into IPv4 and IPv6 addresses.
- **TCP Connection:** Establishes TCP connections with IPv4/IPv6 fallback.
- **TLS Handshake:** Establishes secure HTTPS connections with certificate verification.
- **HTTP Requests:** Constructs and sends raw HTTP/1.1 GET requests over sockets.
- **Response Parsing:** Extracts HTTP status codes, headers and response bodies.
- **Redirect Handling:** Automatically follows redirects (301, 302, 303, 307 and 308).
- **Loop Protection:** Detects redirect loops and limits the number of redirects.
- **Performance Measurement:** Measures DNS lookup, TCP connection, TLS handshake, TTFB and total execution time.
- **CLI Report:** Displays connection details, response information and timing breakdowns for every request hop.

## How It Works

Every URL goes through a series of networking operations before a response is received.

```text
          URL Input
              |
              v
         URL Parsing
              |
              v
        DNS Resolution
         /         \
       IPv4        IPv6
         \         /
              |
              v
        TCP Connection
              |
              v
        TLS Handshake
         (HTTPS only)
              |
              v
       HTTP GET Request
              |
              v
       Receive Response
              |
              v
      Parse HTTP Response
              |
              v
       Check Redirect Status
          /          \
        Yes           No
         |             |
         v             v
    Follow Redirect  Final Result
         |
         v
   Start Next Request
```

Each redirect is treated as a new request. The tool performs DNS resolution, establishes a fresh TCP connection and, for HTTPS, completes a new TLS handshake.

## Performance Metrics

Traceable Request measures the time spent at different stages of the request lifecycle.

| Metric | Description |
|---|---|
| DNS Lookup | Time taken to resolve the hostname |
| TCP Connection | Time taken to establish a TCP connection |
| TLS Handshake | Time required to establish a secure connection |
| TTFB | Time between sending the request and receiving the first response bytes |
| Total Execution | Time taken to complete the request, including redirects |

All timings are reported in milliseconds.

## Tech Stack

- Python 3
- Socket Programming
- SSL/TLS
- HTTP/1.1
- DNS Resolution
- `argparse`
- `time.perf_counter()`

No high-level HTTP client libraries such as `requests` or `httpx` are used.

## Project Structure

```text
Traceable-Request/
│
├── backend/
│   ├── main.py                 # Command-line entry point
│   ├── request_tracer.py       # Structured trace results for the website
│   ├── web_app.py              # Standard-library web server and trace API
│   └── networking/
│       ├── __init__.py         # Networking package
│       ├── url_parser.py       # URL parsing and validation
│       ├── dns.py              # IPv4 and IPv6 DNS resolution
│       ├── tcp.py              # TCP connection management
│       ├── tls.py              # TLS handshake and certificate handling
│       └── http_parser.py      # HTTP request and response parsing
├── frontend/
│   ├── index.html              # Project landing page
│   └── app.html                # Browser tracing workbench
└── readme.md
```

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/sahib2005singh/traceable-request.git
```

### 2. Navigate to the project directory

```bash
cd traceable-request
```

### 3. Run the tool

```bash
python3 backend/main.py --url https://example.com
```

## Web Interface

The browser workbench uses the same URL parsing, DNS, TCP, TLS, and HTTP socket modules as the CLI. Start the standard-library web server from the project directory:

```bash
python3 backend/web_app.py
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000) for the project introduction, then choose **Try the workbench** to trace a URL at `/app`. The server binds to localhost by default. For a deployment platform that provides a `PORT` environment variable, set `HOST=0.0.0.0`; the server reads `PORT` automatically and exposes `/healthz` for health checks. Put the service behind HTTPS at the hosting layer before making it public.

No third-party Python packages are required. The UI only traces publicly routable IP addresses to prevent the deployed endpoint from being used to reach private or local network services.

You can also run the command-line tool without providing a URL:

```bash
python3 backend/main.py
```

The application will ask you to enter one.

## Usage

**Basic HTTP request**

```bash
python3 backend/main.py --url http://example.com
```

**HTTPS request**

```bash
python3 backend/main.py --url https://httpbin.co/get
```

**Follow multiple redirects**

```bash
python3 backend/main.py --url https://httpbin.co/redirect/5
```

**Test relative redirects**

```bash
python3 backend/main.py --url https://httpbin.co/relative-redirect/3
```

## Tests

Install the development dependency and run the suite from the repository root:

```bash
python3 -m pip install -r requirements-dev.txt
python3 -m pytest
```

The tests mock network stages and exercise the web handler directly; they do not open sockets or contact public websites.

## Known Limitations

The current version focuses on the core HTTP request lifecycle and basic GET requests.

- Supports HTTP/1.1 GET requests only.
- Chunked transfer encoding is not decoded.
- Compressed responses (gzip/Brotli) are not decompressed.
- Persistent connections and connection pooling are not supported.
- It is not a complete HTTP/1.1 implementation.

## Author

**Sahibjot Singh**

Computer Science Undergraduate

[GitHub](https://github.com/sahib2005singh)

---

*Built from scratch to understand what happens behind an HTTP request, one connection at a time.*
