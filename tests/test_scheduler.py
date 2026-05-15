"""Tests for TaskScheduler and SchedulingLoop."""

from __future__ import annotations

import datetime
import unittest
from unittest.mock import patch

from task_app.models.task import Task
from task_app.scheduler.scheduler import SchedulingLoop, TaskScheduler


class TestTaskScheduler(unittest.TestCase):
    def test_due_tasks_filters_by_time(self) -> None:
        t1 = Task(
            id="a",
            user_id="u",
            action="sync",
            schedule_time="10:05",
            params={},
        )
        t2 = Task(
            id="b",
            user_id="u",
            action="sync",
            schedule_time="11:00",
            params={},
        )
        sch = TaskScheduler([t1, t2])
        when = datetime.datetime(2026, 5, 15, 10, 5, 0)
        due = sch.due_tasks(when)
        self.assertEqual([x.id for x in due], ["a"])

    def test_add_task_and_tasks_property(self) -> None:
        sch = TaskScheduler([])
        t = Task(
            id="x",
            user_id="u",
            action="sync",
            schedule_time="00:00",
            params={},
        )
        sch.add_task(t)
        self.assertEqual(len(sch.tasks), 1)


class TestSchedulingLoop(unittest.TestCase):
    def test_invalid_interval(self) -> None:
        with self.assertRaises(ValueError):
            SchedulingLoop(0, lambda w: None)

    def test_run_forever_one_iteration_via_sleep(self) -> None:
        processed: list[datetime.datetime] = []

        def proc(when: datetime.datetime) -> None:
            processed.append(when)

        loop = SchedulingLoop(1.0, proc)

        class Done(Exception):
            pass

        with patch(
            "task_app.scheduler.scheduler.time.sleep",
            side_effect=Done,
        ):
            with self.assertRaises(Done):
                loop.run_forever()
        self.assertEqual(len(processed), 1)


if __name__ == "__main__":
    unittest.main()
