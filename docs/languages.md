# Languages

The pipeline is language-neutral. The recognizer and the voice are not. Pick a pair that both cover the language you want, then decide whether the reply should follow the user.

## Defaults

| Stage | Backend | Coverage worth remembering |
| --- | --- | --- |
| STT | Parakeet TDT | 25 European languages. The decoder chooses. `--parakeet_tdt_language` is accepted and does not constrain decoding. |
| STT | Whisper family | Broad. `--language zh` locks it, `--language auto` detects each turn. |
| STT | Paraformer | Depends on the checkpoint. The usual default is Chinese-oriented. |
| TTS | Qwen3-TTS | Multilingual, with `--qwen3_tts_language auto`. |
| TTS | Kokoro | Several language and voice maps. macOS install needs Python 3.11 or 3.12. |
| TTS | Pocket | English, French, German, Portuguese, Italian, Spanish. A separate Farsi model is a different setup. |
| TTS | Kitten | English. |
| TTS | ChatTTS | English and Chinese. |
| TTS | MMS | Wide, one checkpoint at a time. |
| TTS | OmniVoice | Very wide, plus cloning and voice design. Weights are non-commercial. |
| TTS | Irodori | Japanese. |
| TTS | Phonon 31M | English by default. Text normalization can be fixed to `en`, `fr`, `de`, `es`, `pt`, or `none`. |

## Make the reply follow the speaker

```bash
speech-to-speech serve \
    --stt parakeet-tdt \
    --enable_lang_prompt \
    --detect_llm_output_language \
    --qwen3_tts_language auto
```

`--enable_lang_prompt` adds a short instruction so the language model answers in the language that was recognized. `--detect_llm_output_language` then labels each assistant chunk and hands that code to the voice, which matters when the reply is in a different language from the user. Very short or ambiguous chunks reuse the last confident label for that reply. If the voice cannot speak the detected language, the session language wins.

Qwen3-TTS already infers a language from text when its setting is `auto`. Force one language with a name the backend accepts, for example `--qwen3_tts_language german`.

## One language, on purpose

Chinese on Apple Silicon, Whisper MLX, Qwen3 voice left as the default:

```bash
speech-to-speech local \
    --stt whisper-mlx \
    --stt_model_name large-v3 \
    --language zh
```

Install the extra first: `pip install "speech-to-speech[whisper-mlx]"`.

Japanese with Irodori is an upstream source install, not a pip extra. Follow the Irodori section in the upstream README and keep the recognizer on a model that actually emits Japanese text.

## Farsi

Two different stacks show up in upstream docs:

- Streaming recognition: `--stt nemotron-streaming` with `--nemotron_streaming_model_name mehdi-hf/nemotron-asr-streaming-farsi`, the `nemo` extra, NeMo >= 3, Python >= 3.11.
- Pocket TTS Farsi v2: a separate voice model and a pinned fork of Pocket, with a Persian reference recording. Weights are CC-BY-NC-4.0. The upstream Pocket section is the procedure, including the phoneme frontend the released Pocket package does not yet accept.

Tell the language model to answer in Persian. That Farsi voice does not switch languages mid-session from STT detection.

## What not to mix

- `--language` with Parakeet. It will not lock the language.
- An English-only voice (Kitten, default Phonon) with a multilingual recognizer, if you expect the reply to be spoken in the user's language.
- A cloned voice, until you have the right to that recording. OmniVoice's weight license is also non-commercial.

When a session sets `session.audio.input.transcription.language`, the recognizer keeps that language. The voice can still receive a detected assistant language, subject to the rules above.
