"""Command-line TCP client for the grade-average server."""

import argparse
import json
import math
import socket
import sys

DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 5000
TIMEOUT_SECONDS = 10
MAX_RESPONSE_BYTES = 128 * 1024


def parse_grades(raw):
    if not raw.strip():
        raise ValueError("Please enter at least one grade.")
    try:
        grades = [float(value) for value in raw.replace(",", " ").split()]
    except ValueError:
        raise ValueError("Grades must be numbers. Please try again.") from None
    if not grades:
        raise ValueError("Please enter at least one grade.")
    if not all(math.isfinite(grade) for grade in grades):
        raise ValueError("Grades must be finite numbers (not NaN or infinity).")
    return grades


def read_name(value):
    if value is not None:
        if not value.strip():
            raise ValueError("Student name cannot be empty.")
        return value.strip()
    while True:
        name = input("Enter student name: ").strip()
        if name:
            return name
        print("Student name cannot be empty.")


def read_grades(value):
    if value is not None:
        return parse_grades(value)
    while True:
        raw = input("Enter grades separated by spaces or commas: ")
        try:
            return parse_grades(raw)
        except ValueError as error:
            print(error)


def is_finite_number(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    try:
        return math.isfinite(value)
    except OverflowError:
        return False


def receive_response(connection):
    with connection.makefile("rb") as stream:
        raw = stream.readline(MAX_RESPONSE_BYTES + 1)
    if not raw:
        raise ValueError("The server disconnected before sending a result.")
    if len(raw) > MAX_RESPONSE_BYTES or not raw.endswith(b"\n"):
        raise ValueError("The server returned an incomplete or oversized response.")
    try:
        response = json.loads(raw.decode("utf-8"))
    except (ValueError, RecursionError):
        raise ValueError("The server returned an unreadable response.") from None
    if not isinstance(response, dict):
        raise ValueError("The server returned an invalid response.")
    if "error" in response:
        if not isinstance(response["error"], str):
            raise ValueError("The server returned an invalid error response.")
        return response
    if not isinstance(response.get("name"), str) or not is_finite_number(response.get("average")):
        raise ValueError("The server returned an invalid response.")
    return response


def parse_args(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", default=DEFAULT_HOST, help="server IPv4 address or hostname (default: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT, help="server port (default: 5000)")
    parser.add_argument("--name", help="student name; prompts interactively when omitted")
    parser.add_argument("--grades", help='space- or comma-separated grades, e.g. "18, 19.5, 20"')
    args = parser.parse_args(argv)
    if not 1 <= args.port <= 65535:
        parser.error("--port must be between 1 and 65535")
    return args


def main(argv=None):
    args = parse_args(argv)
    try:
        name = read_name(args.name)
        grades = read_grades(args.grades)
    except (EOFError, KeyboardInterrupt):
        print("\nInput cancelled.", file=sys.stderr)
        return 1
    except ValueError as error:
        print(error, file=sys.stderr)
        return 1

    request = {"name": name, "grades": grades}
    try:
        payload = (json.dumps(request, allow_nan=False, separators=(",", ":")) + "\n").encode("utf-8")
        with socket.create_connection((args.host, args.port), timeout=TIMEOUT_SECONDS) as connection:
            connection.sendall(payload)
            response = receive_response(connection)
    except (OSError, ValueError) as error:
        print(f"Could not communicate with the server: {error}", file=sys.stderr)
        return 1

    if "error" in response:
        print(f"Server error: {response['error']}", file=sys.stderr)
        return 1
    print(f"Average grade for {response['name']}: {response['average']:.2f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
