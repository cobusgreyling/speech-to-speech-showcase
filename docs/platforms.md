# Platforms

The pip package picks a language-model build for the machine. You do not pass a platform flag for the default stack.

| Platform | What `speech-to-speech local` uses | Memory to plan for | Extra step before pip |
| --- | --- | --- | --- |
| Apple Silicon | MLX Qwen3.5-4B 4-bit, MLX Audio Qwen3-TTS, Parakeet | 16 GB unified | Install Python 3.11 if `python3` is 3.9. |
| Linux with NVIDIA | Transformers Qwen3.5-4B, GGML Qwen3-TTS, Parakeet | 24 GB VRAM | `sudo apt-get install libportaudio2 libsndfile1` on Ubuntu. Match the TTS wheel if CUDA is not 12.8. |
| Windows with NVIDIA | Same as Linux | 24 GB VRAM | Activate with `.venv\Scripts\Activate.ps1`. Windows is outside the upstream CI matrix. |
| CPU-only | Transformers on CPU | Slow replies | Same audio libraries on Linux. Expect to wait. |

Apple Silicon CI upstream covers an installed-package smoke test on CPython 3.11–3.14. Linux CI runs the test suite and that smoke test on the same versions. Treat other combinations as "try, then read the error," not as a promised target.

## Apple Silicon notes

- `--mac-optimal-settings` fills MLX-friendly defaults. Explicit model and device flags override it. [examples/mac.yaml](../examples/mac.yaml) turns the preset on.
- Microphone permission is per terminal app. The doctor cannot see it. The [clinic](../SELF-HELP.md#it-hears-nothing) can.
- Kokoro's extra wants Python 3.11 or 3.12 on macOS. Qwen3-TTS does not.
- Intel Macs do not get the MLX path.

## Linux CUDA notes

The default Qwen3-TTS wheel targets CUDA 12.8 and a glibc new enough for Ubuntu 24.04. Older CUDA, older glibc, and CUDA 13 on ARM64 (DGX Spark) need a different wheel, installed before the package. The commands and the warning about `uv sync` replacing the wheel are in the [clinic](../SELF-HELP.md#tts-or-cuda-wheel-failed) and, when versions move, in the upstream README's CUDA note.

`--qwen3_tts_backend torch` keeps the earlier PyTorch implementation when you are comparing it with GGML.

## Docker

`docker compose up` from an upstream checkout expects the NVIDIA Container Toolkit. It publishes the llama.cpp port `8080` and the realtime port `8765`. Use it when you want that packaged pair, and use pip when you want the default MLX or Transformers stack on the host. The compose file is upstream; this guide does not copy it.

## A laptop that is none of the above

Install with Python 3.11, run `speech-to-speech local`, and let it fall through to CPU. Then decide whether to move only the language model to llama.cpp or a hosted API. Both keep recognition and the voice local. The commands are in [recipes](recipes.md).
