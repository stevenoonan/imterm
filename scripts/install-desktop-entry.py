#!/usr/bin/env python3
"""Register an existing Linux build in the current user's application menu."""

import argparse
import os
import shutil
from pathlib import Path


APP_ID = "io.github.stevenoonan.imterm"


def desktop_value(value):
    return (value.replace("\\", r"\\").replace("\n", r"\n")
            .replace("\r", r"\r").replace("\t", r"\t"))


def exec_argument(argument):
    value = str(argument).replace("%", "%%")
    for character in '\\"`$':
        value = value.replace(character, "\\" + character)
    return f'"{desktop_value(value)}"'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("executable", type=Path, help="path to the built imterm binary")
    parser.add_argument("--env", action="append", default=[], metavar="NAME=VALUE",
                        help="set a launch environment variable (repeatable)")
    args = parser.parse_args()
    for assignment in args.env:
        name, separator, _ = assignment.partition("=")
        if not separator or not name.isascii() or not name.isidentifier():
            parser.error(f"invalid environment assignment: {assignment!r}")
    executable = args.executable.resolve()
    if not executable.is_file() or not os.access(executable, os.X_OK):
        parser.error(f"not an executable file: {executable}")

    data_home = Path(os.environ.get("XDG_DATA_HOME", ""))
    if not data_home.is_absolute():
        data_home = Path.home() / ".local" / "share"

    icon_source = (Path(__file__).resolve().parents[1] / "resources" / "images"
                   / "imterm-embedded-console.png")
    icon = data_home / "icons" / "hicolor" / "256x256" / "apps" / f"{APP_ID}.png"
    icon.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(icon_source, icon)

    entry = data_home / "applications" / f"{APP_ID}.desktop"
    entry.parent.mkdir(parents=True, exist_ok=True)
    # COSMIC's launcher needs an explicit cd to reuse the settings directory.
    command = exec_argument(
        'cd "$1" && shift && '
        'while [ "$#" -gt 1 ]; do export "$1" || exit; shift; done && '
        'exec "$1"'
    )
    launch_args = [Path.cwd(), *args.env, executable]
    arguments = " ".join(exec_argument(argument) for argument in launch_args)
    entry.write_text(
        "[Desktop Entry]\n"
        "Type=Application\n"
        "Name=imterm\n"
        "Comment=Serial terminal\n"
        f"Exec=/bin/sh -c {command} imterm {arguments}\n"
        f"Icon={desktop_value(str(icon))}\n"
        "Terminal=false\n"
        "Categories=Utility;\n"
        f"StartupWMClass={APP_ID}\n",
        encoding="utf-8",
    )
    print(f"Installed {entry}")


if __name__ == "__main__":
    main()
