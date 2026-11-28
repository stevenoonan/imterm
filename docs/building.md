# Building

Run commands from the repository root. Conan supplies GLFW, Dear ImGui, TOML,
Vulkan, and test dependencies; other libraries under `deps/` are built by CMake.

## Requirements

- C++20 compiler, CMake 3.24+, Make or Ninja
- [Conan 2](https://docs.conan.io/2/installation.html)
- A Vulkan loader and graphics driver to run the app

Keep `JetBrainsMono-Medium.ttf` (copied by the build) next to the executable.

## Linux

```sh
python3 -m venv .venv && . .venv/bin/activate
python -m pip install 'conan>=2,<3'

./scripts/bootstrap.sh
cmake --preset conan-debug
cmake --build --preset conan-debug
./out/conan/build/Debug/imterm
```

`bootstrap.sh` installs Debug and Release dependencies into `out/conan` and
generates `CMakeUserPresets.json`. It never uses `sudo`. Rerun it after changing
dependencies. For Release, use the `conan-release` preset.

To add imterm to your desktop's application menu, run this from the directory
you normally launch from (so it picks up the same settings):

```sh
python3 scripts/install-desktop-entry.py out/conan/build/Debug/imterm
```

Use `--env NAME=VALUE` to pass environment variables to the launcher.

## Windows

From a Visual Studio developer shell, with Conan 2 and Ninja installed (run
`conan profile detect` if you have no default profile):

```sh
conan install . --output-folder=out/conan --build=missing -s build_type=Release -c tools.cmake.cmaketoolchain:generator=Ninja
conan install . --output-folder=out/conan --build=missing -s build_type=Debug -c tools.cmake.cmaketoolchain:generator=Ninja
cmake --preset conan-debug
cmake --build --preset conan-debug
.\out\conan\build\Debug\imterm.exe
```

Visual Studio can also open the folder as a CMake project and use these presets.

## Options

**Custom Conan profile:** add `--profile=NAME` to each `conan install`. Use a
fresh build directory when switching compilers or generators.

**Missing system packages:** install what Conan lists, or let Conan do it:

```sh
conan install . --output-folder=out/conan --build=missing -s build_type=Debug \
  -c tools.system.package_manager:mode=install \
  -c tools.system.package_manager:sudo=True
```

**GLFW/ImGui from submodules** (each option is independent):

```sh
git submodule update --init --recursive
cmake --preset conan-debug -DGLFW_USE_SUBMODULE=ON -DIMGUI_USE_SUBMODULE=ON
```

**Warnings as errors** (as in CI): `-DIMTERM_WARNINGS_AS_ERRORS=ON`.

## Serial-port access

On Linux your account needs read/write access to the device. Check with
`ls -l /dev/ttyUSB0` and `id -nG`. On most distributions:

```sh
sudo usermod -aG dialout "$USER"   # then log out and back in
```

Also close any other program using the port. On Windows, check the COM port in
Device Manager.

## Troubleshooting

| Symptom | Fix |
| --- | --- |
| Window won't open | Install your GPU's Vulkan driver; run from a graphical session |
| Garbled text | Match all UART settings, including stop bits and flow control |
| Lines start mid-row | **New Line Mode → Add CR to LF** |
| Settings change between launches | `imterm.toml`/`imterm.ini` are read from the working directory |
