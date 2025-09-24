"""Legacy wrapper for the assembly service."""

from services.assembly import assembly_service
from core.models import MediaBundle, ScriptSegment, UserPreferences


def create_video(script: str, images: list[str], clips: list[str], out_dir: str | None = None):
    dummy_segments = [ScriptSegment(order=i, text=chunk) for i, chunk in enumerate(script.split("\n\n"))]
    bundle = MediaBundle(images=images, clips=clips)
    _, narration_clip = assembly_service.synthesize_narration(script, UserPreferences())
    return assembly_service.assemble_video(dummy_segments, bundle, narration_clip, title="Legacy video")
