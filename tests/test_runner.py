"""Tests for TaskOrchestrator."""

from __future__ import annotations

import datetime
import unittest

from task_app.executor.executor import ActionExecutor
from task_app.models.task import Task
from task_app.runner import TaskOrchestrator
from task_app.scheduler.scheduler import TaskScheduler
from task_app.users.quota import QuotaService
from task_app.users.user_manager import UserManager


class RecordingLogger:
    def __init__(self) -> None:
        self.events: list[tuple[str, str]] = []

    def on_start(self, task: Task) -> None:
        self.events.append(("start", task.id))

    def on_success(self, task: Task, result=None) -> None:
        self.events.append(("ok", task.id))

    def on_failure(self, task: Task, error: BaseException) -> None:
        self.events.append(("fail", task.id))

    def on_quota_exceeded(self, task: Task) -> None:
        self.events.append(("quota", task.id))


class TestTaskOrchestrator(unittest.TestCase):
    def setUp(self) -> None:
        self.um = UserManager()
        self.um.register("alice", 2)
        self.quota = QuotaService(self.um)
        self.noon = datetime.datetime(2026, 5, 15, 12, 0, 0)

    def test_runs_multiple_due_tasks_same_user(self) -> None:
        tasks = [
            Task(
                id="t1",
                user_id="alice",
                action="a1",
                schedule_time="12:00",
                params={},
            ),
            Task(
                id="t2",
                user_id="alice",
                action="a2",
                schedule_time="12:00",
                params={},
            ),
        ]
        sch = TaskScheduler(tasks)
        ex = ActionExecutor()
        ex.register("a1", lambda t, c: "1")
        ex.register("a2", lambda t, c: "2")
        rec = RecordingLogger()
        orch = TaskOrchestrator(sch, self.quota, ex, rec)
        out = orch.run_tick(self.noon)
        self.assertEqual(len(out), 2)
        self.assertEqual(self.quota.executed_count("alice"), 2)

    def test_quota_skips_with_event(self) -> None:
        self.um.register("bob", 0)
        tasks = [
            Task(
                id="t1",
                user_id="bob",
                action="x",
                schedule_time="12:00",
                params={},
            ),
        ]
        sch = TaskScheduler(tasks)
        ex = ActionExecutor()
        ex.register("x", lambda t, c: 1)
        rec = RecordingLogger()
        orch = TaskOrchestrator(sch, self.quota, ex, rec)
        orch.run_tick(self.noon)
        self.assertIn(("quota", "t1"), rec.events)

    def test_handler_failure_logged_no_consume(self) -> None:
        tasks = [
            Task(
                id="t1",
                user_id="alice",
                action="boom",
                schedule_time="12:00",
                params={},
            ),
        ]
        sch = TaskScheduler(tasks)
        ex = ActionExecutor()

        def boom_task(task: Task, ctx: object) -> None:
            raise RuntimeError("nope")

        ex.register("boom", boom_task)
        rec = RecordingLogger()
        orch = TaskOrchestrator(sch, self.quota, ex, rec)
        orch.run_tick(self.noon)
        self.assertIn(("fail", "t1"), rec.events)
        self.assertEqual(self.quota.executed_count("alice"), 0)


if __name__ == "__main__":
    unittest.main()
