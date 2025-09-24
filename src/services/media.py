"""Media sourcing and planning utilities."""

from __future__ import annotations

import tempfile
from dataclasses import dataclass
from typing import Iterable, List

import requests
from PIL import Image, ImageDraw

from __init__ import get_pexels_key, get_unsplash_key, logger
from core.models import MediaBundle, MediaPlanItem, ScriptSegment


@dataclass
class MediaPlan:
    items: List[MediaPlanItem]


class MediaService:
    """Responsible for planning and sourcing still and motion assets."""

    def __init__(self) -> None:
        self._unsplash_key = get_unsplash_key()
        self._pexels_key = get_pexels_key()

    def build_plan(self, segments: Iterable[ScriptSegment]) -> MediaPlan:
        items: List[MediaPlanItem] = []
        for seg in segments:
            keywords = " ".join(seg.keyword_tags[:3]) or seg.text[:40]
            items.append(
                MediaPlanItem(
                    segment_index=seg.order,
                    asset_type="image",
                    search_query=keywords,
                    fallback_prompt=f"Concept art about {keywords}",
                )
            )
            if seg.order % 2 == 0:
                items.append(
                    MediaPlanItem(
                        segment_index=seg.order,
                        asset_type="video_clip",
                        search_query=f"{keywords} b roll",
                        fallback_prompt=f"Motion graphic inspired by {keywords}",
                    )
                )
        logger.info("MediaService: planned %d assets", len(items))
        return MediaPlan(items=items)

    def gather(self, plan: MediaPlan, topic: str) -> MediaBundle:
        images, clips = [], []
        if self._unsplash_key or self._pexels_key:
            fetched_images, fetched_clips = self._fetch_open_media(topic)
            images.extend(fetched_images)
            clips.extend(fetched_clips)
        needed_images = sum(1 for item in plan.items if item.asset_type == "image")
        if len(images) < needed_images:
            images.extend(self._generate_placeholders(topic, needed_images - len(images)))
        logger.info(
            "MediaService: gathered %d images and %d clips", len(images), len(clips)
        )
        return MediaBundle(images=images[:needed_images], clips=clips)

    def _fetch_open_media(self, topic: str, n_img: int = 6, n_clip: int = 3):
        images, clips = [], []
        if self._unsplash_key:
            try:
                resp = requests.get(
                    "https://api.unsplash.com/search/photos",
                    params={"query": topic, "per_page": n_img},
                    headers={"Accept-Version": "v1"},
                    timeout=10,
                )
                resp.raise_for_status()
                for photo in resp.json().get("results", []):
                    img_resp = requests.get(photo["urls"]["small"], timeout=10)
                    img_resp.raise_for_status()
                    path = tempfile.mktemp(suffix=".jpg")
                    with open(path, "wb") as file:
                        file.write(img_resp.content)
                    images.append(path)
            except Exception as exc:  # pragma: no cover - network variability
                logger.warning("MediaService: Unsplash failed: %s", exc)
        if self._pexels_key:
            try:
                resp = requests.get(
                    "https://api.pexels.com/videos/search",
                    params={"query": topic, "per_page": n_clip},
                    headers={"Authorization": self._pexels_key},
                    timeout=10,
                )
                resp.raise_for_status()
                for video in resp.json().get("videos", []):
                    link = video.get("video_files", [{}])[0].get("link")
                    if not link:
                        continue
                    vid_resp = requests.get(link, timeout=10)
                    vid_resp.raise_for_status()
                    path = tempfile.mktemp(suffix=".mp4")
                    with open(path, "wb") as file:
                        file.write(vid_resp.content)
                    clips.append(path)
            except Exception as exc:  # pragma: no cover
                logger.warning("MediaService: Pexels failed: %s", exc)
        return images, clips

    def _generate_placeholders(self, topic: str, count: int) -> List[str]:
        outputs: List[str] = []
        for idx in range(count):
            img = Image.new("RGB", (1280, 720), color=(40, 40, 60))
            draw = ImageDraw.Draw(img)
            text = f"{topic}\nplaceholder #{idx + 1}"
            draw.text((40, 40), text, fill=(255, 255, 255))
            path = tempfile.mktemp(suffix=".png")
            img.save(path)
            outputs.append(path)
        logger.info("MediaService: generated %d placeholder images", len(outputs))
        return outputs


media_service = MediaService()
