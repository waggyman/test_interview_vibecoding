from __future__ import annotations

from task_app.executor.executor import ActionExecutor, ExecutionContext
from task_app.models.task import Task


def _target(task: Task) -> str:
    return str(task.params.get("target", ""))


def register_default_handlers(executor: ActionExecutor) -> None:
    def sync(task: Task, ctx: ExecutionContext) -> str:
        t = _target(task)
        print(f"Executing sync on {t} for {task.user_id}")
        return f"sync:{t}"

    def backup(task: Task, ctx: ExecutionContext) -> str:
        t = _target(task)
        print(f"Executing backup on {t} for {task.user_id}")
        return f"backup:{t}"

    def delete(task: Task, ctx: ExecutionContext) -> str:
        t = _target(task)
        print(f"Executing delete on {t} for {task.user_id}")
        return f"delete:{t}"

    executor.register("sync", sync)
    executor.register("backup", backup)
    executor.register("delete", delete)
