from datetime import datetime, timezone


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def handle_message(payload: dict) -> dict:
    content = str(payload.get("payload", {}).get("content", "")).strip()
    return {
        "type": "assistant_message_end",
        "payload": {
            "full_content": content,
            "mood": {"valence": 0.0, "arousal": 0.6},
            "sources": [],
        },
        "timestamp": utc_now(),
    }
