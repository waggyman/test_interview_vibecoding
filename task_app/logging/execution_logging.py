from __future__ import annotations

import logging
from typing import Any, Protocol

from task_app.models.task import Task

logger = logging.getLogger(__name__)


class ExecutionLogger(Protocol):
    def on_start(self, task: Task) -> None: ...
    def on_success(self, task: Task, result: Any = None) -> None: ...
    def on_failure(self, task: Task, error: BaseException) -> None: ...
    def on_quota_exceeded(self, task: Task) -> None: ...


class PrintExecutionLogger:
    """Simple stdout logger (legacy-friendly)."""

    def on_start(self, task: Task) -> None:
        logger.debug("start task=%s action=%s user=%s", task.id, task.action, task.user_id)

    def on_success(self, task: Task, result: Any = None) -> None:
        pass

    def on_failure(self, task: Task, error: BaseException) -> None:
        logger.error("task %s failed: %s", task.id, error)

    def on_quota_exceeded(self, task: Task) -> None:
        print(f"{task.user_id} has exceeded quota.")


class LoggingExecutionLogger:
    """Structured logging via the stdlib logging module."""

    def on_start(self, task: Task) -> None:
        logger.info(
            "executing task=%s user=%s action=%s params=%s",
            task.id,
            task.user_id,
            task.action,
            task.params,
        )

    def on_success(self, task: Task, result: Any = None) -> None:
        logger.info("completed task=%s result=%s", task.id, result)

    def on_failure(self, task: Task, error: BaseException) -> None:
        logger.exception("task=%s failed", task.id)

    def on_quota_exceeded(self, task: Task) -> None:
        logger.warning("quota exceeded user=%s task=%s", task.user_id, task.id)


class CompositeExecutionLogger:
    """Fan-out to multiple loggers (extensibility hook)."""

    def __init__(self, loggers: list[ExecutionLogger]) -> None:
        self._loggers = list(loggers)

    def add(self, execution_logger: ExecutionLogger) -> None:
        self._loggers.append(execution_logger)

    def on_start(self, task: Task) -> None:
        for lg in self._loggers:
            lg.on_start(task)

    def on_success(self, task: Task, result: Any = None) -> None:
        for lg in self._loggers:
            lg.on_success(task, result)

    def on_failure(self, task: Task, error: BaseException) -> None:
        for lg in self._loggers:
            lg.on_failure(task, error)

    def on_quota_exceeded(self, task: Task) -> None:
        for lg in self._loggers:
            lg.on_quota_exceeded(task)
