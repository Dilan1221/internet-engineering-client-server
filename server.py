"""Threaded TCP server for calculating a student's average grade."""

import argparse
import json
import math
import socket
import statistics
import sys
import threading

DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 5000
TIMEOUT_SECONDS = 10
MAX_REQUEST_BYTES = 64 * 1024


def is_finite_number(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    try:
        return math.isfinite(value)
    except OverflowError:
        return False


def send_response(connection, data):
    message = json.dumps(data, allow_nan=False, separators=(",", ":")) + "\n"
    connection.sendall(message.encode("utf-8"))


def build_response(request):
    if not isinstance(request, dict):
        return {"error": "Request must be a JSON object."}

    name = request.get("name")
    grades = request.get("grades")
    if not isinstance(name, str) or not name.strip():
        return {"error": "Student name cannot be empty."}
    if not isinstance(grades, list) or not grades:
        return {"error": "Enter at least one grade."}
    if any(isinstance(grade, bool) or not isinstance(grade, (int, float)) for grade in grades):
        return {"error": "Grades must all be numbers."}
    if not all(is_finite_number(grade) for grade in grades):
        return {"error": "Grades must be finite numbers."}

    try:
        average = float(statistics.mean(grades))
    except (OverflowError, ValueError):
        return {"error": "Could not calculate a finite average."}
    if not math.isfinite(average):
        return {"error": "Could not calculate a finite average."}
    return {"name": name.strip(), "average": average}


def handle_client(connection, address):
    print(f"Connected: {address[0]}:{address[1]}", flush=True)
    try:
        with connection:
            connection.settimeout(TIMEOUT_SECONDS)
            with connection.makefile("rb") as stream:
                while True:
                    raw = stream.readline(MAX_REQUEST_BYTES + 1)
                    if not raw:
                        break
                    if len(raw) > MAX_REQUEST_BYTES:
                        send_response(connection, {"error": "Message is too large."})
                        break
                    if not raw.endswith(b"\n"):
                        send_response(connection, {"error": "Messages must end with a newline."})
                        break
                    try:
                        request = json.loads(raw.decode("utf-8"))
                    except (ValueError, RecursionError):
                        send_response(connection, {
                            "error": "Invalid message format. Send one UTF-8 JSON object per line."
                        })
                        continue
                    send_response(connection, build_response(request))
    except OSError as error:
        print(f"Connection ended: {error}", flush=True)
    finally:
        print(f"Disconnected: {address[0]}:{address[1]}", flush=True)


def parse_args(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", default=DEFAULT_HOST, help="IPv4 address to bind (default: 127.0.0.1)")
    parser.add_argument(
        "--port", type=int, default=DEFAULT_PORT,
        help="port to listen on (default: 5000; 0 chooses a free port)"
    )
    args = parser.parse_args(argv)
    if not 0 <= args.port <= 65535:
        parser.error("--port must be between 0 and 65535")
    return args


def main(argv=None):
    args = parse_args(argv)
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
            server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            server.bind((args.host, args.port))
            server.listen()
            port = server.getsockname()[1]
            print(f"Grade server is listening on {args.host}:{port}.", flush=True)
            while True:
                connection, address = server.accept()
                thread = threading.Thread(target=handle_client, args=(connection, address), daemon=True)
                thread.start()
    except KeyboardInterrupt:
        print("\nServer stopped.")
        return 0
    except OSError as error:
        print(f"Server error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
