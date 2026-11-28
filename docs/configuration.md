# Configuration

Settings live in `imterm.toml` in the launch directory. Setup edits apply when
you click **Save**; menu changes (newline mode, logging, zoom, port) apply and
save immediately.

```toml
version = 1

[default.serial]
serial_port = 'COM1'
baud = 115200
data_bits = 8
stop_bits = '2'
parity = 'none'
flow_control = 'none'

[default.input]
new_line_mode = 'strict'

[default.logging]
enabled = false
line_numbers = true
timestamps = true
path = '/home/you/imterm/logs'

[default.display]
zoom_factor = 1.0
```

Values above are the defaults, except `path`, which defaults to `imterm/logs` in
your home directory.

## Values

| Key | Accepted values |
| --- | --- |
| `serial_port` | Nonempty name or path, max 4096 bytes |
| `baud` | Integer 1–4294967295 (the driver may reject unusual rates) |
| `data_bits` | 5, 6, 7, 8 |
| `stop_bits` | `1`, `1.5`, `2` |
| `parity` | `none`, `odd`, `even`, `mark`, `space` |
| `flow_control` | `none`, `software`, `hardware` (hardware disables manual RTS) |
| `new_line_mode` | `strict`, `add_cr_to_lf`, `add_lf_to_cr` (affects received text only) |
| `enabled`, `line_numbers`, `timestamps` | Booleans controlling the text log |
| `path` | Log directory; created when logging starts. Relative to the working directory |
| `zoom_factor` | Positive number, snapped to the nearest zoom preset |

View line numbers/timestamps, auto-scroll, auto reconnect, and DTR/RTS are not
saved.

## Errors and recovery

- **Missing file:** created with defaults. If `imterm.toml.bak` exists, it is
  restored instead.
- **Invalid fields:** fall back to defaults individually; malformed TOML uses all
  defaults. The file is not overwritten until you Save. Hover **Configuration
  notice** in Setup for details.
- **Newer `version`:** defaults are used and the file is never overwritten. Use a
  matching release or move the file aside.
- **Saving** writes a temporary file and then replaces the original, keeping the
  previous copy as `imterm.toml.bak`. If a save fails, the settings stay active
  for the session and the error is shown.
