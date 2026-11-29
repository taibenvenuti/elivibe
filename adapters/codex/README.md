# eliVibe for Codex

eliVibe explains how the pieces of a technical handoff fit together, why they matter, and what the available evidence leaves open. It preserves the original handoff and does not verify the work independently.

These instructions target v3.0.0. Once the GitHub tag is public, install from your shell:

```sh
codex plugin marketplace add taibenvenuti/elivibe@v3.0.0 &&
  codex plugin add elivibe@elivibe
```

Start a fresh session and use the `$` picker to select **explain** or **more** from eliVibe. See [installation and rollback](https://github.com/taibenvenuti/elivibe/blob/v3.0.0/docs/installation.md#codex-plugin), [capabilities by host](https://github.com/taibenvenuti/elivibe/blob/v3.0.0/docs/parity.md#current-feature-matrix), and [what reaches the model](https://github.com/taibenvenuti/elivibe/blob/v3.0.0/docs/privacy.md). Until the tag is public, use the [published v2.0.0 instructions](https://github.com/taibenvenuti/elivibe/blob/v2.0.0/docs/installation.md#codex).

- `$elivibe:explain [question]` asks about the technical handoff in view, or about the concept you name.
- `$elivibe:more` asks for a deeper explanation using the preceding explanation and its original handoff if both are clear. If either is missing or ambiguous, supply the relevant non-sensitive excerpts.

Both are explicit prompt-only skills. Source selection is conversational guidance, not a native message binding. Codex handles each request as an ordinary turn, keeping the explanation inline. There are no hooks, automatic modes, persistent preferences, deterministic local controls or enforced tool veto. In v2.0.0 the packaged invocation was `$elivibe:elivibe`; replace it in saved prompts and shortcuts. The standalone skill name is unchanged.

Copyright (c) 2026 Tai Benvenuti. Licensed under [GPL-3.0-only](LICENSE).
