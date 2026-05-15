"""Tests for execution loggers."""

from __future__ import annotations

import logging
import unittest
from io import StringIO
from unittest.mock import patch

from task_app.logging.execution_logging import (
    CompositeExecutionLogger,
    LoggingExecutionLogger,
    PrintExecutionLogger,
)
from task_app.models.task import Task


def _sample_task() -> Task:
    return Task(
        id="t1",
        user_id="alice",
        action="sync",
        schedule_time="12:00",
        params={"target": "/x"},
    )


class TestPrintExecutionLogger(unittest.TestCase):
    def test_quota_exceeded_prints(self) -> None:
        lg = PrintExecutionLogger()
        task = _sample_task()
        buf = StringIO()
        with patch("sys.stdout", buf):
            lg.on_quota_exceeded(task)
        self.assertIn("alice has exceeded quota", buf.getvalue())

    def test_start_and_failure_use_logging(self) -> None:
        lg = PrintExecutionLogger()
        task = _sample_task()
        with self.assertLogs(
            "task_app.logging.execution_logging", level="DEBUG"
        ) as cm:
            logging.getLogger("task_app.logging.execution_logging").setLevel(
                logging.DEBUG
            )
            lg.on_start(task)
        self.assertTrue(any("start task=t1" in x for x in cm.output))

        with self.assertLogs(
            "task_app.logging.execution_logging", level="ERROR"
        ) as cm2:
            lg.on_failure(task, ValueError("bad"))
        self.assertTrue(any("failed" in x.lower() for x in cm2.output))


class TestLoggingExecutionLogger(unittest.TestCase):
    def test_all_hooks_emit(self) -> None:
        lg = LoggingExecutionLogger()
        task = _sample_task()
        with self.assertLogs(
            "task_app.logging.execution_logging", level="INFO"
        ) as cm:
            lg.on_start(task)
            lg.on_success(task, "r")
        self.assertTrue(len(cm.output) >= 2)

        with self.assertLogs(
            "task_app.logging.execution_logging", level="WARNING"
        ) as cm2:
            lg.on_quota_exceeded(task)
        self.assertTrue(any("quota" in x.lower() for x in cm2.output))

        with self.assertLogs(
            "task_app.logging.execution_logging", level="ERROR"
        ):
            try:
                raise RuntimeError("x")
            except RuntimeError as exc:
                lg.on_failure(task, exc)


class TestCompositeExecutionLogger(unittest.TestCase):
    def test_fan_out_and_add(self) -> None:
        calls: list[str] = []

        class L:
            def on_start(self, task: Task) -> None:
                calls.append("s")

            def on_success(self, task: Task, result=None) -> None:
                calls.append("ok")

            def on_failure(self, task: Task, error: BaseException) -> None:
                calls.append("f")

            def on_quota_exceeded(self, task: Task) -> None:
                calls.append("q")

        c = CompositeExecutionLogger([L()])
        task = _sample_task()
        c.on_start(task)
        c.on_success(task, 1)
        c.on_failure(task, ValueError())
        c.on_quota_exceeded(task)
        c.add(L())
        c.on_start(task)
        self.assertGreaterEqual(calls.count("s"), 2)


if __name__ == "__main__":
    unittest.main()
