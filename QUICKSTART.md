# Quick start

A local voice conversation. The models run on your machine. The default path needs no API key.

When a step fails, run `python3 scripts/s2s-doctor.py` and open the [self-help clinic](SELF-HELP.md) at the heading it prints. This page is the happy path.

## What has to be true first

| Requirement | Why it matters |
| --- | --- |
| CPython 3.11, 3.12, 3.13, or 3.14 | The package requires Python `>=3.11`. 3.11 is the version upstream recommends. 3.15 is not supported yet. |
| A network connection for the first launch | Weights download into the Hugging Face cache. Later runs can be offline. |
| Headphones, or speakers plus `--echo-cancellation` | Open speakers let the assistant hear its own voice. |
| About 16 GB unified memory on Apple Silicon, or 24 GB of NVIDIA VRAM | That is the budget the default models are chosen for. A CPU-only machine still runs, and replies are slow. |

Check the interpreter you will actually use:

```bash
python3 --version
```

macOS often prints 3.9 here. That interpreter cannot install the package. Install 3.11 and create the virtual environment with it (`python3.11 -m venv .venv`). Homebrew: `brew install python@3.11`.

On Ubuntu, install the audio libraries before the Python package:

```bash
sudo apt-get install libportaudio2 libsndfile1
```

## Install and talk

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -U pip
python -m pip install speech-to-speech
speech-to-speech local
```

On Windows, activate with `.venv\Scripts\Activate.ps1` and use the same `python -m pip` and `speech-to-speech` lines.

The first launch prints `Loading models…` and can stay there for several minutes while weights download. When the devices are open and the session is configured, the line you want is:

```text
Ready — start speaking.
```

Say one short sentence, then pause. Your transcript is yellow. The reply streams in green and plays on the output device. Stop with `Ctrl+C`.

Routine loader logs stay hidden. Warnings and errors still print. If the process returns to the shell before `Ready — start speaking.`, scroll for the error and match it in the [clinic](SELF-HELP.md).

## Speakers in the room

Headphones can use the command above. With speakers, add echo cancellation so you can still interrupt by voice:

```bash
speech-to-speech local --echo-cancellation
```

Cancellation is a help, not a guarantee. A loud room, high volume, or different input and output clocks can still leak. Send and receive rates have to match: both 16 kHz (the default) or both 24 kHz. Upstream writes the limits in [echo cancellation](https://github.com/huggingface/speech-to-speech/blob/main/docs/echo-cancellation.md).

## Prove it is a server

`local` is convenient. Applications talk to `serve`.

Terminal 1:

```bash
speech-to-speech serve
```

The listening URL is `ws://127.0.0.1:8765/v1/realtime`.

Terminal 2, same virtual environment:

```bash
speech-to-speech talk --url ws://127.0.0.1:8765/v1/realtime
```

`local` always uses loopback. `serve` stays on `127.0.0.1` unless you pass `--host 0.0.0.0`. That flag exposes an unauthenticated realtime endpoint. Leave it off while you are learning.

## The first three changes

Pin a different Qwen3-TTS speaker. The default is Aiden:

```bash
speech-to-speech local --qwen3_tts_speaker Ryan
```

Names used by the upstream browser demo include Dylan, Eric, Serena, Vivian, Sohee, Ono_Anna, and Uncle_Fu. If a name is rejected, that install does not offer it. `speech-to-speech serve -h` is the list for your build.

Ask the language model to reply in the language you just spoke:

```bash
speech-to-speech local --enable_lang_prompt
```

Parakeet TDT, the default recognizer, covers 25 European languages. Other languages need a different recognizer. The pairing rules are in [languages](docs/languages.md).

See the machinery while you talk:

```bash
speech-to-speech local --verbose
```

`--verbose --log_level debug` is the next step. Transcript text stays out of the logs unless you add `--log_transcripts`. Leave that off if you might paste the output into a ticket.

## After the first conversation

| Next | Where |
| --- | --- |
| Picture of the threads, queues, and turns | [docs/how-it-works.md](docs/how-it-works.md) |
| A smaller voice, a llama.cpp brain, or a hosted brain | [docs/recipes.md](docs/recipes.md) |
| A saved Mac or Linux configuration | [examples/](examples/) |
| Your own client | [docs/realtime-clients.md](docs/realtime-clients.md) |
| Unplug the network | [docs/offline.md](docs/offline.md) |
