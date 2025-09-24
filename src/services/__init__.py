"""Re-export service singletons for convenience."""

from .assembly import AssemblyService, assembly_service
from .auth import InMemoryAuthService, auth_service
from .media import MediaPlan, MediaService, media_service
from .metrics import MetricsService, metrics_service
from .scheduling import InMemoryScheduler, scheduler
from .scripting import ScriptService, script_service
from .trends import TrendIdea, fetch_trending_topics, recommend_video_length

__all__ = [
    "AssemblyService",
    "InMemoryAuthService",
    "MediaPlan",
    "MediaService",
    "MetricsService",
    "ScriptService",
    "TrendIdea",
    "assembly_service",
    "auth_service",
    "fetch_trending_topics",
    "media_service",
    "metrics_service",
    "recommend_video_length",
    "scheduler",
    "script_service",
]
