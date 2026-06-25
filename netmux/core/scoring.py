def score_latency(latency: float | None) -> int:
    if latency is None:
        return 0

    if latency < 20:
        return 100
    if latency < 40:
        return 90
    if latency < 80:
        return 70
    if latency < 150:
        return 50
    return 20
