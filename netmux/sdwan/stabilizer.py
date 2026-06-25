import time


class Stabilizer:
    def __init__(self, threshold: int = 15, cooldown: int = 10) -> None:
        self.last_scores: dict[str, int] = {}
        self.last_apply: float = 0
        self.threshold = threshold
        self.cooldown = cooldown

    def should_apply(self, new_scores: dict[str, int]) -> bool:
        now = time.time()

        if not self.last_scores:
            self.last_scores = new_scores.copy()
            self.last_apply = now
            return True

        if set(self.last_scores.keys()) != set(new_scores.keys()):
            self.last_scores = new_scores.copy()
            self.last_apply = now
            return True

        if now - self.last_apply < self.cooldown:
            return False

        for iface, score in new_scores.items():
            old = self.last_scores.get(iface)

            if old is None:
                continue

            if abs(old - score) >= self.threshold:
                self.last_scores = new_scores.copy()
                self.last_apply = now
                return True

        self.last_scores = new_scores.copy()
        return False
