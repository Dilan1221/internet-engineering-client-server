# Internet Engineering: TCP Client/Server in Python

A Python 3 command-line client and threaded TCP server for calculating a student's average grade. The client sends a student name and a list of grades; the server validates the request and returns the average as JSON. The project uses only the Python standard library.

## Features

- IPv4 TCP sockets with a threaded server that handles multiple clients concurrently.
- Newline-delimited UTF-8 JSON messages; a connection can carry multiple requests.
- Input validation for the student name, grade types, empty lists, and non-finite numbers.
- Interactive client mode and optional command-line arguments for repeatable runs.
- Configurable host and port; defaults to `127.0.0.1:5000` for local use.
- No external dependencies or database required.

## Requirements

- Python 3.8 or newer
- Two terminals for interactive use

## Run locally

### 1. Start the server

Linux / macOS:

```bash
python3 server.py
```

Windows (PowerShell):

```powershell
py -3 server.py
```

The server prints `Grade server is listening on 127.0.0.1:5000.` Leave it running. Stop it with `Ctrl+C`.

### 2. Start the client in a second terminal

Linux / macOS:

```bash
python3 client.py
```

Windows (PowerShell):

```powershell
py -3 client.py
```

Example session (sample data):

```text
Enter student name: Student A
Enter grades separated by spaces or commas: 18, 19.5, 20
Average grade for Student A: 19.17
```

Grades may be separated by spaces or commas. The client accepts finite numeric values and does not assume a fixed grading scale.

### Non-interactive example

```bash
python3 client.py --name "Student A" --grades "18, 19.5, 20"
```

Use `--help` with either script for available options. For example, if port `5000` is busy:

```bash
python3 server.py --port 5001
python3 client.py --port 5001 --name "Student A" --grades "18, 19.5, 20"
```

Run these commands in separate terminals. The server also accepts `--port 0` to let the operating system choose a free port; it prints the assigned port. The client exits with a nonzero status if input, communication, or the server response is invalid.

## Protocol

Each message is one UTF-8 JSON object followed by a newline (`\n`). The server supports multiple requests on the same connection; the bundled client sends one request and exits.

Request:

```json
{"name":"Student A","grades":[18,19.5,20]}
```

Success response:

```json
{"name":"Student A","average":19.166666666666668}
```

Error response example:

```json
{"error":"Enter at least one grade."}
```

- `name` must be a non-empty string; surrounding whitespace is trimmed.
- `grades` must be a non-empty array of finite numbers; booleans are not accepted as grades.
- The server uses `statistics.mean` for the arithmetic mean; the client displays it to two decimal places.
- Requests are limited to 64 KiB including the newline; malformed, non-object, or incomplete requests receive an error response.
- Each connection has a 10-second socket timeout for inactivity. Grades are not stored.

## Optional LAN use

The default bind address is loopback (`127.0.0.1`). To allow another machine on a trusted network to connect, start the server with `--host 0.0.0.0` and point the client to the server machine's IPv4 address, for example:

```bash
python3 server.py --host 0.0.0.0 --port 5000
python3 client.py --host 192.168.1.10 --port 5000
```

The IP above is an example; replace it with your server's actual address. Allow the chosen port through the firewall only if needed. This educational demo has **no authentication or TLS**; do not expose it to the public internet.

## Repository structure

```text
02-internet-engineering-client-server-python/
├── client.py
├── server.py
└── README.md
```

## Author

Dilan Jamini — B.Sc. Student in Computer Engineering, University of Kurdistan  
Contact: [dilan.1021.dilan@gmail.com](mailto:dilan.1021.dilan@gmail.com)
