import io
import tokenize

from pathlib import Path
from time import perf_counter_ns

from .run import *
from .colors import *

def remove_comments(code: str) -> str:
    tokens = tokenize.generate_tokens(io.StringIO(code).readline)

    result = []

    for token in tokens:
        if token.type == tokenize.COMMENT:
            continue

        result.append(token)

    return tokenize.untokenize(result)

def parse_makefile(path: Path) -> tuple[dict[str, list[str]], dict[str, list[str]]]:
    fINSTRUCTIONS = {}
    INSTRUCTIONS = {}

    DEPENDENCIES = {}

    with open(Path(path, "Makefile").resolve(), 'r', encoding='utf-8') as file:
        content = file.read()

    content = remove_comments(content)

    VARIABLES = []

    SAVE_STATE = ""
    SAVE_COMMANDS_CACHE = []
    for line in content.splitlines():
        if line == "":
            continue
        if not line[0].isspace():
            if line.find(":") == -1 and line.find("=") == -1:
                continue
            if line.find(":") < line.find("=") and line.find(":") != -1 or line.find("=") == -1:
                SAVE_STATE = line.split(":")[0]
                target, _, dependencies = line.partition(":")
                DEPENDENCIES[target]= dependencies.split()
                SAVE_COMMANDS_CACHE = []
            else:
                VARIABLES.append([line.split("=")[0].strip(), line.split("=")[1].strip()])
        else:
            SAVE_COMMANDS_CACHE.append(line.strip())

        fINSTRUCTIONS[SAVE_STATE] = SAVE_COMMANDS_CACHE

    VARIABLES_NAME = [var[0] for var in VARIABLES]
    for command, instructions in fINSTRUCTIONS.items():
        INSTRUCTIONS[command] = []
        for instruction in instructions:
            INS_CACHE = instruction
            for variable in VARIABLES:
                INS_CACHE = INS_CACHE.replace(f"$({variable[0]})", variable[1])

            while VARIABLES_NAME and any(f"$({var})" in INS_CACHE for var in VARIABLES_NAME):
                for variable in VARIABLES:
                    INS_CACHE = INS_CACHE.replace(f"$({variable[0]})", variable[1])

            INSTRUCTIONS[command].append(INS_CACHE)

    return INSTRUCTIONS, DEPENDENCIES

def execute_instructions(command: str, INSTRUCTIONS: dict[str, list[str]], DEPENDENCIES: dict[str, list[str]], breakpointer=False, sequencial=False, stream=True):
    def execute_command(command: str):
        SYS_TIME = 0

        if not INSTRUCTIONS:
            print("[NMAKE] No instructions found on the Makefile")
            return SYS_TIME

        if command not in INSTRUCTIONS:
            print(f"[NMAKE] No instructions found for command {BLUE}{command}{RESET}")
            return SYS_TIME

        steps = INSTRUCTIONS[command]

        if not steps:
            print(f"[NMAKE] No instructions found for command {BLUE}{command}{RESET}")
            return SYS_TIME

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
                START = perf_counter_ns()
                result = execute_stream(step)
                END = perf_counter_ns()
                SYS_TIME += END - START
            else:
                START = perf_counter_ns()
                result = execute(step)
                END = perf_counter_ns()
                SYS_TIME += END - START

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
                    return SYS_TIME

        if failed_count == 0:
            print(f"\n{BOLD}[NMAKE] Success, all returned with code [{GREEN}0{RESET}]{RESET}")

        elif success_count > 0:
            print(f"\n{BOLD}[NMAKE] Partial success, {success_count}/{total} commands succeeded.{RESET}")

        else:
            print(f"\n{BOLD}[NMAKE] All commands failed, return with code [{RED}1{RESET}]{RESET}")

        return SYS_TIME

    SYS_TIME_TOTAL = 0
    for dependency in DEPENDENCIES.get(command, []):
        SYS_TIME_TOTAL += execute_command(dependency)

    return SYS_TIME_TOTAL + execute_command(command)