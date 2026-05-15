"""Tests for ActionExecutor and default handlers."""

from __future__ import annotations

import io
import unittest
from contextlib import redirect_stdout
from task_app.executor.executor import ActionExecutor, ExecutionContext
from task_app.executor.handlers import register_default_handlers
from task_app.models.task import Task


class TestActionExecutor(unittest.TestCase):
    def test_execute_unknown_action(self) -> None:
        ex = ActionExecutor()
        task = Task(
            id="t",
            user_id="u",
            action="nope",
            schedule_time="00:00",
            params={},
        )
        with self.assertRaises(KeyError):
            ex.execute(task)

    def test_register_unregister_execute(self) -> None:
        ex = ActionExecutor()

        def boom(task: Task, ctx: ExecutionContext) -> str:
            return "ok"

        ex.register("custom", boom)
        task = Task(
            id="t",
            user_id="u",
            action="custom",
            schedule_time="00:00",
            params={},
        )
        self.assertEqual(ex.execute(task, None), "ok")
        ex.unregister("custom")
        with self.assertRaises(KeyError):
            ex.execute(task)


class TestDefaultHandlers(unittest.TestCase):
    def _task(self, action: str) -> Task:
        return Task(
            id="t1",
            user_id="alice",
            action=action,
            schedule_time="12:00",
            params={"target": "/tmp/x"},
        )

    def test_sync_backup_delete_print_and_return(self) -> None:
        ex = ActionExecutor()
        register_default_handlers(ex)
        for action, prefix in (
            ("sync", "sync"),
            ("backup", "backup"),
            ("delete", "delete"),
        ):
            task = self._task(action)
            buf = io.StringIO()
            with redirect_stdout(buf):
                out = ex.execute(task)
            self.assertIn(f"Executing {action} on /tmp/x for alice", buf.getvalue())
            self.assertEqual(out, f"{prefix}:/tmp/x")

    def test_handler_uses_empty_target_when_missing(self) -> None:
        ex = ActionExecutor()
        register_default_handlers(ex)
        task = Task(
            id="t",
            user_id="bob",
            action="sync",
            schedule_time="12:00",
            params={},
        )
        buf = io.StringIO()
        with redirect_stdout(buf):
            self.assertEqual(ex.execute(task), "sync:")


if __name__ == "__main__":
    unittest.main()
