#!/usr/bin/env python3
"""Open a local speech-to-speech realtime socket and print the first events.

This does not open the microphone and does not send audio. It checks that
`speech-to-speech serve` is speaking the Realtime protocol.

    speech-to-speech serve
    python -m pip install openai
    python examples/minimal_realtime.py

The API key is a placeholder. The local server does not check it.
"""

from __future__ import annotations

import argparse
import sys


DEFAULT_BASE = "http://127.0.0.1:8765/v1"
DEFAULT_WS = "ws://127.0.0.1:8765/v1"


def main() -> int:
    parser = argparse.ArgumentParser(description="Print the first realtime events from a local server.")
    parser.add_argument("--base-url", default=DEFAULT_BASE)
    parser.add_argument("--websocket-base-url", default=DEFAULT_WS)
    parser.add_argument("--events", type=int, default=3, help="How many events to print before closing.")
    args = parser.parse_args()

    try:
        from openai import OpenAI
    except ImportError:
        print("Install the OpenAI SDK into this interpreter: python -m pip install openai", file=sys.stderr)
        return 1

    client = OpenAI(
        base_url=args.base_url,
        websocket_base_url=args.websocket_base_url,
        api_key="not-needed",
    )

    seen = 0
    try:
        with client.realtime.connect(model="local") as conn:
            conn.send(
                {
                    "type": "session.update",
                    "session": {
                        "type": "realtime",
                        "instructions": "You are a concise voice assistant.",
                        "audio": {
                            "input": {
                                "turn_detection": {
                                    "type": "server_vad",
                                    "interrupt_response": True,
                                }
                            }
                        },
                    },
                }
            )
            for event in conn:
                event_type = getattr(event, "type", None) or str(event)
                print(event_type)
                seen += 1
                if seen >= args.events:
                    break
    except KeyboardInterrupt:
        return 130
    except Exception as exc:  # noqa: BLE001 - surface the connection failure as the result
        print(f"Could not complete a realtime handshake: {exc}", file=sys.stderr)
        print("Start the server first: speech-to-speech serve", file=sys.stderr)
        return 1

    if seen == 0:
        print("The socket opened and closed without an event.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
