from __future__ import annotations


class UserManager:
    """Registers users and their quota limits (metadata only — not execution counts)."""

    def __init__(self) -> None:
        self._quotas: dict[str, int] = {}

    def register(self, user_id: str, quota: int) -> None:
        if quota < 0:
            raise ValueError("quota must be non-negative")
        self._quotas[user_id] = quota

    def has_user(self, user_id: str) -> bool:
        return user_id in self._quotas

    def get_quota(self, user_id: str) -> int:
        if user_id not in self._quotas:
            raise KeyError(f"unknown user: {user_id}")
        return self._quotas[user_id]
