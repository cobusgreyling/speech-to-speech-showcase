# Speech-to-Speech Field Guide

A public companion for the [Hugging Face speech-to-speech](https://github.com/huggingface/speech-to-speech) pipeline: a local voice agent you can talk to on your own machine.

The pipeline is four open models in a row. **Silero VAD** decides when you are speaking, **Parakeet TDT** writes down what you said, **Qwen3.5-4B** answers, and **Qwen3-TTS** speaks the answer. The server uses the OpenAI Realtime protocol, so an app written for that protocol can point at your computer.

This repository does not ship that pipeline. It gets you into a conversation, helps you pick a stack, and tells you what to do when the first launch misbehaves.

[![Upstream](https://img.shields.io/badge/upstream-huggingface%2Fspeech--to--speech-ffd21e)](https://github.com/huggingface/speech-to-speech)
[![PyPI](https://img.shields.io/pypi/v/speech-to-speech)](https://pypi.org/project/speech-to-speech/)
[![License](https://img.shields.io/badge/license-Apache%202.0-blue)](LICENSE)
[![Checked](https://img.shields.io/badge/guide%20checked-2026--12--02-lightgrey)](#keeping-this-guide-honest)

## Start here

| You want to | Open |
| --- | --- |
| Talk within a few minutes | [QUICKSTART.md](QUICKSTART.md) |
| Fix a launch that failed | [SELF-HELP.md](SELF-HELP.md) |
| Check this machine before you install | `python3 scripts/s2s-doctor.py` |
| Understand the four stages | [docs/how-it-works.md](docs/how-it-works.md) |
| Choose a recognizer, brain, or voice | [docs/choose-a-stack.md](docs/choose-a-stack.md) |
| Copy a working setup | [docs/recipes.md](docs/recipes.md) |
| Connect your own app | [docs/realtime-clients.md](docs/realtime-clients.md) |
| Speak more than one language | [docs/languages.md](docs/languages.md) |
| Run after the downloads finish | [docs/offline.md](docs/offline.md) |
| Look up a word the logs keep using | [docs/glossary.md](docs/glossary.md) |
| Match the guide to your machine | [docs/platforms.md](docs/platforms.md) |

A first sitting, once Python 3.11+ is available: run the doctor, follow the quick start, read [how it works](docs/how-it-works.md), then try one recipe.

## The default conversation

```mermaid
flowchart LR
  mic[Microphone] --> vad[Silero VAD]
  vad --> stt[Parakeet TDT]
  stt --> llm[Qwen3.5-4B]
  llm --> tts[Qwen3-TTS]
  tts --> spk[Speakers]
```

Smart Turn sits beside the voice-activity detector and checks whether a pause is really the end of your sentence. Each stage can be swapped. The command you type only decides how the server and the microphone are wired.

```mermaid
flowchart TD
  local["speech-to-speech local"] --> loop[Server and microphone in one process]
  serve["speech-to-speech serve"] --> url["ws://127.0.0.1:8765/v1/realtime"]
  talk["speech-to-speech talk"] --> url
```

| Command | What it does |
| --- | --- |
| `local` | Starts the server and the microphone client together. This is the command in the quick start. |
| `serve` | Starts only the server, on loopback, at port `8765`. |
| `talk --url …` | Microphone and speakers for a server that is already running. |

`serve` listens on `127.0.0.1` until you pass `--host 0.0.0.0`. The server does not authenticate clients. Leave it on loopback unless you have a reason to expose it.

## What the default stack asks of the machine

The installer picks the language-model build for the platform.

| Machine | Language model | Plan for |
| --- | --- | --- |
| Apple Silicon | [Qwen3.5-4B 4-bit](https://huggingface.co/mlx-community/Qwen3.5-4B-4bit) through MLX | 16 GB of unified memory |
| Linux or Windows with NVIDIA | [Qwen3.5-4B](https://huggingface.co/Qwen/Qwen3.5-4B) through Transformers | 24 GB of VRAM |
| Anything else | The same model on CPU | Slow replies |

Speech recognition and the voice stay on the machine in all three rows. A hosted language model is optional and is covered in the [recipes](docs/recipes.md). Your audio still does not have to leave the computer.

Python support for the default install, as published upstream: CPython 3.11 through 3.14, with 3.11 the comfortable choice. The package requires `>=3.11`. Python 3.15 is not supported yet. On macOS, the optional Kokoro voice needs 3.11 or 3.12.

## Check the machine

From a clone of this guide:

```bash
python3 scripts/s2s-doctor.py
```

The doctor is read-only. It checks the interpreter, memory, the install, port `8765`, disk space, and a few environment traps. It then points at a section of [SELF-HELP.md](SELF-HELP.md). It does not install anything and it does not open the microphone.

## A safe shape for the server

- Bind to `127.0.0.1` while you are learning.
- Treat `--host 0.0.0.0` as publishing an open realtime endpoint.
- Turn on `--enable_llm_proxy` only on a network you trust. The proxy adds an OpenAI-compatible HTTP API beside the voice session and does not add a password.
- Leave `--log_transcripts` off when logs might be copied into a ticket. Without it, the server logs sizes, not the words you said.
- Voice-cloning extras have their own weight licenses and need a recording you are allowed to use. See [choose a stack](docs/choose-a-stack.md).

## Keeping this guide honest

Checked on **2 December 2026** against the public upstream README, `docs/configuration.md`, `docs/echo-cancellation.md`, `demo/README.md`, `example_configs/mac.yaml`, and the PyPI metadata for `speech-to-speech` 1.1.0 (`requires-python >=3.11`).

When a flag in this guide disagrees with the installed help, trust the install:

```bash
speech-to-speech serve -h
speech-to-speech talk -h
```

Pass a backend before `-h` to see that backend's flags, for example `speech-to-speech serve --stt mlx-audio-whisper -h`.

Upstream issues and pull requests belong on [huggingface/speech-to-speech](https://github.com/huggingface/speech-to-speech/issues). Corrections to this guide belong here.

## Credits

The pipeline is built and maintained by Hugging Face and the authors of the models it runs. It is the conversation backend used by [Reachy Mini](https://huggingface.co/blog/reachy-mini). Component citations live in the [upstream README](https://github.com/huggingface/speech-to-speech#citations).

This field guide is independent. See [NOTICE](NOTICE) and [LICENSE](LICENSE).
