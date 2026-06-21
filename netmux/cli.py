import signal
import sys
import time

from netmux.core.health import get_health
from netmux.sdwan.controller import reconcile


def print_report():
    report = get_health()

    print("\nNetMux - Link Health\n")

    for r in report:
        print(r["interface"])
        print(f"  latency: {r['latency']}")
        print(f"  score:   {r['score']}")
        print("-" * 30)


# -----------------------
# MODOS MANUAIS
# -----------------------


def once():
    print_report()
    reconcile()


def watch():
    try:
        while True:
            print("\033c", end="")
            print_report()
            time.sleep(2)
    except KeyboardInterrupt:
        print("\nStopped.")


# -----------------------
# DAEMON (systemd)
# -----------------------

RUNNING = True


def handle_reload(_signum, _frame):
    print("NetMux: soft reload")
    reconcile()


def handle_stop(_signum, _frame):
    global RUNNING
    RUNNING = False


def daemon():
    print("NetMux daemon started")

    signal.signal(signal.SIGUSR1, handle_reload)
    signal.signal(signal.SIGTERM, handle_stop)
    signal.signal(signal.SIGINT, handle_stop)

    while RUNNING:
        reconcile()
        time.sleep(5)

    print("NetMux stopped")


# -----------------------
# ENTRYPOINT
# -----------------------


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "once"

    if mode == "once":
        once()
    elif mode == "watch":
        watch()
    elif mode == "daemon":
        daemon()
    else:
        print("Usage: netmux [once|watch|daemon]")
