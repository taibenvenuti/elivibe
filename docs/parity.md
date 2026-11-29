# Cross-harness parity development ledger

**Status: blocked on native Codex capabilities; no parity release candidate.** The stable product remains [v2.0.0](status.md), GPL-3.0-only. Development is based on `21556e1c244216ea5ad00e397947629f194e8de8` (`main`). Its [hosted product and OMP checks](https://github.com/taibenvenuti/elivibe/actions/runs/46245884270) succeeded before this work. v1.1.0 and v2.0.0 evidence and published files are unchanged.

## Host investigation

| Capability | Codex CLI 0.172.0 | Claude Code 2.1.332 |
|---|---|---|
| Install and admission | A disposable marketplace hook fixture installed and initially showed untrusted; native `hooks/list` → `config/batchWrite` → reload trusted the reviewed fixture IDs/hashes. No bypass or production configuration changes. | `--plugin-dir` loaded a JS module from `hooks/hooks.json`, including a relative import. Normal workspace, plugin, organization and hook policies still govern admission. Local package installation and interactive admission are separate checks. |
| Native command identity | [Structured `skill` input](https://github.com/openai/codex/blob/rust-v0.172.0/codex-rs/app-server-protocol/schema/typescript/v2/UserInput.ts#L11) works, but [the prompt hook projects only text](https://github.com/openai/codex/blob/rust-v0.172.0/codex-rs/core/src/hook_runtime.rs#L709-L743). In loopback, structured+text and raw text had identical hook input fields. A skill-only input had an empty `prompt`; raw qualified text could load the skill even inside a quote. | `prompt.submit` exposes host-stamped `command` and `origin`; a programmatic `asUser:true` submission still had plugin origin. Classic `UserPromptExpansion` reports command provenance, not human origin. An exact registered local command reaches `command.run`. |
| Local settings/status/help | [Hook blocking](https://github.com/openai/codex/blob/rust-v0.172.0/codex-rs/core/src/session/turn.rs#L1155-L1194) produced stop/warning events and no assistant response. There is no plugin local command registration; the plugin `commands` compatibility path [migrates prompt commands into skills](https://github.com/openai/codex/blob/rust-v0.172.0/codex-rs/core-plugins/src/command_migration/plugin.rs). A hook veto is not guaranteed pre-compaction. | A mod returned display-only text via `command.run`, with zero model calls and no text in later model history. Native command specs reject `:`; namespaced skills are separate. `$.ui.ask` is a terminal selector, not a model request; the actual composer picker needs acceptance. Classic hook drop returns a host blocking notice, not this command output. |
| Same-turn automatic policy | `UserPromptSubmit.additionalContext` arrived in the first ordinary request and was still present in later history. [PreModelRequest](https://github.com/openai/codex/blob/rust-v0.172.0/codex-rs/hooks/src/events/model_request.rs#L112-L140) observes requests; it cannot rewrite the prompt or recover skill admission. | `env_info_simple` plus cache refresh after a **local** change passed a Light → Full → Off system-payload fixture, without persisting teaching paragraphs in messages. Invalidation immediately before a request or at `turn.start` was one request late; rewriting `prompt.attachment` persisted its output. The adapter therefore uses a session-mode system section that applies only with a fresh eligible user marker on the current main turn. |
| Tool veto | `PreToolUse` can deny a covered Bash call using `session_id` and `turn_id` (verified fixture marker did not get written); the next ordinary call ran. No reliable native explanation admission to bind to this turn. `PreToolUse` is not a global sandbox. | A native nonce matched only the current API-form user row; tool IDs from `turn.step` joined to `tool.call`. Explicit Reads were denied; the next ordinary Reads ran. Skill-scoped classic hooks remained active on that ordinary turn and are not used. The mod gate is limited to covered host tool calls; provider-side/other non-intercepted actions are not controlled. |
| Completion, interruption, resume | Pinned [schemas](https://github.com/openai/codex/tree/rust-v0.172.0/codex-rs/hooks/schema/generated) include Stop and Interrupt turn IDs, session startup/resume/clear/compact/fork, and compaction events. No hard source identity from those fields alone. | `turn.complete` supplied the matching ID and aborted reason after a native SDK interrupt. Ordinary tools worked afterward, even with the cancelled receipt in earlier history. A bounded transcript read supplied a completed assistant UUID. Full composer, resume and compaction checks remain distinct. |

Official references: [OpenAI hooks](https://learn.chatgpt.com/docs/hooks), [plugin packaging](https://developers.openai.com/plugins/build/plugins), [directory submission](https://developers.openai.com/plugins/deploy/submission); [Anthropic hooks](https://code.claude.com/docs/en/hooks), [mods](https://code.claude.com/docs/en/plugins/mods/overview), [pinned mod types](https://github.com/anthropics/claude-code/blob/v2.1.332/mods/types/claude-code.d.ts). The pins match the installed stable releases in this investigation, not every other host version. OpenAI's public directory excludes lifecycle hooks. A GitHub-installed extension and a directory-compatible prompt-only package are different claims; no submission was made.

## Implementation boundaries

- [ADR 0007](../design/adr/0007-equivalent-host-integrations.md) changes the target, not the released support claims. One canonical teaching methodology at [`skills/elivibe/SKILL.md`](../skills/elivibe/SKILL.md); generated `explain`/`more` resources live in the narrow native host roots. The standalone skill keeps its name.
- **OMP:** `/elivibe [question]`, `/elivibe more`, `/elivibe mode …`, `/elivibe depth …`, `/elivibe settings`, `/elivibe status`, `/elivibe help` remain unchanged.
- **Codex development:** `$elivibe:explain [question]` and `$elivibe:more` are explicit prompt-only skills. No automatic mode, durable settings or native veto is advertised. A documented hidden alias for the old qualified skill was not found.
- **Claude development:** `/elivibe:explain [question]`, `/elivibe:more`, and local `/elivibe mode …`, `/elivibe depth …`, `/elivibe settings`, `/elivibe status`, `/elivibe help`. In the full path, only terminal composer origin may mutate preferences; an SDK can invoke an explicit explanation without gaining that authority. If native policy refuses the mod, no local command, automatic teaching or veto is available. Do not infer the mod is active from skill discovery.
- Preferences and handoff identifiers are session-keyed in the Claude plugin's local store. Recent supported transcript access is bounded; only UUIDs and supplement metadata are saved, not reports, prompts, tools, or model responses. If the original cannot be reliably located, ask the user to paste context. No separate model, provider, key, account, server, tool permission, or developer runtime is required by the adapters.
- Claude's in-turn system guidance and opt-outs are instructions, not hard guarantees about output. Automatic work retains its normal tools. Explicit local tool veto is a separate, scoped mechanism. No indication about teaching efficacy or reader satisfaction follows from a controlled response.

## Acceptance matrix

**PASS** means the named installed implementation was observed, not merely documentation, a mock unit test, or a hook fixture that is not the product. OMP here is the unchanged v2.0.0 product, smoke-tested on 19.3.0 in an isolated synthetic loopback with published, digest-checked ZIP/npm/native artifacts. The smoke's local copy changed only the host version/digest pin; 28 ordinary model requests, no auxiliary route. Other historical results remain in [compatibility](compatibility.md). **BLOCKED** is a concrete unmet prerequisite; **NOT TESTED** is not acceptance. Light and Full synthetic reports show transport and displayed fixture output, not the model's decision.

The [Codex native driver](../dev/native_codex.py) verified the new manual package through a local marketplace, and tested prompt-hook capabilities in a separate synthetic plugin. The [Claude native driver](../dev/native_claude.py) installed the actual adapter via its local-scope CLI marketplace and issued 13 synthetic requests. It checked source binding, scoped Read denial, interruption and session resume; it did not exercise human composer mode changes. OMP linked this development checkout, found only the canonical skill, and removed it without discovering either other host's actions.

| Required behavior | OMP 19.3.0 | Codex 0.172.0 development | Claude 2.1.332 development |
|---|---|---|---|
| Fresh install and single discovery | PASS | PASS | PASS |
| Manual default | PASS | PASS | PASS |
| Bare explicit explanation after a report | PASS | NOT TESTED | PASS |
| Focused conceptual question | PASS | PASS | PASS |
| Self-contained question without a handoff | NOT TESTED | NOT TESTED | PASS |
| Dedicated deepening and original source binding | PASS | BLOCKED (skill command works) | PASS |
| Ordinary conversational follow-up | PASS | NOT TESTED | PASS |
| Brief, Auto and Detailed independent of activation | PASS | BLOCKED | NOT TESTED |
| All four activation modes | PASS | BLOCKED | NOT TESTED |
| Light skips trivial work | NOT TESTED | BLOCKED | NOT TESTED |
| Light supplements a consequential gap | PASS (fixture) | BLOCKED | NOT TESTED |
| Full supplements a meaningful handoff | PASS (fixture) | BLOCKED | NOT TESTED |
| Preserve original report and evidence | PASS | PASS | PASS |
| Exact-format and per-turn opt-out | PASS | BLOCKED | NOT TESTED (Manual exact format exercised) |
| Off and Manual turn off previously enabled automatic teaching | NOT TESTED (Off exercised) | BLOCKED | NOT TESTED |
| No unsolicited teaching on ordinary follow-up with automatic mode active | NOT TESTED | BLOCKED | NOT TESTED |
| Native settings, status and help | NOT TESTED | BLOCKED | NOT TESTED (status/help PASS; composer picker untested) |
| No model calls for local controls | PASS (mode and depth) | BLOCKED | PASS (SDK read-only controls and mutation refusal) |
| No extra model call for automatic teaching | PASS | BLOCKED | NOT TESTED |
| Resume restores changed settings | NOT TESTED | BLOCKED | NOT TESTED (session and reports restored) |
| Session, branch and project isolation | NOT TESTED | BLOCKED | NOT TESTED (project isolation PASS) |
| Missing or compacted handoff handled honestly | NOT TESTED (missing exercised) | BLOCKED | NOT TESTED (missing cases PASS; native compaction untested) |
| Explicit-turn veto prevents tool execution | PASS | BLOCKED | PASS (covered Read) |
| Ordinary coding tools work after explanation | PASS | NOT TESTED | PASS |
| Cancellation and interruption cleanup | NOT TESTED | BLOCKED | PASS (native SDK interrupt) |
| Update, rollback and removal | PASS (update/rollback used registry fixtures) | NOT TESTED (removal PASS) | NOT TESTED (removal PASS) |
| Disable/re-enable | NOT TESTED | NOT TESTED | PASS |
| Preserve unrelated installation and files | PASS | PASS | PASS (consumer file) |
| Disabled/untrusted runtime does not claim full support | NOT TESTED | BLOCKED for full product (untrusted fixture identified) | PASS (disabled hooks leave only skills) |
| Representative live Light and Full | BLOCKED (isolated credential database is read-only) | BLOCKED | NOT TESTED |

## Review and follow-up

- Independent packaging review found an invalid set literal, stale former plugin paths in release procedures, and missing checks for new docs/drivers. Fixed the literal, scoped the old directory recipe to published tags, and extended the checked paths. Scoped package tests, documentation check and Ruff pass.
- Independent Claude review found that the 2.1.332 runtime does not implement versioned `$.store` reads/writes even though newer declarations describe them. The adapter now uses the host's plain store, with one key per preference so a depth write cannot overwrite mode. The review also found miscounted split assistant rows and a late completion clearing a newer receipt. Source positions now count merged assistant rows, and old completion cannot erase a newer admission. Tests cover both and cancellation before sampling. An unsupported origin cannot get a soft-only fallback through the active adapter's explicit command; streams close their inner iterator on cancellation.
- OMP live preflight used the verified native archive in a fresh scratch project with read-only authorized configuration and credential database. OMP 19.3.0 stopped at `SQLITE_READONLY` before provider inference; no settings or credentials were changed. The previously published live evidence is not a result of this attempt.

## Release and remaining work

- No new release version has been approved. Removing the old qualified names without hidden aliases is a breaking invocation change. Under the current [release policy](release.md#version-and-contents) with v2.0.0 as the last tag, a breaking proposed squash implies **3.0.0**. This is a conditional classification, not an exact-candidate dry run. The branch still uses 2.0.0 source metadata; do not publish it.
- Codex needs both host-stamped skill selection available to a scoped tool hook and a supported successful local command result before inference or compaction. If upstream adds these, re-run the positive and negative cases, including literal and quoted tokens, ordinary next-turn tools, stale state, and normal trust. A separate launcher or a paid settings turn changes the product boundary and is not an equivalent implementation.
- Complete the unverified product-native matrix rows, including Claude interactive control/settings, changed preference restore, compaction and live Light/Full. Preserve first cleared synthetic/live evidence separately. Obtain independent review of the final complete candidate.
- No parity artifact, remote candidate, release PR, or candidate hosted CI is evidence in this ledger yet. The [published identities](status.md#v200-release-identity) are stable baseline artifacts only. Candidate work does not authorize merging, tags, GitHub or npm publication, directory submission, or outreach.
