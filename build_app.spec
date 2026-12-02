# PyInstaller build spec for the PAN-OS Multi-Firewall Tool.
# Produces a single bundled app with no loose .py files.
#   Mac:      ./.venv/bin/pyinstaller build_app.spec      -> dist/PAN-OS Runner.app
#   Windows:  .venv\Scripts\pyinstaller build_app.spec    -> dist\PAN-OS Runner\PAN-OS Runner.exe
# Build on the OS you want to ship to; PyInstaller cannot cross-build.

import sys
from PyInstaller.utils.hooks import collect_data_files

APP_NAME = "PAN-OS Runner"

# ntc-templates ships its TextFSM templates as data files that PyInstaller doesn't
# see by itself; collect them so parsing keeps working when bundled.
try:
    template_datas = collect_data_files("ntc_templates")
except Exception:
    template_datas = []

a = Analysis(
    ["pan_gui.py"],                       # pan_runner.py is pulled in as an import
    pathex=[],
    binaries=[],
    datas=template_datas,
    # ntc-templates ships its TextFSM templates as data files that PyInstaller
    # doesn't see by itself; collect them so parsing keeps working when bundled.
    hiddenimports=["pan_runner", "pan_api"],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=["pytest", "setuptools"],
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name=APP_NAME,
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,                        # no terminal window; it's a GUI
    disable_windowed_traceback=False,
    argv_emulation=True,                  # lets macOS pass file opens through
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name=APP_NAME,
)

# On macOS, wrap the collected build into a double-clickable .app bundle.
if sys.platform == "darwin":
    app = BUNDLE(
        coll,
        name=f"{APP_NAME}.app",
        icon=None,
        bundle_identifier="com.local.panos-runner",
        info_plist={
            "NSHighResolutionCapable": True,
            "LSMinimumSystemVersion": "11.0",
        },
    )
