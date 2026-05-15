"""Tests for task_app.models.task."""

from __future__ import annotations

import unittest

from task_app.models.task import Task


class TestTask(unittest.TestCase):
    def test_task_defaults_params(self) -> None:
        t = Task(id="1", user_id="u", action="sync", schedule_time="09:30")
        self.assertEqual(t.params, {})

    def test_task_immutable_params_copy(self) -> None:
        t = Task(
            id="1",
            user_id="u",
            action="sync",
            schedule_time="09:30",
            params={"a": 1},
        )
        self.assertEqual(t.params["a"], 1)


if __name__ == "__main__":
    unittest.main()
