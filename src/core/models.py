"""Domain models for the AI Video Creator scaffold."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional


class TaskStatus(str, Enum):
    """Lifecycle for a video generation task."""

    PLANNED = "planned"
    SCHEDULED = "scheduled"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass
class UserPreferences:
    """Captured preferences that influence script tone, pacing, etc."""

    voice_profile: str = "neutral-explainer"
    target_platform: str = "youtube_shorts"
    preferred_duration_seconds: int = 90
    auto_generate_script: bool = True
    auto_generate_assets: bool = True


@dataclass
class User:
    """Simple representation of a dashboard user."""

    username: str
    email: str
    hashed_password: str
    preferences: UserPreferences = field(default_factory=UserPreferences)
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class ScriptSegment:
    """A slice of the script with semantic tags for media alignment."""

    order: int
    text: str
    keyword_tags: List[str] = field(default_factory=list)
    duration_hint_seconds: int = 5


@dataclass
class MediaPlanItem:
    """Describes an asset to be sourced for a segment."""

    segment_index: int
    asset_type: str  # e.g. "image" | "video_clip"
    search_query: str
    fallback_prompt: Optional[str] = None


@dataclass
class MediaBundle:
    """Container for media assets resolved by the media service."""

    images: List[str] = field(default_factory=list)
    clips: List[str] = field(default_factory=list)


@dataclass
class VideoTask:
    """Represents a user request to produce a short-form video."""

    id: str
    owner: str
    topic: str
    created_at: datetime
    status: TaskStatus = TaskStatus.PLANNED
    scheduled_for: Optional[datetime] = None
    script_source: str = "user"  # or "auto" / "hybrid"
    user_script: Optional[str] = None
    generated_script: Optional[str] = None
    script_segments: List[ScriptSegment] = field(default_factory=list)
    media_plan: List[MediaPlanItem] = field(default_factory=list)
    media_bundle: MediaBundle = field(default_factory=MediaBundle)
    narration_path: Optional[str] = None
    video_path: Optional[str] = None
    seo_notes: Dict[str, str] = field(default_factory=dict)
    metrics_snapshot: Dict[str, float] = field(default_factory=dict)
    run_log: List[str] = field(default_factory=list)
    completed_at: Optional[datetime] = None


@dataclass
class PipelineContext:
    """Context shared across services while executing a task."""

    user: User
    preferences: UserPreferences
    task: VideoTask
    now: datetime = field(default_factory=datetime.utcnow)
    data: Dict[str, object] = field(default_factory=dict)
