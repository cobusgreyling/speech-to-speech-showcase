# How it works

Speech-to-speech is a cascade. Audio goes in one end, audio comes out the other, and text is the hand-off between the middle two stages. Nothing in the default path calls a cloud API.

```mermaid
flowchart LR
  client[Client audio] --> vad[VAD thread]
  vad --> stt[STT thread]
  stt --> llm[LLM thread]
  llm --> tts[TTS thread]
  tts --> client
```

Each box is its own thread. Queues connect them. That split is why you can replace the recognizer without touching the voice, and why a slow language model does not rewrite the voice-activity detector.

| Stage | Default | Job |
| --- | --- | --- |
| Voice activity | [Silero VAD](https://github.com/snakers4/silero-vad) | Notice speech, pauses, and the moment a turn might be over. |
| Speech to text | [Parakeet TDT 0.6B v3](https://huggingface.co/nvidia/parakeet-tdt-0.6b-v3) | Transcribe the turn. Partial text can stream before the turn closes. |
| Language model | Qwen3.5-4B, MLX on Apple Silicon and Transformers elsewhere | Stream a reply, including tool calls when you add tools. |
| Text to speech | [Qwen3-TTS CustomVoice](https://huggingface.co/Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice) | Speak the reply. MLX Audio on Apple Silicon, GGML elsewhere. |

An optional fifth piece, speech-to-viseme, emits timed mouth shapes after synthesis for an avatar or a robot. It stays off until you pass `--enable_visemes`. Reachy Mini is the production system that already uses this pipeline as its conversation backend.

## Turns, not a stream of words

A pause is not always the end of a sentence. Silero proposes an end. [Smart Turn v3.2](https://huggingface.co/pipecat-ai/smart-turn-v3) looks at the audio of the current turn and agrees or asks for a little more time. Smart Turn is on by default.

While a turn can still reopen, the server holds the final "speech stopped" event. If you keep talking, the same user turn continues and the speculative work from the false ending is dropped. When the turn commits, the client sees one stop, one committed user item, and one final transcript.

You can turn Smart Turn off with `--no_smart_turn`. Do that when its checkpoint cannot be downloaded, and expect simpler endpointing. The tuning flags (`--smart_turn_threshold`, the incomplete delay, the max wait) are worth touching only after a normal conversation already works. The [clinic](../SELF-HELP.md#you-cannot-interrupt) separates this from barge-in: Smart Turn ends *your* turn, interruption stops *the assistant*.

## What the client speaks

The server implements a tested core of the OpenAI Realtime protocol over WebSocket and WebRTC. The WebSocket URL on a default `serve` is:

```text
ws://127.0.0.1:8765/v1/realtime
```

Clients send `input_audio_buffer.append`, `session.update`, `conversation.item.create`, `response.create`, and `response.cancel`. The server sends speech boundaries, transcript deltas, audio deltas, tool calls, and `response.done`. Upstream tests the pinned `@openai/agents` SDK on both transports. That is a real subset, and it is not a promise that every OpenAI Realtime field works. The event matrix lives in the upstream realtime README.

`local` runs a server and the packaged microphone client in one process, on loopback. `talk` is that client alone, pointed at a URL. The packaged client is a good way to learn the sound of the stack. Your own app should speak the protocol, which is covered in [realtime clients](realtime-clients.md).

## Where the language model can sit

By default the model is inside the speech process. Three other arrangements use the same voice pipeline:

| Arrangement | Backend flag | Audio |
| --- | --- | --- |
| In process, Apple Silicon | `mlx-lm` | Stays local |
| In process, everywhere else | `transformers` | Stays local |
| llama.cpp, vLLM, or another OpenAI-compatible server | `responses-api` or `chat-completions` | Stays local; text leaves the process |
| A hosted provider | the same two flags, with a base URL and a key | Stays local; transcribed text and history go to the provider |

`responses-api` posts to `/v1/responses`. `chat-completions` posts to `/v1/chat/completions`. Speech recognition and synthesis do not move when only the language-model backend changes.

There is also a direct-audio mode (`--stt none` with `chat-completions`) that sends the recorded turn to a model which accepts audio input. The default hosted model name is not an audio model. Set `--model_name` to one that is, and expect the provider's own rules for audio content types. Upstream documents this path; the [recipes](recipes.md) stay with the text cascade because that is the one the defaults are built for.

## Logs you can share

Log records are content-free unless you opt in. A transcript-sized line reports a character count, not the sentence, because people ship logs to process managers and paste them into tickets. `--log_transcripts` writes the words and prints a warning at startup. Use it on a machine you control, and strip the words before you publish the log.

## What to read next

- [Choose a stack](choose-a-stack.md) when a default is the wrong shape.
- [Turns and latency](turns-and-latency.md) when the conversation feels late or jumpy.
- [Glossary](glossary.md) when a flag name is new.
