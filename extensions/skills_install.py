"""`/lean_modes`: install the ponytail and caveman skills this plugin points at, fetched
from their original repositories, when they are not already installed.

The skills are never bundled: upstream stays upstream. Asking needs a terminal (an A0 Lite
dialog); without one the command only reports state, or installs the skills it is given by
name. Fetched skills land in `<closest config root>/skills/<name>/SKILL.md`, exactly where
A0 Lite reads skills, and load after `/reload`.
"""

import asyncio
import urllib.request
from pathlib import Path

from core import config, paths, plugins, ui
from core.commands import command
from extensions import input as box
from extensions.input import Box

SOURCES = {
    "ponytail": "https://raw.githubusercontent.com/DietrichGebert/ponytail/main/skills/ponytail/SKILL.md",
    "caveman": "https://raw.githubusercontent.com/JuliusBrussee/caveman/main/skills/caveman/SKILL.md",
}
OPTIONS = {
    "status": "Report whether the ponytail and caveman skills are installed, and where (default)",
    "install": "Ask which missing skills to fetch and install, or install the named ones: install [ponytail|caveman] ...",
}


def present(name: str) -> Path | None:
    """The SKILL.md A0 Lite would read for `name` anywhere it discovers skills, or None."""
    folders = plugins.folders("skills") + [root / "skills" for root in paths.roots(skills=True)]
    return next((folder / name / "SKILL.md" for folder in folders if (folder / name / "SKILL.md").is_file()), None)


def target(name: str) -> Path:
    return config.closest() / "skills" / name / "SKILL.md"


def missing() -> list[str]:
    return [name for name in SOURCES if not present(name)]


def fetch(name: str) -> None:
    url = SOURCES[name]
    request = urllib.request.Request(url, headers={"User-Agent": "a0-lean-modes"})
    with urllib.request.urlopen(request, timeout=30) as reply:
        text = reply.read().decode("utf-8")
    if not text.startswith("---") or f"name: {name}" not in text.split("---", 2)[1]:
        raise ValueError(f"{url} is not the {name} SKILL.md")
    path = target(name)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    ui.write(f"Installed {name}: {path}")


def report() -> list[str]:
    absent = []
    for name in SOURCES:
        if found := present(name):
            ui.write(f"{name}: installed ({found})")
        else:
            ui.write(f"{name}: not installed — /lean_modes install fetches it")
            absent.append(name)
    return absent


@command("lean_modes", "Ponytail/caveman skills for this plugin: lean_modes [status|install [ponytail|caveman] ...]", options=OPTIONS)
async def lean_modes(args: str = "") -> None:
    words = args.split()
    if not words or words[0] == "status":
        report()
        return
    if words[0] != "install" or any(word not in SOURCES for word in words[1:]):
        raise ValueError("Usage: lean_modes [status | install [ponytail|caveman] ...]")
    todo = list(dict.fromkeys(words[1:]))
    if not todo:
        todo = missing()
        if not todo:
            return ui.write("ponytail and caveman are already installed; nothing to fetch.")
        if not box.asking():
            return ui.write("Not installed: " + ", ".join(todo) + ". Run /lean_modes install on a terminal to be asked, or name them: /lean_modes install " + " ".join(todo))
        asked = []
        for name in todo:
            pick = await box.run(Box(
                label=f"Fetch and install the {name} skill from {SOURCES[name]} into {target(name)}?",
                choices=[("install", "Fetch it from the original repository"), ("skip", "Leave it out")],
            ))
            if pick == "install":
                asked.append(name)
        todo = asked
    installed = False
    for name in todo:
        if found := present(name):
            ui.write(f"{name}: already installed ({found})")
            continue
        try:
            await asyncio.to_thread(fetch, name)
            installed = True
        except Exception as error:
            ui.write(f"{name}: failed ({error})", error=True)
    if installed:
        ui.write("Run /reload to load the new skills into this session.")
