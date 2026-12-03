#!/bin/zsh
# Double-click in Finder to open the PAN-OS multi-firewall tool.
# The GUI keeps running on its own, so this Terminal window closes by itself.

cd "${0:A:h}" || exit 1          # folder this file lives in

# Pick a Python that has Netmiko: the project's .venv first, then python3 on your PATH.
PY=""
for candidate in "./.venv/bin/python" "$(command -v python3)"; do
  if [[ -x "$candidate" ]] && "$candidate" -c "import netmiko, tkinter" 2>/dev/null; then
    PY="$candidate"
    break
  fi
done

if [[ -z "$PY" ]]; then
  echo "Couldn't find a Python with Netmiko installed."
  echo
  echo "Fix it once with:"
  echo "  cd \"$PWD\""
  echo "  python3 -m pip install -r requirements.txt"
  echo
  read -k1 "?Press any key to close..."
  exit 1
fi

mkdir -p output
echo "Starting PAN-OS Runner with $PY ..."
# Detached, so closing this window can't kill the GUI. Console messages go to a log file.
nohup "$PY" -m panos_runner >> output/gui_console.log 2>&1 &
disown

# Close this Terminal window once the script has finished.
( sleep 1; osascript -e "tell application \"Terminal\" to close (every window whose tty of selected tab is \"$(tty)\")" ) >/dev/null 2>&1 &!
exit 0
