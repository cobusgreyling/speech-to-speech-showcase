# Turns and latency

A voice agent feels slow for three different reasons. Separate them before you change models.

| You notice | The stage to look at |
| --- | --- |
| It cuts you off, or it waits too long after you stop | VAD and Smart Turn |
| The transcript is late or wrong | Recognizer |
| The transcript is instant and the voice is late | Language model, then the voice |

## What "the end of a turn" means

Silero watches the audio stream. A minimum speech length (`--min_speech_ms`, default 384 ms) rejects clicks. A short silence (`--min_silence_ms`, default 64 ms) proposes a boundary. Smart Turn then decides whether that boundary is a finished thought.

Finished turns start the language model immediately, and the server still waits `--speculative_reopen_ms` (default 800 ms) before it commits audio, so a quick "and another thing" can reopen the same turn. Unfinished turns wait longer before generation (`--smart_turn_incomplete_delay_ms`, default 600 ms) and stay reopenable up to `--smart_turn_max_wait_ms` (default 2 seconds).

Raise `--smart_turn_threshold` above the default 0.5 when ambiguous pauses should lean toward waiting. Lower it when the assistant is too polite. Turn the whole feature off with `--no_smart_turn` when you want Silero's decision to be final.

## Barge-in is a second clock

While the assistant speaks, your voice can cancel the reply. That is on by default. Speakers hide your voice inside the assistant's audio unless `--echo-cancellation` is on, or you are on headphones.

Useful refinements, after barge-in works at all:

| Flag | Effect |
| --- | --- |
| `--min_interruption_words` | Require a few transcribed words before a noise cancels the reply. Default 0 means any detected speech can interrupt. |
| `--barge_in_ms` | A shorter speech minimum used only while the assistant is talking. |
| `--local_audio_interrupt_response false` | Let the reply finish. The microphone still transcribes. |
| `--block-mic-during-playback` | Stop sending mic audio during playback. You cannot interrupt by voice. |

The client also has to throw away audio it already queued. The packaged client does. A custom client must send `conversation.item.truncate` for the part the person never heard, or the next turn continues a reply the user only half caught.

## Playback buffer

The packaged `local` client starts playback immediately for the built-in voices. The OpenAI-compatible TTS backend is the exception: it buffers about 196 ms so a short HTTP gap does not stutter. Override either default with `--playback-buffer-ms`. A bigger buffer hides jitter and delays the first syllable. The browser demo has its own buffer, separate from this flag.

## Reading the server's timings

Supported backends log, per response, the recognizer time, the language-model time, the time to first synthesized audio, and the speech-to-audio total. Tool calls add the number of model rounds. Upstream's response-latency document defines what each number includes. Stages overlap, so summing them over-counts the wait the person felt.

The browser demo can show the same family of numbers under a finished response, excluding the browser's own buffer. MLX lock wait shows up in macOS terminal logs.

## Faster speech without a new model

- Headphones, so echo cancellation is unnecessary and barge-in is cleaner.
- The default 4B model, until you have memory to spare.
- Reasoning off, on any backend that thinks before it talks. The llama.cpp recipe passes `--reasoning off`. Hosted chat completions often want `--responses_api_reasoning_effort none`.
- A smaller voice only after the language model is no longer the long pole. Phonon on CPU is the lightweight English option in [recipes](recipes.md).
- `--torch_num_threads` when the recognizer is a CPU PyTorch model. Silero sets PyTorch to one thread as it loads, and that cap then applies to every other PyTorch CPU model in the process. Raising it can speed transcription and slow Silero. Measure a whole turn, not one stage.

## Where time goes on a small Mac

On a 16 GB Apple Silicon machine the default 4-bit 4B stack is the one that fits. A 9B MLX model, a browser with many tabs, and a second model server will push unified memory into swap, which sounds like a multi-second pause before every reply. The [clinic](../SELF-HELP.md#replies-are-slow) is the checklist.
