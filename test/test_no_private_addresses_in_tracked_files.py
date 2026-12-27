"""No tracked file names an address of a private network, except where it is listed below with its reason.

This repository is public. An address of the team's own machines, reached over the local network or Tailscale, is a
way in for anyone who reads it: so none may be written down. The ranges that cover them (100.64.0.0/10 for Tailscale,
192.168.0.0/16 and 10.0.0.0/8 for home and bench networks) are fine as ranges, and an address followed by a slash and a
length is a range and is not counted.

The allowed pairs are the addresses the repository already documents, each with why it is not a way in: the vehicle's
fixed cable subnet (a design constant, not a host outside its own cable), and example or fixture addresses in tests and
help texts. A new address, in any file, fails here. To add one, say why in the table below.
"""
from __future__ import annotations

import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ADDRESS = re.compile(r'(?<![\d.])(100\.(?:6[4-9]|[7-9]\d|1[01]\d|12[0-7])\.\d{1,3}\.\d{1,3}|192\.168\.\d{1,3}\.\d{1,3}|10\.\d{1,3}\.\d{1,3}\.\d{1,3})(?![\d.])(/\d+)?')
SKIP = ('.png', '.jpg', '.jpeg', '.webp', '.gif', '.woff2', '.woff', '.ttf', '.glb', '.arti', '.pdf', '.ico', '.zst', '.gz')

CABLE = 'the vehicle computer\'s fixed cable subnet 10.42.0.0/24 (a design constant of its wiring, not a host outside its cable)'
EXAMPLE = 'an example or fixture address in a test or help text: no machine has it'
ALLOWED = {
    ('.claude/context/upstream/COVERAGE.md', '10.42.0.1'): CABLE,
    ('README.md', '10.42.0.2'): CABLE,
    ('kutum/README.md', '10.42.0.2'): CABLE,
    ('kutum/setup.sh', '10.42.0.2'): CABLE,
    ('kutum/system/mavlink-router/main.conf', '10.42.0.2'): CABLE,
    ('kutum/system/netplan/60-kutum-eth.yaml', '10.42.0.1'): CABLE,
    ('kutum/system/netplan/60-kutum-eth.yaml', '10.42.0.2'): CABLE,
    ('test/test_kutum.py', '10.42.0.1'): CABLE,
    ('test/test_kutum.py', '10.42.0.10'): CABLE,
    ('tools/_where.py', '10.42.0.28'): CABLE,
    ('tools/pool/pi_share_internet.sh', '10.42.0.1'): CABLE,
    ('galena/app/serve.py', '10.0.0.4'): EXAMPLE + ' (the app\'s self-test of the network rule)',
    ('galena/app/serve.py', '100.101.102.103'): EXAMPLE + ' (the app\'s self-test of the network rule)',
    ('galena/app/serve.py', '192.168.1.20'): EXAMPLE + ' (the app\'s self-test of the network rule)',
    ('src/arati_batighor/test/test_serve_and_fetch.py', '192.168.0.103'): EXAMPLE,
    ('src/arati_manager/arati_manager/connection_config.py', '192.168.2.2'): 'a documented example of a UDP link in a docstring',
    ('src/arati_manager/test/test_connection_config.py', '192.168.2.2'): EXAMPLE,
    ('src/arati_runtime/test/test_a_process_knows_if_the_tether_kills_it.py', '10.0.0.2'): EXAMPLE,
    ('src/arati_runtime/test/test_a_process_knows_if_the_tether_kills_it.py', '10.0.0.3'): EXAMPLE,
    ('tools/pool/batighor_desktop.py', '192.168.0.103'): 'an example address in the operator tool\'s help',
}


def tracked() -> list:
    out = subprocess.run(['git', 'ls-files'], cwd=ROOT, capture_output=True, text=True, check=True).stdout.split('\n')
    # The table above names the addresses it allows, so this file is read by no one but itself.
    return [f for f in out if f and not f.endswith(SKIP) and f != 'test/test_no_private_addresses_in_tracked_files.py']


def found() -> dict:
    """{(file, address): count} of every address written as an address, not as a range."""
    hits = {}
    for name in tracked():
        try:
            text = (ROOT / name).read_text(encoding='utf-8')
        except (OSError, UnicodeDecodeError):
            continue
        for m in ADDRESS.finditer(text):
            if m.group(2):
                continue
            hits[(name, m.group(1))] = hits.get((name, m.group(1)), 0) + 1
    return hits


def test_the_guard_sees_the_repository() -> None:
    assert len(tracked()) > 500, 'the guard reads the tracked files: a short list means it sees nothing'


def test_no_private_address_is_written_down_outside_the_list() -> None:
    new = {k: n for k, n in found().items() if k not in ALLOWED}
    assert not new, 'a private address is written in a tracked file: ' + ', '.join(f'{f} {a}' for f, a in sorted(new))


def test_every_allowed_address_still_has_its_reason() -> None:
    assert all(reason.strip() for reason in ALLOWED.values())
    stale = [k for k in ALLOWED if k not in found()]
    assert not stale, f'the list allows what is no longer there, remove it: {stale}'
