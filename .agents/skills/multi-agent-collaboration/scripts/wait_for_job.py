#!/usr/bin/env python3
"""Quiet foreground runner and read-only job watcher. See references/long-jobs.md."""
import argparse
import json
import math
from pathlib import Path
import re
import signal
import stat
import subprocess
import sys
import time


def positive(value):
    value = float(value)
    if not math.isfinite(value) or value <= 0:
        raise argparse.ArgumentTypeError("expected a positive, finite number of seconds")
    return value


def report(state, **fields):
    try:
        print(json.dumps({"state": state, **fields}, ensure_ascii=False), flush=True)
    except BrokenPipeError:
        sys.stdout = None
        return 3
    if state in ("succeeded", "ready"):
        return 0
    return 1 if state == "failed" else 3


def publish(path, value):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(str(value) + "\n", encoding="ascii")
    tmp.replace(path)


def run(args):
    # Creating the job directory exclusively also guards against a duplicate launch.
    try:
        args.dir.mkdir(mode=0o700)
    except FileExistsError:
        return report("not_started", reason="directory_exists")
    with (args.dir / "process.log").open("xb") as log:
        with subprocess.Popen(args.command, stdin=subprocess.DEVNULL,
                              stdout=log, stderr=subprocess.STDOUT) as child:
            publish(args.dir / "child.pid", child.pid)
            code = child.wait()
    publish(args.dir / "exit.code", code)
    return report("succeeded" if code == 0 else "failed", exit_code=code)


def proc_identity(pid):
    # Commands can contain spaces and ')' characters. Field 22 is starttime.
    if not Path("/proc/self/stat").is_file():
        raise RuntimeError("Linux procfs required")
    try:
        fields = Path(f"/proc/{pid}/stat").read_bytes().rsplit(b") ", 1)[1].split()
    except (FileNotFoundError, ProcessLookupError):
        return None
    return None if fields[0] in (b"Z", b"X") else fields[19]


def progress_key(path):
    try:
        info = path.stat()
    except FileNotFoundError:
        return None
    return info.st_ino, info.st_size, info.st_mtime_ns


def check(args, remaining, identity):
    if args.exit_file:
        try:
            if not stat.S_ISREG(args.exit_file.stat().st_mode):
                return report("unknown", reason="exit_file_not_regular")
            with args.exit_file.open("rb") as f:
                data = f.read(33)
        except FileNotFoundError:
            return None
        if len(data) > 32 or not re.fullmatch(rb"-?[0-9]{1,10}", data.strip()):
            return report("unknown", reason="invalid_exit_file")
        code = int(data)
        return report("succeeded" if code == 0 else "failed", exit_code=code)
    if args.pid is not None:
        if identity is None or proc_identity(args.pid) != identity:
            return report("exited_unknown", pid=args.pid)
        return None

    # An adapter observes one snapshot. Never forward its raw output or errors.
    try:
        probe = subprocess.run([sys.executable, str(args.probe.absolute()), *args.command],
                               stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                               stderr=subprocess.DEVNULL, timeout=min(remaining, args.probe_timeout))
    except subprocess.TimeoutExpired:
        return report("probe_timeout")
    if probe.returncode:
        return report("probe_error", exit_code=probe.returncode)
    state = probe.stdout.strip()
    if state == b"running":
        return None
    if state in (b"succeeded", b"failed", b"ready"):
        return report(state.decode("ascii"))
    return report("unknown", reason="invalid_probe_reply")


def watch(args):
    # Non-interactive shells may start a background watcher with SIGINT ignored.
    # Only interrupt this observer, never signal the job it observes.
    signal.signal(signal.SIGINT, signal.default_int_handler)
    started = time.monotonic()
    deadline = started + args.timeout
    identity = proc_identity(args.pid) if args.pid else None
    last_change = started
    key = progress_key(args.progress) if args.progress else None
    while True:
        remaining = deadline - time.monotonic()
        # At the deadline take one last cheap local snapshot, never start a new probe.
        if remaining <= 0 and args.probe:
            return report("timeout")
        result = check(args, remaining, identity)
        if result is not None:
            return result
        now = time.monotonic()
        if now >= deadline:
            return report("timeout")
        wake = min(deadline, now + args.interval)
        if args.progress:
            current = progress_key(args.progress)
            if current != key:
                key, last_change = current, now
            if now - last_change >= args.stall_after:
                return report("stalled")
            wake = min(wake, last_change + args.stall_after)
        time.sleep(max(0, wake - now))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="mode", required=True)
    runner = modes.add_parser("run", help="run one foreground command in the current cwd")
    runner.add_argument("--dir", required=True, type=Path, help="new private job directory")
    runner.add_argument("command", nargs=argparse.REMAINDER, help="-- command [args ...]")
    watcher = modes.add_parser("watch", help="observe an existing job, never restart or stop it")
    signal = watcher.add_mutually_exclusive_group(required=True)
    signal.add_argument("--exit-file", type=Path, help="fresh atomically published numeric exit code")
    signal.add_argument("--pid", type=int, help="Linux PID, disappearance gives unknown outcome")
    signal.add_argument("--probe", type=Path, help="trusted single-check Python adapter")
    watcher.add_argument("--timeout", type=positive, required=True, help="total watch budget in seconds")
    watcher.add_argument("--interval", type=positive, default=15, help="local check interval in seconds")
    watcher.add_argument("--probe-timeout", type=positive, default=30, help="per-check timeout in seconds")
    watcher.add_argument("--progress", type=Path, help="reliable changing file for stall detection")
    watcher.add_argument("--stall-after", type=positive, help="seconds without file change")
    watcher.add_argument("command", nargs=argparse.REMAINDER, help="-- [probe arguments ...]")
    args = parser.parse_args()
    if args.command[:1] == ["--"]:
        args.command = args.command[1:]
    if args.mode == "run":
        if not args.command:
            parser.error("run needs a command after --")
        return run(args)
    if args.command and not args.probe:
        parser.error("only --probe takes extra arguments")
    if bool(args.progress) != bool(args.stall_after):
        parser.error("use --progress and --stall-after together")
    if args.pid is not None and args.pid <= 0:
        parser.error("invalid PID")
    return watch(args)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        sys.exit(report("interrupted"))
    except (OSError, RuntimeError, IndexError) as error:
        sys.exit(report("unknown", reason=type(error).__name__, errno=getattr(error, "errno", None)))
