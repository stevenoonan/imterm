# Raw capture

Raw capture saves the exact bytes received from the device, which is useful
for diagnosing encoding or ANSI color problems. For readable logs, use
**Options → Log** instead.

1. **Options → Raw Capture → Start...** and choose a `.bin` file.
2. Reproduce the output (for example, reset the board).
3. **Options → Raw Capture On → Stop**.

The file holds received bytes exactly as they arrived, before any parsing:
escape sequences, NUL, CR/LF, and invalid UTF-8 are all kept. It has no
timestamps and no transmitted bytes. Capture continues through Clear,
reconnects, and port changes until you stop it. A write error stops the capture.

## Inspecting

```sh
python3 scripts/inspect_raw_capture.py boot.bin                    # first 4096 bytes
python3 scripts/inspect_raw_capture.py boot.bin --sgr --length 65536
python3 scripts/inspect_raw_capture.py boot.bin --offset 0x1000 --length 4096
```

`--sgr` lists every color sequence with its offset. For example, `32` is green,
`0;32` is reset then green, and `39` is the default foreground.

**Unexpected colors?** imterm only colors what the device's escape sequences
specify. A log prefix like `I` or `W` doesn't select a color, and after `ESC[0m`
text stays in the default color until the next color sequence.
