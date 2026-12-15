"""In-memory notification manager for unread/read state."""

from typing import Any, Dict, List


class NotificationManager:
    """Manages user notifications and read/unread state."""

    def __init__(self) -> None:
        self._items: List[Dict[str, Any]] = []

    def add(self, user_id: int, message: str) -> Dict[str, Any]:
        item = {"id": len(self._items) + 1, "user_id": user_id, "message": message, "read": False}
        self._items.append(item)
        return item

    def mark_read(self, notification_id: int) -> bool:
        for item in self._items:
            if item["id"] == notification_id:
                item["read"] = True
                return True
        return False

    def list_unread(self, user_id: int) -> List[Dict[str, Any]]:
        return [i for i in self._items if i["user_id"] == user_id and not i["read"]]
