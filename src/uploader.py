"""Stubbed upload service to be replaced with real distribution endpoints."""

from __future__ import annotations

import os
from datetime import datetime

from __init__ import logger


class UploadService:
    def simulate_upload(self, video_path: str, topic: str) -> bool:
        if not video_path or not os.path.exists(video_path):
            logger.error("UploadService: video missing at %s", video_path)
            return False
        log_path = os.path.join(os.path.dirname(__file__), "..", "upload_logs.txt")
        with open(log_path, "a", encoding="utf-8") as handle:
            handle.write(
                f"{datetime.utcnow().isoformat()}Z | simulated upload | topic={topic} | file={os.path.basename(video_path)}\n"
            )
        logger.info("UploadService: logged simulated upload to %s", log_path)
        return True


upload_service = UploadService()
