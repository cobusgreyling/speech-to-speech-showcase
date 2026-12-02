# Self-help clinic

Use this page when `speech-to-speech` does not reach a conversation. Each section is the same shape: what you see, why it happens, what to try, and when to stop guessing.

Run the read-only doctor from a clone of this guide. It does not install packages and it does not open the microphone.

```bash
python3 scripts/s2s-doctor.py
```

Match the heading it prints. If you already know the symptom, jump straight there.

| What you see | Section |
| --- | --- |
| `command not found: speech-to-speech` | [The command is not found](#the-command-is-not-found) |
| `requires-python`, or the install refuses this interpreter | [Python cannot run the package](#python-cannot-run-the-package) |
| `pip` errors, missing `portaudio`, build failures | [Installation failed](#installation-failed) |
| Stuck on `Loading models…` | [Still loading](#still-loading) |
| `libcudart`, a GGML wheel, or Qwen3-TTS fails at import | [TTS or CUDA wheel failed](#tts-or-cuda-wheel-failed) |
| Ready, and your words never appear | [It hears nothing](#it-hears-nothing) |
| Your words appear, and no reply follows | [It never answers](#it-never-answers) |
| Text replies, and the room stays quiet | [You hear nothing](#you-hear-nothing) |
| The assistant answers its own voice | [The assistant talks to itself](#the-assistant-talks-to-itself) |
| You cannot break in | [You cannot interrupt](#you-cannot-interrupt) |
| Long gaps, fans, or swap | [Replies are slow](#replies-are-slow) |
| Address already in use, or the doctor says port 8765 is taken | [The port is taken](#the-port-is-taken) |
| Fine online, fails with `HF_HUB_OFFLINE` | [Offline mode fails](#offline-mode-fails) |
| Browser orb, no audio, or a socket that never opens | [The browser cannot connect](#the-browser-cannot-connect) |
| A flag from a blog does nothing | [A copied flag does nothing](#a-copied-flag-does-nothing) |
| You are about to open an issue | [Ask for help](#ask-for-help) |

## The command is not found

**What you see.** The shell says `speech-to-speech` does not exist.

**Why.** The console script is installed into the virtual environment's `bin` (or `Scripts`) directory. A new terminal does not activate that environment for you. A system Python and the venv Python are different installs.

**Try.**

```bash
source .venv/bin/activate
which speech-to-speech
python -m pip show speech-to-speech
```

On Windows the activate script is `.venv\Scripts\Activate.ps1`.

`which` should point inside `.venv`. If `pip show` only works with a different `python`, you installed the package into another interpreter. Recreate the venv with the Python you mean to keep, then install again. The [quick start](QUICKSTART.md) is the sequence.

**Stop** searching the whole disk for the binary. Activate the environment that owns the install.

## Python cannot run the package

**What you see.** `pip` says the package requires a newer Python, or you are on 3.15 and a wheel is missing.

**Why.** Upstream supports CPython 3.11 through 3.14 for the default install. 3.11 is the recommended version. Python 3.10 is no longer supported. Python 3.15 is blocked by missing wheels (ONNX Runtime, and the pinned macOS PyTorch). On macOS, `python3` is often the system 3.9, which cannot install the package at all.

**Try.**

```bash
python3.11 --version
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install speech-to-speech
```

Create the environment with the 3.11 binary. Activating it is what makes later `python` and `pip` commands hit that install.

Kokoro is a special case: on macOS its Misaki dependency wants Python below 3.13, so use 3.11 or 3.12 for `speech-to-speech[kokoro]`. The default Qwen3-TTS voice does not need that extra.

**Stop** upgrading the system Python in place on macOS. Add a separate 3.11 and point the venv at it.

## Installation failed

**What you see.** `pip install speech-to-speech` exits with a compiler error, a missing shared library, or a dependency conflict.

**Why.** The default install is a large set of wheels. The usual breaks are an old interpreter, a missing system audio library on Linux, or mixing extras whose NumPy pins disagree.

**Try.**

1. Confirm `python --version` inside the active venv is 3.11–3.14.
2. On Ubuntu: `sudo apt-get install libportaudio2 libsndfile1`, then install again.
3. Upgrade pip first: `python -m pip install -U pip`.
4. Install the default package alone before any extra: `python -m pip install speech-to-speech`.
5. Add one extra at a time, for example `python -m pip install "speech-to-speech[faster-whisper]"`.

DeepFilterNet wants `numpy<2` and Pocket TTS wants `numpy>=2`. Do not put both in the same environment.

If the failure names `qwentts-cpp-python` or `libcudart`, use the next section. That failure often appears at first launch, after pip has already returned.

**Stop** combining every extra into one `pip install` line until the default `speech-to-speech local` has spoken once.

## Still loading

**What you see.** `Loading models…` for a long time, or a download that stalls.

**Why.** The first launch pulls Silero VAD, Parakeet, Qwen3.5, Qwen3-TTS, and the Smart Turn checkpoint. On a slow link that is several quiet minutes. A stalled Hugging Face download looks the same until it errors.

**Try.**

- Wait through the first download. Ten minutes on a home link is ordinary.
- Watch the cache grow: `du -sh ~/.cache/huggingface`.
- If it errors with a network or 401 message, retry on a stable connection. A gated model needs `HF_TOKEN` or `hf auth login`. The default public stack does not.
- If `HF_HUB_OFFLINE=1` is set, the process cannot fetch anything. Unset it for the first successful run. See [offline mode](#offline-mode-fails).

Startup failures are supposed to print their diagnostics. A hang with no new output and a cache that is not growing is a network problem.

**Stop** killing the process every minute. Each interrupt can leave a partial file that the next start has to sort out.

## TTS or CUDA wheel failed

**What you see.** An import error for `qwentts`, `libcudart.so.12`, or a wheel tagged `manylinux_2_39` / CUDA 12.8. On a DGX Spark (Linux ARM64, CUDA 13) the CUDA 12 wheel is a known mismatch.

**Why.** On Linux the default Qwen3-TTS path uses a GGML wheel aimed at CUDA 12.8 and a recent glibc, such as Ubuntu 24.04. An older driver, an older glibc, or CUDA 13 does not match that wheel. macOS does not use this wheel; it uses MLX Audio.

**Try.** Install the matching wheel from the upstream wheelhouse *before* `speech-to-speech`, then install the package. The current filenames and indexes are in the upstream README under the CUDA note for Qwen3-TTS. The patterns at the time of writing:

```bash
# CUDA 13.x
pip install "qwentts-cpp-python==0.3.1+cu130" \
  -f https://huggingface.co/datasets/andito/qwentts-cpp-python-wheels/tree/main/whl/cu130

# CUDA 12.4
pip install "qwentts-cpp-python==0.3.1+cu124" \
  -f https://huggingface.co/datasets/andito/qwentts-cpp-python-wheels/tree/main/whl/cu124

# CPU-only
pip install "qwentts-cpp-python==0.3.1+cpu" \
  -f https://huggingface.co/datasets/andito/qwentts-cpp-python-wheels/tree/main/whl/cpu

pip install speech-to-speech
```

Re-check those versions against the upstream CUDA note before you pin them. A newer release may have moved the wheel version.

On DGX Spark the upstream instructions are different: sync the repo, install the CUDA 13 ARM64 wheel with `--no-deps`, and launch with `--no-sync` so a later sync does not replace it. Follow that section in the upstream README rather than the snippet above.

`--qwen3_tts_backend torch` selects the older CUDA-graphs implementation instead of GGML, which is a useful comparison when the wheel is the part that fails.

**Stop** forcing the default CUDA 12.8 wheel on a machine whose driver cannot load it. Match the wheel, or use the CPU wheel and accept slower speech.

## It hears nothing

**What you see.** `Ready — start speaking.` and then silence in the transcript, whatever you say.

**Why.** The client opened a device that is not the microphone you are using, the operating system never granted microphone permission, or the voice-activity threshold is above the level of your voice.

**Try.**

1. On macOS, allow the terminal application under **System Settings → Privacy & Security → Microphone**. A denied prompt produces a ready client that hears nothing. The doctor cannot see this permission.
2. Relaunch after granting access. Permission changes apply to the next start.
3. Run `speech-to-speech local --verbose` and read which input device opened.
4. Pick the device explicitly if the default is wrong. The packaged client accepts `--input-device` and `--output-device` (see `speech-to-speech talk -h`).
5. If the room is quiet and you are close to the mic, leave the threshold alone at first. Raising `--thresh` or the client's VAD threshold rejects more audio, including a soft voice.

**Stop** reinstalling the package. A ready process has already loaded the models. This is a device or permission problem.

## It never answers

**What you see.** Your words show up in yellow. No green reply, or a reply that never ends.

**Why.** Recognition worked. The language model did not produce speakable text, or speech synthesis failed after the text existed. With a remote brain (`responses-api` or `chat-completions`) the usual causes are a wrong base URL, a missing key, or a model name the server does not serve.

**Try.**

- Run once with `--verbose` and read the first error after your utterance.
- If you did not pass `--llm_backend`, the brain is local. Give it memory. On a 16 GB Mac, quit other large apps and stay on the default 4-bit 4B model. A 9B model on that machine will sit in swap.
- If you pointed at llama.cpp or another server, confirm that server answers on its own HTTP port before you blame the voice pipeline. The recipe is in [recipes](docs/recipes.md).
- If synthesis is the line that errors, use [TTS or CUDA wheel failed](#tts-or-cuda-wheel-failed).

**Stop** changing `--stt` while the transcript is already correct. The failure is later in the cascade.

## You hear nothing

**What you see.** The green transcript streams. The speakers stay quiet.

**Why.** Text generation worked. Playback is going to a device you are not listening to, the output is muted, or the client is buffering audio that never starts because the machine cannot keep up.

**Try.**

- Check the system output device and its volume.
- With `--verbose`, confirm the output device name.
- Select it with the client's output-device flag (`speech-to-speech talk -h`).
- If audio stutters and then gives up, try a larger playback buffer on the packaged client: `--playback-buffer-ms 200`. Larger values wait longer before the first sound. Headphones and a local voice should be fine at the default, which starts playback immediately for the built-in voice.

**Stop** swapping the language model. You already have the words on screen.

## The assistant talks to itself

**What you see.** After the first reply, the transcript fills with the assistant's own sentences, and it keeps answering them.

**Why.** The microphone hears the speakers. Voice activity treats that audio as you.

**Try.**

- Use headphones. They remove the loop.
- Or relaunch with `speech-to-speech local --echo-cancellation`.
- Lower the speaker volume if a little of the voice still gets through.
- Echo cancellation cannot be combined with blocking the microphone during playback. Blocking the mic would also stop you from interrupting by voice.

The canceller can turn your voice down while the assistant is speaking, and it does not fix clock drift between separate input and output devices. Those limits are upstream, in the echo-cancellation note.

**Stop** raising the VAD threshold until the room is silent. A high threshold also rejects you.

## You cannot interrupt

**What you see.** You start talking over the reply and the reply keeps going.

**Why.** Either the microphone cannot hear you during playback (no echo cancellation, or the mic is blocked), or interruption was turned off.

**Try.**

- With speakers, use `--echo-cancellation` so your voice is still visible to the detector while audio plays.
- Interruption is on by default. If a previous command passed `local --local_audio_interrupt_response false` or `talk --no-interrupt-response`, drop that flag.
- `--block-mic-during-playback` stops sending microphone audio, so you cannot barge in by voice. Leave it off if you want to interrupt.

A short cough can still cut a reply. Upstream's `--min_interruption_words` asks for a few transcribed words before treating overlap as a real interruption. The default is off. Turn it up only after normal barge-in works.

**Stop** toggling Smart Turn to fix barge-in. Smart Turn decides when a pause is the end of your turn. Interruption is a separate switch.

## Replies are slow

**What you see.** Several seconds of quiet, the fans spin, or the whole machine stalls.

**Why.** The default NVIDIA stack wants about 24 GB of VRAM. The default Apple Silicon stack wants about 16 GB of unified memory. Below that, weights spill into system RAM or swap. CPU-only Transformers is the fallback on machines without MLX or CUDA, and it is slow on purpose. A hosted or llama.cpp brain can be faster or slower depending on where it runs. Reasoning models add time before the first spoken word.

**Try.**

- Stay on the default 4B model until a conversation feels snappy.
- On Apple Silicon the faster local upgrade path is a larger MLX build only when you have the memory: `--model_name mlx-community/Qwen3.5-9B-4bit` needs more than the 16 GB budget.
- Close browsers and other GPU apps, then retry the same command.
- For a llama.cpp brain, upstream turns reasoning off in the example server. Extra thinking time is audible silence. See [recipes](docs/recipes.md).
- `--responses_api_reasoning_effort none` matters for some hosted chat-completions models that otherwise think before they speak.

Server logs can report STT, language-model, and first-audio times. How those numbers are defined is in the upstream [response latency](https://github.com/huggingface/speech-to-speech/blob/main/docs/response-latency.md) guide. Stages overlap. Do not add them into one total.

**Stop** stacking a bigger model and a second server on a machine that is already swapping. Get one comfortable conversation first.

## The port is taken

**What you see.** The server cannot bind, or the doctor reports that something is already accepting connections on `127.0.0.1:8765`.

**Why.** A previous `serve` or `local` is still running, or another program uses that port.

**Try.**

```bash
lsof -nP -iTCP:8765 -sTCP:LISTEN
```

Quit that process, or start this one on another port if your build's `--help` shows a port flag, and point `talk --url` at the same port. `local` chooses the port and wires the client itself. A second `local` beside a live server will collide.

**Stop** port-forwarding 8765 to the public internet to "see if that helps." The server has no authentication.

## Offline mode fails

**What you see.** The same command worked yesterday. With `HF_HUB_OFFLINE=1` it cannot find a model, tokenizer, or the Smart Turn file.

**Why.** Offline mode refuses network fetches. Anything that was not cached on a previous online run of *this* configuration is missing. A new `--model_name`, a new voice, or a first-time Smart Turn file still needs the network.

**Try.**

1. Unset `HF_HUB_OFFLINE`.
2. Run the exact command you want to keep, once, until it reaches `Ready — start speaking.`
3. Stop it, then:

```bash
HF_HUB_OFFLINE=1 speech-to-speech local
```

Use the same flags you warmed. Smart Turn can be pointed at a downloaded ONNX file with `--smart_turn_model_path`, or disabled with `--no_smart_turn` when you accept simpler end-of-turn behavior. The full sequence is in [offline](docs/offline.md).

Hosted language models still need a network. Offline mode does not make OpenAI, the Hugging Face router, or OpenRouter local.

**Stop** copying a cache directory between machines with different backends and expecting every filename to match.

## The browser cannot connect

**What you see.** The upstream demo orb never connects, the microphone prompt never appears, or WebRTC fails while WebSocket works.

**Why.** Browsers only expose the microphone on `https://` or on `localhost` / `127.0.0.1`. A page opened as `http://192.168.x.x` cannot call `getUserMedia`. WebSocket and WebRTC also dial from different places, so a Docker hostname that works for one fails for the other.

**Try.**

1. Start the backend and wait until it listens: `speech-to-speech serve`.
2. Open the demo as `http://localhost:7860/`, following the upstream [demo quick start](https://github.com/huggingface/speech-to-speech/blob/main/demo/README.md).
3. For WebSocket from the browser, the URL has to be one the browser can resolve, usually `ws://localhost:8765/v1/realtime`.
4. WebRTC needs the `webrtc` extra (`pip install "speech-to-speech[webrtc]"`). Without it, the calls endpoint answers 501.
5. Inside Docker, WebRTC is dialed by the container and WebSocket is dialed by the browser. One `SPEECH_TO_SPEECH_URL` cannot satisfy both. The demo README draws that distinction. Running the demo with uvicorn on the host avoids it.

**Stop** debugging model quality until a `session.created` event has arrived. The [minimal client](examples/minimal_realtime.py) checks the socket without a browser.

## A copied flag does nothing

**What you see.** You passed `--language`, `--mode`, or a long flag from an older article. Nothing changes, or the process prints a warning and exits.

**Why.** `--mode` is deprecated. During the migration window, `--mode realtime` means `serve` and `--mode local` means `local`. Other mode values are gone. `--language` belongs to Whisper, not to Parakeet. Inactive backends ignore their flags with a warning, so a Kokoro flag does nothing while `--tts qwen3` is selected.

**Try.**

```bash
speech-to-speech serve -h
speech-to-speech serve --tts kokoro -h
```

Put the backend selector first when you want that backend's flags. In a YAML file, unknown settings fail fast, which is safer than a silent ignore. Start from [examples/mac.yaml](examples/mac.yaml) or [examples/linux.yaml](examples/linux.yaml).

**Stop** mixing a YAML file and a pile of legacy flags. Upstream file mode wants the settings in the file.

## Ask for help

Gather a report the maintainer can read without receiving your conversation or your keys.

```bash
python3 scripts/s2s-doctor.py --paste
speech-to-speech local --verbose
```

Paste the doctor block, the command you ran, and the error lines. Delete any transcript if you had `--log_transcripts` on. Delete `HF_TOKEN`, `OPENAI_API_KEY`, and other credentials if they appear.

- Pipeline bugs and model failures go to [huggingface/speech-to-speech/issues](https://github.com/huggingface/speech-to-speech/issues).
- Wrong or stale pages in this guide go to [this repository's issues](https://github.com/cobusgreyling/speech-to-speech-showcase/issues).

Include the `speech-to-speech` version from `python -m pip show speech-to-speech` and the platform line from the doctor.
