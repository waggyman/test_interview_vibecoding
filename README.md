# Task runner (`task_app`)

Small Python library and CLI for **scheduled tasks**, **per-user quotas**, and **pluggable actions** with arbitrary **`params` dicts**. The repo includes a demo `app.py` that wires everything together.

## Requirements

- **Python 3.10+** recommended (3.9+ may work if your environment supports postponed evaluation of annotations).

No runtime dependencies beyond the standard library.

## Getting started

Clone the repository and run commands from the project root (so `task_app` and `app.py` are importable):

```bash
cd test_interview
python app.py
```

By default this runs **one scheduling tick** at the current local time. Tasks in the demo use `schedule_time` in `HH:MM` form; they only run when the clock matches that minute.

### CLI options

| Option | Description |
|--------|-------------|
| `--loop` | Keep running and call the scheduler repeatedly. |
| `--interval SECONDS` | Seconds between ticks when `--loop` is set (default: `30`). |

Examples:

```bash
python app.py
python app.py --loop --interval 60
```

## Using `task_app` as a library

Import the building blocks and compose your own pipeline: **users → quota → tasks + scheduler → executor → orchestrator**.

### 1. Users and quota

```python
from task_app.users import UserManager, QuotaService

users = UserManager()
users.register("alice", quota=3)

quota = QuotaService(users)
assert quota.can_execute("alice")
quota.consume("alice")
```

- **`UserManager`**: who exists and their **quota limit**.
- **`QuotaService`**: how many successful runs have been charged per user (`consume` is called only after a successful execute in `TaskOrchestrator`).

### 2. Task model (`dict` params)

Each task has an **`action`** name and a **`params` dictionary** (any JSON-serializable keys/values you choose). Handlers read from `task.params`.

```python
from task_app.models import Task

task = Task(
    id="job-1",
    user_id="alice",
    action="sync",
    schedule_time="14:30",  # local time HH:MM
    params={"target": "/data/x", "recursive": True},
)
```

Several tasks may share the same user and the same **`schedule_time`**; all due tasks are considered in order until quota blocks further runs.

### 3. Scheduler

```python
import datetime
from task_app.scheduler import TaskScheduler

scheduler = TaskScheduler([task])
due = scheduler.due_tasks(datetime.datetime.now())
```

### 4. Executor and custom actions

Register callables **`(task, ExecutionContext) -> result`**. Use `task.params` inside the handler.

```python
from task_app.executor import ActionExecutor, ExecutionContext
from task_app.models import Task

def deploy(task: Task, ctx: ExecutionContext) -> str:
    env = task.params.get("environment", "staging")
    return f"deployed:{env}"

executor = ActionExecutor()
executor.register("deploy", deploy)
```

Built-in demo handlers (`sync`, `backup`, `delete`) expect a **`target`** key in `params` (see `task_app.executor.handlers.register_default_handlers`).

### 5. Logging (extensible)

Implement the same hooks as `ExecutionLogger`, or compose several loggers:

```python
from task_app.logging.execution_logging import CompositeExecutionLogger, LoggingExecutionLogger

logger = CompositeExecutionLogger([LoggingExecutionLogger()])
```

You can **`add()`** more loggers at runtime.

### 6. Run due tasks (`TaskOrchestrator`)

```python
from task_app.runner import TaskOrchestrator

orchestrator = TaskOrchestrator(
    scheduler=scheduler,
    quota=quota,
    executor=executor,
    execution_logger=logger,
)
results = orchestrator.run_tick()  # optional explicit datetime
```

Flow per due task: **quota check → `on_start` → execute → on success `on_success` + `consume`; on failure `on_failure` (quota not consumed)**.

### 7. Long-running scheduler loop

`SchedulingLoop` calls `processor(now)` every `interval_seconds`, then sleeps. **`run_forever()`** does not exit on its own; use it from a service entrypoint.

```python
from task_app.scheduler import SchedulingLoop

SchedulingLoop(30.0, orchestrator.run_tick).run_forever()
```

## Project layout

| Path | Role |
|------|------|
| `task_app/models/` | `Task` dataclass |
| `task_app/users/` | `UserManager`, `QuotaService` |
| `task_app/executor/` | `ActionExecutor`, default handlers |
| `task_app/logging/` | `ExecutionLogger` pattern, composite logger |
| `task_app/scheduler/` | `TaskScheduler`, `SchedulingLoop` |
| `task_app/runner.py` | `TaskOrchestrator` |
| `app.py` | Demo wiring + `main()` / CLI |

## Tests and coverage

Development dependency: see `requirements-dev.txt` (`coverage`).

```bash
python -m pip install -r requirements-dev.txt
coverage run -m unittest discover -s tests -p "test_*.py" -v
coverage report --fail-under=60
```

Configuration: `.coveragerc`.

## Installing as a package (optional)

There is no `pyproject.toml` in this repo yet. To consume it from another project, either:

- Add this directory to **`PYTHONPATH`**, or
- Vendor/copy the `task_app` package, or
- Add packaging (`pyproject.toml` / `setup.cfg`) in a follow-up change and `pip install -e .`.

## See also

- `REFACTOR_CHECKLIST.md` — design checklist for the refactor.
