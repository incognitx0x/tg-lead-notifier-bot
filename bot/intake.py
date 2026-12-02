"""Lead intake state machine and Telegram formatting helpers."""

from dataclasses import dataclass, field
from typing import Dict, Optional, Tuple


@dataclass
class LeadSession:
    """Tracks multi-step intake progress for a single Telegram user."""

    step: str = "name"
    name: str = ""
    need: str = ""
    budget: str = ""
    completed: bool = False


class LeadIntakeManager:
    """Manages interactive /start lead capture flows across users."""

    def __init__(self) -> None:
        self._sessions: Dict[int, LeadSession] = {}

    def handle_message(self, user_id: int, username: str, text: str) -> Tuple[str, Optional[str]]:
        """Process an incoming message; returns (reply_to_user, optional_admin_alert)."""
        cleaned = text.strip()
        if cleaned == "/start" or user_id not in self._sessions:
            self._sessions[user_id] = LeadSession(step="name")
            return ("Hi! What is your name?", None)

        session = self._sessions[user_id]
        if session.completed:
            return ("Thanks! Your request is already submitted. Send /start to submit another.", None)

        if session.step == "name":
            session.name = cleaned
            session.step = "need"
            return ("Got it. Briefly describe what you want built or automated:", None)

        if session.step == "need":
            session.need = cleaned
            session.step = "budget"
            return ("What is your target budget and timeline?", None)

        session.budget = cleaned
        session.completed = True
        handle = f"@{username}" if username else f"user:{user_id}"
        alert = (
            "New Lead Received\n"
            f"From: {session.name} ({handle})\n"
            f"Need: {session.need}\n"
            f"Budget/Timeline: {session.budget}"
        )
        return ("Thank you! Your inquiry has been forwarded and we will reply shortly.", alert)
