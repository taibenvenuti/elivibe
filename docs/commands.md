# eliVibe commands

Use the row for the installed route. The [capability matrix](parity.md#current-feature-matrix) distinguishes native behavior from instructions to the model.

| Published v2.0.0 route | Explain |
|---|---|
| OMP plugin | `/elivibe` or `/elivibe <question>`; settings and `more` below. |
| OMP skill | `/skill:elivibe`, when host skill commands are enabled; no plugin controls or veto through this entry point. |
| Codex CLI marketplace / standalone skill | `$elivibe:elivibe [question]` / `$elivibe [question]`. |
| Claude Code CLI marketplace / standalone skill | `/elivibe:elivibe [question]` / `/elivibe [question]`. |

For a published skill-only route, name the handoff or paste the relevant non-sensitive excerpt if it is unclear. Ask any deeper question in ordinary chat; there is no dedicated `more`, persistent setting or eliVibe-enforced tool veto.

## OMP commands

| In OMP | What it does |
|---|---|
| `/elivibe` | Ask for a distinct explanation of the latest applicable handoff. Default mode is **Manual**: nothing is added automatically. |
| `/elivibe Why isn't a passing checksum enough?` | Ask a specific question. `/elivibe explain` and `/elivibe explain <question>` also work; use the latter if the question starts with a command word. |
| `/elivibe more` | Go deeper on the latest applicable eliVibe explanation. Its original handoff must still be available. If it isn't, supply the relevant non-sensitive facts in a self-contained `/elivibe explain <question>` and follow up in the same conversation. |
| `/elivibe light` | For later tasks on this session branch, teach only when a meaningful gap warrants it. |
| `/elivibe full` | For later tasks on this session branch, explain meaningful technical handoffs after the ordinary report. |
| `/elivibe manual` or `/elivibe off` | Disable automatic explanations. Explicit commands still work in both modes (and in Light and Full). `/elivibe mode <mode>` is an equivalent setter. |
| `/elivibe depth auto`, `brief`, or `detailed` | Fit the explanation to the task, focus on the key distinction, or show connected concepts and consequences. `adaptive` is an alias for `auto`, the default. |
| `/elivibe status` or `/elivibe help` | Inspect settings or command usage without asking the model. |
| `/elivibe settings` | Open the terminal mode/depth picker. Cancel to leave settings unchanged. If the picker is unavailable, use the text commands shown instead. |

Manual and Off control automatic explanations within the active plugin; they do not disable or uninstall it. To remove its commands from new sessions, [disable or uninstall the OMP plugin](installation.md#omp-plugin).

Light and Full add instructions to ordinary turns, not a separate judgment or model request. Your selected depth applies in both modes. An explicit explanation or `more` is another ordinary turn using the active OMP model and conversation; it can include more context than the report alone. Say “skip eliVibe for this reply” or ask for an exact output format to keep that reply free of a supplement. The report is the source account; eliVibe does not approve actions or independently verify conclusions.

## Unreleased CLI actions

These names apply to development packages, not v2.0.0. OMP's names stay the same.

### Codex CLI

- `$elivibe:explain [question]` explains the named or clearly applicable handoff. With no handoff, ask a self-contained conceptual question or paste the relevant excerpt.
- `$elivibe:more [focus]` asks for a deeper explanation using the previous eliVibe lesson **and its original handoff**, not the most recent unrelated reply. If the pairing is unclear, name or paste the two relevant excerpts. This is guidance in an ordinary Codex turn, not native source binding or local refusal.
- Ordinary follow-ups work without choosing the skill again. Request brief or detailed treatment in the question; there are no persistent eliVibe modes, local settings or scoped native veto. The terminal `$` picker exposes the action names; a typed or quoted token is not proof of native selection.

### Claude Code CLI

- `/elivibe:explain [question]` explains an available handoff or answers a self-contained question. `/elivibe:more` deepens the preceding applicable explanation against its original handoff. With the Mod active, missing source identity can cause a local refusal even if some text still appears in the transcript. Paste the relevant non-sensitive text with `/elivibe:explain` instead; don't use `@file` on the admitted explanation path.
- With the Mod active, `/elivibe mode manual|off|light|full` (or `/elivibe <mode>`), `/elivibe depth auto|brief|detailed`, and `/elivibe settings` change preferences from the **terminal composer**. The settings pane has Save and Escape; if it cannot be placed, use the text commands. `/elivibe status` and `/elivibe help` are local read-only controls; the SDK can use them but cannot mutate preferences. Light/Full automatic teaching applies to eligible composer requests, not SDK work.
- Explicit requests run in the working conversation and remain available in Manual and Off. Same-session resume retains native settings; a fork starts at Manual/Auto and does not bind inherited reports. If host policy disables hooks, the prompt actions can still be present, but the local controls, binding, automatic teaching and native veto are unavailable.
