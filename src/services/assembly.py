"""Video assembly and narration helpers."""

from __future__ import annotations

import os
import tempfile
from typing import List, Tuple

import moviepy.editor as mp

from __init__ import logger
from core.models import MediaBundle, ScriptSegment, UserPreferences


class AssemblyService:
    def __init__(self, out_dir: str | None = None) -> None:
        base_dir = os.path.dirname(__file__)
        self._out_dir = out_dir or os.path.abspath(os.path.join(base_dir, "..", "outputs"))
        os.makedirs(self._out_dir, exist_ok=True)

    def synthesize_narration(self, script: str, preferences: UserPreferences) -> Tuple[str, mp.AudioFileClip]:
        voice = preferences.voice_profile
        try:  # pragma: no cover - runtime heavy path
            from TTS.api import TTS

            tts = TTS(model_name="tts_models/en/ljspeech/tacotron2-DDC", progress_bar=False)
            path = tempfile.mktemp(suffix=".wav")
            tts.tts_to_file(text=script, file_path=path)
            logger.info("AssemblyService: narration generated with local TTS (%s)", voice)
            return path, mp.AudioFileClip(path)
        except Exception as exc:
            logger.warning("AssemblyService: local TTS failed (%s), falling back: %s", voice, exc)
            try:
                from gtts import gTTS

                path = tempfile.mktemp(suffix=".mp3")
                gTTS(text=script, lang="en").save(path)
                return path, mp.AudioFileClip(path)
            except Exception as gtts_exc:  # pragma: no cover
                logger.error("AssemblyService: gTTS failed: %s", gtts_exc)
                return self._silent_narration(len(script.split()) // 2)

    def _silent_narration(self, duration_seconds: int) -> Tuple[str, mp.AudioFileClip]:
        duration_seconds = max(10, duration_seconds)
        audio_clip = mp.AudioClip(lambda t: 0, duration=duration_seconds)
        path = tempfile.mktemp(suffix=".wav")
        audio_clip.write_audiofile(path, fps=44100)
        return path, mp.AudioFileClip(path)

    def assemble_video(
        self,
        segments: List[ScriptSegment],
        media: MediaBundle,
        narration: mp.AudioFileClip,
        title: str,
    ) -> str:
        clips: List[mp.VideoClip] = []
        images_iter = iter(media.images)
        clips_iter = iter(media.clips)
        for seg in segments:
            media_path = next(images_iter, None)
            if media_path:
                clip = mp.ImageClip(media_path, duration=max(4, seg.duration_hint_seconds))
            else:
                video_path = next(clips_iter, None)
                if video_path:
                    with mp.VideoFileClip(video_path) as raw_clip:
                        clip = raw_clip.subclip(0, min(10, raw_clip.duration))
                else:
                    clip = mp.ColorClip(size=(1280, 720), color=(30, 30, 50), duration=5)
            clips.append(clip)
        if not clips:
            raise ValueError("No media available for assembly")
        timeline = mp.concatenate_videoclips(clips, method="compose")
        timeline = timeline.set_audio(narration).resize((1280, 720))
        title_overlay = (
            mp.TextClip(title, fontsize=42, color="white")
            .set_duration(min(5, narration.duration))
            .set_pos(("center", "top"))
        )
        bumper = mp.TextClip("AI generated video", fontsize=24, color="white").set_duration(timeline.duration)
        bumper = bumper.set_pos(("center", "bottom"))
        final = mp.CompositeVideoClip([timeline, bumper, title_overlay.set_start(0)])
        output_path = os.path.join(self._out_dir, f"video_{abs(hash(title)) % 10_000}.mp4")
        final.write_videofile(output_path, fps=24, codec="libx264", audio_codec="aac")
        # Release resources to avoid file locks when running multiple tasks.
        narration.close()
        for clip in clips:
            clip.close()
        title_overlay.close()
        bumper.close()
        final.close()
        timeline.close()
        logger.info("AssemblyService: video exported to %s", output_path)
        return output_path


assembly_service = AssemblyService()
