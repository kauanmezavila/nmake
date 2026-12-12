import io
import tokenize
import platform

from pathlib import Path
from time import perf_counter_ns

from .run import *
from .colors import *
from .code import *

def remove_comments(code: str) -> str:
    tokens = tokenize.generate_tokens(io.StringIO(code).readline)

    result = []

    for token in tokens:
        if token.type == tokenize.COMMENT:
            continue

        result.append(token)

    return tokenize.untokenize(result)

def parse_makefile(path: Path) -> tuple[
    dict[str, list[str]],
    dict[str, list[str]],
    dict[str, list[str]],
]:
    fINSTRUCTIONS = {}
    INSTRUCTIONS = {}

    DEPENDENCIES = {}

    INSTRUCTIONS_OS = {
        "windows": [],
        "linux": [],
        "darwin": [],
        "all": []
    }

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
                DEPENDENCIES[target] = []
                for dependencie in dependencies.split():
                    if "??" in dependencie:
                        if dependencie.split("??")[1].lower() in INSTRUCTIONS_OS.keys():
                            INSTRUCTIONS_OS[dependencie.split("??")[1].lower()].append(target.strip())
                    else:
                        DEPENDENCIES[target].append(dependencie)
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

    INS_OS_CACHE = []
    for command in INSTRUCTIONS.keys():
        if command not in set([item for sublist in INSTRUCTIONS_OS.values() for item in sublist]):
            INS_OS_CACHE.append(command)

    INSTRUCTIONS_OS["all"].extend(INS_OS_CACHE)

    for key in INSTRUCTIONS_OS:
        INSTRUCTIONS_OS[key] = list(INSTRUCTIONS_OS[key])

    return INSTRUCTIONS, DEPENDENCIES, INSTRUCTIONS_OS

def execute_instructions(command: str, INSTRUCTIONS: dict[str, list[str]], DEPENDENCIES: dict[str, list[str]], INSTRUCTIONS_OS: dict[str, list[str]], breakpointer=False, sequencial=False, stream=True, pardon=False):
    USER_OS = INSTRUCTIONS_OS.get(platform.system().lower(), [])
    
    RESULT = {
        "sys_time": 0,
        "last_command": "",
        "last_returncode": 0,
        "runned": 0,
        "success": 0,
        "failed": 0,
    }
    
    def execute_command(command: str):
        RESULT = {
            "sys_time": 0,
            "last_command": "",
            "last_returncode": 0,
            "runned": 0,
            "success": 0,
            "failed": 0,
        }

        SYS_TIME = 0

        if not INSTRUCTIONS:
            print("[NMAKE] No instructions found on the Makefile")
            RESULT["sys_time"] += SYS_TIME
            return RESULT

        if command not in INSTRUCTIONS:
            print(f"[NMAKE] No instructions found for command {BLUE}{command}{RESET}")
            RESULT["sys_time"] += SYS_TIME
            return RESULT

        if command not in USER_OS and command not in INSTRUCTIONS_OS["all"]:
            print(f"[NMAKE] '{command}' is not compatible with your OS, skipping...")
            RESULT["sys_time"] += SYS_TIME
            return RESULT

        steps = INSTRUCTIONS[command]

        if not steps:
            print(f"[NMAKE] No instructions found for command {BLUE}{command}{RESET}")
            RESULT["sys_time"] += SYS_TIME
            return RESULT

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
                RESULT["last_command"] = step
                RESULT["last_returncode"] = result["returncode"]
            else:
                START = perf_counter_ns()
                result = execute(step)
                END = perf_counter_ns()
                SYS_TIME += END - START
                RESULT["last_command"] = step
                RESULT["last_returncode"] = result["returncode"]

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
                    RESULT["sys_time"] += SYS_TIME
                    RESULT["runned"] += total
                    RESULT["success"] += success_count
                    RESULT["failed"] += failed_count
                    return RESULT

        if failed_count == 0:
            print(f"\n{BOLD}[NMAKE] Success, all returned with code [{GREEN}0{RESET}]{RESET}")

        elif success_count > 0:
            print(f"\n{BOLD}[NMAKE] Partial success, {success_count}/{total} commands succeeded.{RESET}")

        else:
            print(f"\n{BOLD}[NMAKE] All commands failed, return with code [{RED}1{RESET}]{RESET}")

        RESULT["sys_time"] += SYS_TIME
        RESULT["runned"] += total
        RESULT["success"] += success_count
        RESULT["failed"] += failed_count
        return RESULT

    if command not in INSTRUCTIONS:
        if command == ".":
            command = list(INSTRUCTIONS.keys())[1]

    SYS_TIME_TOTAL = 0
    for dependency in DEPENDENCIES.get(command, []):
        result = execute_command(dependency)

        if pardon:
            SYS_TIME_TOTAL += result["sys_time"]
            RESULT["runned"] += result["runned"]
            RESULT["success"] += result["success"]
            RESULT["failed"] += result["failed"]
            RESULT["last_command"] = result["last_command"]
            RESULT["last_returncode"] = result["last_returncode"]
        else:
            if result["failed"] >= 1:
                SYS_TIME_TOTAL += result["sys_time"]
                RESULT["runned"] += result["runned"]
                RESULT["success"] += result["success"]
                RESULT["failed"] += result["failed"]
                RESULT["last_command"] = result["last_command"]
                RESULT["last_returncode"] = result["last_returncode"]

                print(f"{BOLD}[NMAKE] Dependency execution interrupted due to fails. {result['success']}/{result['runned']} commands succeeded.{RESET}")
                print(f"{DIM}[NMAKE] [In order to ignore any dependency fails run with the --pardon flag]{RESET}")
                return RESULT

    result = execute_command(command)
    SYS_TIME_TOTAL += result["sys_time"]
    RESULT["sys_time"] += SYS_TIME_TOTAL
    RESULT["runned"] += result["runned"]
    RESULT["success"] += result["success"]
    RESULT["failed"] += result["failed"]
    RESULT["last_command"] = result["last_command"]
    RESULT["last_returncode"] = result["last_returncode"]
    return RESULT

def execute_code(command: str, stream=True):    
    RESULT = {
        "sys_time": 0,
        "returncode": 0
    }
    
    def execute_command(command: str):
        RESULT = {
            "sys_time": 0,
            "returncode": 0
        }

        SYS_TIME = 0

        print(f"{DIM}$ {command}{RESET}")

        if stream:
            START = perf_counter_ns()
            result = execute_stream(command)
            END = perf_counter_ns()
            SYS_TIME += END - START
            RESULT["returncode"] = result["returncode"]
        else:
            START = perf_counter_ns()
            result = execute(command)
            END = perf_counter_ns()
            SYS_TIME += END - START
            RESULT["returncode"] = result["returncode"]

            if result["success"]:
                if not stream and result.get("stdout"):
                    print(result["stdout"])

                print(f">>> [NMAKE] Success, return with code [{GREEN}{result['returncode']}{RESET}]\n")

            else:
                if not stream and result.get("stdout"):
                    print(result["stdout"])

                print(f">>> [NMAKE] Error, return with code [{RED}{result['returncode']}{RESET}]:")

                if result.get("stderr"):
                    print(fr"{DIM}    \{result["stderr"]}{RESET}")

        RESULT["sys_time"] += SYS_TIME
        return RESULT

    SYS_TIME_TOTAL = 0

    result = execute_command(smart_decode(command))
    SYS_TIME_TOTAL += result["sys_time"]
    RESULT["sys_time"] += SYS_TIME_TOTAL
    RESULT["returncode"] = result["returncode"]
    return RESULT

def create_instructions(command: str, INSTRUCTIONS: dict[str, list[str]], DEPENDENCIES: dict[str, list[str]]):  
    RESULT = []
    
    def execute_command(command: str, dependecies=False):
        RESULT = []

        if not INSTRUCTIONS:
            print("[NMAKE] No instructions found on the Makefile")
            return RESULT

        if command not in INSTRUCTIONS:
            print(f"[NMAKE] No instructions found for command {BLUE}{command}{RESET}")
            return RESULT

        steps = INSTRUCTIONS[command]

        if not steps:
            print(f"[NMAKE] No instructions found for command {BLUE}{command}{RESET}")
            return RESULT

        print("- Appending dependecie..." if dependecies else "\n- Appending main command")
        for step in steps:
            print(f"{DIM}+ {step}{RESET}")
            RESULT.append(step)

        return RESULT

    if command not in INSTRUCTIONS:
        if command == ".":
            command = list(INSTRUCTIONS.keys())[1]

    for dependency in DEPENDENCIES.get(command, []):
        RESULT.append(execute_command(dependency, dependecies=True))

    RESULT.append(execute_command(command))

    FINAL = " && ".join(x for xs in RESULT for x in xs)
    return FINAL


def lookup_instructions(INSTRUCTIONS: dict[str, list[str]], DEPENDENCIES: dict[str, list[str]], INSTRUCTIONS_OS: dict[str, list[str]], path: Path, command=None):
    USER_OS = INSTRUCTIONS_OS.get(platform.system().lower(), [])
    ALL_OS = INSTRUCTIONS_OS.get("all", [])

    def check(command, parents=None):
        parents = parents or set()

        if command in parents:
            return {
                "command": command,
                "compatible": False,
                "error": "circular dependency",
                "steps": [],
                "dependencies": []
            }

        if command not in INSTRUCTIONS:
            return {
                "command": command,
                "compatible": False,
                "error": "not found",
                "steps": [],
                "dependencies": []
            }

        COMMAND_OS = [
            OS
            for OS, COMMANDS in INSTRUCTIONS_OS.items()
            if command in COMMANDS
        ]

        dependencies = [
            check(dependency, parents | {command})
            for dependency in DEPENDENCIES.get(command, [])
        ]

        compatible = (
            (command in USER_OS or command in ALL_OS)
            and all(dependency["compatible"] for dependency in dependencies)
        )

        return {
            "command": command,
            "compatible": compatible,
            "error": None,
            "os": "/".join(COMMAND_OS) or "unknown",
            "steps": INSTRUCTIONS[command],
            "dependencies": dependencies
        }

    def display(node, prefix="", last=True):
        branch = "└── " if last else "├── "
        STATUS = GREEN + "V" + RESET if node["compatible"] else RED + "X" + RESET

        os_name = node.get("error") or node.get("os", "unknown")

        print(f"{prefix}{branch}[{STATUS}] {node['command']} ({os_name})")

        CHILDREN = (
            [("step", step) for step in node["steps"]]
            + [("dependency", dependency) for dependency in node["dependencies"]]
        )

        child_prefix = prefix + ("    " if last else "│   ")

        for i, (kind, child) in enumerate(CHILDREN):
            is_last = i == len(CHILDREN) - 1

            if kind == "step":
                branch = "└── " if is_last else "├── "
                print(f"{child_prefix}{branch}{DIM}$ {child}{RESET}")
            else:
                display(child, child_prefix, is_last)

    COMMANDS = [command] if command else list(INSTRUCTIONS.keys())
    RESULTS = []

    MAKEFILE_PATH = Path(path / "Makefile")

    print(
        f"{BOLD}Look Up on the Makefile "
        f"({platform.system()}){RESET}\n\n{MAKEFILE_PATH}"
    )

    for target in COMMANDS:
        if not target:
            continue

        RESULTS.append(check(target))

    for i, result in enumerate(RESULTS):
        display(result, last=i == len(RESULTS) - 1)
