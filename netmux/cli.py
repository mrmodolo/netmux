import time
import sys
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


def daemon():
    print("NetMux daemon started")

    while True:
        try:
            reconcile()
        except Exception as e:
            print("error:", e)

        time.sleep(5)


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
