# <img src="resources/images/imterm-embedded-console.png" alt="" width="40" height="40"> imterm

A graphical serial (UART) terminal for embedded development, with ANSI colors
and cursor control, ESP32-style console interaction, scrollback search, UTF-8,
and logging. Runs on Linux and Windows; requires a Vulkan-capable driver.

![imterm displaying an interactive serial console session](resources/images/imterm-demo.gif)

## Quick start

Requires a C++20 compiler, CMake 3.24+, Make or Ninja, and Python 3. For
Windows, see the [build guide](docs/building.md#windows).

```sh
git clone https://github.com/stevenoonan/imterm.git
cd imterm

python3 -m venv .venv
. .venv/bin/activate
python -m pip install 'conan>=2,<3'

./scripts/bootstrap.sh
cmake --preset conan-debug
cmake --build --preset conan-debug
./out/conan/build/Debug/imterm
```

Skip the venv steps if Conan 2 is already on your `PATH`. If bootstrap reports
missing system packages, install them and rerun it.

## Connecting

1. In **Setup**, pick the **Serial Port** (`/dev/ttyUSB0`, `/dev/ttyACM0`, `COM3`, ...).
2. Match the device's UART settings. A typical ESP32 is **115200 8N1, no flow
   control**. Note that the default stop bits is 2.
3. Pick a **New Line Mode**: **Strict** for CRLF output, **Add CR to LF** for
   LF-only output, **Add LF to CR** for CR-only output.
4. Click **Save** to connect.

The menu named after the port lets you change parameters, disconnect, or toggle
**Auto Reconnect** (on by default). On Linux, a permission error means you need
[serial access](docs/building.md#serial-port-access). Settings are saved to
`imterm.toml` in the launch directory.

## Controls

| Action | Control |
| --- | --- |
| Find | **Ctrl+F**; Enter / Shift+Enter for next / previous |
| Select | Drag; double-click word; triple-click line; **Ctrl+A** all |
| Copy | **Ctrl+Insert**, or right-click a selection |
| Paste | **Ctrl+V**, **Shift+Insert**, or right-click with no selection |
| Interrupt device | **Ctrl+C** (sends `0x03`) |
| Zoom | **Ctrl++**, **Ctrl+-**, **Ctrl+0**, or Ctrl+wheel |
| Scrollback | Turn **Auto Scroll Off**, then scroll; **Ctrl+Home/End** |
| Line numbers, timestamps | **Options → View** |

**Logging:** enable in Setup and choose a directory (default `~/imterm/logs`).
**Raw capture:** **Options → Raw Capture** records exact received bytes; see
[raw capture](docs/raw-capture.md).

## Documentation

- [Building](docs/building.md)
- [Configuration](docs/configuration.md)
- [Terminal semantics](docs/terminal-semantics.md): supported ANSI commands, keys, UTF-8
- [Raw capture](docs/raw-capture.md)
- [Architecture](docs/architecture.md)
- [Testing](tests/README.md)

Built with C++20, [Dear ImGui](https://github.com/ocornut/imgui), GLFW, and
Vulkan. The terminal view is based on
[ImGuiColorTextEdit](https://github.com/BalazsJako/ImGuiColorTextEdit).
See [LICENSE](LICENSE).
