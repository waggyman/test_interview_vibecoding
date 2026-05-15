from __future__ import annotations

from task_app.users.user_manager import UserManager


class QuotaService:
    """Enforces per-user execution limits against UserManager-defined quotas."""

    def __init__(self, user_manager: UserManager) -> None:
        self._user_manager = user_manager
        self._executed: dict[str, int] = {}

    def can_execute(self, user_id: str) -> bool:
        self._ensure_known_user(user_id)
        used = self._executed.get(user_id, 0)
        return used < self._user_manager.get_quota(user_id)

    def consume(self, user_id: str, n: int = 1) -> None:
        self._ensure_known_user(user_id)
        if n < 1:
            raise ValueError("n must be >= 1")
        self._executed[user_id] = self._executed.get(user_id, 0) + n

    def executed_count(self, user_id: str) -> int:
        self._ensure_known_user(user_id)
        return self._executed.get(user_id, 0)

    def reset_counts(self) -> None:
        self._executed.clear()

    def _ensure_known_user(self, user_id: str) -> None:
        if not self._user_manager.has_user(user_id):
            raise KeyError(f"unknown user: {user_id}")
