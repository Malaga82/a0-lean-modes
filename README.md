# Caveman · Ponytail · RTK — lean modes for A0 Lite

[![A0 Lite Plugin](https://api.agent-zero.ai/lite/plugins/badge.svg?repo=Malaga82/a0-lean-modes)](https://www.agent-zero.ai/p/lite/plugins/?repo=Malaga82/a0-lean-modes)

A small A0 Lite plugin that turns three everyday agent behaviors on by default in every
session, and manages them as one unit:

- **Ponytail (full)** — smallest complete change, no over-engineering.
- **Caveman (full)** — terse replies in the language of the user, every technical fact kept.
- **RTK** — terminal command output condensed by `rtk` before it reaches the model context.

A0 Lite has no Claude Code hooks to activate third-party skills at session start, so this
plugin activates the modes the A0 Lite way: a single extension adds three sections to the
system prompt, each one pointing at an external skill or binary. The two skills are
fetched from their original repositories on request (see
[Installation](#installation)); nothing is bundled.
No daemons, no network calls, no stored credentials, no code execution beyond the prompt
sections themselves.

## Contents

- [What each mode does](#what-each-mode-does)
- [Requirements](#requirements)
- [Installation](#installation)
- [Turning the plugin on and off](#turning-the-plugin-on-and-off)
- [How it works](#how-it-works)
- [Layout](#layout)
- [Configuration](#configuration)
- [Uninstalling](#uninstalling)
- [Development](#development)
- [Troubleshooting](#troubleshooting)
- [Compatibility](#compatibility)
- [License](#license)

## What each mode does

All three modes are **on by default** in every new session. Each one stays on until the
user turns it off with the phrases listed below (or turns the whole plugin off, see
[below](#turning-the-plugin-on-and-off)).

### Ponytail — full

Follow the `ponytail` skill at its full level: the smallest change that completely solves
the task, reusing what already exists, and naming what was skipped plus any remaining risk
in the reply.

- Stop: say `stop ponytail` or `normal mode`, or type `/ponytail off`.
- Switch level: `/ponytail lite` or `/ponytail ultra`.

### Caveman — full

Follow the `caveman` skill (full is that skill itself, not `ultracave` or `megacave`) in the
language of the user: answer first, drop the fluff, keep every technical fact.

- Stop: say `stop caveman` or `normal mode`.
- Switch mode: `/caveman ultra`, `/caveman wenyan`.
- `/caveman status` reports exactly `Caveman mode: caveman (not tracked by this host)`,
  because this host does not track the mode itself.
- Interaction with Ponytail, when both are on: keep the Ponytail "skipped / risk" lines
  short and terse, and use full sentences only where the caveman skill requires them —
  security warnings, irreversible actions, questions to the user, and text persisted
  outside the chat.

### RTK — terminal output compaction

Run terminal commands through `rtk` so command output is condensed before it reaches the
model context, saving tokens on every tool call.

- For a simple command, when unsure, ask `rtk rewrite -- <cmd>` and run the rewrite it
  prints (exit code 0 or 3). If it prints nothing (exit code 1) there is no RTK equivalent:
  run the original command unchanged.
- Prefer the native RTK wrappers for supported tools where they exist, for example
  `rtk ls`, `rtk read`, `rtk git`, `rtk grep`, `rtk rg`, `rtk find`, and the many other
  tool-specific filters `rtk` ships.
- For stateless shell strings use `rtk run -c '<cmd>'`. Never wrap stateful or interactive
  steps of a persistent shell (such as `cd`, `export`, or other session state) in a
  subshell, because that state would be lost when the subshell exits.
- Fallback: if RTK output is unusable — empty although output was clearly expected,
  garbled, or contradicting its exit code — re-run the command as `rtk bypass <cmd>` and
  treat the unfiltered result as authoritative.
- Stop: say `stop rtk` or `normal mode`.

## Requirements

- **A0 Lite** `>=0.21` (declared in `plugin.json`; developed and verified on 0.21.1).
- **Skills** `ponytail` and `caveman` — optional at install time and **not bundled** in
  this plugin (they are fetched from their original repositories, never copied). If they
  are not already installed, `/lean_modes install` offers to fetch them (see
  [Installation](#installation)). Typical locations: `~/.agents/skills/ponytail/SKILL.md`,
  `~/.agents/skills/caveman/SKILL.md`, or `<config root>/skills/<name>/SKILL.md`.
- **`rtk` binary on `PATH`** (verified with rtk 1.3.0): `rtk --version`.

If a skill or the binary is missing, the corresponding prompt section still loads but has
nothing to point at. Fetch the skills with `/lean_modes install`, install
the binary, or say `stop ponytail` / `stop caveman` /
`stop rtk` in the session.

## Installation

From GitHub (recommended, so updates arrive as plugin updates):

```sh
$A0LITE plugins install -y Malaga82/a0-lean-modes
$A0LITE reload
```

Manually, by copying this repository into the `plugins/<author>/<repo>/` folder of any
config root. For the global user config root that is:

```sh
mkdir -p ~/.a0lite/config/.a0lite/plugins/malaga82
cp -R a0-lean-modes ~/.a0lite/config/.a0lite/plugins/malaga82/a0_lean_modes
```

Then reload A0 Lite (`/reload`) so the extension is loaded. Changes to plugins, extensions,
skills, and prompts always take effect only after a reload or a restart.

Verify the installation:

```sh
$A0LITE plugins
```

A GitHub install registers the plugin as `malaga82/a0_lean_modes` (the `name` in
`plugin.json`). The author's development machine instead runs a local copy named
`local/lean_modes`, with its own `plugin.json` carrying that name and the same
extension. In both cases, use the exact name shown by `$A0LITE plugins`.

### Fetching the ponytail and caveman skills

The prompt sections point at the `ponytail` and `caveman` skills, which this plugin does
not bundle. Either install them yourself in `~/.agents/skills/` (shared with other agents)
or anywhere else A0 Lite discovers skills, or let the plugin fetch them in A0 Lite form:

```text
/lean_modes                report whether each skill is installed, and where
/lean_modes install        ask, per missing skill, whether to fetch it from its original repository
/lean_modes install ponytail caveman   install the named skills without asking
```

- Asking uses an A0 Lite dialog on the terminal and needs someone to ask: from a
  non-interactive shell, `install` without names only reports what is missing.
- Sources: `ponytail` from
  <https://raw.githubusercontent.com/DietrichGebert/ponytail/main/skills/ponytail/SKILL.md>,
  `caveman` from
  <https://raw.githubusercontent.com/JuliusBrussee/caveman/main/skills/caveman/SKILL.md>
  (the `main` branch of each original project, fetched at request time, never vendored).
- Destination: `<config root>/skills/<name>/SKILL.md` of the closest config root — exactly
  where A0 Lite reads skills — followed by `/reload` to load them.
- A skill already found anywhere A0 Lite discovers skills (config roots, `~/.agents`, or
  another plugin) is reported and left untouched; a fetched file is accepted only if it is
  a skill file for that name.
- Skipping is fine at install time: the plugin works without the skills, and the
  corresponding mode simply has nothing to follow until the skill appears (or the user
  says `stop ponytail` / `stop caveman`). Re-run `/lean_modes install` any time later.

## Turning the plugin on and off

The whole plugin — all three prompt sections — is toggled as one:

```sh
$A0LITE plugins off malaga82/a0_lean_modes   # then /reload
$A0LITE plugins on  malaga82/a0_lean_modes   # then /reload
```

(On a local copy installed as `local/lean_modes`, use that name instead.)

`plugin.json` may also carry `"disabled": true` to ship the plugin off by default, and the
`plugins` map in `config.json` overrides that per name. Config roots merge closest-first,
so a project-level config root can turn the plugin off for that folder even when the user
has it on globally. While off, none of its extensions are imported and its skills and
prompts are not read.

Per-mode control without touching the plugin (see [above](#what-each-mode-does)):
`stop ponytail`, `stop caveman`, `stop rtk`, `normal mode`, `/ponytail off`,
`/ponytail lite`, `/ponytail ultra`, `/caveman ultra`, `/caveman wenyan`, and
`/lean_modes` to check or fetch the skills behind the first two.

## How it works

The prompt sections live in one file, `extensions/modes.py`, which registers a handler after `extensions.agent.sections`
(order 2) and sets three entries in the system-prompt sections:

```python
from core.extensions import Call, after

@after("extensions.agent.sections", order=2)
def prompt(call: Call) -> None:
    call.result["ponytail"] = "Ponytail full is on by default: ..."
    call.result["caveman"]  = "Caveman full is on by default: ..."
    call.result["rtk"]      = "RTK is on by default: ..."
```

The model reads each pointed-at skill once during the session and follows it. That is the
entire mechanism: there is no hook rewriting tool calls, no wrapper script, and nothing in
this plugin executes at command time. RTK compaction happens because the agent chooses to
run commands through `rtk`, as instructed by the `rtk` section.

A second file, `extensions/skills_install.py`, adds the `/lean_modes` command: it reports
skill presence and, only after asking, fetches missing skills into the closest config root
(see [Installation](#installation)).

This plugin replaced a standalone `modes.py` that used to live directly in
`<config root>/extensions/`; moving it into a plugin folder makes the three modes
installable, updatable, and switchable as one named unit in `/plugins`.

## Layout

```text
a0-lean-modes/
├── plugin.json          # name, title, description, version, A0 Lite requirement
├── README.md            # this file
├── .gitignore           # __pycache__/ and *.pyc
└── extensions/
    ├── modes.py            # the ponytail / caveman / rtk prompt sections
    └── skills_install.py   # /lean_modes: status + asked fetch of the two skills
```

## Configuration

There is no runtime configuration file and no setting of its own. Behavior is fixed by the
three prompt-section strings in `extensions/modes.py`; edit those strings to change the
wording, the default levels, or the stop phrases, then reload.

The only other knob is `/lean_modes install [ponytail|caveman] ...`, which decides per
skill whether to fetch it (see [Installation](#installation)).

`plugin.json` fields used:

| Key | Value on the author machine |
| --- | --- |
| `name` | `malaga82/a0_lean_modes` |
| `title` | `Caveman · Ponytail · RTK` |
| `description` | Default-on modes: ponytail (full), caveman (full) and rtk output compaction, injected as system-prompt sections |
| `version` | `0.2.0` |
| `a0lite` | `>=0.21` |
| `categories` | `prompting`, `context`, `personality` |

An unmet `a0lite` requirement is a warning only; it never stops an install or a start.

## Uninstalling

1. Turn the plugin off: `$A0LITE plugins off local/lean_modes`, then `/reload`.
2. Remove the plugin folder, for example
   `~/.a0lite/config/.a0lite/plugins/malaga82/a0_lean_modes` for a GitHub install,
   or the folder shown by `$A0LITE plugins` for a local copy.
3. Reload again.

The external pieces are unaffected and stay installed: the `ponytail` and `caveman` skills
in `~/.agents/skills/` (and any copies `/lean_modes install` fetched into
`<config root>/skills/ponytail/` or `<config root>/skills/caveman/`), and the `rtk` binary. To go back to the pre-plugin setup instead,
copy `extensions/modes.py` into `<config root>/extensions/modes.py` and remove the plugin
folder.

## Development

```sh
# syntax-check the extension and the manifest
python3 -m py_compile extensions/modes.py
python3 -m json.tool plugin.json > /dev/null

# after any edit: reload, then confirm the plugin shows as on with no problems
$A0LITE plugins
```

Publishing notes for contributors pushing to this repository:

- One plugin per repository; keep `plugin.json` at the repository root with a non-empty
  `title` and `description`, and keep the A0 Lite Plugin badge in this README.
- Pushing with a fine-grained GitHub PAT requires that this repository is explicitly in the
  token repository access list with **Contents: Read and write**. A token scoped to other
  repositories (even the author's other A0 Lite plugins) gets `403 Write access to
  repository not granted` here, and the repository is invisible (404) through such a token.
- Bump `version` in `plugin.json` when the prompt sections or behavior change.

## Troubleshooting

- **Modes do not appear in a session.** Confirm the plugin is on (`$A0LITE plugins`), then
  `/reload`. The sections are built when the system prompt is assembled, so a profile
  change made mid-session applies from the next prompt rebuild.
- **`/lean_modes` reports a skill as not installed.** Run `/lean_modes install` on a
  terminal: it asks per missing skill and fetches on confirmation. Without a terminal it
  cannot ask, so name the skills: `/lean_modes install ponytail caveman`. Then `/reload`.
- **Ponytail or Caveman seems inactive.** The section only points at the skill; check that
  `ponytail` / `caveman` actually resolve (`$A0LITE info` lists every skill in use with its
  path) and install them under `~/.agents/skills/` if missing.
- **`rtk: command not found`.** Install `rtk` and put it on `PATH`, or say `stop rtk`.
- **RTK output looks wrong.** Re-run the command unfiltered once with `rtk bypass <cmd>`;
  prefer the bypass result whenever the filtered output is empty, garbled, or contradicts
  the exit code. For commands that `rtk rewrite` does not handle (exit code 1), run the
  original command unchanged.
- **Stateful shell steps broke (`cd`/`export` had no effect).** Do not wrap persistent-shell
  steps in `rtk run -c` or any other subshell; run them directly in the session shell.
- **`plugins install` or push is refused.** Installing executes third-party code with the
  permissions of the user, so A0 Lite asks for confirmation unless `-y` is given. For git
  pushes, see the PAT repository-access note under [Development](#development).

## License

[![License: MITNC-1.1](https://img.shields.io/badge/License-MITNC--1.1-red.svg)](https://github.com/the-shop/mitnc/blob/v1.1/LICENSE)

Written in [`LICENSE`](LICENSE) according to
<https://github.com/the-shop/mitnc> (MITNC-1.1,
`SPDX-License-Identifier: LicenseRef-MITNC-1.1`): MIT-style rights for
everyone, with all rights — including text-and-data-mining rights under
EU 2019/790 Art. 4(3) — reserved against "Excluded Parties": AI labs that
train on publicly available works and then asymmetrically restrict public
research or VIP-gate frontier models. `NC` means **No Capture**, not
NonCommercial: commercial use, forks, and resale stay free for everyone
else, and a lab that cures its conduct for 30 consecutive days regains
rights automatically. (MITNC-1.0, the first "No Claude" edition, named a
single company; 1.1 replaces the name with conduct-based rules.) GitHub
shows this repository's license as `Other`, as the MITNC project itself
documents for forges.

## Compatibility

- A0 Lite `>=0.21` (requirement in `plugin.json`).
- Verified by the author on A0 Lite 0.21.1 with rtk 1.3.0.
- No dependencies between plugins. The `ponytail`/`caveman` skills are deliberately not
  bundled or copied into this repository: `/lean_modes install` fetches them from their
  originals on request, and the `rtk` binary is a plain runtime requirement.
- Licensed under MITNC-1.1 (MIT + No Capture) from <https://github.com/the-shop/mitnc> — see [License](#license).
