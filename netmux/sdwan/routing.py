import subprocess
from typing import TypedDict


class NexthopEntry(TypedDict):
    dev: str
    gateway: str
    weight: int


class DefaultRoute(TypedDict):
    nexthops: list[NexthopEntry]


def run(cmd: list[str]) -> str:
    return subprocess.check_output(cmd, text=True)


def apply_ecmp(default_route: DefaultRoute) -> None:
    cmd = ["ip", "route", "replace", "default"]

    for nh in default_route["nexthops"]:
        cmd += [
            "nexthop",
            "via",
            nh["gateway"],
            "dev",
            nh["dev"],
            "weight",
            str(nh["weight"]),
        ]

    subprocess.run(cmd, check=True)
