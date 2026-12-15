"""Stream reconnection policy with capped exponential backoff."""


class ReconnectionPolicy:
    """Computes capped backoff delays for stream reconnection attempts."""

    def __init__(self, base_delay: float = 1.0, max_delay: float = 30.0, max_retries: int = 5) -> None:
        self.base_delay = base_delay
        self.max_delay = max_delay
        self.max_retries = max_retries

    def next_delay(self, attempt: int) -> float:
        if attempt <= 0:
            return self.base_delay
        return min(self.max_delay, self.base_delay * (2 ** (attempt - 1)))

    def should_retry(self, attempt: int) -> bool:
        return attempt <= self.max_retries
