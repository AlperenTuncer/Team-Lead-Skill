#!/usr/bin/env python3
"""agent-pulse: checks whether running Codex / Gemini (agy) / Claude (claude -p) processes and
Claude Code sub-agents are stuck. Read-only; it never stops a process and never calls a model.
Works on macOS, Linux and Windows; needs no extra packages.

Usage (on Windows use `py -3` or `python` instead of `python3`):
  python3 agent-pulse.py                    # one-off table
  python3 agent-pulse.py --threshold 180    # this many seconds of silence counts as "stuck" (default 180)
  python3 agent-pulse.py --watch 60         # repeat every 60 s (exit with Ctrl+C)
  python3 agent-pulse.py --json             # machine-readable output
  python3 agent-pulse.py --window 3         # how many hours back to look for Claude Code sub-agents (default 3)
  python3 agent-pulse.py --log a.log --log b.log
                                            # these files are checked when a process's output file is not found

Exit code: 0 = nothing stuck, 1 = at least one agent is STUCK.

Statuses:
  RUNNING   last output is newer than the threshold
  QUIET     no output for longer than the threshold but the CPU is busy (long thinking/render possible)
  STUCK     no output for longer than the threshold and the CPU is idle, or a known stuck sign is present
  DONE      (Claude Code sub-agent only) the transcript looks finished
  STOPPED   (Claude Code sub-agent only) the user stopped it by hand; not running, not counted as stuck

Platform differences:
  macOS/Linux  processes are found with `ps`, the output file and stdin with `lsof` (on Linux, /proc if
               lsof is missing).
  Windows      processes are read with PowerShell (`Get-CimInstance Win32_Process`). Windows does not say
               which file a process's output is redirected to, so the output file is taken from the
               `-o <file>` value on the command line and from the files you pass with `--log`.
               The "waiting on stdin" guess cannot be made on Windows; it is caught from signs in the log.
"""
import argparse, glob, json, os, re, shutil, subprocess, sys, time
from datetime import datetime

WINDOWS = os.name == "nt"
HOME = os.path.expanduser("~")
EMPTY_INPUT = ("/dev/null", "NUL", "nul")
WRAPPERS = ("node", "bun", "deno", "npx", "sh", "bash", "zsh", "cmd", "powershell", "pwsh", "env", "winpty")
SIGNS = [
    (r"Reading (additional input|prompt) from stdin", "waiting on stdin (bash: append `< /dev/null` to the command; PowerShell: `$null | <command>`)"),
    (r"No prompt provided via stdin", "prompt did not arrive (argument order: prompt, then -i)"),
    (r"took \"--\w+\" as its prompt", "agy did not get the prompt (put the prompt right after -p)"),
    (r"rate limit|usage limit|\b429\b|quota exceeded|RESOURCE_EXHAUSTED", "quota/limit exhausted"),
    (r"PreToolUse Failed", "a hook rejected it (PreToolUse Failed)"),
    (r"waiting for approval|Do you want to|Allow this|\(y/n\)", "waiting for approval"),
    (r"not logged in|login required|401 Unauthorized|Failed to authenticate", "login required"),
]

# Windows: the instantaneous percentage comes from the CPU-time difference between two samples (takes ~1 s).
PS_PROCESSES = r"""
$ErrorActionPreference = 'SilentlyContinue'
[Console]::OutputEncoding = [Text.Encoding]::UTF8
$a = Get-CimInstance Win32_Process | Select-Object ProcessId, KernelModeTime, UserModeTime
Start-Sleep -Milliseconds 1000
$b = Get-CimInstance Win32_Process
$h = @{}
foreach ($p in $a) { $h[[int]$p.ProcessId] = [double]$p.KernelModeTime + [double]$p.UserModeTime }
$now = Get-Date
$b | ForEach-Object {
  $t = [double]$_.KernelModeTime + [double]$_.UserModeTime
  $o = $h[[int]$_.ProcessId]; if ($null -eq $o) { $o = $t }
  $s = 0; if ($_.CreationDate) { $s = [int]($now - $_.CreationDate).TotalSeconds }
  [pscustomobject]@{ pid = [int]$_.ProcessId; ppid = [int]$_.ParentProcessId; elapsed = $s
                     cpu = [math]::Round(($t - $o) / 100000, 1); command = [string]$_.CommandLine }
} | ConvertTo-Json -Compress
"""


def run(command, timeout=10):
    try:
        return subprocess.run(command, capture_output=True, text=True, encoding="utf-8",
                              errors="replace", timeout=timeout).stdout or ""
    except Exception:
        return ""


def etime_seconds(s):
    # ps etime: [[dd-]hh:]mm:ss
    days = 0
    if "-" in s:
        d, s = s.split("-", 1)
        days = int(d)
    p = [int(x) for x in s.split(":")]
    while len(p) < 3:
        p.insert(0, 0)
    return days * 86400 + p[0] * 3600 + p[1] * 60 + p[2]


def process_list_posix():
    result = []
    for line in run(["ps", "-axo", "pid=,ppid=,etime=,pcpu=,command="]).splitlines():
        p = line.split(None, 4)
        if len(p) < 5:
            continue
        try:
            result.append({"pid": p[0], "ppid": p[1], "elapsed": etime_seconds(p[2]), "cpu": float(p[3]), "command": p[4]})
        except ValueError:
            continue
    return result


def parse_windows_json(text):
    """Turns the PowerShell output (a single object or an array) into a process list."""
    try:
        data = json.loads(text)
    except Exception:
        return []
    if isinstance(data, dict):
        data = [data]
    result = []
    for v in data:
        if not isinstance(v, dict) or not v.get("command"):
            continue
        result.append({"pid": str(v.get("pid")), "ppid": str(v.get("ppid")), "elapsed": int(v.get("elapsed") or 0),
                       "cpu": float(v.get("cpu") or 0), "command": str(v["command"])})
    return result


def process_list_windows():
    for shell in ("powershell", "pwsh"):
        if shutil.which(shell):
            output = run([shell, "-NoProfile", "-NonInteractive", "-Command", PS_PROCESSES], timeout=40)
            result = parse_windows_json(output)
            if result:
                return result
    return []


def fd_target(pid, fd):
    """The path an fd of the process (0=stdin, 1=stdout, cwd) points to. Unknown on Windows."""
    if WINDOWS:
        return ""
    if shutil.which("lsof"):
        for line in run(["lsof", "-a", "-p", str(pid), "-d", str(fd), "-Fn"]).splitlines():
            if line.startswith("n"):
                return line[1:]
    try:  # on Linux when lsof is missing
        return os.readlink(f"/proc/{pid}/cwd" if fd == "cwd" else f"/proc/{pid}/fd/{fd}")
    except Exception:
        return ""


def tail(path, nbytes=4000):
    try:
        with open(path, "rb") as f:
            f.seek(0, 2)
            f.seek(max(0, f.tell() - nbytes))
            return f.read().decode("utf-8", "replace")
    except Exception:
        return ""


def find_sign(text):
    for pattern, explanation in SIGNS:
        if re.search(pattern, text, re.I):
            return explanation
    return ""


def find_type(command):
    """Agent type from the command line: codex | gemini | claude | ''."""
    # The desktop apps' own background processes are not agents.
    if ".app/Contents/" in command or "agent-pulse" in command or "ajan-nabiz" in command or "\\WindowsApps\\" in command:
        return ""
    parts = [x.strip('"') for x in re.findall(r'"[^"]*"|\S+', command)]
    name = lambda x: re.sub(r"\.(exe|cmd|bat|ps1|js|mjs)$", "", os.path.basename(x.replace("\\", "/")).lower())
    # The agent command is first, or right behind a wrapper:
    # `codex exec ...`, `node /path/codex exec ...`, `cmd /c codex exec ...`, `"C:\Program Files\nodejs\node.exe" ...\codex.js exec ...`
    for i, x in enumerate(parts[:5]):
        if name(x) in ("codex", "agy", "claude"):
            tool, rest = name(x), parts[i + 1:]
            break
        if not (name(x) in WRAPPERS or x.startswith("-") or x.lower() == "/c"):
            return ""
    else:
        return ""
    if tool == "codex":
        return "codex" if "exec" in rest[:5] else ""
    if any(k in ("-p", "--print", "--prompt") or k.startswith(("-p=", "--print=", "--prompt=")) for k in rest):
        return "gemini" if tool == "agy" else "claude"
    return ""


def output_in_command(command):
    """The output file given with `-o <file>` / `--output-last-message <file>` (if any)."""
    m = re.search(r"\s(?:-o|--output-last-message)[\s=]+(\"[^\"]+\"|'[^']+'|\S+)", command)
    return m.group(1).strip("\"'") if m else ""


def codex_rollout(start_ts):
    """The Codex session record closest to the process start (within 90 s)."""
    best, diff = "", 91
    day = datetime.fromtimestamp(start_ts)
    for d in {day.strftime("%Y/%m/%d"), datetime.now().strftime("%Y/%m/%d")}:
        for path in glob.glob(os.path.join(HOME, ".codex", "sessions", *d.split("/"), "rollout-*.jsonl")):
            m = re.search(r"rollout-(\d{4}-\d{2}-\d{2}T\d{2}-\d{2}-\d{2})", path)
            if not m:
                continue
            t = datetime.strptime(m.group(1), "%Y-%m-%dT%H-%M-%S").timestamp()
            if abs(t - start_ts) < diff:
                best, diff = path, abs(t - start_ts)
    return best


def processes(threshold, plist=None, extra_logs=()):
    now = time.time()
    if plist is None:
        plist = process_list_windows() if WINDOWS else process_list_posix()
    result, candidates, children, cpus = [], [], {}, {}
    for s in plist:
        children.setdefault(s["ppid"], []).append(s["pid"])
        cpus[s["pid"]] = s["cpu"]
        kind = find_type(s["command"])
        if kind:
            candidates.append((s, kind))
    for s, kind in candidates:
        pid, command, elapsed = s["pid"], s["command"], s["elapsed"]
        # If both a wrapper (node/sh/cmd) and the real process match, count only the child.
        if any(a["ppid"] == pid for a, _ in candidates):
            continue
        # Commands the agent launched (tests, renders) count as work too: sum the CPU of the child processes.
        stack, cpu, seen = [pid], 0.0, set()
        while stack:
            x = stack.pop()
            if x in seen:
                continue
            seen.add(x)
            cpu += cpus.get(x, 0.0)
            stack.extend(children.get(x, []))
        cwd, stdin, stdout = fd_target(pid, "cwd"), fd_target(pid, 0), fd_target(pid, 1)
        times, text, log = [], "", ""
        candidate_files = [stdout, output_in_command(command)]
        if not (stdout and os.path.isfile(stdout)):
            candidate_files += list(extra_logs)   # if the output file is unknown, the ones the user gave
        for path in candidate_files:
            if path and os.path.isfile(path):
                times.append(os.path.getmtime(path))
                text += tail(path)
                log = log or path
        if kind == "codex":
            r = codex_rollout(now - elapsed)
            if r:
                times.append(os.path.getmtime(r))
                text += tail(r, 2000)
        quiet = max(0, int(now - max(times))) if times else None
        reason = find_sign(text)
        if (not reason and stdin and stdin not in EMPTY_INPUT and not os.path.isfile(stdin)
                and elapsed > 60 and cpu < 0.5 and (quiet is None or quiet > 60)):
            reason = "stdin is open and the process is idle (may be waiting on stdin)"
        if reason or (quiet is not None and quiet >= threshold and cpu < 1.0):
            status = "STUCK"
            reason = reason or f"no output for {quiet} s, CPU idle"
        elif quiet is not None and quiet >= threshold:
            status, reason = "QUIET", f"no output for {quiet} s but CPU at {cpu:.1f}%"
        elif quiet is None and elapsed >= threshold and cpu < 1.0:
            status, reason = "QUIET", "output file not found, CPU idle (check by hand or pass --log)"
        else:
            status = "RUNNING"
        result.append({"type": kind, "pid": int(pid), "status": status, "elapsed_s": elapsed, "quiet_s": quiet,
                       "cpu": round(cpu, 1), "reason": reason, "cwd": cwd, "output": log,
                       "command": re.sub(r"\s+", " ", command)[:140]})
    return result


def claude_sub_agents(threshold, window_hours):
    now = time.time()
    result = []
    pattern = os.path.join(HOME, ".claude", "projects", "*", "*", "subagents", "agent-*.meta.json")
    for meta_path in glob.glob(pattern):
        log = meta_path.replace(".meta.json", ".jsonl")
        if not os.path.isfile(log):
            continue
        mt = os.path.getmtime(log)
        if now - mt > window_hours * 3600:
            continue
        try:
            with open(meta_path, encoding="utf-8") as f:
                meta = json.load(f)
        except Exception:
            meta = {}
        quiet = int(now - mt)
        if meta.get("finished"):
            status, reason = "DONE", ""
        elif "[Request interrupted by user]" in tail(log, 1500):
            # A hand-stopped agent gets no "finished" mark; it is not stuck.
            status, reason = "STOPPED", "stopped by the user (transcript not closed, not running)"
        elif quiet >= threshold:
            status, reason = "STUCK", f"nothing written to the transcript for {quiet} s and not marked finished"
            extra = find_sign(tail(log, 3000))
            if extra:
                reason += f"; {extra}"
        else:
            status, reason = "RUNNING", ""
        result.append({"type": "claude-sub", "pid": None, "status": status, "elapsed_s": None, "quiet_s": quiet,
                       "cpu": None, "reason": reason, "cwd": "", "output": log,
                       "command": f"{meta.get('description', '?')} ({meta.get('model', '?')})"})
    return result


def format_duration(sec):
    if sec is None:
        return "-"
    if sec < 60:
        return f"{sec} s"
    if sec < 3600:
        return f"{sec // 60} min {sec % 60} s"
    return f"{sec // 3600} h {sec % 3600 // 60} min"


def table(agents):
    if not agents:
        print("No running Codex/Gemini/Claude process and no recently active Claude Code sub-agent.")
        return
    order = {"STUCK": 0, "QUIET": 1, "RUNNING": 2, "STOPPED": 3, "DONE": 4}
    for a in sorted(agents, key=lambda x: order[x["status"]]):
        print(f"[{a['status']:<9}] {a['type']:<10} pid={a['pid'] or '-':<6} elapsed={format_duration(a['elapsed_s']):<12} "
              f"last output={format_duration(a['quiet_s'])} ago  {a['command'][:70]}")
        if a["reason"]:
            print(f"            -> {a['reason']}")
        if a["status"] in ("STUCK", "QUIET") and a["output"]:
            print(f"            -> log: {a['output']}")
    stuck = sum(a["status"] == "STUCK" for a in agents)
    print(f"\nSummary: {len(agents)} agents, {stuck} stuck, "
          f"{sum(a['status'] == 'QUIET' for a in agents)} quiet, "
          f"{sum(a['status'] == 'RUNNING' for a in agents)} running.")


def main():
    for stream in (sys.stdout, sys.stderr):  # keep non-ASCII characters intact in the Windows console
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
    ap = argparse.ArgumentParser(description="Are the Codex/Gemini/Claude agents stuck?")
    ap.add_argument("--threshold", type=int, default=180)
    ap.add_argument("--window", type=float, default=3)
    ap.add_argument("--watch", type=int, default=0)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--hide-finished", action="store_true")
    ap.add_argument("--log", action="append", default=[], metavar="FILE",
                    help="log file to check for processes whose output file is not found (repeatable)")
    a = ap.parse_args()
    while True:
        agents = processes(a.threshold, extra_logs=a.log) + claude_sub_agents(a.threshold, a.window)
        if a.hide_finished:
            agents = [x for x in agents if x["status"] not in ("DONE", "STOPPED")]
        if a.json:
            print(json.dumps(agents, ensure_ascii=False, indent=1))
        else:
            if a.watch:
                print(f"\n=== {datetime.now():%H:%M:%S} ===")
            table(agents)
        if not a.watch:
            sys.exit(1 if any(x["status"] == "STUCK" for x in agents) else 0)
        time.sleep(a.watch)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
