# scripts

## s2s-doctor.py

Read-only check of the interpreter, platform, memory, install, Hugging Face cache mode, free disk, and port 8765.

```bash
python3 scripts/s2s-doctor.py
python3 scripts/s2s-doctor.py --paste
python3 scripts/s2s-doctor.py --json
```

Exit `0` means nothing to report. Exit `1` means warnings. Exit `2` means a blocker, such as Python older than 3.11.

The script does not install packages, download weights, or open the microphone. Warnings name a heading in [SELF-HELP.md](../SELF-HELP.md).
