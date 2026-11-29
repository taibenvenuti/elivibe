# eliVibe for Claude Code

eliVibe explains how the pieces of a technical handoff fit together, why they matter, and what the available evidence leaves open. It preserves the original handoff and does not verify the work independently.

These instructions target v3.0.0. Once the GitHub tag is public, install from your project directory:

```sh
claude plugin marketplace add 'taibenvenuti/elivibe#v3.0.0' --scope local &&
  claude plugin install elivibe@elivibe-marketplace --scope local
```

Start a fresh session in that project. See [installation and rollback](https://github.com/taibenvenuti/elivibe/blob/v3.0.0/docs/installation.md#claude-code-plugin), [capabilities by host](https://github.com/taibenvenuti/elivibe/blob/v3.0.0/docs/parity.md#current-feature-matrix), and [what reaches the model](https://github.com/taibenvenuti/elivibe/blob/v3.0.0/docs/privacy.md). Until the tag is public, use the [published v2.0.0 instructions](https://github.com/taibenvenuti/elivibe/blob/v2.0.0/docs/installation.md#claude-code).

- With the mod admitted, bare `/elivibe:explain` uses the latest intact handoff; `/elivibe:explain --handoff <focus>` focuses on that same handoff.
- For a free-form question or pasted context, use `/elivibe:explain QUESTION`; use `/elivibe:explain source: TEXT` to explicitly replace retained context with the pasted facts. Neither binds a handoff for a later `more`.
- Bare `/elivibe:more` deepens a retained explanation and its original handoff. After an eligible automatic turn it can deepen the whole ordinary reply, not a separately identified eliVibe passage.
- `/elivibe help`, `/elivibe settings`, and `/elivibe status` show usage, open session settings, and report current preferences. In the terminal settings pane, use the displayed number to choose a value, then `s` to save or Escape to cancel.
- `/elivibe mode <off|manual|light|full>` and `/elivibe depth <auto|brief|detailed>` set preferences for the current session.

The unnamespaced `/elivibe` controls require a compatible Claude Code runtime and native host policy admission. Installing the plugin does not grant that approval. Check `/elivibe status` separately from skill discovery. If the host does not admit the mod, use the two namespaced skills explicitly if available; there is no native source binding, veto or automatic teaching on that path. Give a focused question or the relevant excerpts when the source is unclear.

The admitted mod restores preferences on same-session resume. A native fork starts independently: retained transcript text is not proof of an inherited report identity. Without an eligible source, the mod refuses a source-dependent explanation rather than guessing. Its tool restrictions cover intercepted calls on the explicit turn, not ordinary coding or provider-side actions. Teaching stays in the ordinary conversation. In v2.0.0 the packaged command was `/elivibe:elivibe`; replace it in saved prompts and shortcuts. Standalone invocation is unchanged.

Copyright (c) 2026 Tai Benvenuti. Licensed under [GPL-3.0-only](LICENSE).
