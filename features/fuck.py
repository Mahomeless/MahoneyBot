from slack.types import SlackEvent

TRIGGER = "fuck you"

def matches(event: SlackEvent) -> bool:
    # Only respond when someone mentions the app
    if event.type != "app_mention":
        return False
    return TRIGGER in event.clean_text()

def handle(event: SlackEvent, slack) -> None:
    if not event.channel or not event.user:
        return

    # Reply with a user mention (shows their display name in Slack)
    slack.post_message(event.channel, f"i'll cut you <@{event.user}>")
