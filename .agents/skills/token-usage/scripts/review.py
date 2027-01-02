#!/usr/bin/env python3
"""Read-only Codex task usage review. All times in the report are UTC."""
import argparse
from collections import Counter, defaultdict
from datetime import datetime
import json
import os
from pathlib import Path
import re
import shutil
import sqlite3
import subprocess

HOME = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")
UUID = re.compile(r"[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}", re.I)
WARN = set()


def records(path, header=False):
    proc = None
    try:
        if path.suffix == ".zst":
            proc = subprocess.Popen(["zstd", "-qdc", str(path)], stdout=subprocess.PIPE,
                                    stderr=subprocess.DEVNULL)
            stream = proc.stdout
        else:
            stream = path.open("rb")
        with stream:
            for line in stream:
                try:
                    yield json.loads(line)
                except ValueError:
                    WARN.add("存在不完整日志行")
                if header:
                    break
    except OSError:
        WARN.add("部分日志无法读取，请检查权限和 zstd")
    finally:
        if proc and proc.wait() and not header:
            WARN.add("压缩日志未完整读取")


def files_for_review():
    paths = defaultdict(list)
    for name in ("sessions", "archived_sessions"):
        for path in sorted((HOME / name).rglob("rollout-*.jsonl*")):
            match = UUID.search(path.name)
            if match and path.suffix in (".jsonl", ".zst"):
                paths[match[0]].append(path)
    return paths


def resolve(explicit, files):
    if explicit:
        match = UUID.search(explicit)
        if not match:
            raise SystemExit("请指定主会话链接或完整 UUID")
        return match[0].lower(), "指定会话"
    current = os.environ.get("CODEX_THREAD_ID")
    if not current:
        raise SystemExit("缺少会话上下文，请提供主会话链接或 ID")
    for db in sorted(HOME.glob("state_*.sqlite"), reverse=True):
        try:
            conn = sqlite3.connect(db.as_uri() + "?mode=ro", uri=True, timeout=1)
            try:
                row = conn.execute("SELECT attached_thread_parent_id FROM threads WHERE id=?",
                                   (current,)).fetchone()
            finally:
                conn.close()
            if row and row[0]:
                return row[0], "侧边会话的主会话"
        except sqlite3.Error:
            continue
    for path in files.get(current, []):
        for event in records(path, header=True):
            meta = event["payload"]
            if meta.get("attached_thread"):
                if not meta.get("forked_from_id"):
                    raise SystemExit("侧边会话缺少来源，请指定主会话链接或 ID")
                return meta["forked_from_id"], "侧边会话的主会话"
    return current, "当前会话"


def tasks(paths):
    pending, done = {}, []
    current = None
    for path in sorted(paths, key=lambda p: p.name):
        for event in records(path):
            p = event["payload"]
            kind, tid = p.get("type"), p.get("turn_id")
            if event["type"] == "event_msg" and kind == "task_started":
                current = pending[tid] = dict(turn=tid, root=p.get("root_turn_id") or tid,
                                              start=event["timestamp"], delegated=False)
            elif event["type"] == "event_msg" and kind in ("task_complete", "turn_aborted"):
                task = pending.pop(tid, None)
                if task and kind == "task_complete":
                    task["end"] = event["timestamp"]
                    task["seconds"] = round((stamp(task["end"]) - stamp(task["start"])).total_seconds())
                    done.append(task)
                current = None
            elif current and p.get("name") in ("spawn_agent", "followup_task"):
                current["delegated"] = True
    return sorted(done, key=lambda t: t["end"], reverse=True)


def stamp(ts):
    return datetime.fromisoformat(ts.replace("Z", "+00:00"))


def family(main, files):
    children, roles = defaultdict(set), {main: "主控"}
    for tid, paths in files.items():
        if tid == main:
            continue
        for path in paths:
            for event in records(path, header=True):
                m = event["payload"]
                src = m.get("source")
                spawn = src.get("subagent", {}).get("thread_spawn", {}) if isinstance(src, dict) else {}
                if not spawn and m.get("thread_source") != "subagent":
                    continue
                parent = spawn.get("parent_thread_id") or m.get("parent_thread_id")
                if parent:
                    children[parent].add(tid)
                    roles[tid] = spawn.get("agent_path") or m.get("agent_nickname") or tid[:12]
            if tid in roles:
                break
    group = {main: roles[main]}
    todo = [main]
    while todo:
        for child in sorted(children[todo.pop()]):
            if child not in group:
                group[child] = roles[child]
                todo.append(child)
    return group


def ccusage(files, group, start, end):
    cli = shutil.which("ccusage") or str(Path.home() / ".local/bin/ccusage")
    cmd = [cli, "codex", "session", "--since", start, "--until", end,
           "--timezone", "UTC", "--offline", "--no-cost", "--json"]
    try:
        out = subprocess.run(cmd, capture_output=True, check=True, timeout=90)
        rows = json.loads(out.stdout)["sessions"]
        owners = {p.name.split(".jsonl")[0]: tid for tid in group for p in files[tid]}
        totals = defaultdict(Counter)
        for row in rows:
            key = Path(row["sessionId"]).name.split(".jsonl")[0]
            if key in owners:
                totals[owners[key]].update(cached=row["cacheReadTokens"],
                                           uncached=row["inputTokens"], output=row["outputTokens"])
        return totals
    except (OSError, subprocess.SubprocessError, ValueError, KeyError, TypeError):
        WARN.add("ccusage 不可用或格式不兼容，仅显示日志统计")
        return None


def signals(p, calls, flags):
    kind = p.get("type")
    if kind in ("function_call", "custom_tool_call"):
        name = calls[p.get("call_id")] = p.get("name")
        if name in ("send_message", "sleep"):
            flags[name] += 1
    elif kind in ("function_call_output", "custom_tool_call_output"):
        name = calls.pop(p.get("call_id"), None)
        data = p.get("output", "")
        if isinstance(data, list):
            data = "".join(i.get("text", "") for i in data if isinstance(i, dict))
        if not isinstance(data, str):
            return
        if name == "wait_agent":
            flags["wait_agent"] += 1
            if re.search(r'"timed_out"\s*:\s*true', data):
                flags["wait_timeout"] += 1
        if name == "wait" and data.startswith("Script running") and not data.partition("Output:")[2].strip():
            flags["empty_wait"] += 1
        if len(data) > 4000:
            flags["outputs_over_4000_chars"] += 1


def collect(main, task, group, files):
    days, results, seen, pending = defaultdict(Counter), {}, set(), {}
    start, end = task["start"][:10], task["end"][:10]
    for tid, role in group.items():
        usage, flags, models, calls = Counter(), Counter(), set(), {}
        active = False
        for path in sorted(files[tid], key=lambda p: p.name):
            for event in records(path):
                p, ts = event["payload"], event["timestamp"]
                kind = event["type"]
                if kind == "event_msg" and p.get("type") == "task_started":
                    active = (p.get("turn_id") == task["turn"] if tid == main
                              else p.get("root_turn_id") == task["root"])
                if kind == "event_msg" and p.get("type") == "token_count":
                    pending.pop(tid, None)
                if kind == "response_item" and active:
                    signals(p, calls, flags)
                if kind != "token_usage_record" or (p.get("thread_id") or tid) != tid:
                    continue
                rid = p.get("response_id")
                if not rid:
                    WARN.add("缺少请求 ID 的记录未纳入")
                    continue
                if (tid, rid) in seen:
                    continue
                seen.add((tid, rid))
                u = p.get("usage") or {}
                if not all(k in u for k in ("cached_input_tokens", "input_tokens", "output_tokens")):
                    WARN.add("部分记录缺少用量字段")
                    continue
                v = dict(cached=u["cached_input_tokens"], uncached=u["input_tokens"]-u["cached_input_tokens"],
                         output=u["output_tokens"])
                if start <= ts[:10] <= end:
                    days[tid].update(v)
                selected = (p.get("turn_id") == task["turn"] if tid == main
                            else p.get("root_turn_id") == task["root"])
                if not selected and task["end"] < ts and ts[:10] <= end:
                    pending[tid] = Counter(v)
                if selected:
                    usage.update(v, calls=1)
                    models.add(p.get("model") or "?")
        if usage:
            results[tid] = dict(role=role, models=sorted(models), **usage, signals=dict(flags))
    return days, results, pending


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--thread", help="Codex thread ID or URL")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--list", action="store_true", help="latest 12 completed tasks")
    mode.add_argument("--latest", action="store_true", help="include brief follow-up turns")
    mode.add_argument("--turn", help="unique completed turn ID prefix")
    args = parser.parse_args()
    files = files_for_review()
    target, source = resolve(args.thread, files)
    if not files.get(target):
        raise SystemExit("未在本机找到目标会话日志，请核实主机和会话 ID")
    done = tasks(files[target])
    if not done:
        raise SystemExit("没有可识别的已完成请求，请检查日志及 zstd 支持")
    if args.list:
        print(json.dumps(dict(thread=target, tasks=done[:12], warnings=sorted(WARN)), ensure_ascii=False))
        return
    if args.turn:
        match = [t for t in done if t["turn"].startswith(args.turn)]
        if len(match) != 1:
            raise SystemExit("请用 --list 选择唯一的已完成轮次")
        task = match[0]
    else:
        task = next((t for t in done if args.latest or t["delegated"] or t["seconds"] >= 300), done[0])
    group = family(target, files)
    days, results, pending = collect(target, task, group, files)
    check = ccusage(files, group, task["start"][:10], task["end"][:10])
    if target not in results:
        raise SystemExit("该轮缺少主控逐请求用量，无法可靠拆分，不能用整日用量代替")
    if task["delegated"] and len(results) == 1:
        WARN.add("发现派工但没有可关联的子代理用量，可能不完整")
    status = "unavailable"
    if check is not None:
        mismatch = [tid for tid in group if days[tid] != check[tid]]
        status = "matched"
        if mismatch and all(t in pending and check[t] + pending[t] == days[t] for t in mismatch):
            status = "matched_except_later_pending_request"
            WARN.add("全日差额恰为目标任务之后尚无 token_count 回执的末次请求，未计入本轮")
        elif mismatch:
            status = "mismatch"
            WARN.add(f"同日会话用量与 ccusage 有 {len(mismatch)} 个线程未对齐，表中按逐请求记录")
    total = {k: sum(r[k] for r in results.values()) for k in ("cached", "uncached", "output", "calls")}
    print(json.dumps(dict(source=source, thread=target, task=task, agents=results, total=total,
                          ccusage_day_check=status,
                          warnings=sorted(WARN)), ensure_ascii=False))


if __name__ == "__main__":
    main()
