import time

from netmux.sdwan.controller import reconcile


def main() -> None:
    print("NetMux SD-WAN v0.3 active")
    while True:
        try:
            reconcile()
        except Exception as e:
            print(f"Error during reconciliation: {e}")

        time.sleep(5)  # Wait for 5 seconds before the next reconciliation
