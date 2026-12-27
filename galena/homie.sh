#!/usr/bin/env bash
# Galena on the team PC, the team's PC: a systemd USER service, always on, reached over the local network and Tailscale only.
#
#   galena/homie.sh install     first time: venv, the repository's Galena copied over, unit written, started
#   galena/homie.sh update      after a change here: copy again and restart (the same steps as install)
#   galena/homie.sh status      running or not, its addresses, how much room it takes
#   galena/homie.sh stop        stop it now; it starts again at the next login of the user
#   galena/homie.sh undo        stop it, remove the unit, and MOVE its folders to ~/attic/<date>-galena (nothing is deleted)
#
# Runs on the laptop and reaches the team PC by key only (BatchMode: a password is never asked for). No sudo, no new account.
# the team PC's graphics card is not used: the models need it and this script installs no model library, so "Look at it" is
# refused there with the reason. Training is started from the page only by a named person (see serve.py).
set -euo pipefail

HOST="${GALENA_HOST:?set GALENA_HOST to the ssh name of the team PC, in your shell only}"
PORT="${GALENA_PORT:-8792}"
REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SHIP=(galena tools .claude/context docs/assets src/arati_batighor/theme src/arati_planner/arati_planner/missions/competition_config.py)
MIN_FREE_GB=3   # refuse to install with less room than this: the team PC's disk is 97 % full

ssh_homie() { distrobox-host-exec ssh -o BatchMode=yes -o ConnectTimeout=10 "$HOST" "$@"; }

write_unit() {
  cat <<UNIT
[Unit]
Description=Galena: Arati's ledger and labelling, the team's copy
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
WorkingDirectory=%h/galena-home
Environment=ARATI_DATA=%h/galena-data
Environment=GALENA_PYTHON=%h/galena-home/venv/bin/python
Environment=CUDA_VISIBLE_DEVICES=
Environment=PYTHONUNBUFFERED=1
ExecStart=%h/galena-home/venv/bin/python %h/galena-home/galena/app/serve.py --port ${PORT} --lan --tailnet
Restart=on-failure
RestartSec=20
Nice=19
IOSchedulingClass=idle
CPUWeight=20
MemoryHigh=1200M
MemoryMax=1800M

[Install]
WantedBy=default.target
UNIT
}

ship() {
  # The repository's Galena and the few files it reads, as one tar over the same key. No pictures of the library are copied.
  tar -C "$REPO" --exclude='__pycache__' -cf - "${SHIP[@]}" \
    | distrobox-host-exec ssh -o BatchMode=yes "$HOST" 'mkdir -p ~/galena-home && tar -C ~/galena-home -xf -'
}

case "${1:-status}" in
install | update)
  free=$(ssh_homie 'df -BG --output=avail ~ | tail -1 | tr -dc 0-9')
  if [ "$free" -lt "$MIN_FREE_GB" ]; then
    echo "refused: ${free} GB free on the team PC, need ${MIN_FREE_GB}" >&2
    exit 1
  fi
  if [ "$1" = install ] || ! ssh_homie 'test -x ~/galena-home/venv/bin/python'; then
    ssh_homie 'set -e
mkdir -p ~/galena-home ~/galena-data ~/.arati ~/.config/systemd/user
python3 -m venv ~/galena-home/venv
~/galena-home/venv/bin/python -m ensurepip
~/galena-home/venv/bin/python -m pip install -q --no-cache-dir numpy pyyaml opencv-python-headless'
  fi
  # The library's address is written on the team PC only (read only there); nothing in the repository names it.
  ssh_homie 'test -d /mnt/homie/Archive/Underwater && test ! -e ~/.arati/library_root && printf "%s\n" /mnt/homie/Archive/Underwater > ~/.arati/library_root || true'
  ship
  write_unit | ssh_homie 'cat > ~/.config/systemd/user/galena.service'
  ssh_homie "set -e
systemctl --user daemon-reload
systemctl --user enable galena.service >/dev/null
systemctl --user restart galena.service
for i in \$(seq 1 40); do curl -s -o /dev/null http://127.0.0.1:${PORT}/ && break; sleep 1; done
curl -s -o /dev/null -w 'this machine: %{http_code}\n' http://127.0.0.1:${PORT}/"
  "$0" status
  ;;
status)
  ssh_homie "systemctl --user is-active galena.service 2>/dev/null | sed 's/^/service: /' || true
echo \"starts at login: \$(systemctl --user is-enabled galena.service 2>/dev/null || echo no)\"
lan=\$(ip -4 -o addr show scope global | awk '\$2 ~ /^(en|wl)/ {sub(/\\/.*/, \"\", \$4); print \$4; exit}')
ts=\$(tailscale ip -4 2>/dev/null | head -1 || true)
echo \"addresses: http://\$lan:${PORT} (local network), http://\$ts:${PORT} (Tailscale)\"
echo \"room: \$(du -sh ~/galena-home 2>/dev/null | cut -f1) the code, \$(du -sh ~/galena-data 2>/dev/null | cut -f1) the data, \$(df -h ~ | tail -1 | awk '{print \$4}') free on the disk\"
echo \"runs with nobody logged in (linger): \$(loginctl show-user \"\$USER\" -p Linger 2>/dev/null | cut -d= -f2)\""
  ;;
stop)
  ssh_homie 'systemctl --user stop galena.service && echo stopped'
  ;;
undo)
  ssh_homie 'set -e
systemctl --user disable --now galena.service 2>/dev/null || true
rm -f ~/.config/systemd/user/galena.service
systemctl --user daemon-reload
dest=~/attic/$(date +%F)-galena
mkdir -p "$dest"
for f in ~/galena-home ~/galena-data; do if [ -e "$f" ]; then mv "$f" "$dest/"; fi; done
echo "moved to $dest; nothing deleted"'
  ;;
*)
  echo "usage: $0 install|update|status|stop|undo" >&2
  exit 2
  ;;
esac
