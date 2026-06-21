# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

NetMux is a dynamic Multi-WAN load balancer for Linux. It probes multiple internet links via ICMP ping, scores them by latency, and applies weighted ECMP (Equal-Cost Multi-Path) routes via `ip route replace default`. Requires root to modify kernel routing tables.

## Development setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
```

## Commands

```bash
# Run modes (once and daemon require sudo)
sudo netmux once     # probe + reconcile routes, then exit
netmux watch         # live latency/score display, no root needed
sudo netmux daemon   # continuous loop (5s interval), SIGUSR1 triggers immediate reconcile

# Linting / type checking
ruff check .
ruff format .
mypy netmux/
```

No test suite exists yet.

## Architecture

Data flow on each reconcile cycle:

```
probe.py          → pings 3 DNS targets per interface (1.1.1.1, 8.8.8.8, 9.9.9.9)
                     via `ping -I <iface>`, returns mean RTT
core/health.py    → fans out all (iface × target) ping jobs via ThreadPoolExecutor,
                     aggregates RTT per interface, calls score_latency()
core/scoring.py   → maps avg latency to score (0–100)
core/network.py   → reads current routes/interfaces via `ip` CLI subprocess calls
sdwan/policy.py   → score → ECMP weight (1–4)
sdwan/stabilizer.py → Stabilizer singleton in controller.py guards against flapping:
                       blocks apply if score delta < 15 pts OR cooldown < 10s
sdwan/routing.py  → calls `ip route replace default nexthop via ... weight N ...`
sdwan/controller.py → reconcile() orchestrates the full pipeline; single Stabilizer
                       instance lives here as module-level state
cli.py            → parses argv[1] mode, calls once()/watch()/daemon()
```

The `Stabilizer` is instantiated once at module load in `controller.py`. In `daemon` mode this persists across reconcile cycles; in `once` mode it is ephemeral.

## Production deployment

```bash
sudo ./scripts/install.sh   # installs to /opt/netmux/venv, creates systemd unit
```

Key integration points:
- `contrib/netmux.service` → systemd unit running `netmux daemon` as root
- `scripts/90-netmux` → NetworkManager dispatcher: sends `SIGUSR1` to netmux on link changes
- `scripts/90-dualwan` → deprecated experiment, do not use

## Scoring table

| Avg latency | Score | ECMP weight |
|-------------|-------|-------------|
| < 20 ms     | 100   | 4           |
| < 40 ms     | 90    | 4           |
| < 80 ms     | 70    | 2           |
| < 150 ms    | 50    | 2           |
| ≥ 150 ms    | 20    | 1           |
| unreachable | 0     | 1           |
