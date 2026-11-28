# Terminal semantics

imterm implements a small ANSI/VT subset. Unsupported sequences, including
private (`?`) and `=` modes, are ignored.

## CSI commands

| Sequence | Behavior | Default |
| --- | --- | --- |
| `A` `B` `C` `D` | Cursor up / down / right / left | 1 |
| `E` `F` | Down / up, then column 1 | 1 |
| `G` | Absolute column | 1 |
| `H` `f` | Absolute row; column | 1;1 |
| `s` `u` | Save / restore cursor | |
| `J` | Erase display: 0 after, 1 before, 2 all, 3 scrollback only | 0 |
| `K` | Erase line: 0 after, 1 before, 2 all | 0 |
| `m` | SGR attributes and colors | reset |
| `5n` `6n` | Status / cursor-position report | |

Coordinates are one-based and relative to the visible screen, not scrollback.
Erase ranges include the cursor cell.

**SGR:** colors 30–37, 40–47, 39, 49 and the standard attributes are tracked,
but only the foreground color is drawn (inverse draws the background color as
text). Bold, underline, background fills, bright colors, 256-color, and
true color are not rendered.

## Newline modes

| Mode | Received CR | Received LF |
| --- | --- | --- |
| Strict | Column 1 | Next row, same column |
| Add CR to LF | Column 1 | Next row, column 1 |
| Add LF to CR | Next row, column 1 | Next row, same column |

Newline mode never changes transmitted bytes.

## Keys sent to the device

| Key | Bytes |
| --- | --- |
| Enter / Tab / Backspace / Delete | `0A` / `09` / `7F` / `ESC[3~` |
| Arrows | `ESC[A` `ESC[B` `ESC[C` `ESC[D` |
| Home / End | `ESC[1~` / `ESC[4~` |
| Ctrl+C / Ctrl+Z | `03` / `1A` |
| Text | UTF-8 |

Page Up/Down, Ctrl+Home/End, Ctrl+A/F/V/Insert, and zoom keys are handled locally
and send nothing. Line editing, history, and tab completion come from the device.

## UTF-8

- Each invalid received byte becomes U+FFFD. The display, copy, search, and logs
  all use this cleaned-up text; [raw capture](raw-capture.md) keeps the
  original bytes.
- A partial character split across reads is held until it completes, or replaced
  when the connection closes.
- NUL bytes are not displayed.
- Paste sends the clipboard's bytes unchanged, with no newline conversion.

Every Unicode code point takes one cell. Wide characters, combining marks,
bidirectional text, and font fallback are not supported. Characters missing from
the font show as boxes but copy correctly.

## Known limitation: received tabs

Tabs are displayed at tab stops, but the cursor only advances one column, so
text after a received tab can overwrite the wrong cells. Devices that need
aligned columns should send spaces.
