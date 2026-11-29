# Cross-harness parity development ledger

**Status: blocked on native Codex capabilities; no parity release candidate.** The stable product remains [v2.0.0](status.md), GPL-3.0-only. Development is based on `21556e1c244216ea5ad00e397947629f194e8de8` (`main`). Its [hosted product and OMP checks](https://github.com/taibenvenuti/elivibe/actions/runs/46245884270) succeeded before this work. v1.1.0 and v2.0.0 evidence and published files are unchanged.

## Host investigation

| Capability | Codex CLI 0.172.0 | Claude Code 2.1.332 |
|---|---|---|
| Install and admission | A disposable marketplace hook fixture installed and initially showed untrusted; native `hooks/list` → `config/batchWrite` → reload trusted the reviewed fixture IDs/hashes. No bypass or production configuration changes. | `--plugin-dir` loaded a JS module from `hooks/hooks.json`, including a relative import. Normal workspace, plugin, organization and hook policies still govern admission. Local package installation and interactive admission are separate checks. |
| Native command identity | [Structured `skill` input](https://github.com/openai/codex/blob/rust-v0.172.0/codex-rs/app-server-protocol/schema/typescript/v2/UserInput.ts#L11) works, but [the prompt hook projects only text](https://github.com/openai/codex/blob/rust-v0.172.0/codex-rs/core/src/hook_runtime.rs#L709-L743). In loopback, structured+text and raw text had identical hook input fields. A skill-only input had an empty `prompt`; raw qualified text could load the skill even inside a quote. | `prompt.submit` exposes host-stamped `command` and `origin`; a programmatic `asUser:true` submission still had plugin origin. Classic `UserPromptExpansion` reports command provenance, not human origin. An exact registered local command reaches `command.run`. |
| Local settings/status/help | [Hook blocking](https://github.com/openai/codex/blob/rust-v0.172.0/codex-rs/core/src/session/turn.rs#L1155-L1194) produced stop/warning events and no assistant response. There is no plugin local command registration; the plugin `commands` compatibility path [migrates prompt commands into skills](https://github.com/openai/codex/blob/rust-v0.172.0/codex-rs/core-plugins/src/command_migration/plugin.rs). A hook veto is not guaranteed pre-compaction. | A mod returned display-only text via `command.run`, with zero model calls and no text in later model history. Native command specs reject `:`; namespaced skills are separate. `$.ui.ask` is a terminal selector, not a model request; the actual composer picker needs acceptance. Classic hook drop returns a host blocking notice, not this command output. |
| Same-turn automatic policy | `UserPromptSubmit.additionalContext` reached the first ordinary request and persisted in later context. [PreModelRequest](https://github.com/openai/codex/blob/rust-v0.172.0/codex-rs/core/src/session/turn.rs#L1155-L1194) cannot recover skill admission. | A mode-dependent system section passed a controlled SDK fixture but was absent in the first real composer run; per-turn cache invalidation also raced the outgoing request. The adapter now attaches expiring canonical policy to the current eligible `prompt.submit` request. |
| Tool veto | `PreToolUse` can deny a covered Bash call using `session_id` and `turn_id` (verified fixture marker did not get written); the next ordinary call ran. No reliable native explanation admission to bind to this turn. `PreToolUse` is not a global sandbox. | A native nonce matched only the current API-form user row; tool IDs from `turn.step` joined to `tool.call`. Explicit Reads were denied; the next ordinary Reads ran. Skill-scoped classic hooks remained active on that ordinary turn and are not used. The mod gate is limited to covered host tool calls; provider-side/other non-intercepted actions are not controlled. |
| Completion, interruption, resume | Pinned [schemas](https://github.com/openai/codex/tree/rust-v0.172.0/codex-rs/hooks/schema/generated) include Stop and Interrupt turn IDs, session startup/resume/clear/compact/fork, and compaction events. No hard source identity from those fields alone. | `turn.complete` supplied the matching ID and aborted reason after a native SDK interrupt. Ordinary tools worked afterward, even with the cancelled receipt in earlier history. A bounded transcript read supplied a completed assistant UUID. Full composer, resume and compaction checks remain distinct. |

Official references: [OpenAI hooks](https://learn.chatgpt.com/docs/hooks), [plugin packaging](https://developers.openai.com/plugins/build/plugins), [directory submission](https://developers.openai.com/plugins/deploy/submission); [Anthropic hooks](https://code.claude.com/docs/en/hooks), [mods](https://code.claude.com/docs/en/plugins/mods/overview), [pinned mod types](https://github.com/anthropics/claude-code/blob/v2.1.332/mods/types/claude-code.d.ts). The pins match the installed stable releases in this investigation, not every other host version. OpenAI's public directory excludes lifecycle hooks. A GitHub-installed extension and a directory-compatible prompt-only package are different claims; no submission was made.

## Implementation boundaries

- [ADR 0007](../design/adr/0007-equivalent-host-integrations.md) changes the target, not the released support claims. One canonical teaching methodology at [`skills/elivibe/SKILL.md`](../skills/elivibe/SKILL.md); generated `explain`/`more` resources live in the narrow native host roots. The standalone skill keeps its name.
- **OMP:** `/elivibe [question]`, `/elivibe more`, `/elivibe mode …`, `/elivibe depth …`, `/elivibe settings`, `/elivibe status`, `/elivibe help` remain unchanged.
- **Codex development:** `$elivibe:explain [question]` and `$elivibe:more` are explicit prompt-only skills. No automatic mode, durable settings or native veto is advertised. A documented hidden alias for the old qualified skill was not found.
- **Claude development:** `/elivibe:explain [question]`, `/elivibe:more`, and local `/elivibe mode …`, `/elivibe depth …`, `/elivibe settings`, `/elivibe status`, `/elivibe help`. In the full path, only terminal composer origin may mutate preferences; an SDK can invoke an explicit explanation without gaining that authority. If native policy refuses the mod, no local command, automatic teaching or veto is available. Do not infer the mod is active from skill discovery.
- Claude's store keeps session-keyed mode, depth, handoff UUIDs and supplement metadata. It does not copy reports, prompts, tool output or model responses into that store. Bounded transcript access asks for missing context rather than substituting a stale source. No separate model, provider, key, account, server, tool permission, or developer runtime is required by the adapters.
- Automatic guidance can remain in Claude's normal conversation history. The active attachment explicitly expires. Each new request without active teaching gets a short instruction not to apply earlier policy, including after a mode change or fork. These are instructions, not hard output guarantees. Automatic work retains normal tools; explicit tool veto uses a separate host mechanism.

## Acceptance matrix

**PASS** means the named installed implementation was observed, not merely documentation, a mock unit test, or a hook fixture that is not the product. OMP here is the unchanged v2.0.0 product, smoke-tested on 19.3.0 in an isolated synthetic loopback with published, digest-checked ZIP/npm/native artifacts. The smoke's local copy changed only the host version/digest pin; 28 ordinary model requests, no auxiliary route. Other historical results remain in [compatibility](compatibility.md). **BLOCKED** is a concrete unmet prerequisite; **NOT TESTED** is not acceptance. Light and Full synthetic reports show transport and displayed fixture output, not the model's decision.

The [Codex native driver](../dev/native_codex.py) verified the new manual package through a local marketplace, and tested hooks in a separate synthetic plugin. The [Claude native driver](../dev/native_claude.py) installed the adapter through the local-scope CLI marketplace and issued 14 synthetic requests. It checked source binding, scoped Read denial, interruption, resume and fork separation. The SDK fixture does not test human composer preferences; that evidence is reported separately below. OMP linked the development checkout, found only the canonical skill, and removed it without discovering other hosts' actions.

OMP's isolated native RPC also restored Light/Detailed after resuming a persisted conversation ID. Status, help, the RPC settings fallback, and the preference changes caused no requests; the synthetic handoff used one. Without an actual user/assistant exchange, OMP did not persist the empty session in the first preflight.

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
| All four activation modes | PASS | BLOCKED | PASS (live composer controls) |
| Light skips trivial work | NOT TESTED | BLOCKED | PASS (first live trivial handoff) |
| Light supplements a consequential gap | PASS (fixture) | BLOCKED | PASS (first repaired live fixture) |
| Full supplements a meaningful handoff | PASS (fixture) | BLOCKED | PASS (first repaired live fixture) |
| Preserve original report and evidence | PASS | PASS | PASS |
| Exact-format and per-turn opt-out | PASS | BLOCKED | PASS (native inputs and first live replies) |
| Off and Manual turn off previously enabled automatic teaching | NOT TESTED (Off exercised) | BLOCKED | PASS (live fixtures) |
| No unsolicited teaching on ordinary follow-up with automatic mode active | NOT TESTED | BLOCKED | PASS (first live follow-up) |
| Native settings, status and help | NOT TESTED (RPC local controls exercised) | BLOCKED | NOT TESTED (picker opened and cancelled; selection unconfirmed) |
| No model calls for local controls | PASS (RPC) | BLOCKED | PASS (SDK status/help; live composer local-only session) |
| No extra model call for automatic teaching | PASS | BLOCKED | PASS (one relevant native request record per live fixture; host title generation separate) |
| Resume restores changed settings | PASS | BLOCKED | PASS (composer Light/Brief) |
| Session, branch and project isolation | NOT TESTED | BLOCKED | PASS (native SDK fork, separate session and project) |
| Missing or compacted handoff handled honestly | NOT TESTED (missing exercised) | BLOCKED | NOT TESTED (missing cases PASS; native compaction untested) |
| Explicit-turn veto prevents tool execution | PASS | BLOCKED | PASS (covered Read) |
| Ordinary coding tools work after explanation | PASS | NOT TESTED | PASS |
| Cancellation and interruption cleanup | NOT TESTED | BLOCKED | PASS (native SDK interrupt) |
| Update, rollback and removal | PASS (update/rollback used registry fixtures) | NOT TESTED (removal PASS) | NOT TESTED (removal PASS) |
| Disable/re-enable | NOT TESTED | NOT TESTED | PASS |
| Preserve unrelated installation and files | PASS | PASS | PASS (consumer file) |
| Disabled/untrusted runtime does not claim full support | NOT TESTED | BLOCKED for full product (untrusted fixture identified) | PASS (disabled hooks leave only skills) |
| Representative live Light and Full | BLOCKED (isolated credential database is read-only) | BLOCKED | PASS (corrected composer fixtures; not a quality measurement) |

## Review and follow-up

- Independent packaging review found an invalid set literal, stale former plugin paths in release procedures, and missing checks for new docs/drivers. Fixed the literal, scoped the old directory recipe to published tags, and extended the checked paths. Scoped package tests, documentation check and Ruff pass.
- Independent Claude review found that the 2.1.332 runtime does not implement versioned `$.store` reads/writes even though newer declarations describe them. The adapter now uses the host's plain store, with one key per preference so a depth write cannot overwrite mode. The review also found miscounted split assistant rows and a late completion clearing a newer receipt. Source positions now count merged assistant rows, and old completion cannot erase a newer admission. Tests cover both and cancellation before sampling. An unsupported origin cannot get a soft-only fallback through the active adapter's explicit command; streams close their inner iterator on cancellation.
- OMP live preflight used the verified native archive in a fresh scratch project with read-only authorized configuration and credential database. OMP 19.3.0 stopped at `SQLITE_READONLY` before provider inference; no settings or credentials were changed. The previously published live evidence is not a result of this attempt.
- First live Claude Code 2.1.332 / Sonnet 5.5 run: Full and Light had the correct mode receipt but neither showed a distinct supplement; neither saved system snapshot contained the methodology. Synthetic reports also included some unsupported claims about run history and queue guarantees. The original sanitized replies were retained locally. This was a real composer, not an SDK response or an output fixture.
- After switching to the current prompt attachment, the first Full and Light responses both included distinct causal supplements; the host recorded the canonical methodology on their user requests. Off, Manual, exact format, `No eliVibe.`, a trivial Light task and an ordinary Light follow-up had no extra supplement. The exact reply was `COMPOSER-42`. The corrected run used a fresh session in the same isolated profile, with the same authorized login and model. Native records show one substantive request per fixture and a separate host title request, not a packet capture. Some model claims still exceeded their fixtures; no efficacy claim is made.
- The local-only composer set Brief without changing Light, restored both on native resume, and issued no model request. With the normal tool roster the settings picker opened, moved focus and cancelled without a write. The PTY did not complete selection using its displayed Enter affordance; row-number and Space also did not select. The picker remains unaccepted, not replaced with a model turn.
- A delta review found that retained policy also needs an inactive guard after a fork or superseded prompt, not just after a locally remembered teaching turn. The final guard no longer relies on a stored history flag. This adds a short non-teaching note to inactive requests; earlier attachments are not erased from the host's history.

## Release and remaining work

- The pinned semantic-release dry-run on the development history selected **3.0.0** from v2.0.0: the qualified name removal is breaking and has no supported hidden alias. The verifier stopped at the intentional 2.0.0 manifest mismatch. No manifest version was approved for release, and this is not an exact-candidate acceptance result.
- Codex needs both host-stamped skill selection available to a scoped tool hook and a supported successful local command result before inference or compaction. If upstream adds these, re-run the positive and negative cases, including literal and quoted tokens, ordinary next-turn tools, stale state, and normal trust. A separate launcher or a paid settings turn changes the product boundary and is not an equivalent implementation.
- Complete unverified cases including the picker selection, native compaction, rollback and the unavailable Codex behavior. Preserve the original sanitized observations and obtain independent review of a complete candidate.
- [Draft PR #13](https://github.com/taibenvenuti/elivibe/pull/13) checkpoints the work; **do not merge or release**. The initial signed head `4f6ddca7bf7e719997964a82e23fa8e59f7f2d8d` passed [hosted product and OMP checks](https://github.com/taibenvenuti/elivibe/actions/runs/46256713028). All three CLIs installed that exact public Git revision into disposable profiles, discovered the intended commands, and removed it without disturbing unrelated test items. Those tests are acquisition evidence, not release qualification. No parity artifacts were built for publication. The [published identities](status.md#v200-release-identity) describe stable v2.0.0 only.

### Reproducing the draft Git acquisition

Use one pinned native CLI in its own disposable profile, not the same profile as a stable eliVibe install. These branch commands are for development, not product release instructions:

```sh
omp plugin install 'github:taibenvenuti/elivibe#feat/cross-harness-parity'
```

```sh
codex plugin marketplace add 'taibenvenuti/elivibe@feat/cross-harness-parity'
codex plugin add elivibe@elivibe
```

```sh
claude plugin marketplace add 'taibenvenuti/elivibe#feat/cross-harness-parity' --scope local
claude plugin install elivibe@elivibe-marketplace --scope local
```

Confirm the exact draft commit before comparing bytes; a moving branch is not a release pin. Claude mod admission remains subject to its native workspace, plugin, and managed policies. The Codex draft has no hooks; the independent hook fixture required normal trust. For stable install, removal and rollback use the [v2.0.0 instructions](installation.md).
