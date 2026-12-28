# Lean modes: Caveman · Ponytail · RTK

Plugin locale che gestisce come uno solo il lavoro finora sparso:
`extensions/modes.py` (ex `config/.a0lite/extensions/modes.py`) inietta nel
system prompt le sezioni `ponytail`, `caveman` e `rtk`.

- On/off: `/plugins off local/lean_modes` / `/plugins on local/lean_modes`, poi `/reload`.
- Dipendenze esterne (non copiate, già installate e condivise): skill
  `ponytail`/`caveman` in `~/.agents/skills/`, binario `rtk` su `PATH`.
- Disinstalla: rimuovi questa cartella (o rimetti `modes.py` in `extensions/`).

[![A0 Lite Plugin](https://api.agent-zero.ai/lite/plugins/badge.svg?repo=Malaga82/a0-lean-modes)](https://www.agent-zero.ai/p/lite/plugins/?repo=Malaga82/a0-lean-modes)
