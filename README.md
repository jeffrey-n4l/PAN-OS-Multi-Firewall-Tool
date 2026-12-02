# PAN-OS Runner

A desktop app that collects information from many Palo Alto firewalls at once and saves
it as CSV and JSON. Pick ready-made reports (system info, licenses, security and NAT rules
with hit counts, unused rules, URL filtering profiles, objects, VPN…), or type your own
CLI commands.

## Download

Go to the [**Releases**](../../releases/latest) page and download the file for your system:

- **Mac** — `PAN-OS-Runner-mac.zip`
- **Windows** — `PAN-OS-Runner-windows.zip`. The Windows build of the latest version is
  on its way; until then, use the previous version from the
  [v1.0.0 release](../../releases/tag/v1.0.0) (SSH commands only, no report picker).

You don't need Python or anything else installed — the app includes everything.

## Run it

**Mac**
1. Double-click the downloaded `.zip` to unzip it.
2. Double-click **PAN-OS Runner**.
3. First time only: macOS may say it's from an unidentified developer.
   Right-click the app → **Open** → **Open**.

**Windows**
1. Unzip the downloaded file.
2. Open the folder and run **PAN-OS Runner.exe**.
3. First time only: if SmartScreen warns, click **More info** → **Run anyway**.

## Using the app

1. Make a plain text file with one firewall IP (or hostname) per line.
2. In the app, click **Browse…** and pick that file.
3. Choose what to collect (section 2):
   - **Pick reports (API)** — tick the reports you want. Fast and read-only; it never
     changes anything on the firewalls.
   - **Type CLI commands (SSH)** — type commands, one per line. Use this for config
     changes or `| match` filters.
4. Enter your firewall username and password (used for every firewall; never saved).
5. Click **Run**. The table fills in as each firewall responds.
   Double-click a row to see that firewall's full output.

### Reports

| Group | Reports |
|---|---|
| Device | System info, licenses, interfaces, session summary, NTP, URL cloud status |
| Policies | Security rules + hit counts, unused rules (0 hits), NAT rules + hit counts, zones |
| URL filtering | URL filtering profiles, actions per category, custom URL categories, external dynamic lists |
| Profiles & objects | Security profile groups, security profiles, address/service objects and groups |
| VPN | IPsec tunnels, IKE SAs, GlobalProtect users |

Rules, profiles and objects pushed from Panorama are included.

### Results

Results are saved to a **PAN-OS Runner** folder in your home directory, in a subfolder
named by the date and time of the run. Each report gets its own CSV. Every CSV starts
with the firewall's **hostname** and IP, and rows are sorted so each firewall's rows sit
together.

### Notes
- Connect to the VPN first if your firewalls are only reachable through it.
- Reports use the firewall's XML API (HTTPS). Your account needs XML API access.
- The app logs in once to get an API key and reuses it on every firewall. If that first
  login fails (wrong password), the run stops straight away so your account isn't locked out.
- Config commands (`set …`, `delete …`, SSH tab) are validated automatically; nothing is
  committed unless you turn that on.
- Your password is only held in memory for the run and is never written to any file.
