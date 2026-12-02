# Glossary

Short definitions for the words this guide and the upstream logs share.

| Term | Meaning |
| --- | --- |
| Cascade | The four-stage pipeline: detect speech, transcribe, generate text, synthesize speech. Each stage is replaceable. |
| `local` | One process that runs the server and the packaged microphone client, connected over loopback. |
| `serve` | The realtime server alone. Default bind is `127.0.0.1:8765`. |
| `talk` | The packaged microphone and speaker client. Needs a `--url`. |
| Realtime API | The OpenAI event protocol this server speaks over WebSocket, and over WebRTC when that extra is installed. |
| VAD | Voice activity detection. Silero, by default. Decides where speech starts and stops. |
| Smart Turn | A small ONNX model that checks whether a VAD pause is actually the end of the user's thought. On by default. |
| Barge-in | The user talking over the assistant and cancelling the reply. On by default. Separate from Smart Turn. |
| STT | Speech to text. Parakeet TDT by default. |
| TTS | Text to speech. Qwen3-TTS by default. Speaker `Aiden` unless you change it. |
| MLX | Apple's array framework. The default Mac language model and the Mac Qwen3 voice run on it. |
| GGML | The runtime used for Qwen3-TTS on Linux and Windows. The wheel is sensitive to the CUDA version. |
| `responses-api` | Language-model backend that calls an OpenAI-compatible `/v1/responses` endpoint. |
| `chat-completions` | Language-model backend that calls `/v1/chat/completions`. Same connection flags, different path. |
| LLM proxy | Optional HTTP API on the speech server that forwards to the remote language model. Off by default. No authentication of its own. |
| Extra | An optional pip feature, written `speech-to-speech[name]`. |
| `--mac-optimal-settings` | A preset of Mac defaults. Explicit flags override it. |
| Echo cancellation | Removes speaker audio from the microphone so open speakers can still be interrupted by voice. Off by default. |
| `HF_HUB_OFFLINE` | When set to `1`, Hugging Face libraries refuse network access. Requires a warm cache. |
| Visemes | Timed mouth shapes derived from the synthesized audio, for avatars and robots. Off until `--enable_visemes`. |
| Pipeline pool | `--num_pipelines` independent copies of the stack in one process, for concurrent sessions. |
