import json
import logging
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from slack.types import SlackEvent

log = logging.getLogger(__name__)

DATA_FILE = Path("data/maptap_results.json")

HEADER_RE = re.compile(
    r"(?:www\.maptap\.gg|<https?://www\.maptap\.gg\|www\.maptap\.gg>)\s+([^\n]+)",
    re.IGNORECASE,
)
FINAL_SCORE_RE = re.compile(r"Final score:\s*(\d+)", re.IGNORECASE)
SCORE_RE = re.compile(r"(\d+):([a-zA-Z0-9_+-]+):")


def matches(event: SlackEvent) -> bool:
    if event.type != "message":
        return False

    text = event.text or ""
    lowered = text.lower()

    return (
        "maptap.gg" in lowered
        and "final score:" in lowered
    )


def handle(event: SlackEvent, slack) -> None:
    if not event.channel or not event.user or not event.ts:
        return

    result = parse_maptap_result(event)

    if not result:
        log.info("MapTap message matched but could not be parsed: %r", event.text)
        return

    save_result(result)

    try:
        slack.add_reaction(
            channel=event.channel,
            timestamp=event.ts,
            name="white_check_mark",
        )
    except Exception:
        log.exception("Failed to add check mark reaction")


def parse_maptap_result(event: SlackEvent) -> Optional[dict]:
    text = event.text or ""

    header_match = HEADER_RE.search(text)
    final_match = FINAL_SCORE_RE.search(text)

    if not header_match or not final_match:
        return None

    game_label = header_match.group(1).strip()
    final_score = int(final_match.group(1))

    scores = []
    for score_match in SCORE_RE.finditer(text):
        scores.append(
            {
                "score": int(score_match.group(1)),
                "badge": score_match.group(2),
            }
        )

    submitted_at = slack_ts_to_iso(event.ts)

    return {
        "source": "maptap",
        "user": event.user,
        "channel": event.channel,
        "message_ts": event.ts,
        "submitted_at": submitted_at,
        "game_label": game_label,
        "round_scores": scores,
        "final_score": final_score,
        "raw_text": text,
    }


def slack_ts_to_iso(ts: str) -> Optional[str]:
    try:
        seconds = float(ts)
        return datetime.fromtimestamp(seconds, tz=timezone.utc).isoformat()
    except Exception:
        return None


def save_result(result: dict) -> None:
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)

    if DATA_FILE.exists():
        with DATA_FILE.open("r", encoding="utf-8") as f:
            data = json.load(f)
    else:
        data = []

    # Avoid saving the same Slack message twice
    existing_ts = {item.get("message_ts") for item in data}
    if result.get("message_ts") in existing_ts:
        log.info("MapTap result already saved: %s", result.get("message_ts"))
        return

    data.append(result)

    with DATA_FILE.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)