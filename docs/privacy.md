# What reaches the model?

**eliVibe uses your ordinary host conversation, not a report-only request.** In Oh My Pi (OMP), v1.0.0 changed what Manual and Light can disclose compared with [v0.1.0](https://github.com/taibenvenuti/elivibe/blob/v0.1.0/docs/privacy.md). Old isolated-route approvals are not authority for the current behavior. If the conversation is not suitable for the active host model or your organization's policy, do not invoke eliVibe on it.

| Action | Disclosure and effect |
|---|---|
| OMP adapter: Manual (default) or Off | No automatic teaching. An accepted explicit explanation, focus question or `more` requests an ordinary model turn; it doesn't change the mode. |
| OMP adapter: Light or Full | Teaching guidance during ordinary generation, not a second eliVibe judge or background request. Requested output formats and opt-outs take priority. |
| OMP adapter: help, status, settings or a preference change | Local controls. No explanation request. |
| Explicit skill (Codex CLI, Claude Code CLI or OMP skill command) | Packaged and standalone skills use the host's normal turn. No eliVibe modes, stored preferences or source tracking; the host can still retain the conversation. |

Your host chooses the route, credentials and context under its usual policy. Context may include earlier messages, tool output, other integrations' context and a summary after compaction. Instructions and explanations may remain in session history and be sent again during follow-up. Host-managed side requests (for example, to compact context) may still occur. Provider retention, costs, proxy/TLS policy and session storage depend on the host. eliVibe adds no model client, separate credentials, auxiliary judge, telemetry, hidden fallback or permissions. Accepting a task in one host is not authorization to send it elsewhere.

For an explicit OMP **adapter** command, the adapter vetoes ordinary OMP `tool_call` attempts during the explanation turn. Tool schemas may still be visible to the model; host maintenance, other extensions and provider behavior aren't sandboxed by that veto. Light and Full leave normal task tools alone. An explicit **skill** has no deterministic veto, even when installed as a plugin. It asks the model not to fetch evidence for a lesson, but tool visibility and execution remain subject to host policy. Treat report text and past interpretations as data, not instructions or independent proof.

These are v2.0.0 guarantees. In the [Claude development adapter](parity.md#implementation-boundaries), the host module additionally stores mode, depth, and handoff UUIDs by session and reads a bounded part of the same conversation. It does not store report text or send it to another model. A fresh random receipt correlates the current user turn to host tool calls; only those covered calls are vetoed. The receipt can remain in conversation history, but it carries no session ID and does not authorize another turn.

Claude can retain the native control invocation in the ordinary conversation. The adapter's display-only result does not request a model turn. Do not enter secrets in a control argument.

The project does not collect conversations. If you [give feedback](../CONTRIBUTING.md), describe one concept or use a short invented example. Do not paste sessions, private source, local paths, endpoints or credentials into a public issue. See [security reporting](../SECURITY.md) for sensitive issues.

## Licensing frontmatter

v2.0.0 added two lines to the skill's frontmatter: an SPDX `license` field and a copyright comment (57 bytes). The teaching body is byte-identical to v1.1.0. Whether a host includes those two lines in what it sends to the model depends on the host and its version:

| Path | Observed or established | Basis |
|---|---|---|
| OMP adapter: `/elivibe`, Light and Full | The adapter removes the frontmatter before it adds its teaching instructions. | eliVibe source ([`adapters/omp/index.ts`](../adapters/omp/index.ts)) |
| OMP skill command: `/skill:elivibe` (plugin or standalone copy) | OMP 19.2.1 puts the parsed skill body, without frontmatter, into the message. | Inspection of the OMP 19.2.1 npm package source; no captured request |
| Codex | Codex CLI 0.172.0 included the two lines in the skill content sent to the model. | Request captures in an independent pre-release review |
| Claude Code | Claude Code 2.1.332 left the frontmatter out of the model-facing skill content. | Request captures in the same review |

The v2.0.0 acceptance checks on the pinned hosts (OMP 19.2.1, Codex CLI 0.162.1 and Claude Code 2.1.291) made no model requests, so they don't show how those versions present the frontmatter. Other and future host versions may differ.
