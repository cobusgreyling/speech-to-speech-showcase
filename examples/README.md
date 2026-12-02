# Examples

| File | Run it when |
| --- | --- |
| [mac.yaml](mac.yaml) | You want a saved Apple Silicon pipeline: Silero, Parakeet, Qwen3.5-4B 4-bit on MLX, Qwen3-TTS. |
| [linux.yaml](linux.yaml) | You want the same cascade with Transformers on NVIDIA Linux or Windows. |
| [minimal_realtime.py](minimal_realtime.py) | The server is up and you want proof the Realtime socket answers, without a microphone. |

```bash
speech-to-speech local -f examples/mac.yaml
speech-to-speech local -f examples/linux.yaml
python examples/minimal_realtime.py
```

Shell recipes that need a second process, a hosted key, or the upstream demo live in [docs/recipes.md](../docs/recipes.md).
