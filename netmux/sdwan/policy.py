from typing import TypedDict

from netmux.core.health import InterfaceHealth, get_health

# Peso máximo por interface — limita links mais lentos (ex: Wi-Fi) mesmo com boa latência.
# Interfaces não listadas herdam o máximo padrão (4).
INTERFACE_MAX_WEIGHT: dict[str, int] = {
    "wlp2s0": 2,
}


class PolicyEntry(TypedDict):
    dev: str
    gateway: None
    score: int
    weight: int


def build_score_map(health: list[InterfaceHealth]) -> dict[str, int]:
    return {h["interface"]: h["score"] for h in health}


def score_to_weight(score: int) -> int:
    if score >= 90:
        return 4
    if score >= 75:
        return 3
    if score >= 50:
        return 2
    return 1


def effective_weight(iface: str, score: int) -> int:
    cap = INTERFACE_MAX_WEIGHT.get(iface, 4)
    return min(score_to_weight(score), cap)


def build_policy() -> list[PolicyEntry]:
    health = get_health()

    nexthops: list[PolicyEntry] = []

    for h in health:
        nexthops.append(
            {
                "dev": h["interface"],
                "gateway": None,
                "score": h["score"],
                "weight": score_to_weight(h["score"]),
            }
        )

    return nexthops
