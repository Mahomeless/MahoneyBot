import os
import re
import logging
from typing import Optional

import requests

from slack.types import SlackEvent

log = logging.getLogger(__name__)

ZIP_RE = re.compile(r"\b(\d{5})\b")


def _extract_zip(text: str) -> Optional[str]:
    m = ZIP_RE.search(text or "")
    return m.group(1) if m else None


def matches(event: SlackEvent) -> bool:
    # Only run when the bot is mentioned
    if event.type != "app_mention":
        return False

    # Look for a 5-digit ZIP anywhere in the mention text
    return _extract_zip(event.text) is not None


def handle(event: SlackEvent, slack) -> None:
    if not event.channel:
        return

    api_key = os.getenv("WEATHERAPI_KEY")
    if not api_key:
        slack.post_message(event.channel, "Weather is not configured (missing WEATHERAPI_KEY).")
        return

    zip_code = _extract_zip(event.text)
    if not zip_code:
        slack.post_message(event.channel, "Please include a 5-digit ZIP code (e.g., `@bot 28202`).")
        return

    # WeatherAPI Forecast endpoint: q can be a US ZIP; days 1-14
    # We'll ask for 3 days: today + next 2 days
    url = "https://api.weatherapi.com/v1/forecast.json"
    params = {
        "key": api_key,
        "q": zip_code,
        "days": 3,
        "aqi": "no",
        "alerts": "no",
    }

    try:
        r = requests.get(url, params=params, timeout=10)
        r.raise_for_status()
        data = r.json()
    except Exception:
        log.exception("Weather API request failed")
        slack.post_message(event.channel, f"Sorry — I couldn't fetch weather for {zip_code} right now.")
        return

    location = data.get("location", {}) or {}
    current = data.get("current", {}) or {}
    forecast_days = (data.get("forecast", {}) or {}).get("forecastday", []) or []

    place = location.get("name") or location.get("region") or zip_code
    temp_f = current.get("temp_f")
    cond = (current.get("condition", {}) or {}).get("text")
    wind_mph = current.get("wind_mph")

    lines = []
    lines.append(f"*Weather for {place} ({zip_code})*")
    lines.append(f"*Now:* {temp_f}°F, {cond}, wind {wind_mph} mph")

    # Next two days (skip index 0, which is today)
    for day in forecast_days[1:3]:
        date = day.get("date")
        dayinfo = day.get("day", {}) or {}
        hi = dayinfo.get("maxtemp_f")
        lo = dayinfo.get("mintemp_f")
        dcond = (dayinfo.get("condition", {}) or {}).get("text")
        lines.append(f"*{date}:* High {hi}°F / Low {lo}°F — {dcond}")

    slack.post_message(event.channel, "\n".join(lines))
