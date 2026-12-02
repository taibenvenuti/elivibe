# eliVibe

**Build with AI. Understand what you build.** eliVibe is an open-source learning companion for AI coding agents. It explains how the parts fit together, why a change matters, and what the available evidence does not establish. It leaves the original report intact and does not verify the work.

`elivibe/SKILL.md` is the canonical standalone skill. Use the skill explicitly after a technical handoff. The host handles the explanation as an ordinary turn using its normal processing and settings; the standalone skill does not bind a handoff or enforce tool isolation. If the relevant evidence is missing or unclear, supply a short, non-sensitive excerpt.

The [v2.0.0 tag](https://github.com/taibenvenuti/elivibe/tree/v2.0.0/skills) also used this directory as the native Codex and Claude Code plugin root. Those tagged plugins used `$elivibe:elivibe` and `/elivibe:elivibe`, respectively.

For staged v3.1.1, see the [quickstart](https://github.com/taibenvenuti/elivibe/blob/v3.1.1/README.md#try-it), [standalone installation and rollback](https://github.com/taibenvenuti/elivibe/blob/v3.1.1/docs/installation.md#standalone-skill), [capabilities by host](https://github.com/taibenvenuti/elivibe/blob/v3.1.1/docs/parity.md#current-feature-matrix), and [what reaches the model](https://github.com/taibenvenuti/elivibe/blob/v3.1.1/docs/privacy.md). To install the published release now or roll back, use the [v3.1.0 standalone instructions](https://github.com/taibenvenuti/elivibe/blob/v3.1.0/docs/installation.md#standalone-skill). For a rollback to v2.0.0, use its [standalone instructions](https://github.com/taibenvenuti/elivibe/blob/v2.0.0/docs/installation.md#standalone-skill). Install one copy per host.

Copyright (c) 2026 Tai Benvenuti. This copy and releases from v2.0.0 are [GPL-3.0-only](LICENSE). The v0.1.0, v1.0.0, and v1.1.0 releases remain MIT-licensed.
