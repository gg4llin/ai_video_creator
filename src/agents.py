"""Agent-oriented scaffolding for the autonomous pipeline."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, List

from __init__ import logger
from core.models import PipelineContext, TaskStatus
from services.assembly import assembly_service
from services.media import MediaPlan, media_service
from services.metrics import metrics_service
from services.scripting import script_service


class Agent:
    name = "agent"

    def run(self, context: PipelineContext) -> None:  # pragma: no cover - interface
        raise NotImplementedError


class ScriptAgent(Agent):
    name = "script"

    def run(self, context: PipelineContext) -> None:
        task = context.task
        if not task.generated_script or task.script_source != "user":
            task.generated_script = script_service.generate(task.topic, context.preferences)
            logger.info("ScriptAgent: generated script for %s", task.id)
        merged_script = script_service.merge(task.user_script, task.generated_script or "")
        task.script_segments = script_service.segment(
            merged_script, context.preferences.preferred_duration_seconds
        )
        task.seo_notes = script_service.seo_notes(task.topic, task.script_segments)
        context.data["script"] = merged_script
        task.run_log.append("script-complete")


class MediaAgent(Agent):
    name = "media"

    def run(self, context: PipelineContext) -> None:
        task = context.task
        plan: MediaPlan = media_service.build_plan(task.script_segments)
        task.media_plan = plan.items
        task.media_bundle = media_service.gather(plan, task.topic)
        task.run_log.append("media-complete")
        logger.info("MediaAgent: collected assets for %s", task.id)


class AssemblyAgent(Agent):
    name = "assembly"

    def run(self, context: PipelineContext) -> None:
        task = context.task
        script_text = str(context.data.get("script", task.generated_script or ""))
        narration_path, narration_clip = assembly_service.synthesize_narration(
            script_text, context.preferences
        )
        task.narration_path = narration_path
        task.video_path = assembly_service.assemble_video(
            segments=task.script_segments,
            media=task.media_bundle,
            narration=narration_clip,
            title=task.topic,
        )
        task.run_log.append("assembly-complete")
        logger.info("AssemblyAgent: video exported for %s", task.id)


class MetricsAgent(Agent):
    name = "metrics"

    def run(self, context: PipelineContext) -> None:
        task = context.task
        script_text = str(context.data.get("script", task.generated_script or ""))
        metrics_service.record(
            task,
            name="estimated_watch_seconds",
            value=max(30.0, len(script_text.split()) * 0.6),
        )
        task.metrics_snapshot = metrics_service.summary()
        task.run_log.append("metrics-complete")


@dataclass
class Orchestrator:
    agents: List[Agent]

    def __init__(self, agents: Iterable[Agent] | None = None) -> None:
        self.agents = list(agents) if agents else [
            ScriptAgent(),
            MediaAgent(),
            AssemblyAgent(),
            MetricsAgent(),
        ]

    def run(self, context: PipelineContext) -> None:
        for agent in self.agents:
            logger.debug("Orchestrator: running %s", agent.name)
            agent.run(context)
        context.task.status = TaskStatus.COMPLETED
        context.task.run_log.append("orchestrator-complete")

