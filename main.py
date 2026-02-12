import time
import logging

from config import SLACK_APP_TOKEN, SLACK_BOT_TOKEN
from slack.client import SlackApi
from slack.socket_runner import start_socket
from features.registry import FEATURES

logging.basicConfig(level=logging.INFO)

def main():
    slack_api = SlackApi(SLACK_BOT_TOKEN)
    start_socket(SLACK_APP_TOKEN, slack_api, FEATURES)

    logging.info("Bot running.")
    while True:
        time.sleep(60)

if __name__ == "__main__":
    main()
