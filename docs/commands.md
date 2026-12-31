# eliVibe commands

Use the row for the installed route. The [capability matrix](parity.md#current-feature-matrix) distinguishes native behavior from instructions to the model.

| Route | Explain |
|---|---|
| OMP plugin | `/elivibe` or `/elivibe <question>`; settings and `more` below. |
| OMP skill | `/skill:elivibe`, when host skill commands are enabled; no plugin controls or veto through this entry point. |
| Codex CLI marketplace | `$elivibe:explain [question]`; `$elivibe:more [focus]` deepens a prior explanation. |
| Claude Code CLI marketplace | `/elivibe:explain [question]` and `/elivibe:more`; local `/elivibe` controls and native source binding require Mod admission. |
| Codex CLI / Claude Code CLI standalone skill | `$elivibe [question]` / `/elivibe [question]`. |
| Pi terminal | `/skill:elivibe [question]`; `/elivibe-status` shows local help without a model call. |

For the standalone skill, OMP skill entry point or Pi skill, name the handoff or paste the relevant non-sensitive excerpt if it is unclear. Ask deeper questions in ordinary chat; these entry points have no dedicated `more`, persistent settings or eliVibe-enforced tool veto.

## OMP commands

| In OMP | What it does |
|---|---|
| `/elivibe` | Ask for a distinct explanation of the latest applicable handoff. Default mode is **Manual**: nothing is added automatically. |
| `/elivibe Why isn't a passing checksum enough?` | Ask a specific question. `/elivibe explain` and `/elivibe explain <question>` also work; use the latter if the question starts with a command word. |
| `/elivibe more` | Go deeper on the latest applicable eliVibe explanation. Its original handoff must still be available. If it isn't, supply the relevant non-sensitive facts in a self-contained `/elivibe explain <question>` and follow up in the same conversation. |
| `/elivibe evaluate` | Unreleased OMP source prototype: start an optional one-question exam from the latest retained technical handoff. |
| `/elivibe evaluate <answer>` | Submit your own answer to the current question. The question and original handoff must both still be reliably bound. |
| `/elivibe light` | For later tasks on this session branch, teach only when a meaningful gap warrants it. |
| `/elivibe full` | For later tasks on this session branch, explain meaningful technical handoffs after the ordinary report. |
| `/elivibe manual` or `/elivibe off` | Disable automatic explanations. Explicit commands still work in both modes (and in Light and Full). `/elivibe mode <mode>` is an equivalent setter. |
| `/elivibe depth auto`, `brief`, or `detailed` | Fit the explanation to the task, focus on the key distinction, or show connected concepts and consequences. `adaptive` is an alias for `auto`, the default. |
| `/elivibe status` or `/elivibe help` | Inspect settings or command usage without asking the model. |
| `/elivibe settings` | Open the terminal mode/depth picker. Cancel to leave settings unchanged. If the picker is unavailable, use the text commands shown instead. |

The unreleased exam prototype is OMP-native only; no `/elivibe:evaluate` or `$elivibe:evaluate` packaged action is provided on Claude Code or Codex. The question turn requests no answer key, hints or score. Submit an answer explicitly with `/elivibe evaluate <answer>`; another ordinary conversation turn abandons the current question. Each attempt assesses demonstrated understanding of one question, not improvement, retention, or independent verification. The active model supplies the question and assessment, so their content and quality are guidance, not deterministic grading. The existing OMP explicit-turn tool veto and source proof apply; unavailable or unconfirmed context is refused. No separate learner profile or score store is created. Start a fresh question when ready.

Manual and Off control automatic explanations within the active plugin; they do not disable or uninstall it. To remove its commands from new sessions, [disable or uninstall the OMP plugin](installation.md#omp-plugin).

In v3.1.1 on OMP, `/elivibe more` refuses if a source-bound Codex WebSocket explanation finished on a chained continuation after a blocked tool call. Ask a focused follow-up, or [switch OMP to SSE and run a fresh explanation](integration.md#omp-codex-websocket-and-more). Changing transport does not make the earlier answer eligible.

Light and Full add instructions to ordinary turns, not a separate judgment or model request. Your selected depth applies in both modes. An explicit explanation or `more` is another ordinary turn using the active OMP model and conversation; it can include more context than the report alone. Say “skip eliVibe for this reply” or ask for an exact output format to keep that reply free of a supplement. The report is the source account; eliVibe does not approve actions or independently verify conclusions.

<a id="unreleased-cli-actions"></a>

## Codex and Claude Code marketplace actions

v3.0.0 replaces the packaged `$elivibe:elivibe` and `/elivibe:elivibe` names from v2.0.0; neither old name is an alias. OMP and standalone names are unchanged. See [migration and rollback](installation.md#migrate-from-v200).

In OMP and the admitted Claude Mod, `more` after a separately identified explanation can deepen that interpretation against its own source. After an eligible automatic answer, it can deepen the **whole answer**, even if no lesson was generated. A heading in the report does not identify a lesson or end the evidence; later caveats still count. See the [historical correction record](review-corrections.md) for the difference from the earlier implementation.

### Codex CLI

- `$elivibe:explain [question]` explains the named or clearly applicable handoff. With no handoff, ask a self-contained conceptual question or paste the relevant excerpt.
- `$elivibe:more [focus]` asks for a deeper explanation using the previous eliVibe lesson **and its original handoff**, not the most recent unrelated reply. If the pairing is unclear, name or paste the two relevant excerpts. This is guidance in an ordinary Codex turn, not native source binding or local refusal.
- Ordinary follow-ups work without choosing the skill again. Request brief or detailed treatment in the question; there are no persistent eliVibe modes, local settings or scoped native veto. The terminal `$` picker exposes the action names; a typed or quoted token is not proof of native selection.

### Claude Code CLI

The native behavior below requires the Mod. Without it, exposed `/elivibe:explain` and `/elivibe:more` actions are prompt guidance only: name or paste the relevant non-sensitive source if it is unclear.

- `/elivibe:explain` selects a retained native handoff. Use `/elivibe:explain --handoff Why does this check matter?` to focus on that identified report and keep the pair eligible for `more`.
- `/elivibe:explain QUESTION` can discuss a handoff, a pasted excerpt, or a source-free concept; the adapter cannot certify which source a free-form question meant. `/elivibe:explain source: The checksum matched. No restore was tested.` explicitly selects text you supplied, even if another handoff is visible. Neither form gives that excerpt an assistant-message identity. Ask the next question in ordinary conversation, or provide the excerpt again.
- `/elivibe:more` requires an eligible native source; it doesn't inherit one on a fresh fork. If refused, paste non-sensitive text with `/elivibe:explain`. Keep it plain text: because `@`-prefixed terms can be file mentions, the admitted path may also refuse technical identifiers such as `@scope/package`. Spell it as “package under scope” rather than adding an attachment.
- With the Mod active, `/elivibe mode manual|off|light|full` (or `/elivibe <mode>`), `/elivibe depth auto|brief|detailed`, and `/elivibe settings` change preferences from the **terminal composer**. The settings pane has Save and Escape; if it cannot be placed, use the text commands. `/elivibe status` and `/elivibe help` are local read-only controls; the SDK can use them but cannot mutate preferences. Light/Full automatic teaching applies to eligible composer requests, not SDK work.
- Explicit requests run in the working conversation and remain available in Manual and Off. Same-session resume retains native settings; a fork starts at Manual/Auto and does not bind inherited reports. If host policy disables hooks, the prompt actions can still be present, but the local controls, binding, automatic teaching and native veto are unavailable.
