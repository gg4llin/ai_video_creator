"""Trend and SEO suggestion utilities.

Real implementation would query social APIs, SEO tools, or custom models.
Here we provide deterministic placeholders so the UI can be wired up.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import List

from __init__ import logger


@dataclass
class TrendIdea:
    topic: str
    momentum_score: float
    sentiment: str
    keywords: List[str]


def fetch_trending_topics(seed: str | None = None) -> List[TrendIdea]:
    logger.info("TrendService: fetching trends for seed=%s", seed)
    base_topics = [
        "AI tools for creators",
        "Sustainable tech breakthroughs",
        "Space exploration milestones",
        "Mindful productivity hacks",
    ]
    seed = (seed or "emerging ideas").lower()
    ideas = []
    for idx, topic in enumerate(base_topics, start=1):
        sentiment = "positive" if idx % 2 == 0 else "uplifting"
        keywords = [kw.strip() for kw in topic.split(" ") if kw]
        ideas.append(
            TrendIdea(
                topic=f"{topic} – {seed.title()}",
                momentum_score=0.65 + idx * 0.05,
                sentiment=sentiment,
                keywords=keywords + [seed.replace(" ", "-")],
            )
        )
    logger.info("TrendService: returning %d ideas", len(ideas))
    return ideas


def recommend_video_length(platform: str) -> int:
    platform = platform.lower()
    defaults = {
        "youtube_shorts": 60,
        "tiktok": 45,
        "instagram_reels": 30,
        "linkedin": 120,
    }
    return defaults.get(platform, 90)


def next_review_window(now: datetime | None = None) -> datetime:
    now = now or datetime.utcnow()
    return now.replace(minute=0, second=0, microsecond=0)
