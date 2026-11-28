# Testing

Tests use GoogleTest and CTest. Core, session, and headless ImGui UI tests need
no display, GPU, or serial hardware. Linux PTY tests exercise native serial I/O
through `/dev/ptmx`.

## Running

After the [build setup](../docs/building.md):

```sh
./scripts/test.sh                          # Debug
./scripts/test.sh release                  # or: all
./scripts/test.sh all 'Parser|TerminalInput'   # CTest regex filter
```

Without the wrapper:

```sh
cmake --preset conan-debug -DBUILD_TESTING=ON
cmake --build --preset conan-debug
ctest --preset conan-debug --output-on-failure
```

ImGui must be built with `use_wchar32=True` (already set in `conanfile.py`).
Otherwise you'll hit an ABI mismatch.

## Sanitizers

ASan and UBSan, with GCC or Clang:

```sh
cmake -S . -B out/sanitizers \
  -DCMAKE_TOOLCHAIN_FILE="$PWD/out/conan/build/Debug/generators/conan_toolchain.cmake" \
  -DCMAKE_BUILD_TYPE=Debug -DBUILD_TESTING=ON -DIMTERM_ENABLE_SANITIZERS=ON
cmake --build out/sanitizers --parallel
ctest --test-dir out/sanitizers --output-on-failure
```

LeakSanitizer won't run under a debugger.

## Fuzzing

The parser fuzzer requires Clang with libFuzzer:

```sh
CC=clang CXX=clang++ conan profile detect --name=imterm-clang
CC=clang CXX=clang++ conan install . --output-folder=out/fuzz-deps --build=missing \
  -pr:h=imterm-clang -s build_type=Debug \
  -c tools.cmake.cmaketoolchain:generator=Ninja \
  -c 'tools.cmake.cmaketoolchain:user_presets='
cmake -S . -B out/fuzz -G Ninja \
  -DCMAKE_TOOLCHAIN_FILE="$PWD/out/fuzz-deps/build/Debug/generators/conan_toolchain.cmake" \
  -DCMAKE_C_COMPILER=clang -DCMAKE_CXX_COMPILER=clang++ \
  -DCMAKE_BUILD_TYPE=Debug -DBUILD_TESTING=OFF -DIMTERM_BUILD_FUZZER=ON
cmake --build out/fuzz --target imterm_parser_fuzz
./out/fuzz/imterm_parser_fuzz -max_total_time=60
```

## Graphics lifecycle tests

`-DIMTERM_ENABLE_GRAPHICS_TESTS=ON` adds tests that repeatedly start, render,
resize, and shut down the real application. They also inject failures at each
startup step. These tests need a display and a Vulkan driver.

```sh
cmake --preset conan-debug -DIMTERM_ENABLE_GRAPHICS_TESTS=ON
cmake --build --preset conan-debug
ctest --preset conan-debug --output-on-failure -L graphics
```

Set `IMTERM_VALIDATE_VULKAN=1` to make Vulkan validation errors fail the tests.

## CI

[`cmake.yml`](../.github/workflows/cmake.yml) builds Debug and Release on Ubuntu
GCC, Ubuntu Clang, and Windows MSVC, with both Conan and submodule dependencies.
Linux jobs also run the PTY tests and the Vulkan lifecycle tests under
Xvfb/lavapipe. A separate Clang job runs ASan/UBSan and a 30-second fuzz run. The
`CI` check summarizes all jobs. An experimental macOS Apple Clang job builds and
runs the headless tests, but its failures don't fail `CI`.

To reproduce a job locally:

```sh
python scripts/ci.py --configuration Debug --dependencies conan
python scripts/ci.py --sanitizers --fuzz --dependencies submodules   # with Clang
xvfb-run -a --server-args="-screen 0 1280x1024x24 -nolisten tcp -noreset" \
  python scripts/ci.py --configuration Debug --graphics --lavapipe   # needs xvfb, mesa-vulkan-drivers
```

The driver writes only to `out/ci` and `out/ci-deps`. Add
`--install-system-packages` to let it install prerequisites with sudo.

## Manual smoke test

CI can't cover physical UART and modem lines, Windows display scaling, or
Wayland. Before a release, check these with a real device:

- Connect with representative UART settings. Receive ASCII, CR/LF variants, tabs,
  ANSI colors, and UTF-8.
- Use the device's line editing: arrows, Home/End, Tab, Backspace, history, Ctrl+C.
- Select (drag, word, line), copy, and paste Unicode to the device.
- Resize, zoom (100–200% scale), and toggle line numbers and timestamps.
- Turn off auto-scroll and browse scrollback.
- Toggle DTR/RTS and observe CTS/DSR/DCD.
- Enable logging, then disconnect and reconfigure, and check the log.
- Unplug the device, confirm auto reconnect, and cancel a reconnect once.
- Change ports and parameters repeatedly, then exit normally.
