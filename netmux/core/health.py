from netmux.core.network import get_state
from netmux.core.scoring import score_latency
from netmux.probe import TARGETS, ping


def evaluate_interface(interface):
    results = []

    for target in TARGETS:
        rtt = ping(interface, target)
        if rtt is not None:
            results.append(rtt)

    if not results:
        return {"interface": interface, "latency": None, "score": 0}

    avg = sum(results) / len(results)

    return {
        "interface": interface,
        "latency": round(avg, 2),
        "score": score_latency(avg),
    }


def get_health():
    state = get_state()

    report = []

    for iface in state["interfaces"]:
        report.append(evaluate_interface(iface))

    return report
