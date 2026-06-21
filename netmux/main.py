import time
from netmux.sdwan.controller import reconcile


def main():
    print("NetMux SD-WAN v0.3 active")
    while True:
        reconcile()
        time.sleep
