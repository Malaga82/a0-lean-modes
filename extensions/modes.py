"""Default modes: ponytail (full), caveman (full) and rtk on in every session, until the user turns them off.

A0 Lite has no Claude Code hooks to activate the skills at session start, so the activation rides in
the system prompt as sections that point at the skills: the model reads each skill once and follows
it. "Full" for caveman is the legacy name of the `caveman` skill itself (ultra is `ultracave`).
"""

from core.extensions import Call, after


@after("extensions.agent.sections", order=2)
def prompt(call: Call) -> None:
    call.result["ponytail"] = (
        "Ponytail full is on by default: follow the `ponytail` skill at its full level "
        "(smallest complete change; name what was skipped and any risk). It stays on until the user "
        "says \"stop ponytail\" or \"normal mode\", or `/ponytail off`; `/ponytail lite` and "
        "`/ponytail ultra` switch level."
    )
    call.result["caveman"] = (
        "Caveman full is on by default: follow the `caveman` skill (full is that skill, not "
        "`ultracave` or `megacave`), in the user's language. It stays on until the user says "
        "\"stop caveman\" or \"normal mode\"; `/caveman ultra` and `/caveman wenyan` switch mode, "
        "`/caveman status` reports `Caveman mode: caveman (not tracked by this host)`. "
        "With ponytail also on, keep its skipped/risk lines short and terse; full sentences only "
        "where the caveman skill requires them (security warnings, irreversible actions, questions "
        "to the user, text persisted outside the chat)."
    )
    call.result["rtk"] = (
        "RTK is on by default: run terminal commands through `rtk` so output is condensed before "
        "reaching context. For a simple command, when unsure use `rtk rewrite -- <cmd>` and run its "
        "rewrite (exit 0/3); if it prints nothing (exit 1) run the command unchanged. Prefer native "
        "wrappers for supported tools (`rtk ls|read|git|grep|rg|find|...`). For stateless shell "
        "strings use `rtk run -c '<cmd>'`; never wrap stateful/interactive persistent-shell steps "
        "(cd/export/session state) in a subshell. If rtk output is unusable (empty despite expected "
        "output, garbled, contradicting its exit code) re-run as `rtk bypass <cmd>`. It stays on "
        "until the user says \"stop rtk\" or \"normal mode\"."
    )
