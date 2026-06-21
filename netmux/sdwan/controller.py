from netmux.core.health import get_health
from netmux.core.network import get_gateways_by_interface
from netmux.sdwan.policy import build_score_map, score_to_weight
from netmux.sdwan.routing import apply_ecmp
from netmux.sdwan.stabilizer import Stabilizer

stabilizer = Stabilizer()


def reconcile():
    health = get_health()
    gateways = get_gateways_by_interface()

    score_map = build_score_map(health)

    if not stabilizer.should_apply(score_map):
        return  # evita flapping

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


def reload_state():
    """
    Recarrega estado sem derrubar o daemon.
    Pode ser chamado por signal ou dispatcher.
    """
    try:
        reconcile()
    except Exception as e:
        print("NetMux reload error:", e)
