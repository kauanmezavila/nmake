import argparse
import platform
import textwrap

from .run import *
from .engine import *

def main():
    parser = argparse.ArgumentParser(
        prog= "nmake",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        description=textwrap.dedent("A newer and aesthetic Make command for modern development\nWritten and developed by Kauan M. under KML Research Labs"),
        epilog=textwrap.dedent(f"Compiled by Pipx to {platform.machine()}-{platform.system()}-{platform.release()}\nAny problems open a Issue or email <kmlresearchlabs@gmail.com>")
    )

    parser.add_argument(
        "-v",
        "--version",
        action="store_true",
        help="Shows the version"
    )

    parser.add_argument(
        "command",
        nargs="?",
        default=".",
        help="The command to execute from Makefile"
    )


    parser.add_argument(
        "path",
        nargs="?",
        default=".",
        help="The path of the Makefile"
    )

    parser.add_argument(
        "-i",
        "--interrupt",
        action="store_true",
        help="Break execution on first failure"
    )

    parser.add_argument(
        "-s",
        "--sequential",
        action="store_true",
        help="Execute commands sequentially with each one return"
    )

    parser.add_argument(
        "-b",
        "--buffered",
        action="store_false",
        help="Buffered output (Not streamed)"
    )

    args = parser.parse_args()

    execute_instructions(args.command, parse_makefile(args.path), breakpointer=args.interrupt, sequencial=args.sequential, stream=args.buffered)
