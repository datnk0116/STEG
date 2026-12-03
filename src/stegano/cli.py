"""Command-line interface for the stegano decoder package."""

import argparse
import json

from .audio import decode_sleepy_alarm
from .image import decode_blue3


def build_parser() -> argparse.ArgumentParser:
    """Build and return the CLI argument parser."""
    parser = argparse.ArgumentParser(
        prog="stegano",
        description="Steganography challenge decoders.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    blue3_parser = subparsers.add_parser(
        "blue3",
        help="Decode a Blue 3 PNG image by scanning diagonal grid sizes.",
    )
    blue3_parser.add_argument("image", help="Path to the target PNG image.")
    blue3_parser.add_argument(
        "--min-n",
        type=int,
        default=2,
        help="Minimum grid size n to scan (default: 2).",
    )
    blue3_parser.add_argument(
        "--max-n",
        type=int,
        default=512,
        help="Maximum grid size n to scan (default: 512).",
    )

    sleepy_parser = subparsers.add_parser(
        "sleepy-alarm",
        help="Decode a Sleepy Alarm audio file using 8 kHz ASK demodulation.",
    )
    sleepy_parser.add_argument("audio", help="Path to the target stego audio file.")
    sleepy_parser.add_argument(
        "--reference",
        default=None,
        help="Path to the clean reference audio file for lag subtraction.",
    )
    sleepy_parser.add_argument(
        "--carrier-hz",
        type=float,
        default=8000.0,
        help="ASK carrier frequency in Hz (default: 8000.0).",
    )
    sleepy_parser.add_argument(
        "--baud",
        type=int,
        default=50,
        help="Symbol rate in baud (default: 50).",
    )
    sleepy_parser.add_argument(
        "--duration",
        type=float,
        default=7.0,
        help="Duration in seconds to demodulate (default: 7.0).",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    """Parse CLI arguments, execute the selected decoder, and print JSON."""
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "blue3":
        result = decode_blue3(args.image, min_n=args.min_n, max_n=args.max_n)
        print(json.dumps(result, indent=2))
        return 0 if result["format_valid"] else 2

    if args.command == "sleepy-alarm":
        result = decode_sleepy_alarm(
            args.audio,
            reference_path=args.reference,
            carrier_hz=args.carrier_hz,
            baud=args.baud,
            duration_sec=args.duration,
        )
        print(json.dumps(result, indent=2))
        return 0 if result["format_valid"] else 2

    parser.print_help()
    return 1
