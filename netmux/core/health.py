from concurrent.futures import Future, ThreadPoolExecutor
from typing import TypedDict

from netmux.core.network import get_state
from netmux.core.scoring import score_latency
from netmux.probe import TARGETS, ping


class InterfaceHealth(TypedDict):
    interface: str
    latency: float | None
    score: int


def evaluate_interface(interface: str) -> InterfaceHealth:
    results: list[float] = []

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


def get_health() -> list[InterfaceHealth]:
    state = get_state()
    interfaces = state["interfaces"]

    jobs: list[tuple[str, str]] = []
    for iface in interfaces:
        for target in TARGETS:
            jobs.append((iface, target))

    results_map: dict[str, list[float]] = {iface: [] for iface in interfaces}

    if jobs:
        with ThreadPoolExecutor(max_workers=len(jobs)) as executor:
            futures: dict[Future[float | None], str] = {
                executor.submit(ping, iface, target): iface
                for iface, target in jobs
            }
            for future in futures:
                iface = futures[future]
                try:
                    rtt = future.result()
                    if rtt is not None:
                        results_map[iface].append(rtt)
                except Exception:
                    pass

    report: list[InterfaceHealth] = []
    for iface in interfaces:
        results = results_map[iface]
        if not results:
            report.append({"interface": iface, "latency": None, "score": 0})
        else:
            avg = sum(results) / len(results)
            report.append(
                {
                    "interface": iface,
                    "latency": round(avg, 2),
                    "score": score_latency(avg),
                }
            )

    return report
