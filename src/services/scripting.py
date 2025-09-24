"""Script generation, parsing, and SEO utilities."""

from __future__ import annotations

from typing import List, Optional

from core.models import ScriptSegment, UserPreferences
from __init__ import logger


class ScriptService:
    """Wraps script creation logic with optional HF/LLM backends."""

    def __init__(self) -> None:
        self._hf_generator = None

    def _load_generator(self):
        if self._hf_generator is not None:
            return self._hf_generator
        try:
            from transformers import pipeline

            self._hf_generator = pipeline("text-generation", model="distilgpt2")
            logger.info("ScriptService: HF pipeline loaded")
        except Exception as exc:  # pragma: no cover - depends on local env
            logger.warning("ScriptService: failed to load HF pipeline: %s", exc)
            self._hf_generator = None
        return self._hf_generator

    def generate(self, topic: str, preferences: UserPreferences, max_length: int = 320) -> str:
        generator = self._load_generator()
        tone = preferences.voice_profile.replace("-", " ")
        duration = preferences.preferred_duration_seconds
        prompt = (
            f"Write a concise explainer script about {topic}. "
            f"Tone should be {tone}. Target duration {duration} seconds."
        )
        if not generator:
            logger.info("ScriptService: using fallback script for %s", topic)
            return (
                f"Let's explore {topic}. We'll break down the core ideas, why "
                "they matter today, and how you can act on them."
            )
        try:
            output = generator(prompt, max_length=max_length, temperature=0.7)[0]["generated_text"]
            script = output.replace(prompt, "").strip()
            logger.info("ScriptService: generated script for %s", topic)
            return script
        except Exception as exc:  # pragma: no cover - runtime fallback
            logger.error("ScriptService: generation failed: %s", exc)
            return (
                f"Today we discuss {topic}. Discover the key highlights, "
                "emerging trends, and practical takeaways."
            )

    def merge(self, user_script: Optional[str], generated_script: str) -> str:
        user_script = (user_script or "").strip()
        if not user_script:
            return generated_script
        logger.info("ScriptService: merging user + generated script")
        return f"{user_script}\n\n---\n\nAI Enhancements:\n{generated_script}"

    def segment(self, script: str, target_duration: int) -> List[ScriptSegment]:
        """Split the script into bite-sized chunks for media alignment."""

        sentences = [s.strip() for s in script.split(".") if s.strip()]
        if not sentences:
            sentences = [script]
        approx_segment_length = max(1, len(sentences) // max(1, target_duration // 10))
        segments: List[ScriptSegment] = []
        bucket: List[str] = []
        for idx, sentence in enumerate(sentences, start=1):
            bucket.append(sentence + ".")
            if len(bucket) >= approx_segment_length:
                segments.append(
                    ScriptSegment(
                        order=len(segments),
                        text=" ".join(bucket).strip(),
                        keyword_tags=self._extract_keywords(bucket),
                        duration_hint_seconds=target_duration // max(1, len(sentences)),
                    )
                )
                bucket = []
        if bucket:
            segments.append(
                ScriptSegment(
                    order=len(segments),
                    text=" ".join(bucket).strip(),
                    keyword_tags=self._extract_keywords(bucket),
                    duration_hint_seconds=target_duration // max(1, len(sentences)),
                )
            )
        logger.info("ScriptService: produced %d segments", len(segments))
        return segments

    def seo_notes(self, topic: str, segments: List[ScriptSegment]) -> dict:
        primary_keywords = {kw for seg in segments for kw in seg.keyword_tags}
        return {
            "primary_keyword": max(primary_keywords, key=len, default=topic.lower()),
            "supporting_keywords": ", ".join(sorted(primary_keywords)),
            "cta_suggestion": "Invite viewers to explore additional resources in the description.",
        }

    def _extract_keywords(self, sentences: List[str]) -> List[str]:
        keywords: set[str] = set()
        for sentence in sentences:
            for token in sentence.split():
                token = token.strip(".,!? ").lower()
                if len(token) > 5:
                    keywords.add(token)
        return sorted(keywords)


script_service = ScriptService()
