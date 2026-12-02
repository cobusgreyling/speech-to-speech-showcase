# Realtime clients

`speech-to-speech serve` is an OpenAI-Realtime-shaped WebSocket, plus a WebRTC handshake when the `webrtc` extra is installed. Your application replaces `talk`. The voice pipeline does not care which client sent the audio.

Default URL:

```text
ws://127.0.0.1:8765/v1/realtime
```

The server does not check the API key. Libraries that require one can send `not-needed`. A key only matters if you put your own proxy in front.

## Smoke test

Start `speech-to-speech serve`, then in another shell:

```bash
python -m pip install openai
python examples/minimal_realtime.py
```

The script opens the socket, prints the first events, and closes. It does not touch the microphone. Source and comments: [examples/minimal_realtime.py](../examples/minimal_realtime.py).

A browser check is the upstream demo, documented in [recipes](recipes.md#browser-demo).

## What a session sends

The pattern below is the core the upstream server implements. Field names follow the Realtime GA shape used by the official Python SDK.

```python
from openai import OpenAI

client = OpenAI(
    base_url="http://127.0.0.1:8765/v1",
    websocket_base_url="ws://127.0.0.1:8765/v1",
    api_key="not-needed",
)

with client.realtime.connect(model="local") as conn:
    conn.send({
        "type": "session.update",
        "session": {
            "type": "realtime",
            "instructions": "You are a concise voice assistant. Answer in two short sentences.",
            "audio": {
                "input": {
                    "turn_detection": {
                        "type": "server_vad",
                        "interrupt_response": True,
                    }
                }
            },
        },
    })
    for event in conn:
        print(event.type)
```

Inbound events the server handles include `input_audio_buffer.append`, `session.update`, `conversation.item.create`, `conversation.item.truncate`, `response.create`, and `response.cancel`.

Outbound events include speech start and stop, streaming transcripts, audio deltas, tool calls, and `response.done`.

Treat the list as a tested core. The full matrix, including interruption and false-interruption recovery, is the upstream [realtime README](https://github.com/huggingface/speech-to-speech/blob/main/src/speech_to_speech/api/openai_realtime/README.md).

## Audio shape

Over WebSocket the packaged and browser clients send PCM16 mono, base64, through `input_audio_buffer.append`. The upstream browser demo uses 24 kHz frames of about 40 ms. The packaged Python client defaults to 16 kHz, and echo cancellation needs the send and receive rates to match.

Over WebRTC the microphone is a media track, not `input_audio_buffer.append`. The server rejects appended audio on that transport. Install `speech-to-speech[webrtc]` or the calls endpoint returns 501. NAT traversal beyond a shared machine or LAN needs ICE servers configured on both sides; upstream's demo README is the setup.

## Interruptions

Server VAD can cancel the in-flight reply when the user speaks. The client should drop audio it has queued and tell the server how much was actually played, via `conversation.item.truncate`, so the model's history matches what the person heard. The official Agents SDK does this. If you write a client by hand, read the upstream interruption section before you invent a second policy.

## Tools

The packaged Python client can load a local tool module:

```bash
speech-to-speech talk --url ws://127.0.0.1:8765/v1/realtime --tool-module my_tools
```

`local --tool-module my_tools` is the same idea. The module contract and the web-search examples are upstream, next to the realtime README. A tool that needs a secret should read it from the environment on the machine running the client, not from a string committed beside this guide.

## Side requests while a call is live

`--enable_llm_proxy` exposes the configured remote language model as a normal HTTP API on the same port:

- `POST /v1/chat/completions` when the backend is `chat-completions`
- `POST /v1/responses` when the backend is `responses-api`

The voice session and these HTTP calls run side by side. The proxy is off by default, only works with a remote backend, and does not authenticate or throttle. Enable it on loopback, or put a gateway you control in front of a shared deployment. The `model` field in the request is overwritten with the server's `--model_name`.

## More than one listener

`--num_pipelines` starts that many isolated pipeline instances inside the process. One instance serves one conversation at a time. This is the knob for a small shared demo on a machine that has the memory, not a substitute for a real queue in front of the server.

## Binding

`serve` binds to `127.0.0.1`. `--host 0.0.0.0` publishes the socket on every interface, still without a password. Do that only behind a proxy that already knows who the user is. `local` refuses to leave loopback, which is what you want for a desk session.
