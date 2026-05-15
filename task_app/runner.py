from __future__ import annotations

import datetime
from typing import Any

from task_app.executor.executor import ActionExecutor, ExecutionContext
from task_app.logging.execution_logging import ExecutionLogger
from task_app.models.task import Task
from task_app.scheduler.scheduler import TaskScheduler
from task_app.users.quota import QuotaService


class TaskOrchestrator:
    """Runs due tasks: quota gate -> log -> execute -> consume quota on success."""

    def __init__(
        self,
        scheduler: TaskScheduler,
        quota: QuotaService,
        executor: ActionExecutor,
        execution_logger: ExecutionLogger,
    ) -> None:
        self._scheduler = scheduler
        self._quota = quota
        self._executor = executor
        self._execution_logger = execution_logger

    def run_tick(self, when: datetime.datetime | None = None) -> list[tuple[Task, Any]]:
        when = when or datetime.datetime.now()
        outcomes: list[tuple[Task, Any]] = []
        for task in self._scheduler.due_tasks(when):
            if not self._quota.can_execute(task.user_id):
                self._execution_logger.on_quota_exceeded(task)
                continue
            self._execution_logger.on_start(task)
            try:
                result = self._executor.execute(task, ExecutionContext())
            except Exception as exc:
                self._execution_logger.on_failure(task, exc)
                continue
            self._execution_logger.on_success(task, result)
            self._quota.consume(task.user_id)
            outcomes.append((task, result))
        return outcomes
