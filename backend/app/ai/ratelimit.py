"""In-memory sliding-window rate limiter for the chat (cost and abuse control).

Per-process: fine for the single backend container. A shared store (Redis/Postgres) is needed
once the API runs with several replicas.
"""

import threading
import time
from collections import defaultdict, deque


class RateLimiter:
    def __init__(self, clock=time.monotonic) -> None:
        self._hits: dict[str, deque[float]] = defaultdict(deque)
        self._lock = threading.Lock()
        self._clock = clock

    def check(self, rules: list[tuple[str, int, float]]) -> float | None:
        """rules: (key, limit, window_s). Records one hit on every key only if all pass.

        Returns None when allowed, else seconds until the tightest blocking window frees up.
        """
        now = self._clock()
        with self._lock:
            retry_after = 0.0
            for key, limit, window in rules:
                q = self._hits[key]
                while q and q[0] <= now - window:
                    q.popleft()
                if len(q) >= limit:
                    retry_after = max(retry_after, q[0] + window - now)
            if retry_after > 0:
                return retry_after
            for key, _, _ in rules:
                self._hits[key].append(now)
            if len(self._hits) > 50_000:  # bounded memory: drop keys idle for the longest window
                longest = max(w for _, _, w in rules)
                for k in [k for k, q in self._hits.items() if q[-1] <= now - longest]:
                    del self._hits[k]
            return None

    def reset(self) -> None:
        with self._lock:
            self._hits.clear()


chat_limiter = RateLimiter()
