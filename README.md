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

Pick the device file, choose what to collect, set the username/password, click **Run**.
The table fills in as each firewall finishes. Double-click a row for its full output.
**Re-run failed** retries only the ones that didn't succeed, and **Open results folder** shows the CSV/JSON.

Section 2 has two tabs:

- **Pick reports (API)**: tick the reports you want. Uses the PAN-OS XML API over HTTPS
  (port 443 to the management IP), which is faster than SSH. It is read-only. Reports:
  - Device: system info, licenses, software check, interfaces, session summary, NTP, URL cloud status
  - **Software check**: type one or more PAN-OS versions in its *Version* box (e.g.
    `11.2.10-h17`, or several separated by commas). Each firewall gets one row per version
    with the running version, `downloaded` yes/no and `is running` yes/no. Leave the box
    empty to list every image that's downloaded. It reads the firewall's own image list
    (`request system software info`) and never contacts the update server.
  - Policies: security rules with hit counts, unused rules (0 hits), NAT rules with hit counts, zones
  - URL filtering: profiles, actions per category, custom URL categories, external dynamic lists
  - Profiles & objects: profile groups, security profiles, address/service objects and groups
  - VPN: IPsec tunnels, IKE SAs, GlobalProtect users

  Rules, profiles and objects come from the firewall's merged config, so rules pushed from
  Panorama/SCM are included (`rulebase` column: pre / local / post). **Other show command**
  takes a simple `show …` command (e.g. `show jobs all`) or raw XML API command.
  Login: with a username/password, the tool gets one API key from the first firewall that
  answers and uses it on every firewall. A firewall that rejects that key logs in on its
  own instead. If the first login fails (wrong password), the run stops at once so the
  account isn't locked out. You can also paste an API key instead. The account needs XML
  API permission.
- **Type CLI commands (SSH)**: as before. Use it for config changes or `| match`.

When several reports are picked, each gets its own CSV (`results_<date_time>_<report>.csv`),
one row per rule/object/interface. Every CSV starts with the firewall's `hostname` and IP,
and rows are sorted by hostname so each firewall's rows sit together (firewalls that
failed go last).

## Use (terminal menu)

1. Put your firewall IPs in `devices.txt`, one per line (`#` comments are fine).
2. Ensure VPN is connected.
3. Run `python pan_runner.py`.
4. Enter the command(s) (Enter = `show system info`), confirm the device file, then choose **1) Run now**.
5. Enter your username and password once; they are used for every firewall and never saved.

Results go to `output/<date_time>/`, e.g. `output/2026-11-25_08-40/`:

| File | Contents |
|---|---|
| `results_<date_time>.csv` | hostname, host, status, then only the fields your command returned (`error` if anything failed). Several commands or reports → one CSV each, `results_<date_time>_<name>.csv` |
| `results_<date_time>.json` | Everything, including raw CLI output |
| `run.log` | Timestamped log of every connection, attempt and command |
| `failed_devices.txt` | Firewalls that failed. Load it from the menu (option 3) to re-run just those |

## Config changes

If your commands start with `set`, `delete`, `edit`, etc., the script enters config mode,
applies them, and **always runs `validate full`**. By default it then **reverts** (validate only).
To commit when validation passes, go to Settings → 6. Don't type `configure` or `commit` yourself.