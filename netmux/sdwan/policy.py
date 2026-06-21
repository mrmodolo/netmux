from netmux.core.health import get_health


def build_score_map(health):
    return {h["interface"]: h["score"] for h in health}


def score_to_weight(score):
    if score >= 90:
        return 4
    if score >= 75:
        return 3
    if score >= 50:
        return 2
    return 1


def build_policy():
    health = get_health()

    nexthops = []

    for h in health:
        nexthops.append(
            {
                "dev": h["interface"],
                "gateway": None,  # preenchido depois
                "score": h["score"],
                "weight": score_to_weight(h["score"]),
            }
        )

    return nexthops
