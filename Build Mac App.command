#!/bin/zsh
# Double-click to (re)build the Mac app. Result: dist/PAN-OS Runner.app
cd "${0:A:h}" || exit 1

PY="./.venv/bin/python"
[[ -x "$PY" ]] || PY="$(command -v python3)"

echo "Setting up build tools..."
"$PY" -m pip install -q -r requirements.txt pyinstaller ntc-templates || {
  echo "Install failed."; read -k1 "?Press any key to close..."; exit 1; }

echo "Building (takes a minute)..."
"$PY" -m PyInstaller --noconfirm --distpath dist --workpath build build_app.spec || {
  echo "Build failed."; read -k1 "?Press any key to close..."; exit 1; }

echo
echo "Done. App is in:  dist/PAN-OS Runner.app"
echo "To share it: right-click the app -> Compress, then send the .zip."
read -k1 "?Press any key to close..."
