#!/usr/bin/env python3
"""
pan_gui.py - Simple desktop GUI for pan_runner.py (same engine, same output files).

Run:  python pan_gui.py
Uses Tkinter (bundled with python.org Python on macOS) - no extra packages needed
beyond pan_runner's own requirements (netmiko).
"""

from __future__ import annotations

import faulthandler
import json
import os
import queue
import re
import traceback
import subprocess
import sys
import threading
import time
import tkinter as tk
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

import pan_api as api
import pan_runner as pr


def _base_dir() -> Path:
    """Where to read devices.txt and write output/.

    Running as a plain script: the folder the .py files live in.
    Running as a bundled app (PyInstaller): a visible folder in the user's home,
    because the app bundle itself is read-only / hidden and gets replaced on update.
    """
    if getattr(sys, "frozen", False):
        base = Path.home() / "PAN-OS Runner"
        base.mkdir(parents=True, exist_ok=True)
        return base
    return Path(__file__).resolve().parent


APP_DIR = _base_dir()
OUTPUT_DIR = APP_DIR / "output"
ERROR_LOG = OUTPUT_DIR / "gui_errors.log"


def log_gui_error(where: str, text: str) -> None:
    """Append unexpected errors to output/gui_errors.log (and print them)."""
    msg = f"\n[{datetime.now().isoformat(timespec='seconds')}] {where}\n{text}"
    print(msg, file=sys.stderr)
    try:
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        with ERROR_LOG.open("a") as f:
            f.write(msg + "\n")
    except OSError:
        pass

STATUS_TAGS = {"success": "ok", "partial": "warn", "failed": "bad", "auth_failed": "bad"}
SUMMARY_KEYS = ("hostname", "model", "os", "sw-version", "sw_version", "serial",
                "ip_address", "ip-address", "uptime")


def summarize(dr: pr.DeviceResult) -> str:
    """One-line summary of a firewall's result for the table."""
    if not dr.results:
        return ""
    if dr.results[0].parser == "api":
        parts = []
        for r in dr.results:
            p = r.parsed
            if r.error:
                parts.append(f"{r.command}: error")
            elif isinstance(p, list):
                parts.append(f"{r.command}: {len(p)}")
            elif isinstance(p, dict) and len(dr.results) == 1:
                keys = [k for k in SUMMARY_KEYS if p.get(k)] or [k for k, v in p.items() if v]
                parts.append("   ".join(f"{k}={p[k]}" for k in keys[:5]))
            else:
                parts.append(f"{r.command}: ok")
        return "  |  ".join(parts)
    if len(dr.results) > 1 and dr.results[-1].parser in ("validate", "commit", "raw") \
            and any(r.parser == "validate" for r in dr.results):
        v = next(r for r in dr.results if r.parser == "validate")
        last = dr.results[-1]
        return f"validate={(v.parsed or {}).get('result', '?')}  then {last.command}"
    parsed = dr.results[0].parsed
    if isinstance(parsed, list) and parsed and isinstance(parsed[0], dict):
        parsed = parsed[0]
    if isinstance(parsed, dict):
        keys = [k for k in SUMMARY_KEYS if parsed.get(k)] or [k for k, v in parsed.items() if v]
        return "   ".join(f"{k}={parsed[k]}" for k in keys[:5])
    return " ".join(str(dr.results[0].raw or "").split())[:150]


def format_parsed(parsed, limit: int = 300) -> str:
    """Readable text for the detail window: key/value pairs or one block per row."""
    if isinstance(parsed, dict):
        w = max((len(str(k)) for k in parsed), default=0)
        return "\n".join(f"{k:<{w}} : {v}" for k, v in parsed.items())
    if isinstance(parsed, list):
        if not parsed:
            return "(none)"
        blocks = []
        for i, row in enumerate(parsed[:limit], 1):
            if isinstance(row, dict):
                blocks.append(f"[{i}] " + "\n    ".join(
                    f"{k}: {v}" for k, v in row.items() if str(v).strip()))
            else:
                blocks.append(f"[{i}] {row}")
        more = f"\n… {len(parsed) - limit} more in the CSV" if len(parsed) > limit else ""
        return f"{len(parsed)} rows\n\n" + "\n".join(blocks) + more
    return str(parsed or "")


class App(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("PAN-OS Multi-Firewall Runner")
        self.geometry("1300x880")
        self.minsize(1000, 700)

        self.hosts: list[str] = []
        self.results: dict[str, pr.DeviceResult] = {}
        self.events: queue.Queue = queue.Queue()
        self.stop_event = threading.Event()
        self.worker: threading.Thread | None = None
        self.last_run_dir: Path | None = None
        self._quit_after_run = False

        # Route the window close button AND Cmd+Q through the same safe-quit check
        self.protocol("WM_DELETE_WINDOW", self.on_quit)
        if sys.platform == "darwin":
            self.createcommand("tk::mac::Quit", self.on_quit)

        self._build_ui()
        pr.setup_logging()
        default = APP_DIR / pr.DEFAULT_DEVICE_FILE
        if default.is_file():
            self.load_file(str(default))
        self.after(150, self._drain_events)

    # ------------------------------------------------------------------ UI layout
    def _build_ui(self) -> None:
        pad = {"padx": 8, "pady": 4}
        top = ttk.Frame(self)
        top.pack(fill="x", **pad)

        # Devices
        dev = ttk.LabelFrame(top, text="1. Firewalls (one IP per line)")
        dev.pack(side="left", fill="both", expand=True)
        self.file_var = tk.StringVar()
        row = ttk.Frame(dev)
        row.pack(fill="x", padx=6, pady=6)
        ttk.Entry(row, textvariable=self.file_var).pack(side="left", fill="x", expand=True)
        ttk.Button(row, text="Browse…", command=self.browse).pack(side="left", padx=4)
        self.count_var = tk.StringVar(value="No device file loaded")
        ttk.Label(dev, textvariable=self.count_var).pack(anchor="w", padx=6, pady=(0, 6))

        # What to run: pick reports (API) or type CLI commands (SSH)
        what = ttk.LabelFrame(self, text="2. What to collect")
        what.pack(fill="x", **pad)
        self.tabs = ttk.Notebook(what)
        self.tabs.pack(fill="x", padx=6, pady=6)

        pick = ttk.Frame(self.tabs)
        self.tabs.add(pick, text="  Pick reports  (API – fast, read-only)  ")
        self.report_vars: dict[str, tk.BooleanVar] = {}
        groups: dict[str, list[api.Report]] = {}
        for rep in api.CATALOG:
            groups.setdefault(rep.group, []).append(rep)
        grid = ttk.Frame(pick)
        grid.pack(fill="x", padx=4, pady=4)
        for col, (group, reps) in enumerate(groups.items()):
            box = ttk.LabelFrame(grid, text=group)
            box.grid(row=0, column=col, sticky="nsew", padx=3)
            grid.columnconfigure(col, weight=1)
            for rep in reps:
                v = tk.BooleanVar(value=rep.id == "sysinfo")
                self.report_vars[rep.id] = v
                ttk.Checkbutton(box, text=rep.label, variable=v).pack(anchor="w", padx=4)
                if rep.id == "software":
                    srow = ttk.Frame(box)
                    srow.pack(fill="x", padx=(24, 4), pady=(0, 2))
                    ttk.Label(srow, text="Version:").pack(side="left")
                    self.sw_versions = tk.StringVar()
                    ttk.Entry(srow, textvariable=self.sw_versions, width=14).pack(
                        side="left", fill="x", expand=True, padx=(4, 0))
                    # Typing a version ticks the box
                    self.sw_versions.trace_add("write", lambda *_, v=v: v.set(
                        True) if self.sw_versions.get().strip() else None)
        crow = ttk.Frame(pick)
        crow.pack(fill="x", padx=6, pady=(2, 6))
        ttk.Label(crow, text="Other show command (optional):").pack(side="left")
        self.custom_cmd = tk.StringVar()
        ttk.Entry(crow, textvariable=self.custom_cmd, font=("Menlo", 12)).pack(
            side="left", fill="x", expand=True, padx=6)
        ttk.Button(crow, text="Clear all", command=lambda: [
            v.set(False) for v in self.report_vars.values()]).pack(side="left")

        ssh = ttk.Frame(self.tabs)
        self.tabs.add(ssh, text="  Type CLI commands  (SSH – config changes, | match)  ")
        ttk.Label(ssh, text="One command per line. Config commands (set/delete/…) are "
                  "always validated; see the commit option under Settings.",
                  foreground="#666").pack(anchor="w", padx=6, pady=(6, 0))
        self.cmd_text = tk.Text(ssh, height=5, width=50, font=("Menlo", 12))
        self.cmd_text.pack(fill="both", expand=True, padx=6, pady=6)
        self.cmd_text.insert("1.0", pr.DEFAULT_COMMAND)

        # Settings + credentials
        mid = ttk.Frame(self)
        mid.pack(fill="x", **pad)
        st = ttk.LabelFrame(mid, text="3. Settings")
        st.pack(side="left", fill="x", expand=True, padx=(0, 6))
        self.workers = tk.IntVar(value=pr.DEFAULT_WORKERS)
        self.retries = tk.IntVar(value=pr.DEFAULT_RETRIES)
        self.conn_to = tk.IntVar(value=pr.DEFAULT_CONN_TIMEOUT)
        self.read_to = tk.IntVar(value=pr.DEFAULT_READ_TIMEOUT)
        self.vsys = tk.StringVar()
        self.commit = tk.BooleanVar(value=False)
        g = ttk.Frame(st)
        g.pack(fill="x", padx=6, pady=6)
        for col, (label, var, lo, hi) in enumerate([
                ("At once", self.workers, 1, 50), ("Retries", self.retries, 0, 10),
                ("Connect timeout (s)", self.conn_to, 5, 300),
                ("Read timeout (s)", self.read_to, 10, 1800)]):
            ttk.Label(g, text=label).grid(row=0, column=col, sticky="w", padx=4)
            ttk.Spinbox(g, from_=lo, to=hi, textvariable=var, width=7).grid(
                row=1, column=col, sticky="w", padx=4)
        ttk.Label(g, text="Target vsys").grid(row=0, column=4, sticky="w", padx=4)
        ttk.Entry(g, textvariable=self.vsys, width=8).grid(row=1, column=4, sticky="w", padx=4)
        ttk.Checkbutton(st, text="Config commands: COMMIT when validation passes "
                        "(otherwise validate only, then revert)",
                        variable=self.commit).pack(anchor="w", padx=10, pady=(0, 6))

        cred = ttk.LabelFrame(mid, text="4. Credentials (used for every firewall)")
        cred.pack(side="left", fill="y", padx=(6, 0))
        self.user = tk.StringVar()
        self.pw = tk.StringVar()
        ttk.Label(cred, text="Username").grid(row=0, column=0, sticky="w", padx=6, pady=(6, 2))
        ttk.Entry(cred, textvariable=self.user, width=22).grid(row=0, column=1, padx=6, pady=(6, 2))
        ttk.Label(cred, text="Password").grid(row=1, column=0, sticky="w", padx=6, pady=2)
        pw_entry = ttk.Entry(cred, textvariable=self.pw, show="•", width=22)
        pw_entry.grid(row=1, column=1, padx=6, pady=2)
        pw_entry.bind("<Return>", lambda e: self.start_run())
        self.api_key = tk.StringVar()
        ttk.Label(cred, text="or API key").grid(row=2, column=0, sticky="w", padx=6, pady=2)
        ttk.Entry(cred, textvariable=self.api_key, show="•", width=22).grid(
            row=2, column=1, padx=6, pady=2)
        ttk.Label(cred, text="API key: optional, only if one key works on every firewall",
                  foreground="#666").grid(row=3, column=0, columnspan=2, sticky="w",
                                          padx=6, pady=(0, 6))

        # Run controls
        ctl = ttk.Frame(self)
        ctl.pack(fill="x", **pad)
        self.run_btn = ttk.Button(ctl, text="▶  Run", command=self.start_run)
        self.run_btn.pack(side="left")
        self.stop_btn = ttk.Button(ctl, text="■  Stop", command=self.stop_run, state="disabled")
        self.stop_btn.pack(side="left", padx=6)
        self.rerun_btn = ttk.Button(ctl, text="Re-run failed", command=self.rerun_failed,
                                    state="disabled")
        self.rerun_btn.pack(side="left")
        self.open_btn = ttk.Button(ctl, text="Open results folder", command=self.open_output,
                                   state="disabled")
        self.open_btn.pack(side="left", padx=6)
        self.progress = ttk.Progressbar(ctl, mode="determinate")
        self.progress.pack(side="left", fill="x", expand=True, padx=10)
        self.status_var = tk.StringVar(value="Ready")
        ttk.Label(ctl, textvariable=self.status_var, width=42).pack(side="left")

        # Results table
        tbl = ttk.Frame(self)
        tbl.pack(fill="both", expand=True, **pad)
        cols = ("hostname", "host", "status", "tries", "time", "summary", "error")
        self.tree = ttk.Treeview(tbl, columns=cols, show="headings")
        for c, w, txt in [("hostname", 200, "Hostname"), ("host", 120, "IP"),
                          ("status", 85, "Status"),
                          ("tries", 45, "Tries"), ("time", 60, "Time (s)"),
                          ("summary", 470, "Result"), ("error", 280, "Error")]:
            self.tree.heading(c, text=txt, command=lambda c=c: self.sort_by(c))
            self.tree.column(c, width=w, anchor="w", stretch=c in ("summary", "error"))
        vsb = ttk.Scrollbar(tbl, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        vsb.pack(side="left", fill="y")
        self.tree.tag_configure("ok", foreground="#1a7f37")
        self.tree.tag_configure("warn", foreground="#9a6700")
        self.tree.tag_configure("bad", foreground="#cf222e")
        self.tree.tag_configure("pending", foreground="#888888")
        self.tree.bind("<Double-1>", self.show_detail)
        ttk.Label(self, text="Double-click a firewall to see its full output. "
                  "Results are saved as CSV + JSON in the output folder.",
                  foreground="#666").pack(anchor="w", padx=10, pady=(0, 6))

    # ------------------------------------------------------------------ devices
    def browse(self) -> None:
        path = filedialog.askopenfilename(
            initialdir=str(APP_DIR), title="Choose device list",
            filetypes=[("Text files", "*.txt"), ("All files", "*")])
        if path:
            self.load_file(path)

    def load_file(self, path: str) -> None:
        try:
            self.hosts = pr.load_devices(path)
        except FileNotFoundError as e:
            messagebox.showerror("Device file", str(e))
            return
        self.file_var.set(path)
        self.count_var.set(f"{len(self.hosts)} firewalls loaded")
        self._reset_table()

    def _reset_table(self) -> None:
        self.tree.delete(*self.tree.get_children())
        self.results.clear()
        for h in self.hosts:
            self.tree.insert("", "end", iid=h, values=("", h, "pending", "", "", "", ""),
                             tags=("pending",))

    # ------------------------------------------------------------------ run
    def _commands(self) -> list[str]:
        cmds = [l.strip() for l in self.cmd_text.get("1.0", "end").splitlines() if l.strip()]
        return [c for c in cmds if c.lower() not in ("configure", "commit", "exit", "validate full")]

    def _settings(self) -> pr.Settings | None:
        try:
            s = pr.Settings(device_file=self.file_var.get(), workers=int(self.workers.get()),
                            retries=int(self.retries.get()), conn_timeout=int(self.conn_to.get()),
                            read_timeout=int(self.read_to.get()),
                            commit_after_validate=bool(self.commit.get()))
        except (tk.TclError, ValueError):
            messagebox.showerror("Settings", "Settings must be whole numbers.")
            return None
        v = self.vsys.get().strip()
        if v and not re.fullmatch(r"vsys\d+", v):
            messagebox.showerror("Settings", "Target vsys must look like vsys1, vsys2, … "
                                 "(or leave it blank).")
            return None
        s.target_vsys = v
        return s

    def start_run(self, hosts: list[str] | None = None) -> None:
        if self.worker and self.worker.is_alive():
            return
        hosts = hosts or self.hosts
        if self.file_var.get() and not hosts:
            self.load_file(self.file_var.get())
            hosts = self.hosts
        if not hosts:
            messagebox.showwarning("No firewalls", "Load a device file first.")
            return
        settings = self._settings()
        if not settings:
            return
        username, password = self.user.get().strip(), self.pw.get()
        api_mode = self.tabs.index(self.tabs.select()) == 0
        config_mode = False
        prepare = None

        if api_mode:
            reports = [api.software_report(self.sw_versions.get()) if r.id == "software"
                       else r for r in api.CATALOG if self.report_vars[r.id].get()]
            custom = self.custom_cmd.get().strip()
            if custom:
                try:
                    reports.append(api.custom_report(custom))
                except ValueError as e:
                    messagebox.showerror("Other show command", str(e))
                    return
            if not reports:
                messagebox.showwarning("Nothing picked", "Tick at least one report.")
                return
            key = self.api_key.get().strip()
            if not key and (not username or not password):
                messagebox.showwarning("Credentials", "Enter a username and password "
                                       "(or an API key).")
                return
            cmds = [r.label for r in reports]
            # No key typed: the run thread gets one from the first firewall that answers
            # and reuses it everywhere (see _get_shared_key).
            shared = {"key": key}
            job = lambda h: api.run_on_device_api(h, reports, username, password,
                                                  shared["key"], settings)
            if not key:
                prepare = lambda run_hosts: self._get_shared_key(
                    shared, run_hosts, username, password, settings)
            summary = (f"Collect from {len(hosts)} firewalls over the API (read-only)?\n\n"
                       + "\n".join(f"  • {c}" for c in cmds))
        else:
            cmds = self._commands()
            if not cmds:
                messagebox.showwarning("No command", "Enter at least one command.")
                return
            config_mode = any(pr.is_config_command(c) for c in cmds)
            if config_mode and not all(pr.is_config_command(c) for c in cmds):
                messagebox.showerror("Mixed commands", "Run 'show …' commands and "
                                     "'set/delete …' commands separately.")
                return
            if not username or not password:
                messagebox.showwarning("Credentials", "Enter a username and password.")
                return
            job = lambda h: pr.run_on_device(h, cmds, config_mode, username, password, settings)
            summary = (f"Run on {len(hosts)} firewalls over SSH?\n\nMode: "
                       f"{'CONFIGURATION' if config_mode else 'operational'}\n"
                       + "\n".join(f"  • {c}" for c in cmds))
        if config_mode:
            summary += ("\n\nvalidate full runs on every firewall, then: "
                        + ("COMMIT if validation passes." if settings.commit_after_validate
                           else "revert (nothing is committed)."))
        icon = "warning" if (config_mode and settings.commit_after_validate) else "question"
        if not messagebox.askyesno("Confirm run", summary, icon=icon):
            return

        # reset rows for the hosts being run
        if hosts is self.hosts:
            self._reset_table()
        else:
            for h in hosts:
                self.tree.item(h, values=(self.tree.set(h, "hostname"), h, "pending", "", "", "", ""),
                               tags=("pending",))
        self.progress.configure(maximum=len(hosts), value=0)
        self.stop_event.clear()
        self.run_btn.configure(state="disabled")
        self.rerun_btn.configure(state="disabled")
        self.stop_btn.configure(state="normal")
        self.status_var.set(f"Running 0/{len(hosts)}…")

        self.worker = threading.Thread(
            target=self._run_thread,
            args=(list(hosts), cmds, config_mode, job, settings,
                  "api" if api_mode else "ssh", username, prepare),
            daemon=True)
        self.worker.start()

    def _get_shared_key(self, shared: dict, hosts: list[str], username: str, password: str,
                        settings: pr.Settings) -> str | None:
        """Get one API key from the first firewall that answers; every firewall then uses
        it. Returns an error message to stop the run, or None to go ahead."""
        self.events.put(("status", "Getting the API key…"))
        try:
            shared["key"], src = api.shared_key(hosts, username, password, settings.conn_timeout)
            pr.log.info("Using the API key from %s for every firewall", src)
            self.events.put(("status", f"Got the API key from {src}. Running…"))
        except api.AuthError as e:
            # Stop here: the same bad password on 300 firewalls could lock the account
            return (f"Login failed on the first firewall:\n{e}\n\nCheck the username and "
                    "password. The run was stopped so the account isn't locked out.")
        except Exception as e:
            pr.log.warning("No firewall gave an API key (%s); each firewall will log in "
                           "on its own", getattr(e, "reason", None) or e)
        return None

    def _run_thread(self, hosts, cmds, config_mode, job, settings, method, username,
                    prepare=None) -> None:
        run_dir = pr.new_run_dir(OUTPUT_DIR)
        pr.setup_logging(run_dir)
        pr.log.info("GUI run started: %d firewalls, via=%s, mode=%s, commands=%s, user=%s",
                    len(hosts), method, "config" if config_mode else "op", cmds,
                    username or "(api key)")
        t0 = time.time()
        if prepare:
            problem = prepare(hosts)
            if problem:
                pr.log.error("Run stopped: %s", problem.splitlines()[1])
                self.events.put(("aborted", (run_dir, problem)))
                return
        done: list[pr.DeviceResult] = []
        pool = ThreadPoolExecutor(max_workers=settings.workers, thread_name_prefix="fw")
        futures = {pool.submit(job, h): h for h in hosts}
        partial = run_dir / "partial_results.jsonl"

        def save_partial(dr: pr.DeviceResult) -> None:
            # Written as each firewall finishes, so nothing is lost if the app dies mid-run
            try:
                with partial.open("a") as f:
                    f.write(json.dumps({
                        "host": dr.host, "hostname": dr.hostname, "status": dr.status,
                        "attempts": dr.attempts,
                        "duration_s": dr.duration_s, "error": dr.error,
                        "results": [{"command": c.command, "parser": c.parser,
                                     "error": c.error, "parsed": c.parsed}
                                    for c in dr.results]}, default=str) + "\n")
            except OSError as e:
                pr.log.warning("Could not write partial result for %s: %s", dr.host, e)

        try:
            for fut in as_completed(futures):
                h = futures[fut]
                try:
                    dr = fut.result()
                except Exception as e:
                    dr = pr.DeviceResult(host=h, status="failed", error=f"Unexpected: {e}")
                done.append(dr)
                save_partial(dr)
                self.events.put(("device", dr))
                if self.stop_event.is_set():
                    break
        finally:
            if self.stop_event.is_set():
                pool.shutdown(wait=True, cancel_futures=True)
                finished = {d.host for d in done}
                for fut, h in futures.items():
                    if h not in finished and fut.done() and not fut.cancelled():
                        dr = fut.result()
                        done.append(dr)
                        save_partial(dr)
                        self.events.put(("device", dr))
                pr.log.warning("Run stopped by user after %d/%d firewalls", len(done), len(hosts))
            pool.shutdown(wait=True)

        order = {h: i for i, h in enumerate(hosts)}
        done.sort(key=lambda r: order.get(r.host, 1 << 30))
        pr.write_outputs(run_dir, done, cmds, config_mode)
        partial.unlink(missing_ok=True)          # full CSV/JSON now written
        failed = [d.host for d in done if d.status != "success"]
        if failed:
            (run_dir / "failed_devices.txt").write_text("\n".join(failed) + "\n")
        elapsed = time.time() - t0
        pr.log.info("GUI run finished in %.1fs", elapsed)
        self.events.put(("finished", (run_dir, elapsed, len(done), len(hosts),
                                      self.stop_event.is_set())))

    def stop_run(self) -> None:
        self.stop_event.set()
        self.stop_btn.configure(state="disabled")
        self.status_var.set("Stopping – waiting for firewalls in progress…")

    def rerun_failed(self) -> None:
        failed = [h for h, r in self.results.items() if r.status != "success"]
        if failed:
            self.start_run(hosts=failed)

    # ------------------------------------------------------------------ UI updates
    def _drain_events(self) -> None:
        try:
            while True:
                kind, payload = self.events.get_nowait()
                if kind == "device":
                    self._show_device(payload)
                elif kind == "finished":
                    self._finished(*payload)
                elif kind == "status":
                    self.status_var.set(payload)
                elif kind == "aborted":
                    run_dir, problem = payload
                    self.last_run_dir = run_dir
                    self.run_btn.configure(state="normal")
                    self.stop_btn.configure(state="disabled")
                    self.open_btn.configure(state="normal")
                    self.status_var.set("Stopped: login failed")
                    if self._quit_after_run:
                        self.destroy()
                        return
                    messagebox.showerror("Login failed", problem)
        except queue.Empty:
            pass
        self.after(150, self._drain_events)

    def _counts(self) -> str:
        c: dict[str, int] = {}
        for r in self.results.values():
            c[r.status] = c.get(r.status, 0) + 1
        return "  ".join(f"{k}: {v}" for k, v in sorted(c.items()))

    def _show_device(self, dr: pr.DeviceResult) -> None:
        self.results[dr.host] = dr
        vals = (dr.hostname, dr.host, dr.status, dr.attempts, dr.duration_s, summarize(dr),
                dr.error)
        if self.tree.exists(dr.host):
            self.tree.item(dr.host, values=vals, tags=(STATUS_TAGS.get(dr.status, "bad"),))
        else:
            self.tree.insert("", "end", iid=dr.host, values=vals,
                             tags=(STATUS_TAGS.get(dr.status, "bad"),))
        self.progress.step(1)
        total = int(self.progress.cget("maximum"))
        self.status_var.set(f"{int(self.progress['value'])}/{total}   {self._counts()}")

    def _finished(self, run_dir: Path, elapsed: float, n_done: int, n_total: int,
                  stopped: bool) -> None:
        self.last_run_dir = run_dir
        self.run_btn.configure(state="normal")
        self.stop_btn.configure(state="disabled")
        self.open_btn.configure(state="normal")
        has_failed = any(r.status != "success" for r in self.results.values())
        self.rerun_btn.configure(state="normal" if has_failed else "disabled")
        word = "Stopped" if stopped else "Done"
        self.status_var.set(f"{word} in {elapsed:.0f}s   {self._counts()}")
        if self._quit_after_run:
            self.destroy()

    # ------------------------------------------------------------------ misc
    def show_detail(self, _event=None) -> None:
        sel = self.tree.selection()
        if not sel or sel[0] not in self.results:
            return
        dr = self.results[sel[0]]
        win = tk.Toplevel(self)
        win.title(f"{dr.hostname or dr.host} ({dr.host}) – {dr.status}")
        win.geometry("800x550")
        txt = tk.Text(win, wrap="none", font=("Menlo", 11))
        sb = ttk.Scrollbar(win, orient="vertical", command=txt.yview)
        txt.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        txt.pack(fill="both", expand=True)
        txt.insert("end", f"Firewall : {dr.hostname or '?'} ({dr.host})\nStatus   : {dr.status}\n"
                          f"Attempts : {dr.attempts}\nTime     : {dr.duration_s}s\n")
        if dr.error:
            txt.insert("end", f"Error    : {dr.error}\n")
        for r in dr.results:
            body = format_parsed(r.parsed) if r.parser == "api" else r.raw
            txt.insert("end", f"\n{'=' * 70}\n> {r.command}\n{'=' * 70}\n{body}\n")
            if r.error:
                txt.insert("end", f"[error] {r.error}\n")
        txt.configure(state="disabled")

    def sort_by(self, col: str) -> None:
        items = [(self.tree.set(i, col), i) for i in self.tree.get_children("")]
        def key(t):
            try:
                return (0, float(t[0]))
            except ValueError:
                return (1, t[0].lower())
        reverse = getattr(self, "_sort_state", (None, False)) == (col, False)
        items.sort(key=key, reverse=reverse)
        for idx, (_, i) in enumerate(items):
            self.tree.move(i, "", idx)
        self._sort_state = (col, reverse)

    def open_output(self) -> None:
        target = self.last_run_dir or OUTPUT_DIR
        if sys.platform == "darwin":
            subprocess.run(["open", str(target)], check=False)
        elif sys.platform == "win32":
            os.startfile(str(target))       # type: ignore[attr-defined]

    def on_quit(self) -> None:
        """Close button / Cmd+Q. If a run is going, stop it cleanly and save first."""
        if self.worker and self.worker.is_alive():
            if self._quit_after_run:
                return                              # already stopping
            if not messagebox.askyesno(
                    "Run in progress",
                    "A run is in progress.\n\nStop it, save results for the firewalls that "
                    "have finished, and quit?\n(Firewalls already connected will finish first.)"):
                return
            self._quit_after_run = True
            self.stop_run()
            self.status_var.set("Stopping and saving – will close when done…")
            return
        self.destroy()

    def report_callback_exception(self, exc, val, tb) -> None:
        """Unexpected error inside the GUI: log it and tell the user instead of dying quietly."""
        text = "".join(traceback.format_exception(exc, val, tb))
        log_gui_error("GUI callback error", text)
        messagebox.showerror("Unexpected error",
                             f"{val}\n\nDetails were saved to:\n{ERROR_LOG}")


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    # Hard crashes (segfaults etc.) dump a traceback here instead of vanishing silently
    crash_file = (OUTPUT_DIR / "gui_crash.log").open("a")
    faulthandler.enable(file=crash_file, all_threads=True)
    threading.excepthook = lambda a: log_gui_error(
        f"Error in thread {a.thread.name if a.thread else '?'}",
        "".join(traceback.format_exception(a.exc_type, a.exc_value, a.exc_traceback)))
    try:
        App().mainloop()
    except Exception:
        log_gui_error("Fatal GUI error", traceback.format_exc())
        raise
    finally:
        crash_file.close()


if __name__ == "__main__":
    main()
