from netmux.core.health import get_health
from netmux.core.network import get_gateways_by_interface
from netmux.sdwan.policy import build_score_map, effective_weight
from netmux.sdwan.routing import NexthopEntry, apply_ecmp
from netmux.sdwan.stabilizer import Stabilizer

stabilizer = Stabilizer()


def reconcile() -> None:
    health = get_health()
    gateways = get_gateways_by_interface()

    score_map = build_score_map(health)

    if not stabilizer.should_apply(score_map):
        return  # evita flapping

    nexthops: list[NexthopEntry] = []

    for h in health:
        dev = h["interface"]
        gw = gateways.get(dev)

        if not gw:
            continue

        nexthops.append(
            {"dev": dev, "gateway": gw, "weight": effective_weight(dev, h["score"])}
        )

    if nexthops:
        apply_ecmp({"nexthops": nexthops})


def reload_state() -> None:
    try:
        reconcile()
    except Exception as e:
        print("NetMux reload error:", e)
