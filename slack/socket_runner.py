import logging

from slack_sdk.socket_mode import SocketModeClient
from slack_sdk.socket_mode.response import SocketModeResponse

from slack.types import SlackEvent

log = logging.getLogger(__name__)


def start_socket(app_token: str, slack_api, features):
    client = SocketModeClient(app_token=app_token, web_client=slack_api.web)

    def on_request(sock_client, req):
        # ACK immediately
        sock_client.send_socket_mode_response(
            SocketModeResponse(envelope_id=req.envelope_id)
        )

        if req.type != "events_api":
            return

        # Convert payload -> SlackEvent (normalized)
        slack_event = SlackEvent.from_payload(req.payload)
        if not slack_event:
            return

        # allow message + app_mention (SlackEvent already filters to these)
        # ignore bot loops / edits
        if slack_event.is_bot():
            return
        if slack_event.type == "message" and slack_event.is_edit_or_delete():
            return

        log.info(
            "Dispatching event type=%s text=%r",
            slack_event.type,
            slack_event.text
        )

        for feature in features:
            try:
                if feature.matches(slack_event):
                    feature.handle(slack_event, slack_api)
            except Exception:
                log.exception(
                    "Feature failed: %s",
                    getattr(feature, "__name__", str(feature))
                )

    client.socket_mode_request_listeners.append(on_request)
    client.connect()
    return client
