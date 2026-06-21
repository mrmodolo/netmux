import json
import subprocess


def run(cmd):
    return subprocess.check_output(cmd, text=True)


def get_default_routes():
    data = json.loads(run(["ip", "-j", "route", "show", "default"]))
    return data


def get_state():
    routes = json.loads(run(["ip", "-j", "-4", "route", "show", "default"]))

    interfaces = set()
    ecmp = []
    legacy = []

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


def get_gateways_by_interface():
    data = json.loads(run(["ip", "-j", "-4", "route", "show", "default"]))

    gw_map = {}

    for r in data:
        if "nexthops" in r:
            for nh in r["nexthops"]:
                gw_map[nh["dev"]] = nh.get("gateway")

        else:
            gw_map[r.get("dev")] = r.get("gateway")

    return gw_map
