"""Backward compatible helpers forwarding to the new services layer."""

from services.scripting import script_service
from core.models import UserPreferences


def generate_script(topic: str, preferences: UserPreferences | None = None, max_len: int = 320) -> str:
    prefs = preferences or UserPreferences()
    return script_service.generate(topic, prefs, max_length=max_len)
