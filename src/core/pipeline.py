"""Video generation pipeline orchestrating the scaffold services."""

from __future__ import annotations

from datetime import datetime

from __init__ import logger
from core.models import PipelineContext, TaskStatus, User, VideoTask
from agents import Orchestrator


class VideoPipeline:
    def __init__(self) -> None:
        self._orchestrator = Orchestrator()

    def execute(self, task: VideoTask, user: User) -> VideoTask:
        logger.info("Pipeline: starting task %s for %s", task.id, user.username)
        task.status = TaskStatus.RUNNING
        context = PipelineContext(user=user, preferences=user.preferences, task=task)
        task.run_log.append("pipeline-start")
        self._orchestrator.run(context)
        task.completed_at = datetime.utcnow()
        logger.info("Pipeline: completed task %s", task.id)
        return task


pipeline = VideoPipeline()
