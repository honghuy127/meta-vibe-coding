"""Bounded subprocess exchange with the coding-agent CLIs."""

import asyncio
import logging
import os
import signal
import sys
import time
from collections.abc import Callable

from .core import FlowError

STOP_SECONDS = 5  # How long to wait for a stopped agent process to end.
log = logging.getLogger("meta_vibe_coding")


class CliFailure(FlowError):
    """Keep bounded stdout available for native error classification, never display it."""

    def __init__(self, stdout: bytes):
        super().__init__("unavailable", "The agent process failed. Check its installation and account configuration.")
        self.stdout = stdout


def still_running() -> FlowError:
    return FlowError("still_running", "The agent did not finish and could not be stopped, so it may still be running. Your answers are retained.")


def group_exists(pid: int) -> bool:
    try:
        os.killpg(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        pass
    return True


def kill_group(pid: int) -> bool:
    """Signal every process of the group; true when none is left."""
    try:
        os.killpg(pid, signal.SIGKILL)
    except ProcessLookupError:
        return True
    except PermissionError:
        pass  # On macOS also for a group that has exited but is not reaped yet.
    return False


async def end_group(pid: int) -> None:
    """Return once no process of the group is left. The first process can end before the ones it started."""
    while not kill_group(pid):
        await asyncio.sleep(0.02)


async def run_cli(args: list[str], *, content: str, cwd: str, env: dict[str, str], timeout: float,
                  capture: Callable[[bytes, bytes, int | None], None] | None = None,
                  on_start: Callable[[], None] | None = None,
                  on_survivor: Callable[[int], None] | None = None) -> bytes:
    """No shell; bound both output streams and stop the process group on failure."""
    if timeout <= 0:
        raise TimeoutError()
    started = time.perf_counter()
    # asyncio's subprocess transport closes/kills an in-progress spawn on cancellation.
    process = await asyncio.wait_for(asyncio.create_subprocess_exec(*args, cwd=cwd, env=env,
        stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE, start_new_session=True), timeout)
    if on_start is not None:
        on_start()

    outputs = [bytearray(), bytearray()]

    async def read(stream, limit, output):
        while chunk := await stream.read(min(65_536, limit + 1 - len(output))):
            output.extend(chunk)
            if len(output) > limit:
                raise FlowError("invalid_output", "The agent output exceeded the prototype limit.")
        return bytes(output)

    readers = []

    async def exchange():
        process.stdin.write(content.encode("utf-8"))
        await process.stdin.drain()
        process.stdin.close()
        readers.extend([asyncio.create_task(read(process.stdout, 1_000_000, outputs[0])),
                        asyncio.create_task(read(process.stderr, 128_000, outputs[1]))])
        stdout, _stderr, _returncode = await asyncio.gather(*readers, process.wait())
        if process.returncode:
            raise CliFailure(stdout)
        return stdout

    try:
        return await asyncio.wait_for(exchange(), max(0, timeout - (time.perf_counter() - started)))
    finally:
        stopped = True
        # Descendants must not survive a cancelled or timed-out request. The first signal goes out before any
        # await: when the server is stopped, every await here is cancelled again.
        kill_group(process.pid)
        try:
            await asyncio.wait_for(asyncio.gather(end_group(process.pid), process.wait()), STOP_SECONDS)
        except TimeoutError:  # The signal was really refused. Say so instead of waiting for as long as it runs.
            stopped = False
            log.error("The agent process %s could not be stopped and may still be running.", process.pid)
            if on_survivor is not None:
                on_survivor(process.pid)
        except asyncio.CancelledError:  # A forced stop of the server leaves no time to find out.
            log.error("The server stopped before the agent process %s was seen to end. Check that it is not running.", process.pid)
            raise
        for task in readers:
            task.cancel()
        await asyncio.gather(*readers, return_exceptions=True)
        if capture is not None:
            capture(bytes(outputs[0]), bytes(outputs[1]), process.returncode)
        if not stopped and isinstance(sys.exception(), Exception):  # A complete result, or a cancellation, stands.
            raise still_running()
