from __future__ import annotations

import os
import signal
import subprocess
import sys
import time

from app.config import get_settings

settings = get_settings()

WORKER_COMMANDS = [
    (
        "celery",
        [
            sys.executable,
            "-m",
            "celery",
            "-A",
            "parallel_image_processor.celery_app",
            "worker",
            "--loglevel=info",
            "--queues",
            f"{settings.small_image_queue},{settings.large_image_queue}",
        ],
    ),
    (
        "rabbit-consumer",
        [sys.executable, "-m", "consumer.worker"],
    ),
]

processes: list[subprocess.Popen[str]] = []
shutting_down = False


def terminate_all() -> None:
    global shutting_down
    if shutting_down:
        return

    shutting_down = True

    for process in processes:
        if process.poll() is None:
            process.terminate()

    deadline = time.time() + 10
    while time.time() < deadline:
        if all(process.poll() is not None for process in processes):
            return
        time.sleep(0.2)

    for process in processes:
        if process.poll() is None:
            process.kill()


def handle_signal(signum, frame) -> None:  # noqa: ARG001
    terminate_all()
    raise SystemExit(0)


def main() -> int:
    signal.signal(signal.SIGTERM, handle_signal)
    signal.signal(signal.SIGINT, handle_signal)

    environment = os.environ.copy()

    for name, command in WORKER_COMMANDS:
        process = subprocess.Popen(command, env=environment)
        processes.append(process)
        print(f"started {name} pid={process.pid}", flush=True)

    try:
        while True:
            for process, (name, _) in zip(processes, WORKER_COMMANDS, strict=True):
                return_code = process.poll()
                if return_code is not None:
                    print(
                        f"{name} exited with code {return_code}, stopping all workers",
                        flush=True,
                    )
                    terminate_all()
                    return return_code
            time.sleep(1)
    finally:
        terminate_all()


if __name__ == "__main__":
    raise SystemExit(main())
