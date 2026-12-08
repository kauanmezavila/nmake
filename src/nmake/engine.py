from pathlib import Path

from .run import *
from .colors import *

def parse_makefile(path: Path) -> dict[str, list[str]]:
    INSTRUCTIONS = {}

    with open(Path(path, "Makefile").resolve(), 'r', encoding='utf-8') as file:
        content = file.read()

    SAVE_STATE = ""
    SAVE_COMMANDS_CACHE = []
    for line in content.splitlines():
        if line == "":
            continue
        if not line[0].isspace():
            SAVE_STATE = line.split(":")[0]
            SAVE_COMMANDS_CACHE = []
        else:
            SAVE_COMMANDS_CACHE.append(line.strip())

        INSTRUCTIONS[SAVE_STATE] = SAVE_COMMANDS_CACHE

    return INSTRUCTIONS

def execute_instructions(command: str, INSTRUCTIONS: dict[str, list[str]], breakpointer=False, sequencial=False, stream=True):
    if not INSTRUCTIONS:
        print("[NMAKE] No instructions found on the Makefile")
        return

    if command not in INSTRUCTIONS:
        print(f"[NMAKE] No instructions found for command {BLUE}{command}{RESET}")
        return

    steps = INSTRUCTIONS[command]

    if not steps:
        print(f"[NMAKE] No instructions found for command {BLUE}{command}{RESET}")
        return

    total = len(steps)
    success_count = 0
    failed_count = 0

    i = 0
    for step in steps:
        if i == 0:
            print(f"{DIM}$ {step}{RESET}")
            i += 1
        else:
            print(f"\n{DIM}$ {step}{RESET}")

        if stream:
            result = execute_stream(step)
        else:
            result = execute(step)

        if result["success"]:
            success_count += 1
            if not stream and result.get("stdout"):
                print(result["stdout"])

            if sequencial:
                print(f">>> [NMAKE] Success, return with code [{GREEN}{result['returncode']}{RESET}]\n")

        else:
            failed_count += 1
            if not stream and result.get("stdout"):
                print(result["stdout"])

            print(f">>> [NMAKE] Error, return with code [{RED}{result['returncode']}{RESET}]:")

            if result.get("stderr"):
                print(fr"{DIM}    \{result["stderr"]}{RESET}")


            if breakpointer:
                print(f"{BOLD}[NMAKE] Execution interrupted. {success_count}/{total} commands succeeded.{RESET}")
                return

    if failed_count == 0:
        print(f"\n{BOLD}[NMAKE] Success, all returned with code [{GREEN}0{RESET}]{RESET}")

    elif success_count > 0:
        print(f"\n{BOLD}[NMAKE] Partial success, {success_count}/{total} commands succeeded.{RESET}")

    else:
        print(f"\n{BOLD}[NMAKE] All commands failed, return with code [{RED}1{RESET}]{RESET}")