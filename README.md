# Caveman · Ponytail · RTK — lean modes for A0 Lite

[![A0 Lite Plugin](https://api.agent-zero.ai/lite/plugins/badge.svg?repo=Malaga82/a0-lean-modes)](https://www.agent-zero.ai/p/lite/plugins/?repo=Malaga82/a0-lean-modes)

A small A0 Lite plugin that turns three everyday agent behaviors on by default in every
session, and manages them as one unit:

- **Ponytail (full)** — smallest complete change, no over-engineering.
- **Caveman (full)** — terse replies in the language of the user, every technical fact kept.
- **RTK** — terminal command output condensed by `rtk` before it reaches the model context.

A0 Lite has no Claude Code hooks to activate third-party skills at session start, so this
plugin activates the modes the A0 Lite way: a single extension adds three sections to the
system prompt, each one pointing at an external skill or binary that is already installed.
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
- **Skills** already installed (not bundled in this plugin, because they are shared with
  other agents on the machine):
  - `ponytail` — typically in `~/.agents/skills/ponytail/SKILL.md`
  - `caveman` — typically in `~/.agents/skills/caveman/SKILL.md`
- **`rtk` binary on `PATH`** (verified with rtk 1.3.0): `rtk --version`.

If a skill or the binary is missing, the corresponding prompt section still loads but has
nothing to point at. Install the missing piece, or say `stop ponytail` / `stop caveman` /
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
`/ponytail lite`, `/ponytail ultra`, `/caveman ultra`, `/caveman wenyan`.

## How it works

One file, `extensions/modes.py`, registers a handler after `extensions.agent.sections`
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
    └── modes.py         # the ponytail / caveman / rtk prompt sections
```

## Configuration

There is no runtime configuration file and no setting of its own. Behavior is fixed by the
three prompt-section strings in `extensions/modes.py`; edit those strings to change the
wording, the default levels, or the stop phrases, then reload.

`plugin.json` fields used:

| Key | Value on the author machine |
| --- | --- |
| `name` | `malaga82/a0_lean_modes` |
| `title` | `Caveman · Ponytail · RTK` |
| `description` | Default-on modes: ponytail (full), caveman (full) and rtk output compaction, injected as system-prompt sections |
| `version` | `0.1.0` |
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
in `~/.agents/skills/`, and the `rtk` binary. To go back to the pre-plugin setup instead,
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

## Compatibility

- A0 Lite `>=0.21` (requirement in `plugin.json`).
- Verified by the author on A0 Lite 0.21.1 with rtk 1.3.0.
- No dependencies between plugins; the external skills and the `rtk` binary are runtime
  requirements of the modes, not plugin dependencies, so they are deliberately not copied
  into this repository.
- No `LICENSE` file is included yet.
