"""Command-line entry points for the v2 pipeline."""

import argparse
import json
import sys

from . import __version__
from .parser import CSIParseError, ESP32BinaryParser


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="wifi-csi-v2", description="WiFi CSI v2 utilities")
    parser.add_argument("--version", action="version", version=__version__)
    sub = parser.add_subparsers(dest="command", required=True)
    parse = sub.add_parser("parse-hex", help="parse one ESP32 binary frame encoded as hex")
    parse.add_argument("payload", help="hexadecimal frame payload")
    args = parser.parse_args(argv)
    if args.command == "parse-hex":
        try:
            frame = ESP32BinaryParser().parse(bytes.fromhex(args.payload))
        except (ValueError, CSIParseError) as exc:
            parser.error(str(exc))
        result = {
            "antennas": frame.antennas,
            "subcarriers": frame.subcarriers,
            "metadata": dict(frame.metadata),
        }
        print(json.dumps(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
