"""Compatibility layer bridging legacy imports to the new media service."""

from services.media import MediaPlan, media_service
from core.models import ScriptSegment


def fetch_open_media(script: str, topic: str, n_img: int = 5, n_clip: int = 3):
    plan = media_service.build_plan([ScriptSegment(order=0, text=script)])
    bundle = media_service.gather(plan, topic)
    return bundle.images[:n_img], bundle.clips[:n_clip]


def generate_original_media(topic: str, n: int = 5):
    return media_service._generate_placeholders(topic, n)  # type: ignore[attr-defined]
