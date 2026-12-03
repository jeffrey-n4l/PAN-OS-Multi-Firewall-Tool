# PAN-OS Multi-Firewall Tool

Collect reports from, or run CLI commands on, many Palo Alto firewalls at once, and get
the results as CSV and JSON. Built for PAN-OS 11.2 firewalls managed by Panorama; it
reads each firewall directly, so it needs network access to their management IPs
(e.g. over VPN).

- **Reports (XML API, read-only):** tick what you want — system info, software check,
  rules with hit counts, URL filtering, objects, VPN and more. Fast, and it never changes
  anything on the firewall.
- **CLI commands (SSH):** any command, including `| match` filters and config changes
  (always validated; committed only if you turn that on).

## Setup (once)

Needs Python 3.10 or newer from [python.org](https://www.python.org/downloads/)
(it includes Tkinter for the GUI). On Windows, tick **Add Python to PATH** when installing.

```bash
git clone https://github.com/jeffrey-n4l/PAN-OS-Multi-Firewall-Tool.git
cd PAN-OS-Multi-Firewall-Tool
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Then copy `devices.example.txt` to `devices.txt` and list your firewalls, one management
IP or hostname per line (`#` starts a comment). `devices.txt` is git-ignored so your
firewall list never gets committed.

## Run

- **Mac:** double-click `start-mac.command` in Finder.
- **Windows:** double-click `start-windows.bat` (installs Netmiko the first time if needed).
- **Any OS, from a terminal in this folder:**

  ```bash
  python3 -m panos_runner
  ```

  `python3 -m panos_runner --cli` opens a text menu instead (SSH commands only).

Pick the device file, choose what to collect, enter a username and password (or an API
key), and click **Run**. The table fills in as each firewall finishes; double-click a row
for its full output. **Re-run failed** retries only the firewalls that didn't succeed, and
**Open results folder** shows the files. Credentials are only kept in memory, never saved.

### Pick reports (API)

Uses the PAN-OS XML API over HTTPS (port 443). The account needs XML API permission.

| Group | Reports |
|---|---|
| Device | System info, licenses, software check, interfaces, session summary, NTP, URL cloud status |
| Policies | Security rules + hit counts, unused rules (0 hits), NAT rules + hit counts, zones |
| URL filtering | URL filtering profiles, URL actions per category, custom URL categories, external dynamic lists |
| Profiles & objects | Security profile groups, security profiles, address/service objects and groups |
| VPN | IPsec tunnels, IKE SAs, GlobalProtect users |

- **Software check:** type one or more PAN-OS versions in its *Version* box (e.g.
  `11.2.10-h17`, or several separated by commas). Each firewall gets one row per version
  with the running version, `downloaded` yes/no and `is running` yes/no. Leave the box
  empty to list every downloaded image. It reads the firewall's own image list
  (`request system software info`) and never contacts the update server.
- **Rules, profiles and objects** come from the firewall's merged config. When that has
  no policy (common on Panorama-managed firewalls), the tool adds the Panorama-pushed
  policy, so pushed rules are included (`rulebase` column: pre / local / post;
  `location` shows `panorama` for pushed items).
- **Other show command:** a simple `show …` command (e.g. `show jobs all`) or a raw XML
  API command such as `<request><system><software><info></info></software></system></request>`.
- **Login:** with a username and password, the tool gets one API key from the first
  firewall that answers and reuses it on every firewall (one that rejects it logs in on
  its own). A wrong password stops the run at once, so the account isn't locked out.

### Type CLI commands (SSH)

One command per line. Commands starting with `set`, `delete`, `edit` etc. run in config
mode and are **always followed by `validate full`**. By default the change is then
reverted (validate only); turn on *commit when validation passes* under Settings to
commit. Don't type `configure` or `commit` yourself.

## Results

Each run gets a folder `output/<date_time>/`:

| File | Contents |
|---|---|
| `results_<date_time>.csv` | One row per firewall (or per rule/object/interface), starting with `hostname` and `host`, sorted by hostname. Several reports → one CSV each, `results_<date_time>_<report>.csv` |
| `results_<date_time>.json` | Everything, including raw output |
| `run.log` | Every connection, attempt and command, timestamped |
| `failed_devices.txt` | Firewalls that failed; load it as the device file to re-run just those |

## Project layout

```
panos_runner/
  __main__.py   entry point: python3 -m panos_runner [--cli]
  gui.py        Tkinter GUI
  api.py        XML API engine and the report catalog (read-only)
  runner.py     SSH engine (Netmiko), settings, CSV/JSON output, text menu
docs/
  panos-rest-api-11.2.md   PAN-OS 11.2 REST API reference (for future reports)
devices.example.txt        device list format
start-mac.command          Mac launcher
start-windows.bat          Windows launcher
requirements.txt
```

To add a report, write a function in `panos_runner/api.py` that takes a `Session` and
returns a dict or list of dicts, then add it to `CATALOG`; the GUI picks it up
automatically.
