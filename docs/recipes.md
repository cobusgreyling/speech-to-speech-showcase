# Recipes

Each recipe assumes the [quick start](../QUICKSTART.md) has already produced one conversation with the default stack. The virtual environment is active.

Commands here match the upstream CLI as checked on 2 December 2026. If a flag is rejected, `speech-to-speech serve -h` wins.

## Two terminals

Use this when you want the server to stay up while you restart the microphone.

```bash
speech-to-speech serve
```

```bash
speech-to-speech talk --url ws://127.0.0.1:8765/v1/realtime
```

## Apple Silicon, saved configuration

```bash
speech-to-speech local -f examples/mac.yaml
```

The file pins Silero, Parakeet, the 4-bit MLX Qwen3.5-4B, Qwen3-TTS, and the Mac preset. YAML does not auto-pick a backend the way a bare `local` command does, so the file names each one. See [examples/mac.yaml](../examples/mac.yaml).

A different speaker without editing the file:

```bash
speech-to-speech local --qwen3_tts_speaker Serena
```

## Linux or Windows with NVIDIA

```bash
speech-to-speech local -f examples/linux.yaml
```

That file uses Transformers and `Qwen/Qwen3.5-4B`. Budget about 24 GB of VRAM. On Linux, if the voice fails at import, read [the CUDA wheel section](../SELF-HELP.md#tts-or-cuda-wheel-failed) before you change models.

Ubuntu also needs `libportaudio2` and `libsndfile1` installed first.

## llama.cpp on the same machine

Speech recognition and the voice stay in `speech-to-speech`. The replies come from a GGUF model in llama.cpp. Upstream's worked example is Gemma 4 E4B at Q4_0, about 4.6 GB of weights. Plan on roughly 24 GB of unified memory on a Mac, or 16 GB of VRAM on NVIDIA, because the speech models still need around 8 GB beside the language model.

Install llama.cpp (`brew install llama.cpp` on macOS, or a CUDA build on NVIDIA).

Terminal 1:

```bash
llama-server \
    -hf ggml-org/gemma-4-E4B-it-GGUF:Q4_0 \
    --alias local-gemma \
    --host 127.0.0.1 --port 8080 \
    -ngl all -np 1 -c 8192 -fa on \
    --no-mmproj \
    --reasoning off
```

| Flag | Why it is here |
| --- | --- |
| `-hf …:Q4_0` | Pulls a quantized Gemma 4 checkpoint from the Hugging Face Hub. |
| `--alias local-gemma` | Name the speech process will request. Keep it identical to `--model_name`. |
| `-ngl all` | Put layers on the GPU. |
| `-np 1 -c 8192` | One parallel slot, 8192 tokens of context. Enough for a voice session, small enough to fit. |
| `-fa on` | Flash attention when the build supports it. |
| `--no-mmproj` | Skips the multimodal projector. The recognizer already produced text. |
| `--reasoning off` | A thinking pass is dead air before the first spoken word. |

Terminal 2:

```bash
speech-to-speech local \
    --llm_backend responses-api \
    --model_name local-gemma \
    --responses_api_base_url http://127.0.0.1:8080/v1 \
    --responses_api_api_key ""
```

To try another GGUF, change `-hf` and keep the alias and `--model_name` matched. Confirm the llama server answers on port 8080 before you debug the voice side.

## A hosted brain

Audio still stays on the machine. Transcripts and conversation history go to the provider. Export the key in your shell. Do not write it into a file in this repository.

OpenAI, using the backend's default hosted model (the public README named `gpt-5.6-terra` with reasoning effort `none` on the day this guide was checked):

```bash
export OPENAI_API_KEY="paste-your-key"
speech-to-speech local --llm_backend responses-api
```

An explicit model on the Responses API. Substitute an id your account can call. `gpt-6-luna` is the sample name printed in the upstream README on the day this guide was checked:

```bash
speech-to-speech local \
    --llm_backend responses-api \
    --model_name "gpt-6-luna" \
    --responses_api_api_key "$OPENAI_API_KEY" \
    --responses_api_stream \
    --enable_live_transcription
```

Hugging Face Inference Providers, Qwen through Together. The token is a normal HF access token with permission to call the router:

```bash
speech-to-speech local \
    --llm_backend responses-api \
    --model_name "Qwen/Qwen3.5-9B:together" \
    --responses_api_base_url "https://router.huggingface.co/v1" \
    --responses_api_api_key "$HF_TOKEN" \
    --responses_api_stream \
    --enable_live_transcription
```

Same connection flags, Chat Completions path, reasoning forced off. This shape fits some vLLM servers and some router providers that ignore the Responses thinking switch:

```bash
speech-to-speech serve \
    --llm_backend chat-completions \
    --model_name "google/gemma-4-31B-it:cerebras" \
    --responses_api_base_url "https://router.huggingface.co/v1" \
    --responses_api_api_key "$HF_TOKEN" \
    --responses_api_reasoning_effort none \
    --responses_api_stream
```

| Provider | Base URL | Key |
| --- | --- | --- |
| OpenAI | omit, the default OpenAI host is used | `OPENAI_API_KEY` |
| Hugging Face router | `https://router.huggingface.co/v1` | `HF_TOKEN` |
| OpenRouter | `https://openrouter.ai/api/v1` | `OPENROUTER_API_KEY` |
| vLLM | `http://localhost:8000/v1` | any string, or omit |
| llama.cpp | `http://127.0.0.1:8080/v1` | empty string |

## Browser demo

The browser UI lives in the upstream repository, not in this guide. From a checkout of `huggingface/speech-to-speech`, with the server already listening:

```bash
export SPEECH_TO_SPEECH_URL=ws://localhost:8765/v1/realtime
```

Then follow the upstream [demo quick start](https://github.com/huggingface/speech-to-speech/blob/main/demo/README.md): Node dependencies, the demo's Python requirements, and uvicorn on port 7860. Open `http://localhost:7860/`. `localhost` matters; a LAN IP over plain HTTP cannot open the microphone.

WebRTC needs `pip install "speech-to-speech[webrtc]"` on the server. The clinic's browser section covers the Docker hostname split.

## Docker on NVIDIA

From an upstream checkout, with the [NVIDIA Container Toolkit](https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/install-guide.html) installed:

```bash
docker compose up
```

The published compose file starts a llama.cpp server with Gemma 4 and the realtime server, and exposes ports 8080 and 8765. Read that compose file in upstream before you rely on the image for anything beyond a local trial. This guide does not republish it.

## Phonon as a lighter English voice

```bash
python -m pip install "speech-to-speech[phonon]"
speech-to-speech local --mac-optimal-settings --tts phonon
```

The default checkpoint is `gradium/phonon-31m-en`. In an interactive macOS or Linux terminal, the arrow keys cycle voices after the current reply finishes. The 40M checkpoints are gated and non-commercial; accept their terms and set `HF_TOKEN` before you point `--phonon_tts_model_name` at them.

## One language, Chinese

Parakeet will not do this job. Whisper will, and on Apple Silicon the MLX build is the one to try first:

```bash
python -m pip install "speech-to-speech[whisper-mlx]"
speech-to-speech local \
    --stt whisper-mlx \
    --stt_model_name large-v3 \
    --language zh
```

Pair it with a voice that can speak Chinese. Qwen3-TTS can. Kokoro and Kitten are the wrong tools here. More pairings are in [languages](languages.md).
