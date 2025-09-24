"""Performance and satisfaction tracking scaffolding."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List

from __init__ import logger
from core.models import VideoTask


@dataclass
class MetricEvent:
    name: str
    value: float
    metadata: Dict[str, str]
    recorded_at: datetime = field(default_factory=datetime.utcnow)


class MetricsService:
    def __init__(self) -> None:
        self._events: List[MetricEvent] = []

    def record(self, task: VideoTask, name: str, value: float, **metadata: str) -> None:
        event = MetricEvent(name=name, value=value, metadata={**metadata, "task_id": task.id})
        self._events.append(event)
        logger.debug("Metrics: %s=%.2f for %s", name, value, task.id)

    def summary(self) -> Dict[str, float]:
        aggregates: Dict[str, List[float]] = {}
        for event in self._events:
            aggregates.setdefault(event.name, []).append(event.value)
        return {name: sum(vals) / len(vals) for name, vals in aggregates.items() if vals}


metrics_service = MetricsService()
