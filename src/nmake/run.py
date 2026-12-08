import queue
import threading
import subprocess

def execute(command: str) -> dict:
    try:
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace"
        )

        return {
            "success": result.returncode == 0,
            "stdout": result.stdout,
            "stderr": result.stderr,
            "returncode": result.returncode
        }

    except Exception as e:
        return {
            "success": False,
            "stdout": "",
            "stderr": str(e),
            "returncode": -1
        }

def execute_stream(command: str, stream: bool = True) -> dict:
    try:
        process = subprocess.Popen(
            command,
            shell=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            errors="replace",
            bufsize=1
        )

        output_queue = queue.Queue()
        finished = object()

        def read_output(pipe, name):
            try:
                for line in pipe:
                    output_queue.put((name, line))
            finally:
                pipe.close()
                output_queue.put((name, finished))

        threads = [
            threading.Thread(
                target=read_output,
                args=(process.stdout, "stdout")
            ),
            threading.Thread(
                target=read_output,
                args=(process.stderr, "stderr")
            )
        ]

        for thread in threads:
            thread.start()

        outputs = {
            "stdout": [],
            "stderr": []
        }

        completed = 0

        while completed < 2:
            name, line = output_queue.get()

            if line is finished:
                completed += 1
                continue

            outputs[name].append(line)

            if stream:
                print(line, end="", flush=True)

        returncode = process.wait()

        return {
            "success": returncode == 0,
            "stdout": "".join(outputs["stdout"]),
            "stderr": "".join(outputs["stderr"]),
            "returncode": returncode
        }

    except Exception as e:
        return {
            "success": False,
            "stdout": "",
            "stderr": str(e),
            "returncode": -1
        }