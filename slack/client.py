from slack_sdk.web import WebClient


class SlackApi:
    def __init__(self, bot_token: str):
        self.web = WebClient(token=bot_token)

    def post_message(self, channel: str, text: str):
        return self.web.chat_postMessage(channel=channel, text=text)

    def add_reaction(self, channel: str, timestamp: str, name: str):
        return self.web.reactions_add(
            channel=channel,
            timestamp=timestamp,
            name=name,
        )