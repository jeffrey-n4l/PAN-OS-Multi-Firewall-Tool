#!/usr/bin/env python3
"""
runner.py - Run PAN-OS CLI commands on many Palo Alto firewalls at once over SSH.

  * Interactive menu (load devices, pick commands, adjust settings, run)
  * Firewalls read from a plain text file, one IP/hostname per line (# comments allowed)
  * One username/password prompted at runtime, used for every firewall (never written to disk)
  * Concurrent SSH sessions (default 10) with retries (default 3) per firewall
  * Operational commands -> output parsed into structured data (TextFSM template if one
    exists, otherwise "key: value" parsing, otherwise raw text)
  * Configuration commands (set/delete/...) -> always run `validate full`; you choose
    whether to only validate (then revert) or commit when validation passes
  * Results saved as JSON + CSV, plus a log file, under output/<timestamp>/ in the project folder

Tested against the Netmiko "paloalto_panos" driver. Target: PAN-OS 11.2.x, Python 3.13.
"""

from __future__ import annotations

import csv
import getpass
import ipaddress
import json
import logging
import re
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any

try:
    from netmiko import ConnectHandler
    from netmiko.exceptions import (
        NetmikoAuthenticationException,
        NetmikoTimeoutException,
        ReadTimeout,
    )
except ImportError:
    sys.exit("Netmiko is not installed. Run:  pip install -r requirements.txt")

# --------------------------------------------------------------------------------------
# Defaults (all adjustable from the Settings menu)
# --------------------------------------------------------------------------------------
# The project folder (one up from this package): devices.txt and output/ live there.
PROJECT_DIR = Path(__file__).resolve().parent.parent
DEFAULT_DEVICE_FILE = str(PROJECT_DIR / "devices.txt")
DEFAULT_COMMAND = "show system info"
DEFAULT_WORKERS = 10
DEFAULT_RETRIES = 3
DEFAULT_CONN_TIMEOUT = 30       # seconds to establish SSH
DEFAULT_READ_TIMEOUT = 120      # seconds to wait for a command's output
VALIDATE_TIMEOUT = 600          # seconds to wait for a validate job to finish
COMMIT_TIMEOUT = 900            # seconds to wait for a commit to finish
OUTPUT_ROOT = PROJECT_DIR / "output"

# First word of a command that means "this is a configuration-mode command"
CONFIG_VERBS = {"set", "delete", "edit", "rename", "move", "copy", "clone",
                "override", "load", "up", "top"}

log = logging.getLogger("pan_runner")
print_lock = threading.Lock()


# --------------------------------------------------------------------------------------
# Data structures
# --------------------------------------------------------------------------------------
@dataclass
class Settings:
    device_file: str = DEFAULT_DEVICE_FILE
    workers: int = DEFAULT_WORKERS
    retries: int = DEFAULT_RETRIES
    conn_timeout: int = DEFAULT_CONN_TIMEOUT
    read_timeout: int = DEFAULT_READ_TIMEOUT
    target_vsys: str = ""           # e.g. "vsys2"; blank = don't set a target vsys
    commit_after_validate: bool = False


@dataclass
class CommandResult:
    command: str
    raw: str = ""
    parsed: Any = None
    parser: str = "none"            # textfsm | keyvalue | raw | validate | commit
    error: str = ""


@dataclass
class DeviceResult:
    host: str
    status: str = "pending"         # success | failed | auth_failed | partial
    hostname: str = ""              # the firewall's own name, when it could be read
    attempts: int = 0
    error: str = ""
    started: str = ""
    finished: str = ""
    duration_s: float = 0.0
    results: list[CommandResult] = field(default_factory=list)


# --------------------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------------------
def say(msg: str = "") -> None:
    with print_lock:
        print(msg, flush=True)


def ask(prompt: str, default: str | None = None) -> str:
    suffix = f" [{default}]" if default not in (None, "") else ""
    try:
        value = input(f"{prompt}{suffix}: ").strip()
    except EOFError:
        value = ""
    return value or (default or "")


def ask_int(prompt: str, default: int, lo: int, hi: int) -> int:
    while True:
        raw = ask(prompt, str(default))
        try:
            n = int(raw)
            if lo <= n <= hi:
                return n
        except ValueError:
            pass
        print(f"  Enter a whole number from {lo} to {hi}.")


def ask_yes_no(prompt: str, default: bool = False) -> bool:
    d = "y" if default else "n"
    while True:
        raw = ask(f"{prompt} (y/n)", d).lower()
        if raw in ("y", "yes"):
            return True
        if raw in ("n", "no"):
            return False


def is_config_command(cmd: str) -> bool:
    first = cmd.strip().split(maxsplit=1)[0].lower() if cmd.strip() else ""
    return first in CONFIG_VERBS


def load_devices(path: str) -> list[str]:
    """Read one IP/hostname per line. Blank lines and '#' comments are ignored.
    Duplicates are dropped (first occurrence kept)."""
    p = Path(path).expanduser()
    if not p.is_file():
        raise FileNotFoundError(f"Device file not found: {p}")
    hosts: list[str] = []
    seen: set[str] = set()
    hostname_re = re.compile(r"^[A-Za-z0-9]([A-Za-z0-9\-\.]{0,251}[A-Za-z0-9])?$")
    for lineno, line in enumerate(p.read_text().splitlines(), start=1):
        entry = line.split("#", 1)[0].strip()
        if not entry:
            continue
        try:
            ipaddress.ip_address(entry)
        except ValueError:
            if not hostname_re.match(entry):
                log.warning("Skipping invalid entry on line %d: %r", lineno, entry)
                continue
        if entry in seen:
            log.warning("Skipping duplicate on line %d: %s", lineno, entry)
            continue
        seen.add(entry)
        hosts.append(entry)
    return hosts


def parse_key_value(text: str) -> dict[str, str] | None:
    """Parse PAN-OS 'key: value' style output (e.g. show system info).
    Returns None if the output doesn't look like key/value data."""
    data: dict[str, str] = {}
    lines = [l for l in text.splitlines() if l.strip()]
    for line in lines:
        m = re.match(r"^\s*([A-Za-z0-9][\w\-\.\s/()]*?)\s*:\s?(.*)$", line)
        if m:
            key = re.sub(r"\s+", "-", m.group(1).strip()).lower()
            data[key] = m.group(2).strip()
    # Only trust it if most non-empty lines were key/value pairs
    if lines and len(data) >= max(1, int(len(lines) * 0.6)):
        return data
    return None


def parse_output(conn, command: str, raw: str) -> tuple[Any, str]:
    """Try TextFSM (ntc-templates) first, then key/value, else raw.

    Filtered commands (anything with a '|', e.g. '| match serial') skip TextFSM: the
    template for the unfiltered command would add every one of its fields as empty
    columns and rename fields (sw-version -> os). Key/value parsing keeps exactly the
    lines the firewall returned, with the firewall's own field names."""
    if "|" not in command:
        try:
            from netmiko.utilities import get_structured_data
            structured = get_structured_data(raw, platform="paloalto_panos", command=command)
            if isinstance(structured, list) and structured:
                return structured, "textfsm"
        except Exception:  # template missing / parse error -> fall through
            pass
    kv = parse_key_value(raw)
    if kv:
        return kv, "keyvalue"
    return raw, "raw"


# --------------------------------------------------------------------------------------
# Per-firewall work
# --------------------------------------------------------------------------------------
def run_validate(conn, settings: Settings) -> CommandResult:
    """Run `validate full` in config mode and wait for the job to finish."""
    res = CommandResult(command="validate full", parser="validate")
    out = conn.send_command("validate full", expect_string=r"#", read_timeout=60)
    res.raw = out
    m = re.search(r"jobid\s+(\d+)", out)
    if not m:
        res.error = f"Could not find validate job ID in output: {out.strip()[:200]}"
        res.parsed = {"result": "UNKNOWN"}
        return res
    job_id = m.group(1)
    deadline = time.time() + VALIDATE_TIMEOUT
    job_out = ""
    while time.time() < deadline:
        time.sleep(5)
        job_out = conn.send_command(f"run show jobs id {job_id}", expect_string=r"#",
                                    read_timeout=60)
        row = next((l for l in job_out.splitlines() if re.search(rf"\b{job_id}\b", l)
                    and "Validate" in l), "")
        if re.search(r"\bFIN\b", row):
            result = "OK" if re.search(r"\bOK\b", row) else "FAIL"
            details = job_out.split("Details:", 1)[1].strip() if "Details:" in job_out else ""
            warnings = ""
            if "Warnings:" in job_out:
                warnings = job_out.split("Warnings:", 1)[1].split("Details:", 1)[0].strip()
            res.raw = out + "\n" + job_out
            res.parsed = {"job_id": job_id, "result": result,
                          "warnings": warnings, "details": details}
            if result != "OK":
                res.error = f"Validation failed: {details[:300]}"
            return res
    res.raw = out + "\n" + job_out
    res.parsed = {"job_id": job_id, "result": "TIMEOUT"}
    res.error = f"Validate job {job_id} did not finish within {VALIDATE_TIMEOUT}s"
    return res


def run_on_device(host: str, commands: list[str], config_mode: bool,
                  username: str, password: str, settings: Settings) -> DeviceResult:
    dr = DeviceResult(host=host, started=datetime.now().isoformat(timespec="seconds"))
    t0 = time.time()
    device = {
        "device_type": "paloalto_panos",
        "host": host,
        "username": username,
        "password": password,
        "conn_timeout": settings.conn_timeout,
        "auth_timeout": settings.conn_timeout,
        "banner_timeout": settings.conn_timeout,
        "fast_cli": False,
    }

    for attempt in range(1, settings.retries + 2):   # 1 try + N retries
        dr.attempts = attempt
        dr.results = []
        try:
            log.info("[%s] connecting (attempt %d/%d)", host, attempt, settings.retries + 1)
            with ConnectHandler(**device) as conn:
                try:                                # prompt is "user@hostname"
                    dr.hostname = (conn.base_prompt or "").split("@")[-1].strip()
                except Exception:
                    pass
                if settings.target_vsys:
                    out = conn.send_command(
                        f"set system setting target-vsys {settings.target_vsys}",
                        read_timeout=settings.read_timeout)
                    if re.search(r"(?i)invalid|error|unknown", out):
                        raise RuntimeError(f"Could not set target vsys: {out.strip()[:200]}")

                if not config_mode:
                    for cmd in commands:
                        log.info("[%s] running: %s", host, cmd)
                        cr = CommandResult(command=cmd)
                        try:
                            cr.raw = conn.send_command(cmd, read_timeout=settings.read_timeout)
                            cr.parsed, cr.parser = parse_output(conn, cmd, cr.raw)
                            if re.search(r"(?im)^\s*(invalid syntax|unknown command|"
                                         r"server error)", cr.raw):
                                cr.error = cr.raw.strip()[:300]
                        except ReadTimeout as e:
                            cr.error = f"Read timeout: {e}"
                        dr.results.append(cr)
                else:
                    dr.results.extend(run_config(conn, host, commands, settings))

            errors = [r for r in dr.results if r.error]
            dr.status = "success" if not errors else ("partial" if len(errors) < len(dr.results)
                                                      else "failed")
            dr.error = "; ".join(f"{r.command}: {r.error}" for r in errors)[:1000]
            break

        except NetmikoAuthenticationException as e:
            # Same credentials everywhere -> retrying won't help
            dr.status, dr.error = "auth_failed", f"Authentication failed: {e}".splitlines()[0]
            log.error("[%s] %s", host, dr.error)
            break
        except (NetmikoTimeoutException, ReadTimeout, OSError, EOFError, RuntimeError,
                Exception) as e:
            dr.status = "failed"
            dr.error = f"{type(e).__name__}: {str(e).splitlines()[0] if str(e) else ''}"
            log.warning("[%s] attempt %d failed: %s", host, attempt, dr.error)
            if attempt <= settings.retries:
                time.sleep(min(2 ** attempt, 15))   # 2s, 4s, 8s ...

    dr.duration_s = round(time.time() - t0, 1)
    dr.finished = datetime.now().isoformat(timespec="seconds")
    log.info("[%s] finished: %s in %.1fs", host, dr.status, dr.duration_s)
    return dr


def run_config(conn, host: str, commands: list[str], settings: Settings) -> list[CommandResult]:
    """Apply config commands, always validate, then commit or revert."""
    results: list[CommandResult] = []
    conn.config_mode()
    try:
        for cmd in commands:
            log.info("[%s] config: %s", host, cmd)
            out = conn.send_command(cmd, expect_string=r"#", read_timeout=settings.read_timeout)
            cr = CommandResult(command=cmd, raw=out, parsed=out.strip(), parser="raw")
            if re.search(r"(?i)invalid syntax|unknown command|is not a valid|error", out):
                cr.error = out.strip()[:300]
            results.append(cr)

        if any(r.error for r in results):
            results.append(CommandResult(command="revert config", parser="raw",
                                         error="Skipped validate/commit because a command failed",
                                         raw=conn.send_command("revert config",
                                                               expect_string=r"#",
                                                               read_timeout=120)))
            return results

        vr = run_validate(conn, settings)
        results.append(vr)
        valid = (vr.parsed or {}).get("result") == "OK"

        if valid and settings.commit_after_validate:
            log.info("[%s] validation OK, committing", host)
            cr = CommandResult(command="commit", parser="commit")
            try:
                cr.raw = conn.commit(read_timeout=COMMIT_TIMEOUT)
                cr.parsed = {"result": "OK"}
            except Exception as e:
                cr.error = f"Commit failed: {e}"
                cr.parsed = {"result": "FAIL"}
            results.append(cr)
        else:
            reason = "validate-only mode" if valid else "validation did not pass"
            log.info("[%s] reverting candidate config (%s)", host, reason)
            out = conn.send_command("revert config", expect_string=r"#", read_timeout=120)
            results.append(CommandResult(command="revert config", raw=out,
                                         parsed=reason, parser="raw"))
    finally:
        try:
            conn.exit_config_mode()
        except Exception:
            pass
    return results


# --------------------------------------------------------------------------------------
# Output
# --------------------------------------------------------------------------------------
def new_run_dir(root: Path) -> Path:
    """Create the output folder for a run, named by the date and time it started,
    e.g. output/2026-11-25_08-40 (Finder doesn't allow ':' in names)."""
    name = datetime.now().strftime("%Y-%m-%d_%H-%M")
    run_dir = root / name
    n = 2
    while run_dir.exists():                 # two runs in the same minute -> _2, _3, ...
        run_dir = root / f"{name}_{n}"
        n += 1
    run_dir.mkdir(parents=True)
    return run_dir


def write_outputs(run_dir: Path, results: list[DeviceResult], commands: list[str],
                  config_mode: bool) -> tuple[Path, Path]:
    # File names carry the run time too, so a copied/emailed CSV is still identifiable
    json_path = run_dir / f"results_{run_dir.name}.json"
    csv_path = run_dir / f"results_{run_dir.name}.csv"

    payload = {
        "generated": datetime.now().isoformat(timespec="seconds"),
        "mode": "config" if config_mode else "operational",
        "commands": commands,
        "devices": [
            {
                "host": r.host, "hostname": r.hostname, "status": r.status,
                "attempts": r.attempts,
                "error": r.error, "started": r.started, "finished": r.finished,
                "duration_s": r.duration_s,
                "results": [
                    {"command": c.command, "parser": c.parser, "error": c.error,
                     "parsed": c.parsed, "raw": c.raw}
                    for c in r.results
                ],
            }
            for r in results
        ],
    }
    json_path.write_text(json.dumps(payload, indent=2, default=str))

    # CSV: one file per command when several were run (their columns differ), otherwise
    # one file. Rows: one per firewall, or one per item for table-style output (rules,
    # objects, interfaces...). attempts/duration/parser stay in the JSON and run.log.
    if len(commands) <= 1:
        _write_csv(csv_path, results, None)
    else:
        csv_path = run_dir                     # caller shows the folder
        used: set[str] = set()
        for cmd in commands:
            slug = re.sub(r"[^a-z0-9]+", "-", cmd.lower()).strip("-")[:40] or "command"
            while slug in used:
                slug += "-2"
            used.add(slug)
            _write_csv(run_dir / f"results_{run_dir.name}_{slug}.csv", results, cmd)
    return json_path, csv_path


def _ip_sort_key(host: str) -> tuple:
    try:
        return (0, int(ipaddress.ip_address(host)), "")
    except ValueError:
        return (1, 0, host.lower())


def _write_csv(path: Path, results: list[DeviceResult], only_command: str | None) -> None:
    # Grouped by firewall: hostname first, rows sorted by hostname (firewalls whose name
    # couldn't be read, e.g. unreachable ones, go last, by IP). Each firewall's own
    # rows keep their order (rule position etc.).
    base_cols = (["hostname"] if any(r.hostname for r in results) else []) + ["host", "status"]
    results = sorted(results, key=lambda r: (not r.hostname, r.hostname.lower(),
                                             _ip_sort_key(r.host)))
    rows: list[dict[str, Any]] = []
    extra_cols: list[str] = []

    def add_col(c: str) -> None:
        if c not in extra_cols and c not in base_cols and c != "error":
            extra_cols.append(c)

    def cell(v: Any) -> Any:
        return v if not isinstance(v, (list, dict)) else json.dumps(v)

    for r in results:
        common = {"hostname": r.hostname, "host": r.host, "status": r.status}
        cmds = [c for c in r.results if only_command is None or c.command == only_command]
        if not cmds:
            rows.append({**common, "error": r.error})
            continue
        for c in cmds:
            parsed = c.parsed
            if isinstance(parsed, list) and parsed and all(isinstance(p, dict) for p in parsed):
                for item in parsed:                       # one row per rule/object/...
                    row = {**common, "error": c.error}
                    for k, v in item.items():
                        add_col(str(k).lower())
                        row[str(k).lower()] = cell(v)
                    rows.append(row)
                continue
            row = {**common, "error": c.error}
            if isinstance(parsed, dict):
                for k, v in parsed.items():
                    add_col(str(k).lower())
                    row[str(k).lower()] = cell(v)
            elif isinstance(parsed, list):                # empty table, or odd shapes
                if parsed:
                    add_col("output")
                    row["output"] = json.dumps(parsed)
            else:
                add_col("output")
                row["output"] = (c.raw or "").strip()
            rows.append(row)

    with path.open("w", newline="") as f:
        # Leave out columns that are empty for every row
        extra_cols = [c for c in extra_cols if any(str(r.get(c, "")).strip() for r in rows)]
        if any(str(r.get("error", "")).strip() for r in rows):
            extra_cols.append("error")         # only when something actually failed
        w = csv.DictWriter(f, fieldnames=base_cols + extra_cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


# --------------------------------------------------------------------------------------
# Run orchestration
# --------------------------------------------------------------------------------------
def setup_logging(run_dir: Path | None = None) -> None:
    log.setLevel(logging.INFO)
    if not any(isinstance(h, logging.StreamHandler) and not isinstance(h, logging.FileHandler)
               for h in log.handlers):
        ch = logging.StreamHandler()
        ch.setLevel(logging.WARNING)            # keep the console tidy; details go to file
        ch.setFormatter(logging.Formatter("  ! %(message)s"))
        log.addHandler(ch)
    for h in [h for h in log.handlers if isinstance(h, logging.FileHandler)]:
        log.removeHandler(h)
        h.close()
    if run_dir:
        fh = logging.FileHandler(run_dir / "run.log")
        fh.setLevel(logging.INFO)
        fh.setFormatter(logging.Formatter("%(asctime)s %(levelname)-7s %(threadName)s %(message)s"))
        log.addHandler(fh)
    # Netmiko/Paramiko are noisy; keep them out of the console
    logging.getLogger("paramiko").setLevel(logging.CRITICAL)
    logging.getLogger("netmiko").setLevel(logging.WARNING)


def execute_run(hosts: list[str], commands: list[str], settings: Settings) -> None:
    config_mode = any(is_config_command(c) for c in commands)
    if config_mode and not all(is_config_command(c) for c in commands):
        say("\n  Mixed operational and configuration commands aren't supported in one run.")
        say("  Run 'show ...' commands and 'set/delete ...' commands separately.")
        return

    say("\n" + "=" * 70)
    say(f"  Firewalls : {len(hosts)}")
    say(f"  Mode      : {'CONFIGURATION' if config_mode else 'operational'}")
    say("  Commands  :")
    for c in commands:
        say(f"     - {c}")
    if config_mode:
        say(f"  Validate  : always (validate full)")
        say(f"  Then      : {'COMMIT if validation passes' if settings.commit_after_validate else 'revert (validate only, nothing committed)'}")
    if settings.target_vsys:
        say(f"  Target vsys: {settings.target_vsys}")
    say(f"  Workers   : {settings.workers}   Retries: {settings.retries}   "
        f"Timeout: {settings.conn_timeout}s")
    say("=" * 70)
    if config_mode and settings.commit_after_validate:
        say("  WARNING: this will COMMIT configuration on every firewall that validates.")
    if not ask_yes_no("Proceed?", default=False):
        say("  Cancelled.")
        return

    username = ask("Username")
    if not username:
        say("  A username is required.")
        return
    password = getpass.getpass("Password: ")
    if not password:
        say("  A password is required.")
        return

    run_dir = new_run_dir(OUTPUT_ROOT)
    setup_logging(run_dir)
    log.info("Run started: %d firewalls, mode=%s, commands=%s, user=%s",
             len(hosts), "config" if config_mode else "op", commands, username)

    results: list[DeviceResult] = []
    total, done = len(hosts), 0
    t0 = time.time()
    say(f"\n  Running on {total} firewalls ({settings.workers} at a time). "
        f"Ctrl+C to stop after in-flight devices finish.\n")

    pool = ThreadPoolExecutor(max_workers=settings.workers, thread_name_prefix="fw")
    try:
        futures = {pool.submit(run_on_device, h, commands, config_mode, username,
                               password, settings): h for h in hosts}
        for fut in as_completed(futures):
            host = futures[fut]
            try:
                dr = fut.result()
            except Exception as e:                       # should not happen, but be safe
                dr = DeviceResult(host=host, status="failed", error=f"Unexpected: {e}")
            results.append(dr)
            done += 1
            mark = {"success": "OK  ", "partial": "PART", "auth_failed": "AUTH"}.get(dr.status, "FAIL")
            detail = f"  {dr.error[:80]}" if dr.error else ""
            say(f"  [{done:>3}/{total}] {mark} {dr.host:<20} ({dr.duration_s}s){detail}")
    except KeyboardInterrupt:
        say("\n  Interrupted: cancelling queued firewalls, waiting for in-flight ones...")
        pool.shutdown(wait=True, cancel_futures=True)
        for fut, host in futures.items():
            if fut.done() and not fut.cancelled() and host not in {r.host for r in results}:
                results.append(fut.result())
        log.warning("Run interrupted by user after %d/%d firewalls", len(results), total)
    finally:
        pool.shutdown(wait=True)
        password = ""  # drop reference

    # Keep the output in the same order as the device file
    order = {h: i for i, h in enumerate(hosts)}
    results.sort(key=lambda r: order.get(r.host, 1 << 30))
    json_path, csv_path = write_outputs(run_dir, results, commands, config_mode)

    counts: dict[str, int] = {}
    for r in results:
        counts[r.status] = counts.get(r.status, 0) + 1
    elapsed = time.time() - t0
    log.info("Run finished in %.1fs: %s", elapsed, counts)

    say("\n" + "-" * 70)
    say(f"  Finished in {elapsed:.0f}s  |  " + "  ".join(f"{k}: {v}" for k, v in sorted(counts.items())))
    failed = [r for r in results if r.status != "success"]
    if failed:
        fail_file = run_dir / "failed_devices.txt"
        fail_file.write_text("\n".join(r.host for r in failed) + "\n")
        say(f"  Failed/partial list : {fail_file}  (load it from the menu to re-run)")
    say(f"  JSON : {json_path}")
    say(f"  CSV  : {csv_path}")
    say(f"  Log  : {run_dir / 'run.log'}")
    say("-" * 70)


# --------------------------------------------------------------------------------------
# Interactive menu
# --------------------------------------------------------------------------------------
def prompt_commands(current: list[str]) -> list[str]:
    print("\n  Enter the command(s) to run on every firewall.")
    print("  Press Enter on an empty first line to use: "
          f"{' ; '.join(current) if current else DEFAULT_COMMAND}")
    print("  Several commands: one per line, then an empty line to finish.")
    print("  Config commands (set/delete/...) are validated automatically.\n")
    cmds: list[str] = []
    while True:
        line = ask(f"  cmd {len(cmds) + 1}").strip()
        if not line:
            break
        if line.lower() in ("configure", "commit", "exit", "quit", "validate full"):
            print("  (Not needed - the script enters config mode, validates and commits for you.)")
            continue
        cmds.append(line)
    return cmds or current or [DEFAULT_COMMAND]


def settings_menu(s: Settings) -> None:
    while True:
        print("\n  --- Settings ---")
        print(f"  1) Concurrent firewalls     : {s.workers}")
        print(f"  2) Retries per firewall     : {s.retries}")
        print(f"  3) SSH connect timeout (s)  : {s.conn_timeout}")
        print(f"  4) Command read timeout (s) : {s.read_timeout}")
        print(f"  5) Target vsys              : {s.target_vsys or '(none)'}")
        print(f"  6) Config changes           : "
              f"{'validate, then COMMIT if OK' if s.commit_after_validate else 'validate only (revert)'}")
        print("  0) Back")
        choice = ask("  Choose", "0")
        if choice == "1":
            s.workers = ask_int("  Concurrent firewalls", s.workers, 1, 50)
        elif choice == "2":
            s.retries = ask_int("  Retries", s.retries, 0, 10)
        elif choice == "3":
            s.conn_timeout = ask_int("  Connect timeout", s.conn_timeout, 5, 300)
        elif choice == "4":
            s.read_timeout = ask_int("  Read timeout", s.read_timeout, 10, 1800)
        elif choice == "5":
            v = ask("  Target vsys (e.g. vsys2, blank for none)", s.target_vsys or "")
            s.target_vsys = v if re.fullmatch(r"vsys\d+", v or "") else ""
            if v and not s.target_vsys:
                print("  Must look like 'vsys1', 'vsys2', ... - cleared.")
        elif choice == "6":
            s.commit_after_validate = ask_yes_no(
                "  Commit automatically when validation passes?", s.commit_after_validate)
        elif choice == "0":
            return


def main() -> None:
    setup_logging()
    settings = Settings()
    hosts: list[str] = []
    commands: list[str] = []

    print("\n  PAN-OS multi-firewall CLI runner")
    print("  Make sure you're connected to the org VPN.\n")

    # Step 1: ask for the command(s) first
    commands = prompt_commands([DEFAULT_COMMAND])

    # Step 2: load devices
    try:
        path = ask("  Device file (one IP per line)", settings.device_file)
        hosts = load_devices(path)
        settings.device_file = path
        print(f"  Loaded {len(hosts)} firewalls from {path}")
    except FileNotFoundError as e:
        print(f"  {e}")

    while True:
        print("\n  ================ Menu ================")
        print(f"  Devices  : {len(hosts)} loaded from {settings.device_file}")
        print(f"  Commands : {' ; '.join(commands)}")
        print("  --------------------------------------")
        print("  1) Run now")
        print("  2) Change command(s)")
        print("  3) Load a different device file")
        print("  4) Show loaded devices")
        print("  5) Settings")
        print("  0) Quit")
        choice = ask("  Choose", "1")

        if choice == "1":
            if not hosts:
                print("  No devices loaded - choose 3 first.")
                continue
            execute_run(hosts, commands, settings)
        elif choice == "2":
            commands = prompt_commands(commands)
        elif choice == "3":
            path = ask("  Device file", settings.device_file)
            try:
                hosts = load_devices(path)
                settings.device_file = path
                print(f"  Loaded {len(hosts)} firewalls.")
            except FileNotFoundError as e:
                print(f"  {e}")
        elif choice == "4":
            for i, h in enumerate(hosts, 1):
                print(f"  {i:>4}. {h}")
        elif choice == "5":
            settings_menu(settings)
        elif choice in ("0", "q", "quit", "exit"):
            print("  Bye.")
            return


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n  Bye.")
