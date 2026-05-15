from __future__ import annotations

import datetime
import time
from typing import Callable

from task_app.models.task import Task


class TaskScheduler:
    """Selects tasks whose schedule_time matches current local clock HH:MM."""

    def __init__(self, tasks: list[Task]) -> None:
        self._tasks = list(tasks)

    @property
    def tasks(self) -> list[Task]:
        return list(self._tasks)

    def add_task(self, task: Task) -> None:
        self._tasks.append(task)

    def due_tasks(self, when: datetime.datetime) -> list[Task]:
        stamp = when.strftime("%H:%M")
        return [t for t in self._tasks if t.schedule_time == stamp]


class SchedulingLoop:
    """Periodic tick: calls processor every interval seconds (simple in-process scheduler)."""

    def __init__(
        self,
        interval_seconds: float,
        processor: Callable[[datetime.datetime], None],
    ) -> None:
        if interval_seconds <= 0:
            raise ValueError("interval_seconds must be positive")
        self._interval = interval_seconds
        self._processor = processor

    def run_forever(self) -> None:
        while True:
            self._processor(datetime.datetime.now())
            time.sleep(self._interval)
