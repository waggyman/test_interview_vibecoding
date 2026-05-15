from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable

from task_app.models.task import Task


@dataclass
class ExecutionContext:
    """Per-run context; extend with DB clients, metrics, etc."""

    pass


ActionHandler = Callable[[Task, ExecutionContext], Any]


class ActionExecutor:
    """Registry of action name -> handler. Handlers receive Task.params as a dict."""

    def __init__(self) -> None:
        self._handlers: dict[str, ActionHandler] = {}

    def register(self, action: str, handler: ActionHandler) -> None:
        self._handlers[action] = handler

    def unregister(self, action: str) -> None:
        self._handlers.pop(action, None)

    def execute(self, task: Task, ctx: ExecutionContext | None = None) -> Any:
        handler = self._handlers.get(task.action)
        if handler is None:
            raise KeyError(f"no handler registered for action: {task.action}")
        return handler(task, ctx or ExecutionContext())
