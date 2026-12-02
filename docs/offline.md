# Offline

After one successful online run, the same configuration can start without the network.

## Warm the cache

1. Leave `HF_HUB_OFFLINE` unset.
2. Run the exact command you intend to keep, including any `--model_name`, `--stt`, or `--tts` you care about.
3. Wait until `Ready — start speaking.`
4. Talk for one turn, so every stage has loaded, then `Ctrl+C`.

That pass fills the Hugging Face cache with the recognizer, the language model, the voice, Silero, the Smart Turn ONNX file, and the NLTK data the pipeline asks for.

## Disconnect

```bash
HF_HUB_OFFLINE=1 speech-to-speech local
```

Use the same flags as the warm-up. A new model name is a new download, and offline mode will refuse it.

With llama.cpp, keep that server running (its weights are already on disk) and repeat the URL flags:

```bash
HF_HUB_OFFLINE=1 speech-to-speech serve \
    --llm_backend responses-api \
    --model_name local-gemma \
    --responses_api_base_url "http://127.0.0.1:8080/v1" \
    --responses_api_api_key ""
```

## Smart Turn without the hub

A cached Smart Turn file works under `HF_HUB_OFFLINE=1`. To stop depending on the cache layout, pass a file you control:

```bash
speech-to-speech local --smart_turn_model_path /path/to/smart-turn-v3.2-cpu.onnx
```

If you would rather not ship that file, `--no_smart_turn` disables the check and Silero's endpointing stands alone.

## What stays online

- Any hosted language model (`responses-api` or `chat-completions` pointed at OpenAI, the HF router, or OpenRouter).
- A llama.cpp process that itself still wants to pull a new `-hf` repo.
- Gated downloads you have not accepted and fetched yet (some Phonon 40M checkpoints, for example).

## Moving the cache

The default directory is `~/.cache/huggingface`. `HF_HOME` moves it. Copying a cache to another machine works when the platform and the backend match. An MLX cache does not satisfy a CUDA Transformers process, and the reverse is also true. Warm the target machine once when you can.

The doctor flags `HF_HUB_OFFLINE=1` combined with a missing cache as a blocker. See [offline mode fails](../SELF-HELP.md#offline-mode-fails).
