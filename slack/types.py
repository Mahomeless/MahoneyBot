from dataclasses import dataclass
from typing import Optional


@dataclass
class SlackEvent:
    """
    Normalized Slack event used across the app.
    """
    type: str
    channel: Optional[str]
    user: Optional[str]
    text: str
    subtype: Optional[str]
    bot_id: Optional[str]
    thread_ts: Optional[str]
    ts: Optional[str]

    @classmethod
    def from_payload(cls, payload: dict) -> Optional["SlackEvent"]:
        """
        Create a SlackEvent from a Socket Mode payload.
        Returns None if payload is not an events_api message.
        """
        if not payload:
            return None

        event = payload.get("event")
        if not event:
            return None

        event_type = event.get("type")

        # Only support message + app_mention for now
        if event_type not in ("message", "app_mention"):
            return None

        return cls(
            type=event_type,
            channel=event.get("channel"),
            user=event.get("user"),
            text=event.get("text") or "",
            subtype=event.get("subtype"),
            bot_id=event.get("bot_id"),
            thread_ts=event.get("thread_ts"),
            ts=event.get("ts"),
        )

    def is_bot(self) -> bool:
        """
        True if this message originated from a bot.
        Prevents infinite reply loops.
        """
        return self.bot_id is not None

    def is_edit_or_delete(self) -> bool:
        """
        True if this is an edited or deleted message.
        """
        return self.subtype in ("message_changed", "message_deleted")

    def clean_text(self) -> str:
        """
        Lowercased text with Slack user mentions stripped out.
        Works whether the mention is at the start, middle, or end.
        """
        import re

        text = self.text.strip()

        # Remove Slack user/app mentions like <@U12345>
        text = re.sub(r"<@[^>]+>", "", text)

        # Normalize extra spaces
        text = " ".join(text.split())

        return text.lower()
