#!/usr/bin/env python3
"""Keep independent, private supervisor examples outside projects and the Skill."""
import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import sys
import tempfile

DEFAULT_ROOT = Path.home() / ".local/share/multi-agent-collaboration/supervisors"


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def label(text):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,63}", text):
        raise argparse.ArgumentTypeError("use a short alias or ID with letters, digits, ., _ or -")
    return text


def note(text):
    if not text.strip() or len(text) > 280 or not text.isprintable():
        raise argparse.ArgumentTypeError("use one short, redacted line (max 280 characters)")
    return text.strip()


def save(folder, record):
    with tempfile.NamedTemporaryFile(dir=folder, mode="w", encoding="utf-8", delete=False) as f:
        json.dump(record, f, indent=2, ensure_ascii=False)
        f.write("\n")
    os.replace(f.name, folder / "record.json")


def create(args):
    created = now()
    day = args.root / created[:10]
    day.mkdir(parents=True, exist_ok=True, mode=0o700)
    folder = Path(tempfile.mkdtemp(prefix=args.kind + "-", dir=day))
    save(folder, {"created_utc": created, "kind": args.kind, "project": args.project,
                  "thread": args.thread, "reason": args.reason, "validation": "draft",
                  "candidate": False})
    print(folder)


def finish(args):
    folder = args.folder.resolve(strict=True)
    if folder.parent.parent != args.root.resolve() or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", folder.parent.name):
        raise ValueError("not an archive sample")
    with (folder / "record.json").open(encoding="utf-8") as f:
        record = json.load(f)
    if record["validation"] != "draft":
        raise ValueError("sample already finalized; keep revisions separate")
    sources = sorted(p.name for p in folder.iterdir()
                     if p.is_file() and not p.is_symlink() and p.suffix in (".py", ".sh"))
    if not sources:
        raise ValueError("no .py or .sh supervisor in sample")
    if args.candidate and args.validation != "verified":
        raise ValueError("only verified samples can be candidates")
    record.update(validation=args.validation, note=args.note, candidate=args.candidate,
                  sources=sources, finished_utc=now())
    save(folder, record)
    print(folder)


def samples(root):
    base = root.resolve()
    for path in root.glob("*/*/record.json"):
        try:
            if path.is_symlink() or path.resolve().parent.parent.parent != base:
                continue
            data = json.loads(path.read_text(encoding="utf-8"))
            keys = ("kind", "project", "validation", "candidate", "reason", "created_utc")
            record = {k: data[k] for k in keys}
            label(record["kind"])
            yield path.parent, record
        except (OSError, ValueError, KeyError, TypeError, argparse.ArgumentTypeError):
            print(f"Unreadable record: {path}", file=sys.stderr)


def show(args):
    if args.limit < 1:
        raise ValueError("limit must be positive")
    matches = []
    for folder, record in samples(args.root):
        if args.kind and record["kind"] != args.kind:
            continue
        if args.candidates and not record["candidate"]:
            continue
        created = record.pop("created_utc")
        matches.append((created, json.dumps(dict(folder=str(folder), **record), ensure_ascii=False)))
    for _, row in sorted(matches, reverse=True)[:args.limit]:
        print(row)


def summary(args):
    counts = defaultdict(Counter)
    for _, record in samples(args.root):
        group = counts[record["kind"]]
        group["total"] += 1
        group[record["validation"]] += 1
        group["candidates"] += int(record["candidate"])
    print("kind  total  verified  failed  inconclusive  draft  candidates")
    for kind, group in sorted(counts.items(), key=lambda item: (-item[1]["total"], item[0])):
        print(kind, *(group[k] for k in ("total", "verified", "failed", "inconclusive", "draft", "candidates")))


def main():
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=DEFAULT_ROOT, help="override for an approved location or isolated test")
    commands = parser.add_subparsers(required=True)
    commands.add_parser("summary", help="count examples and candidates by kind").set_defaults(action=summary)
    new = commands.add_parser("new", help="reserve a unique folder and print its path")
    new.add_argument("kind", type=label, help="e.g. gpu-batch, download, queue, service")
    new.add_argument("--project", type=label, required=True, help="non-secret project alias")
    new.add_argument("--thread", type=label, help="optional known Codex thread ID")
    new.add_argument("--reason", type=note, required=True, help="why built-in monitoring does not fit")
    new.set_defaults(action=create)
    done = commands.add_parser("finish", help="record the supervisor validation, not the job outcome")
    done.add_argument("folder", type=Path)
    done.add_argument("validation", choices=("verified", "failed", "inconclusive"))
    done.add_argument("--note", type=note, required=True, help="signals, test evidence and limits")
    done.add_argument("--candidate", action="store_true", help="suggest review for reuse")
    done.set_defaults(action=finish)
    listing = commands.add_parser("list", help="show newest samples without executing code")
    listing.add_argument("--kind", type=label)
    listing.add_argument("--limit", type=int, default=10)
    listing.add_argument("--candidates", action="store_true")
    listing.set_defaults(action=show)
    args = parser.parse_args()
    args.root = args.root.expanduser().resolve()
    try:
        args.action(args)
    except (KeyError, ValueError, OSError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
