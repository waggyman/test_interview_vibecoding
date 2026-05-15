"""Entry point: builds demo users/tasks and runs one tick or a scheduling loop."""

from __future__ import annotations

import argparse
import datetime
import logging

from task_app.executor import ActionExecutor, register_default_handlers
from task_app.logging.execution_logging import (
    CompositeExecutionLogger,
    LoggingExecutionLogger,
    PrintExecutionLogger,
)
from task_app.models import Task
from task_app.runner import TaskOrchestrator
from task_app.scheduler import SchedulingLoop, TaskScheduler
from task_app.users import QuotaService, UserManager


def _build_orchestrator() -> TaskOrchestrator:
    user_manager = UserManager()
    user_manager.register("alice", 3)
    user_manager.register("bob", 5)

    quota = QuotaService(user_manager)

    tasks = [
        Task(
            id="t1",
            user_id="alice",
            action="sync",
            schedule_time="12:00",
            params={"target": "/data/x"},
        ),
        Task(
            id="t2",
            user_id="bob",
            action="backup",
            schedule_time="12:00",
            params={"target": "/srv/y"},
        ),
        Task(
            id="t3",
            user_id="alice",
            action="delete",
            schedule_time="12:00",
            params={"target": "/tmp/z"},
        ),
    ]

    scheduler = TaskScheduler(tasks)
    executor = ActionExecutor()
    register_default_handlers(executor)

    exec_logger = CompositeExecutionLogger(
        [
            PrintExecutionLogger(),
            LoggingExecutionLogger(),
        ]
    )

    return TaskOrchestrator(
        scheduler=scheduler,
        quota=quota,
        executor=executor,
        execution_logger=exec_logger,
    )


def run(when: datetime.datetime | None = None) -> None:
    """Run a single scheduling tick (backward-compatible name)."""

    orchestrator = _build_orchestrator()
    orchestrator.run_tick(when)


def main() -> None:
    logging.basicConfig(level=logging.INFO)
    parser = argparse.ArgumentParser(description="Task runner with quota and scheduling")
    parser.add_argument(
        "--loop",
        action="store_true",
        help="Run forever, checking due tasks every --interval seconds",
    )
    parser.add_argument(
        "--interval",
        type=float,
        default=30.0,
        help="Seconds between ticks when --loop is set (default: 30)",
    )
    args = parser.parse_args()

    orchestrator = _build_orchestrator()
    if args.loop:
        SchedulingLoop(args.interval, orchestrator.run_tick).run_forever()
    else:
        orchestrator.run_tick()


if __name__ == "__main__":
    main()
