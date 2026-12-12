import sys
import argparse
import platform
import textwrap

from time import perf_counter_ns

from .run import *
from .engine import *
from .code import *

def format_time(ns):
    total_s = ns / 1_000_000_000
    minutes, seconds = divmod(total_s, 60)
    return f"{minutes}m{seconds:.3f}s".replace(".", ",")

def main():
    REAL_START = perf_counter_ns()

    parser = argparse.ArgumentParser(
        prog= "nmake",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        description=textwrap.dedent("A newer and aesthetic Make command for modern development\nWritten and developed by Kauan M. under KML Research Labs"),
        epilog=textwrap.dedent(f"Compiled by Pipx to {platform.machine()}-{platform.system()}-{platform.release()}\nAny problems open a Issue or email <kmlresearchlabs@gmail.com>")
    )

    VERSION_TEXT = textwrap.dedent(f"\nCompiled by Pipx to {platform.machine()}-{platform.system()}-{platform.release()}\nCopyright (C) 2025-2027 KML Research Labs, Inc.\nLicense GPLv3+: GNU GPL version 3 or later <http://gnu.org/licenses/gpl.html>\nThis is a free app: you are free to change and redistribute it.\nThere is NO WARRANTY, to the extent permitted by law.")

    parser.add_argument(
        "-v",
        "--version",
        action="version",
        help="Shows the version",
        version="KML nMake 0.4.1" + VERSION_TEXT,
    )

    parser.add_argument(
        "command",
        nargs="?",
        default=".",
        help="The command to execute from Makefile"
    )

    parser.add_argument(
        "-d",
        "--dir",
        nargs="?",
        default=".",
        help="The path of the Makefile"
    )

    parser.add_argument(
        "-i",
        "--interrupt",
        action="store_false",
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

    parser.add_argument(
        "-p",
        "--pardon",
        action="store_true",
        help="Ignore dependency fails"
    )

    parser.add_argument(
        "-c",
        "--code",
        help="Run NCF codes"
    )

    parser.add_argument(
        "-e",
        "--encode",
        help="Get NCF codes from your Makefiles or other"
    )

    parser.add_argument(
        "-l",
        "--look",
        action="store_true",
        help="See the commands and it dependencies"
    )

    args = parser.parse_args()

    if not args.code and not args.encode and not args.look:
        INSTRUCTIONS, DEPENDENCIES, INSTRUCTIONS_OS = parse_makefile(Path(args.dir) if args.dir else Path(".").resolve())
        RESULT = execute_instructions(args.command, INSTRUCTIONS, DEPENDENCIES, INSTRUCTIONS_OS, breakpointer=args.interrupt, sequencial=args.sequential, stream=args.buffered, pardon=args.pardon)

        print("Real Time:   ", format_time(perf_counter_ns()- REAL_START))
        print("System Time: ", format_time(RESULT["sys_time"]))

        sys.exit(RESULT["last_returncode"] if RESULT["last_returncode"] != 0 else 0)

    elif args.code and not args.encode and not args.look:
        RESULT = execute_code(args.code, stream=args.buffered)

        print("\n")
        print("Real Time:   ", format_time(perf_counter_ns()- REAL_START))
        print("System Time: ", format_time(RESULT["sys_time"]))

        sys.exit(RESULT["returncode"] if RESULT["returncode"] != 0 else 0)

    elif not args.code and args.encode and not args.look:
        INSTRUCTIONS, DEPENDENCIES, INSTRUCTIONS_OS = parse_makefile(Path(args.dir) if args.dir else Path(".").resolve())
        RESULT = create_instructions(args.command, INSTRUCTIONS, DEPENDENCIES)

        ENCODED = smart_encode(RESULT)
        print(f"\n{BOLD}Algorithm:{RESET + GREEN}", ENCODED['algorithm'])
        print(f"{RESET + BOLD}Size delta:{RESET + GREEN}", (ENCODED['original_size'] - ENCODED['compressed_size']), f"{RESET + DIM}{ENCODED['original_size']}/{ENCODED['compressed_size']}")
        print(f"{RESET + BOLD}NCF Payload:{RESET}\n-{GREEN}", f"'{ENCODED['payload']}'" + RESET)

    elif args.look and not args.code and not args.encode:
        INSTRUCTIONS, DEPENDENCIES, INSTRUCTIONS_OS = parse_makefile(Path(args.dir) if args.dir else Path(".").resolve())
        RESULT = lookup_instructions(INSTRUCTIONS, DEPENDENCIES, INSTRUCTIONS_OS, Path(args.dir) if args.dir else Path(".").resolve())