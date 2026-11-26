# pan_runner

Run PAN-OS CLI commands on many Palo Alto firewalls at once over SSH.

## Sharing it as a standalone app (no source files)

To hand this to coworkers without the `.py` files, build a bundled app. It includes
Python and Netmiko, so they install nothing. Build on the OS you're shipping to —
PyInstaller can't build a Windows app on a Mac or vice versa.

- **Mac:** double-click **Build Mac App.command**. Result: `dist/PAN-OS Runner.app`.
  To send it, right-click the app → Compress, and share the `.zip`
  (`dist/PAN-OS Runner-mac.zip` is already built).
- **Windows:** copy this folder to a Windows PC with Python 3 installed, then
  double-click **build_windows.bat**. Result: `dist\PAN-OS Runner\` — share that whole folder.

The app reads `devices.txt` from, and writes `output/` to, a **PAN-OS Runner** folder
in the user's home directory (created on first launch).

> Note: bundling removes the loose source so nobody sees it at a glance. It is not
> encryption — a determined expert could still extract bytecode. It stops casual viewing,
> which is what this is for. Don't put passwords or secret keys in the code.

First launch warnings: macOS may say the app is from an unidentified developer
(right-click → Open → Open). Windows SmartScreen may warn (More info → Run anyway).
These appear because the app isn't code-signed.

## Setup (once)

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## GUI

**Easiest:** double-click **Start PAN-OS Runner.command** in Finder. It finds the Python
with Netmiko (this folder's `.venv` first), opens the GUI and closes its Terminal window.
Console messages go to `output/gui_console.log`.

Or from a terminal:

```bash
python pan_gui.py
```

Pick the device file, type the command(s), set the username/password, click **Run**.
The table fills in as each firewall finishes. Double-click a row for its full output.
**Re-run failed** retries only the ones that didn't succeed, and **Open results folder** shows the CSV/JSON.
Same engine and output files as the terminal version below.

## Use (terminal menu)

1. Put your firewall IPs in `devices.txt`, one per line (`#` comments are fine).
2. Ensure VPN is connected.
3. Run `python pan_runner.py`.
4. Enter the command(s) (Enter = `show system info`), confirm the device file, then choose **1) Run now**.
5. Enter your username and password once; they are used for every firewall and never saved.

Results go to `output/<date_time>/`, e.g. `output/2026-11-25_08-40/`:

| File | Contents |
|---|---|
| `results_<date_time>.csv` | host, status, then only the fields your command returned (plus `command` if you ran several, `error` if anything failed) |
| `results_<date_time>.json` | Everything, including raw CLI output |
| `run.log` | Timestamped log of every connection, attempt and command |
| `failed_devices.txt` | Firewalls that failed. Load it from the menu (option 3) to re-run just those |

## Config changes

If your commands start with `set`, `delete`, `edit`, etc., the script enters config mode,
applies them, and **always runs `validate full`**. By default it then **reverts** (validate only).
To commit when validation passes, go to Settings → 6. Don't type `configure` or `commit` yourself.