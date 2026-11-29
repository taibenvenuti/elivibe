# eliVibe

**Build with AI. Understand what you build.** eliVibe is an open-source learning companion for AI coding agents. It explains how the parts fit together, why a change matters, and what the available evidence does not establish. It leaves the original report intact and does not verify the work.

`elivibe/SKILL.md` is the canonical standalone skill. Use the skill explicitly after a technical handoff. The host handles the explanation as an ordinary turn using its normal processing and settings; the standalone skill does not enforce tool isolation.

The [v2.0.0 tag](https://github.com/taibenvenuti/elivibe/tree/v2.0.0/skills) also used this directory as the native Codex and Claude Code plugin root. Those tagged plugins used `$elivibe:elivibe` and `/elivibe:elivibe`, respectively.

See the published v2.0.0 [quickstart](https://github.com/taibenvenuti/elivibe/blob/v2.0.0/README.md#try-it), [standalone installation guide](https://github.com/taibenvenuti/elivibe/blob/v2.0.0/docs/installation.md#standalone-skill), and [privacy notes](https://github.com/taibenvenuti/elivibe/blob/v2.0.0/docs/privacy.md). For development, use `docs/installation.md` from the exact reviewed source checkout instead of mixing tagged and candidate files.

Copyright (c) 2026 Tai Benvenuti. This copy and releases from v2.0.0 are [GPL-3.0-only](LICENSE). The v0.1.0, v1.0.0, and v1.1.0 releases remain MIT-licensed.
