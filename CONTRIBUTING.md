# Contributing

Corrections are welcome, especially when a flag in this guide has drifted from `speech-to-speech serve -h`.

## What belongs here

- A shorter path through a setup the upstream README already supports.
- A self-help section for an error you actually hit, with the error text and the fix.
- A recipe whose flags you ran.

## What belongs upstream

Bugs, model failures, and feature requests for the pipeline itself go to [huggingface/speech-to-speech](https://github.com/huggingface/speech-to-speech/issues). This repository does not vendor that code.

## How to edit

- Write original explanations. Link upstream for the long-form spec, the event matrix, and license text of model weights.
- When you include a command, say what it changes and which machine it fits.
- Do not add API keys, tokens, or private recordings.
- Prefer one new self-help section over a paragraph buried in the quick start.
- Date a factual claim when it depends on a version, or point at `speech-to-speech serve -h` as the tie-breaker.

## Check

```bash
python3 scripts/s2s-doctor.py
python3 -m py_compile scripts/s2s-doctor.py examples/minimal_realtime.py
```

The doctor is supposed to run on Python 3.9 or newer so it can tell people their interpreter is too old. The package it inspects still needs 3.11+.
