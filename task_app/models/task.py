from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class Task:
    """Scheduled work unit: params is an open dict validated by each action handler."""

    id: str
    user_id: str
    action: str
    schedule_time: str  # "HH:MM" (same semantics as legacy script)
    params: dict[str, Any] = field(default_factory=dict)
