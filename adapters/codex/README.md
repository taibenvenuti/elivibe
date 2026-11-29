# eliVibe for Codex

eliVibe explains how the pieces of a technical handoff fit together, why they matter, and what the available evidence leaves open. It preserves the original handoff and does not verify the work independently.

This is the development Git plugin. Use the exact reviewed source checkout for candidate installation. The [published v2.0.0 instructions](https://github.com/taibenvenuti/elivibe/blob/v2.0.0/docs/installation.md#codex) install a different plugin command.

- `$elivibe:explain [question]` asks about the technical handoff in view, or about the concept you name.
- `$elivibe:more` asks for a deeper explanation using the preceding explanation and its original handoff if both are clear. If either is missing or ambiguous, supply the relevant excerpt.

Both are explicit prompt-only skills. Source selection is conversational guidance, not a native message binding. Codex handles the request as an ordinary turn. No hooks, automatic modes, persistent preferences, deterministic local controls or enforced tool veto. In v2.0.0 the packaged invocation was `$elivibe:elivibe`; the standalone skill name is unchanged.

Copyright (c) 2026 Tai Benvenuti. Licensed under [GPL-3.0-only](LICENSE).
