"""Cross-platform, standard-library-only help desk diagnostics."""
import argparse
import json
import platform
import shutil
import socket
from datetime import datetime, timezone
from pathlib import Path

from . import __version__


def system_summary():
    return {
        "os": platform.system(),
        "release": platform.release(),
        "architecture": platform.machine(),
        "python": platform.python_version(),
    }


def disk_summary(path, warning=85.0):
    total, used, free = shutil.disk_usage(path)
    percent = round(used / total * 100, 1) if total else 0.0
    gib = 1024**3
    return {
        "total_gib": round(total / gib, 2),
        "used_gib": round(used / gib, 2),
        "free_gib": round(free / gib, 2),
        "used_percent": percent,
        "status": "warning" if percent >= warning else "ok",
        "warning_threshold_percent": warning,
    }


def connectivity(host, port, timeout):
    """Resolve and try one TCP connection; no application data is sent."""
    result = {"host": host, "port": port, "dns": "unknown", "tcp": "not_attempted"}
    try:
        socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)
        result["dns"] = "ok"
    except socket.gaierror:
        result["dns"] = "failed"
        return result
    try:
        with socket.create_connection((host, port), timeout=timeout):
            result["tcp"] = "ok"
    except (socket.timeout, TimeoutError):
        result["tcp"] = "timeout"
    except ConnectionRefusedError:
        result["tcp"] = "refused"
    except OSError:
        result["tcp"] = "failed"
    return result


def port_value(value):
    number = int(value)
    if not 1 <= number <= 65535:
        raise argparse.ArgumentTypeError("port must be 1–65535")
    return number


def timeout_value(value):
    number = float(value)
    if not 0.1 <= number <= 30:
        raise argparse.ArgumentTypeError("timeout must be between 0.1 and 30 seconds")
    return number


def threshold_value(value):
    number = float(value)
    if not 0 <= number <= 100:
        raise argparse.ArgumentTypeError("threshold must be between 0 and 100")
    return number


def make_parser():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", action="version", version=__version__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("system", help="OS and Python information (no hostname or username)")
    disk = commands.add_parser("disk", help="Disk capacity and threshold warning")
    report = commands.add_parser("report", help="System and disk triage report as JSON")
    for command in (disk, report):
        command.add_argument("--path", default=".", help="Path on the disk to inspect")
        command.add_argument("--warning", type=threshold_value, default=85.0)
    report.add_argument("--output", type=Path, help="New local JSON file; never overwrites")
    network = commands.add_parser("connect", help="DNS and single TCP connectivity check")
    network.add_argument("host", help="Host you are authorized to troubleshoot")
    network.add_argument("--port", type=port_value, default=443)
    network.add_argument("--timeout", type=timeout_value, default=3.0,
                         help="Socket connection timeout; OS DNS resolution may take longer")
    return parser


def main(argv=None):
    parser = make_parser()
    args = parser.parse_args(argv)
    exit_code = 0
    try:
        if args.command == "system":
            data = system_summary()
        elif args.command == "disk":
            data = disk_summary(args.path, args.warning)
            exit_code = 1 if data["status"] == "warning" else 0
        elif args.command == "connect":
            data = connectivity(args.host, args.port, args.timeout)
            exit_code = 0 if data["tcp"] == "ok" else 1
        else:
            data = {
                "schema_version": 1,
                "generated_utc": datetime.now(timezone.utc).isoformat(),
                "system": system_summary(),
                "disk": disk_summary(args.path, args.warning),
            }
            exit_code = 1 if data["disk"]["status"] == "warning" else 0
        payload = json.dumps(data, indent=2)
        output = getattr(args, "output", None)
        if output is not None:
            with output.open("x", encoding="utf-8") as handle:
                handle.write(payload + "\n")
        print(payload)
    except (OSError, ValueError) as exc:
        parser.exit(2, f"Diagnostic error: {exc}\n")
    return exit_code
