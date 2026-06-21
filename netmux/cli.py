import time
import sys
from netmux.core.health import get_health


def print_report(report):
    print("\nNetMux - Link Health\n")

    for r in report:
        print(r["interface"])
        print(f"  latency: {r['latency']}")
        print(f"  score:   {r['score']}")
        print("-" * 30)


def main():
    mode = "watch"

    if len(sys.argv) > 1:
        mode = sys.argv[1]

    if mode == "once":
        print_report(get_health())
        return

    print("NetMux Health Monitor (watch mode)\n")

    try:
        while True:
            report = get_health()

            print("\033c", end="")  # limpa tela
            print_report(report)

            time.sleep(2)

    except KeyboardInterrupt:
        print("\nNetMux stopped.")
