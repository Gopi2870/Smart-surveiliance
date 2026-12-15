"""In-memory thread-safe token revocation store."""

import threading
from typing import Set


class TokenBlacklist:
    """Tracks revoked JWT tokens until they expire."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._revoked: Set[str] = set()

    def revoke(self, token: str) -> None:
        with self._lock:
            self._revoked.add(token)

    def is_revoked(self, token: str) -> bool:
        with self._lock:
            return token in self._revoked


token_blacklist = TokenBlacklist()
