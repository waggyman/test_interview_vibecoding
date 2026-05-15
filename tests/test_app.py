"""Tests for app entrypoint."""

from __future__ import annotations

import datetime
import unittest
from unittest.mock import MagicMock, patch

import app
from task_app.runner import TaskOrchestrator


class TestApp(unittest.TestCase):
    def test_build_orchestrator_returns_orchestrator(self) -> None:
        orchestrator = app._build_orchestrator()
        self.assertIsInstance(orchestrator, TaskOrchestrator)

    @patch.object(app, "_build_orchestrator")
    def test_run_delegates_to_orchestrator(self, build: MagicMock) -> None:
        orch = MagicMock()
        build.return_value = orch
        when = datetime.datetime(2026, 1, 2, 12, 0, 0)
        app.run(when)
        orch.run_tick.assert_called_once_with(when)

    @patch.object(app, "_build_orchestrator")
    def test_main_one_shot(self, build: MagicMock) -> None:
        orch = MagicMock()
        build.return_value = orch
        with patch("sys.argv", ["app.py"]):
            app.main()
        orch.run_tick.assert_called_once()

    @patch.object(app, "_build_orchestrator")
    @patch("app.SchedulingLoop")
    def test_main_loop_builds_scheduling_loop(
        self, Loop: MagicMock, build: MagicMock
    ) -> None:
        orch = MagicMock()
        build.return_value = orch
        loop_instance = MagicMock()
        Loop.return_value = loop_instance
        with patch("sys.argv", ["app.py", "--loop", "--interval", "0.5"]):
            app.main()
        Loop.assert_called_once_with(0.5, orch.run_tick)
        loop_instance.run_forever.assert_called_once()


if __name__ == "__main__":
    unittest.main()
