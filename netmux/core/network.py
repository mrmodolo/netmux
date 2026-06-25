import json
import subprocess
from typing import Any, TypedDict


class ECMPEntry(TypedDict):
    dev: str
    gateway: str | None
    weight: int


class LegacyEntry(TypedDict):
    dev: str
    gateway: str | None
    metric: int | None


class NetworkState(TypedDict):
    interfaces: list[str]
    ecmp: list[ECMPEntry]
    legacy: list[LegacyEntry]


def run(cmd: list[str]) -> str:
    return subprocess.check_output(cmd, text=True)


def get_default_routes() -> list[Any]:
    return json.loads(run(["ip", "-j", "route", "show", "default"]))  # type: ignore[no-any-return]


def get_state() -> NetworkState:
    routes: list[Any] = json.loads(run(["ip", "-j", "-4", "route", "show", "default"]))

    interfaces: set[str] = set()
    ecmp: list[ECMPEntry] = []
    legacy: list[LegacyEntry] = []

    for r in routes:
        if "nexthops" in r:
            for nh in r["nexthops"]:
                interfaces.add(nh.get("dev"))

                ecmp.append(
                    {
                        "dev": nh.get("dev"),
                        "gateway": nh.get("gateway"),
                        "weight": nh.get("weight", 1),
                    }
                )

        else:
            interfaces.add(r.get("dev"))

            legacy.append(
                {
                    "dev": r.get("dev"),
                    "gateway": r.get("gateway"),
                    "metric": r.get("metric"),
                }
            )

    return {"interfaces": list(interfaces), "ecmp": ecmp, "legacy": legacy}


def get_gateways_by_interface() -> dict[str, str | None]:
    data: list[Any] = json.loads(run(["ip", "-j", "-4", "route", "show", "default"]))

    gw_map: dict[str, str | None] = {}

    for r in data:
        if "nexthops" in r:
            for nh in r["nexthops"]:
                gw_map[nh["dev"]] = nh.get("gateway")

        else:
            gw_map[r.get("dev")] = r.get("gateway")

    return gw_map
