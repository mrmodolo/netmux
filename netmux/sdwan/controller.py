from netmux.core.network import get_gateways_by_interface
from netmux.core.health import get_health
from netmux.sdwan.policy import score_to_weight
from netmux.sdwan.routing import apply_ecmp


def reconcile():
    health = get_health()
    gateways = get_gateways_by_interface()

    nexthops = []

    for h in health:
        dev = h["interface"]

        gw = gateways.get(dev)
        if not gw:
            continue

        nexthops.append(
            {"dev": dev, "gateway": gw, "weight": score_to_weight(h["score"])}
        )

    if nexthops:
        apply_ecmp({"nexthops": nexthops})
