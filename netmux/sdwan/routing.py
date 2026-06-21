import subprocess


def run(cmd):
    return subprocess.check_output(cmd, text=True)


def apply_ecmp(default_route):
    """
    default_route = {
        "nexthops": [
            {"dev": "wlp2s0", "gateway": "192.168.86.1", "weight": 4},
            {"dev": "enp1s0", "gateway": "192.168.2.1", "weight": 1}
        ]
    }
    """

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
