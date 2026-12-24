"""Find local executables without launching them, installing packages or using the network."""
import json
import os
from pathlib import Path
import platform
import shutil
import sys


def find_tool(variable, names, candidates):
    override = os.environ.get(variable)
    if override:
        # A misspelled explicit override should never select a different installation.
        return shutil.which(os.path.expanduser(override))
    for name in names:
        found = shutil.which(name)
        if found:
            return str(Path(found).resolve())
    for candidate in candidates:
        if candidate.is_file() and os.access(candidate, os.X_OK):
            return str(candidate.resolve())
    return None


def discover():
    klayout, blender = [], []
    if sys.platform == "darwin":
        for parent in (Path("/Applications"), Path.home() / "Applications"):
            klayout.extend(parent / app / "Contents/MacOS/klayout" for app in ("klayout.app", "KLayout.app"))
            blender.append(parent / "Blender.app/Contents/MacOS/Blender")
    elif os.name == "nt":
        for key in ("ProgramFiles", "LOCALAPPDATA", "APPDATA"):
            if os.environ.get(key):
                parent = Path(os.environ[key])
                klayout.append(parent / "KLayout/klayout_app.exe")
                blender.extend(sorted(parent.glob("Blender Foundation/Blender */blender.exe"), reverse=True))
    return {
        "python": platform.python_version(),
        "platform": platform.system(),
        "klayout": find_tool("KLAYOUT_BIN", ("klayout_app", "klayout"), klayout),
        "blender": find_tool("BLENDER_BIN", ("blender",), blender),
    }


if __name__ == "__main__":
    print(json.dumps(discover(), indent=2))
