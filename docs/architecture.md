# Architecture

The terminal, session, and UI code are shared by all platforms. Only startup,
serial I/O, and the bell are platform-specific. The UI thread owns ImGui and all
terminal state, and a worker thread owns the serial port.

## Modules

| Target | Contents | Depends on |
| --- | --- | --- |
| `imterm_core` | Terminal buffer, parser, UTF-8, selection, input policy, viewport math, palettes, logging, raw capture | — |
| `imterm_session` | Typed config, `CaptureSession`, I/O worker, serial transport | core |
| `imterm_view` | ImGui keyboard adapter, `TerminalRenderer`, `TerminalView` | core |
| `imterm_application` | Capture UI, GLFW window, Vulkan renderer, event loop | session, view |
| `imterm` | Entry point | application |

Dependencies only point downward. The core has no ImGui, Vulkan, or serial
dependency.

## Session and threading

`Capture` (the UI controller) owns the `TerminalView`, settings, and one
`CaptureSession`. The session owns the terminal data, the logger, raw capture,
connection state, and the worker.

- The **worker** opens, reads, writes, and closes the transport, and polls modem
  lines every 250 ms. It never touches UI or terminal state.
- The **UI thread** calls `CaptureSession::Poll` each frame. Poll drains received
  bytes, writes them to raw capture, parses them, and queues replies.
- RX and TX use mutex-protected queues, each limited to 256 KiB. Individual
  I/O calls are at most 4 KiB with a 20 ms timeout. When RX is full, the worker
  stops reading. A TX submission that is too large is rejected.
- Each request carries a generation number, so results from a cancelled or
  replaced connection are discarded.

### Connection states

| State | Meaning |
| --- | --- |
| Disconnected | Idle; Setup available |
| Connecting | Open in progress; can cancel |
| Connected | I/O and modem controls active |
| Reconnecting | Connection dropped; retries every second while auto reconnect is on |
| Reconfiguring | Old port closed; waiting for new settings |
| Failed | Open or I/O failed; error shown, can retry |

Manual disconnect never auto-reconnects. Modem-line errors are reported but do
not drop the connection.

Reconnecting to the same port keeps the terminal contents. A successful switch to
a different port clears them. When a stream ends, partial UTF-8 and escape
sequences are reset, the log is flushed, and unsent TX is dropped.

## Terminal view

| Component | Role |
| --- | --- |
| `TerminalSelection` | UI caret, selection, word/line drag, copy text |
| `terminal_viewport` | Visible rows and scroll-to-reveal math |
| `terminal_input` | Key → device bytes and shortcut precedence |
| `terminal_palette` | Dark, light, and retro-blue themes |
| `terminal_keyboard` | ImGui key/text events → input actions |
| `TerminalRenderer` | Layout, hit testing, and drawing passes |
| `TerminalView` | Dispatches actions, clipboard, and outbound bytes to the session |

Everything except the last three is ImGui-free and lives in `imterm_core`. The
UI caret is independent of the device cursor. Each frame computes a
`TerminalRenderGeometry` snapshot, then handles input and draws margins,
selection, cursor, and text in separate passes.

## Startup and rendering

`RunApplication` creates, in order: GLFW, the window, the ImGui context and
platform backend, `VulkanRenderer`, and `Capture`. They are destroyed in reverse
order, and every owner cleans up correctly even if startup fails partway through.
Exceptions are reported to stderr, and also in a message box on Windows.

The renderer uses Vulkan 1.0 with FIFO presentation and one frame in flight. It
uses one present semaphore per swapchain image
([Khronos guidance](https://docs.vulkan.org/guide/latest/swapchain_semaphore_reuse.html)).
The swapchain is rebuilt on resize or when it becomes out of date or
suboptimal. A minimized window stops rendering. Multi-viewport is disabled.
