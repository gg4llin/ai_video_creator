"""Task scheduling and lifecycle scaffolding."""

from __future__ import annotations

from datetime import datetime
from typing import Dict, List

from __init__ import logger
from core.models import TaskStatus, VideoTask


class InMemoryScheduler:
    """Simple queue for immediate or delayed task execution."""

    def __init__(self) -> None:
        self._tasks: Dict[str, VideoTask] = {}

    def add_task(self, task: VideoTask) -> None:
        self._tasks[task.id] = task
        logger.info("Scheduler: task %s registered", task.id)

    def due_tasks(self, now: datetime | None = None) -> List[VideoTask]:
        now = now or datetime.utcnow()
        ready: List[VideoTask] = []
        for task in self._tasks.values():
            if task.status in {TaskStatus.RUNNING, TaskStatus.COMPLETED}:
                continue
            if task.scheduled_for and task.scheduled_for > now:
                continue
            ready.append(task)
        return ready

    def update(self, task: VideoTask) -> None:
        self._tasks[task.id] = task
        logger.debug("Scheduler: task %s updated (%s)", task.id, task.status)

    def tasks_for_user(self, username: str) -> List[VideoTask]:
        return [task for task in self._tasks.values() if task.owner == username]


scheduler = InMemoryScheduler()
