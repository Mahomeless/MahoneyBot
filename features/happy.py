from slack.types import SlackEvent

TRIGGER = "happygilmore"
REPLY = "just taaaap it in"

def matches(event: SlackEvent) -> bool:
    return TRIGGER in event.clean_text()

def handle(event: SlackEvent, slack) -> None:
    if not event.channel:
        return
    slack.post_message(event.channel, REPLY)
