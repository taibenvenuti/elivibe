# eliVibe for Claude Code

eliVibe explains how the pieces of a technical handoff fit together, why they matter, and what the available evidence leaves open. It preserves the original handoff and does not verify the work independently.

- `/elivibe:explain` explains the latest technical handoff.
- `/elivibe:more` goes deeper using the preceding eliVibe explanation and its original handoff.
- `/elivibe help`, `/elivibe settings`, and `/elivibe status` show usage, open session settings, and report current preferences. In the terminal settings pane, use the displayed number to choose a value, then `s` to save or Escape to cancel.
- `/elivibe mode <off|manual|light|full>` and `/elivibe depth <auto|brief|detailed>` set preferences for the current session.

The unnamespaced `/elivibe` controls require a compatible Claude Code runtime and native host policy admission. Installing the plugin does not grant that approval. In a session where the host does not admit the controls, use the two namespaced skills explicitly if the host makes them available.

The admitted mod restores preferences on same-session resume. A native fork starts independently: retained transcript text is not proof of an inherited report identity. Without an eligible source, the mod refuses a source-dependent explanation rather than guessing. Its tool restrictions cover intercepted calls on the explicit turn, not ordinary coding or provider-side actions. Without the mod, the skill's no-tool instruction is guidance only. In v2.0.0 the packaged command was `/elivibe:elivibe`; standalone invocation is unchanged.

Copyright (c) 2026 Tai Benvenuti. Licensed under [GPL-3.0-only](LICENSE).
