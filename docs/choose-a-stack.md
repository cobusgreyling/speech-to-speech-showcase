# Choose a stack

Change one stage at a time. A working default conversation is the baseline every comparison needs.

```bash
speech-to-speech local
```

Selectors:

| Flag | Stage |
| --- | --- |
| `--stt` | Recognizer |
| `--llm_backend` and `--model_name` | Language model |
| `--tts` | Voice |

Flags for a backend you did not select are accepted and ignored, with a warning. `speech-to-speech serve --stt <name> -h` prints the flags that belong to that recognizer.

## Voice activity

Silero is the default and ships with the base install. FireRed Stream-VAD is the other option (`fireredvad` extra, CUDA or CPU). Stay on Silero until a specific failure in noisy endpointing gives you a reason to move. Thresholds and interruption word-counts are in the upstream VAD arguments; the clinic explains the two you will actually touch.

## Recognizers

| `--stt` | When it is the right tool | Install |
| --- | --- | --- |
| `parakeet-tdt` | Default. 25 European languages, local, no extra. | built in |
| `whisper`, `faster-whisper`, `whisper-mlx`, `mlx-audio-whisper` | You need a language Parakeet does not cover, or you want Whisper's `--language` lock. | Whisper via Transformers is built in; Faster Whisper and Lightning Whisper MLX are extras. MLX Audio Whisper is built in on macOS. |
| `paraformer` | A FunASR checkpoint, often Chinese-oriented. | `paraformer` |
| `qwen3-asr` | You want Qwen's own ASR beside the Qwen voice. | built in |
| `nemotron-streaming`, Parakeet Unified, Orukeet | NVIDIA streaming or NeMo checkpoints, including a Farsi streaming model with an explicit model-name flag. | `nemo` |
| An OpenAI-compatible transcription URL | The recognizer runs in another process or a provider. | built in |

`--language` is a Whisper flag. Parakeet picks the language from the audio and reports it with a language-ID pass over the finished text. Short text stays "unknown" rather than inheriting the previous turn.

## Language models

| Goal | What to run |
| --- | --- |
| Best default on a 16 GB Apple Silicon Mac | Leave the backend alone. You get `mlx-community/Qwen3.5-4B-4bit`. |
| A larger local model on a bigger Mac | `--model_name mlx-community/Qwen3.5-9B-4bit` |
| A larger local model on NVIDIA | `--model_name Qwen/Qwen3.5-9B` |
| Weights in llama.cpp, speech still local | [llama.cpp recipe](recipes.md#llamacpp-on-the-same-machine) |
| A hosted brain, speech still local | [hosted recipe](recipes.md#a-hosted-brain) |

`--mac-optimal-settings` is a macOS preset: it fills in MLX-friendly defaults, and any explicit `--device`, `--stt`, `--llm_backend`, `--model_name`, or `--tts` you pass wins over the preset. The [Mac YAML](../examples/mac.yaml) turns the preset on.

Generation knobs such as `--llm_gen_max_new_tokens` and `--llm_gen_temperature` are shared across local backends. Remote backends use the `responses_api_` prefix for connection settings even when the HTTP path is chat completions.

## Voices

| `--tts` | Character | Install |
| --- | --- | --- |
| `qwen3` | Default. Multilingual, speaker name such as Aiden or Ryan. MLX on Apple Silicon, GGML elsewhere. | built in |
| `kokoro` | Small and fast. On macOS, Python 3.11 or 3.12 only. | `kokoro` |
| `kitten` | English, CPU. | `kitten` |
| `pocket` | Six European languages, plus a separate Farsi path with its own weights. | `pocket` |
| `phonon` | English by default (`gradium/phonon-31m-en`, Apache-2.0). Runs on CPU. Arrow keys in `local` cycle voices on macOS and Linux. | `phonon` |
| `chatTTS` | English and Chinese. | `chattts` |
| `facebookMMS` | Wide language coverage through MMS checkpoints. | built in |
| `omnivoice` | Very wide language coverage, voice design, and cloning. | `omnivoice` |
| `irodori` | Japanese, design or clone. Installed from source, not an extra. | see upstream |
| `openai` or `minimax` | Synthesis leaves the machine. | built-in clients |

The Qwen3 speaker list you can try immediately: Aiden (default), Ryan, Dylan, Eric, Serena, Vivian, Sohee, Ono_Anna, Uncle_Fu. Confirm a rejected name against `speech-to-speech serve -h`.

### Licenses that surprise people

- OmniVoice code is Apache-2.0. The pretrained weights are CC-BY-NC, so they are not for commercial use. Clone a voice only with permission from the person in the recording.
- Pocket TTS Farsi v2 weights are CC-BY-NC-4.0.
- Phonon 31M English is Apache-2.0 and public. The 40M checkpoints are gated and CC BY-NC 4.0.

The base Qwen / Parakeet / Silero path is the one to ship in a demo until you have read the card for the model you swapped in.

## Extras, one at a time

```bash
python -m pip install "speech-to-speech[kokoro]"
python -m pip install "speech-to-speech[pocket]"
python -m pip install "speech-to-speech[faster-whisper]"
python -m pip install "speech-to-speech[webrtc]"
```

`webrtc` is for browser WebRTC, not for the default `local` command. DeepFilterNet and Pocket TTS pin opposite NumPy majors; do not combine them.

Deprecated engines, including MeloTTS, live in the upstream `archive/` tree and are not wired to the CLI.

## A small decision

1. Need a language outside Parakeet's 25? Switch `--stt` first, keep the default voice.
2. Need a different *sound*, same language? Switch `--qwen3_tts_speaker` before you switch `--tts`.
3. Need a smarter or cheaper brain? Switch `--model_name` or `--llm_backend`, keep both audio stages.
4. Need the whole thing on a server you already operate? Use `serve`, and keep the client as `talk` until your own app is ready.
