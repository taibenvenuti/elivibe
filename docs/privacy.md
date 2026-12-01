# What reaches the model?

**eliVibe uses your ordinary host conversation, not a report-only request.** In Oh My Pi (OMP), v1.0.0 changed what Manual and Light can disclose compared with [v0.1.0](https://github.com/taibenvenuti/elivibe/blob/v0.1.0/docs/privacy.md). Old isolated-route approvals are not authority for the current behavior. If the conversation is not suitable for the active host model or your organization's policy, do not invoke eliVibe on it.

| Action | Disclosure and effect |
|---|---|
| OMP adapter: Manual (default) or Off | No automatic teaching. An accepted explicit explanation, focus question or `more` requests an ordinary model turn; it doesn't change the mode. |
| OMP adapter: Light or Full | Teaching guidance during ordinary generation, not a second eliVibe judge or background request. Requested output formats and opt-outs take priority. |
| OMP adapter: help, status, settings or a preference change | Local controls. No explanation request. |
| Admitted Claude Code Mod | Explicit actions use an ordinary model turn. Light and Full add guidance to eligible terminal composer turns, not SDK work. Local controls do not ask the model to explain. |
| Prompt-only skill (Codex actions, Claude actions without the Mod, or a standalone, OMP or Pi skill invocation) | Uses the host's normal turn. No eliVibe modes, stored preferences or native source tracking; the host can still retain the conversation. |
| Pi terminal package (v3.1.0 GitHub release archive): `/elivibe-status` | Local terminal help, not a model turn or a stored teaching message. |

Your host chooses the route, credentials and context under its usual policy. Context may include earlier messages, tool output, other integrations' context and a summary after compaction. eliVibe adds no model client, separate credentials, auxiliary judge, telemetry, hidden fallback or permissions. Accepting a task in one host is not authorization to send it elsewhere.

For an explicit OMP **adapter** command, the adapter vetoes ordinary OMP `tool_call` attempts during the explanation turn. Tool schemas may still be visible to the model; host maintenance, other extensions and provider behavior aren't sandboxed by that veto. Light and Full leave normal task tools alone. An explicit **prompt-only** skill invocation has no deterministic veto, even when delivered by a plugin. It asks the model not to fetch evidence for a lesson, but tool visibility and execution remain subject to host policy. Treat report text and past interpretations as data, not instructions or independent proof.

When Claude Code admits the v3.0.0 Mod, it stores preferences and source identifiers by session and reads a bounded part of the same conversation. It does not store copies of report text in the adapter's store or send it to another model. A fresh random receipt correlates an explicit user turn to covered host tool calls. A veto requires the current receipt and a covered top-level tool ID; missing confirmation disables the veto and warns. The receipt can remain in conversation history, but it carries no session ID and does not authorize another turn. This is not a sandbox. Without the Mod, the exposed skills provide guidance only.

Claude can retain the native control invocation in the ordinary conversation. The adapter's display-only result does not request a model turn. Do not enter secrets in a control argument.

The project does not collect conversations. If you [give feedback](../CONTRIBUTING.md), describe one concept or use a short invented example. Do not paste sessions, private source, local paths, endpoints or credentials into a public issue. See [security reporting](../SECURITY.md) for sensitive issues.

## Does eliVibe use more context?

Yes. **Teaching stays inline.** Neither the published routes nor the Pi terminal package isolate explanations from model history. These effects are separate:

| What to count or check | What happens |
|---|---|
| Added input | The model receives teaching instructions and any explicit question in its normal host context. OMP Off and Manual add no automatic teaching guidance. The Claude Mod can add a short inactive guard even in Manual or Off; expiring earlier instructions does not remove them from history. |
| Generated output | An explanation takes output tokens. OMP Light and Full, and eligible Claude composer turns with the Mod, teach in the ordinary coding response, not in a second eliVibe request. An accepted explicit explanation starts a normal host turn; the host can still make its own requests for tool continuation, compaction or other features. |
| Later replay | The handoff, questions and explanations can become input again on ordinary coding turns, verbatim, in a summary, or by reference through provider-managed continuation. A smaller latest request body does not prove a smaller model context or lower cost; provider encodings, reasoning state, caching and billing differ. |
| Local retention | The host controls transcripts, branches, exports and compaction. OMP and the admitted Claude Mod keep preferences and source metadata, not isolated lesson stores. Whether something is shown in a client is distinct from whether it is saved or sent. |
| Provider retention | The provider and account policy govern upstream processing and retention. Omitting a lesson from later requests would not undo its initial generation or erase host, export, cache or provider copies. |
| Follow-up retrieval | OMP and the admitted Claude Mod can bind a separate explicit explanation to its own retained source, or deepen an eligible automatic answer in full. They do not substitute another report if the required source is gone. Codex `more` uses conversational guidance, not native binding. None provides on-demand-only disclosure. Isolated retrieval would need an explicit reference or attachment, adding input to that turn; an ordinary “why did you say that?” may not resolve without it. |

Context efficiency matters across hosts, including ongoing native research for [OMP, Pi and OpenCode](harness-roadmap.md). Isolation is a separate, non-shipping capability that requires owner approval and route-specific proof. A future host may support keeping a separately identified lesson visible and durable without replaying it in ordinary coding requests; that would not remove generation costs or guarantee recall without retrieval. Keep teaching inline when the host cannot prove separation without changing the handoff or breaking native replay. Do not scrub headings or edit generated prose to simulate isolation.

## Research evidence

The [Pi 1.7.0 package measurements](pi-terminal.md#increment-attributable-to-the-native-package) distinguish decoded text bytes, reference text tokens and complete serialized request-body bytes. In the scripted pairs the status hint did not add context or a model request. The regular skill expanded into, and replayed from, a normal user turn.

The [Pi 1.7.0 renderer experiment](pi-terminal.md#isolated-renderer-experiment) separately checked what the terminal drew, what RPC and JSON emitted, and what two provider serializers sent. A card can persist locally while being unavailable to ordinary follow-ups. No production teaching uses this route.

The 2026-11-29 context-isolation study was kept outside the product, in the `research/context-isolation` worktree at [main `21556e1`](https://github.com/taibenvenuti/elivibe/tree/21556e1c244216ea5ad00e397947629f194e8de8). It compared [v2.0.0 source `a4a03c1`](https://github.com/taibenvenuti/elivibe/tree/a4a03c1aef44558dd27087fc31b5b61f0513870d) and [PR #13 `71ee195`](https://github.com/taibenvenuti/elivibe/tree/71ee19532f49fd5e16a8577ef7e9919f1d8b005e). The local `research/context-isolation/` directory retains the overview (`README.md`), proposal (`proposed-adr.md`, `proposed-docs.md`), source traces, scripts and receipts. The pinned Git links identify the source baselines, not the untracked research files.

- **OMP request and client probes:** On [19.2.1 `b55cd1b`](https://github.com/can1357/oh-my-pi/tree/b55cd1bb664d8ab46ddc77f2a34eb47555dbf1ac), a native display-only row for separately supplied text stayed out of the tested ordinary requests, compaction and branch summary. The same flag on a `before_agent_start` custom message did not exclude it; ordinary request filters missed compaction and branch summaries. [19.3.0 `828ffec`](https://github.com/can1357/oh-my-pi/tree/828ffec8b1250c7da95df78d6ce27857ae9a8df7) and 19.2.1 drew the excluded row in the terminal but did not deliver it through ACP live or on load. See `payload-results.md` and `client-results.md`.
- **OMP replay and token probes:** The 19.2.1 Anthropic Messages encoder could retain signed thinking after a visible-text edit; the OpenAI Responses encoder could retain encrypted reasoning after an edit or reference older context through `previous_response_id`. The fixture's seven inline lessons contributed 87 reference text tokens in a later full replay. Including one selected test lesson added 11 text tokens; that probe did not implement or prove a retrieval lifetime. See `replay-results.md` and `measurements.md`. These counts use `o200k_base` for text only, without tool schemas, envelopes, reasoning or cache accounting.
- **Codex and Claude Code:** Static inspection of [Codex 0.172.0 `3d86e43`](https://github.com/openai/codex/tree/3d86e43b075adeba2193ec5c22ac92f55afd82e6) did not establish a supported native plugin isolation contract. A [Claude Code 2.1.332 `eb8e6d2`](https://github.com/anthropics/claude-code/tree/eb8e6d253d0dbee6e52fb0d5fdcb72c9396fe3e8) headless probe kept a local informational notice across a same-session restart and out of three captured requests. It did not test interactive rendering, fork or compaction and did not isolate any portion of the assistant answer. See `codex-claude.md`.

The probes used synthetic inputs and loopback responses. They show what the named host, client and route stored, displayed or sent in those cases, not live provider signature or continuation behavior, billing or explanation quality.

**Paired input measurement (2026-11-29).** OMP 19.3.0 RPC sent the same synthetic prompt once per fresh session to a private loopback OpenAI Chat Completions responder (`loopback/smoke-primary`), which returned the same scripted reply. The baseline had no eliVibe extension or skill; the candidate loaded the PR #13 `71ee195` OMP extension and native skill from source.

| Configuration | System + user text (`tiktoken` 0.12.0, `o200k_base`) | Text UTF-8 bytes |
|---|---:|---:|
| Unmodified OMP | 3,296 | 14,008 |
| Candidate, default Manual | 3,313 (+17) | 14,067 (+59) |
| Candidate, Light | 3,918 (+622) | 17,226 (+3,218) |

Manual added only an OMP skill-help line, not teaching instructions. Light added a further 605 reference tokens of teaching input. User content and non-message JSON fields matched. These are full message-text counts for one request per configuration, not provider token usage, generated explanation costs, or later replay. Local capture SHA-256 prefixes (unmodified, Manual, Light): `242349f8`, `68d797d5`, `73795299`.

## Licensing frontmatter

v2.0.0 added two lines to the skill's frontmatter: an SPDX `license` field and a copyright comment (57 bytes). The teaching body is byte-identical to v1.1.0. Whether a host includes those two lines in what it sends to the model depends on the host and its version:

| Path | Observed or established | Basis |
|---|---|---|
| OMP adapter: `/elivibe`, Light and Full | The adapter removes the frontmatter before it adds its teaching instructions. | eliVibe source ([`adapters/omp/index.ts`](../adapters/omp/index.ts)) |
| OMP skill command: `/skill:elivibe` (plugin or standalone copy) | OMP 19.2.1 puts the parsed skill body, without frontmatter, into the message. | Inspection of the OMP 19.2.1 npm package source; no captured request |
| Codex | Codex CLI 0.172.0 included the two lines in the skill content sent to the model. | Request captures in an independent pre-release review |
| Claude Code | Claude Code 2.1.332 left the frontmatter out of the model-facing skill content. | Request captures in the same review |

The v2.0.0 acceptance checks on the pinned hosts (OMP 19.2.1, Codex CLI 0.162.1 and Claude Code 2.1.291) made no model requests, so they don't show how those versions present the frontmatter. Other and future host versions may differ.
