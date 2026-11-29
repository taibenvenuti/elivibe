# Cross-harness parity development ledger

**Status: blocked on Codex's native skill and local-command contracts and Claude's native fork metadata; no parity release candidate.** The stable product remains [v2.0.0](status.md), GPL-3.0-only. Development is based on `21556e1c244216ea5ad00e397947629f194e8de8` (`main`). Its [hosted product and OMP checks](https://github.com/taibenvenuti/elivibe/actions/runs/46245884270) succeeded before this work. v1.1.0 and v2.0.0 evidence and published files are unchanged.

## Host investigation

| Capability | Codex CLI 0.172.0 | Claude Code 2.1.332 |
|---|---|---|
| Install and admission | A disposable marketplace hook fixture installed and initially showed untrusted; native `hooks/list` → `config/batchWrite` → reload trusted the reviewed fixture IDs/hashes. No bypass or production configuration changes. | `--plugin-dir` loaded a JS module from `hooks/hooks.json`, including a relative import. Normal workspace, plugin, organization and hook policies still govern admission. Local package installation and interactive admission are separate checks. |
| Native command identity | [Structured `skill` input](https://github.com/openai/codex/blob/rust-v0.172.0/codex-rs/app-server-protocol/schema/typescript/v2/UserInput.ts#L11) works, but [the prompt hook projects only text](https://github.com/openai/codex/blob/rust-v0.172.0/codex-rs/core/src/hook_runtime.rs#L709-L743). In loopback, structured+text and raw text had identical hook input fields. A skill-only input had an empty `prompt`; raw qualified text could load the skill even inside a quote. | `prompt.submit` exposes host-stamped `command` and `origin`; a programmatic `asUser:true` submission still had plugin origin. Classic `UserPromptExpansion` reports command provenance, not human origin. An exact registered local command reaches `command.run`. |
| Local settings/status/help | [Hook blocking](https://github.com/openai/codex/blob/rust-v0.172.0/codex-rs/core/src/session/turn.rs#L1155-L1194) produces stop/warning events, not a local command result, and can run after compaction. The plugin `commands` path [migrates prompt commands into skills](https://github.com/openai/codex/blob/rust-v0.172.0/codex-rs/core-plugins/src/command_migration/plugin.rs). | A mod returned display-only text via `command.run`, with no model request or answer in model history. Mod command names reject `:`. An earlier `$.ui.ask` probe could not complete selection; the replacement native pane saved or cancelled settings in the real terminal without inference. |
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

**PASS** means the named behavior was observed in the installed product. **FAIL** means the exercised product did not satisfy it. **BLOCKED** means a missing prerequisite prevents acceptance; **NOT TESTED** means there is no observation. The OMP 19.3.0 smoke used the unchanged v2.0.0 product and digest-checked artifacts; its 28 ordinary loopback requests used no auxiliary route. A scripted reply verifies transport and display, not a model's teaching decision. The [draft PR's exact-head evidence](https://github.com/taibenvenuti/elivibe/pull/13) supplements the retained drivers; [compatibility](compatibility.md) retains historical results.

The [Codex native driver](../dev/native_codex.py) installed the new manual package and tested hooks in a separate synthetic plugin. The [Claude native driver](../dev/native_claude.py) installed the adapter through the local-scope CLI marketplace and issued 19 synthetic requests. It checked source binding, scoped Read denial, interruption, resume, fork, and a native compaction boundary. The SDK fixture does not test human composer settings; that evidence is reported separately below. OMP discovered only the canonical skill, not the other hosts' actions.

OMP's isolated native RPC also restored Light/Detailed after resuming a persisted conversation ID. Status, help, the RPC settings fallback, and the preference changes caused no requests; the synthetic handoff used one. Without an actual user/assistant exchange, OMP did not persist the empty session in the first preflight.

Additional isolated OMP RPC cases made 11 ordinary synthetic requests and five compaction/recovery requests. A branch inherited Light/Brief without inheriting later reports or changing the parent. Manual stopped automatic policy but still allowed explicit teaching. A deliberately held partial stream aborted and retried against the original report. Compaction removed the preceding lesson from `more` while leaving the retained report usable for `explain`.

| Required behavior | OMP 19.3.0 | Codex 0.172.0 development | Claude 2.1.332 development |
|---|---|---|---|
| Fresh install and single discovery | PASS | PASS | PASS |
| Manual default | PASS | PASS | PASS |
| Bare explicit explanation after a report | PASS | PASS (skill and original assistant report reached loopback model) | PASS |
| Focused conceptual question | PASS | PASS | PASS |
| Self-contained question without a handoff | PASS (scripted answer; zero tools) | PASS (fresh thread, no-report guidance; scripted answer) | PASS |
| Dedicated deepening and original source binding | PASS | BLOCKED (skill command works) | PASS |
| Ordinary conversational follow-up | PASS | PASS (unchanged report and explanation; no new skill injection) | PASS |
| Brief, Auto and Detailed independent of activation | PASS | BLOCKED | PASS (terminal direct controls and pane) |
| All four activation modes | PASS | BLOCKED | PASS (live composer controls) |
| Light skips trivial work | PASS (scripted omission and policy) | BLOCKED | PASS (first live trivial handoff) |
| Light supplements a consequential gap | PASS (fixture) | BLOCKED | PASS (first repaired live fixture) |
| Full supplements a meaningful handoff | PASS (fixture) | BLOCKED | PASS (first repaired live fixture) |
| Preserve original report and evidence | PASS | PASS | PASS |
| Exact-format and per-turn opt-out | PASS | BLOCKED | PASS (native inputs and first live replies) |
| Off and Manual turn off previously enabled automatic teaching | PASS | BLOCKED | PASS (live fixtures) |
| No unsolicited teaching on ordinary follow-up with automatic mode active | PASS (scripted omission and policy) | BLOCKED | PASS (first live follow-up) |
| Native settings, status and help | PASS (TUI pane and status; RPC help) | BLOCKED | PASS (composer native pane, SDK status/help) |
| No model calls for local controls | PASS (TUI and RPC) | BLOCKED | PASS (SDK status/help; local-only terminal) |
| No extra model call for automatic teaching | PASS | BLOCKED | PASS (one relevant native request record per live fixture; host title generation separate) |
| Resume restores changed settings | PASS | BLOCKED | PASS (composer Light/Brief and Light/Detailed) |
| Session and branch isolation | PASS | BLOCKED | PASS (native SDK fork and separate session) |
| Fork inherits mode, depth and available sources at its boundary | PASS (native branch fixture) | BLOCKED | FAIL (new session defaults; retained messages not bound); fix BLOCKED on native metadata |
| Project isolation | PASS (two projects held different settings; fresh session defaulted) | BLOCKED (no full integration preferences) | PASS (local-scope CLI and sibling project) |
| Missing or compacted handoff handled honestly | PASS | BLOCKED | PASS |
| Explicit-turn veto prevents tool execution | PASS | FAIL (draft executed the controlled tool; reliable turn admission is blocked upstream) | PASS (covered Read) |
| Ordinary coding tools work after explanation | PASS | PASS (controlled tool on following ordinary turn) | PASS |
| Cancellation and interruption cleanup | PASS (native RPC abort and retry) | BLOCKED | PASS (native SDK interrupt) |
| Update from earlier published release | PASS (public Git, exact draft ref by native reinstall; registry fixture also passed) | PASS (v2.0.0 → draft by native reinstall, not in-place ref change) | PASS (v2.0.0 → draft by local-scope native reinstall) |
| Rollback and removal | PASS (public Git reinstall at exact v2.0.0 tag) | PASS (native reinstall at exact v2.0.0 tag) | PASS (native reinstall at exact v2.0.0 tag) |
| Disable/re-enable | PASS | PASS (native `/plugins` toggle; restart refreshes stale picker) | PASS |
| Preserve unrelated installation and files | PASS | PASS | PASS (consumer file) |
| Disabled/untrusted runtime does not claim full support | PASS (host disable removed native command and completion) | BLOCKED for full product (untrusted fixture identified) | PASS (disabled hooks leave only skills) |
| Representative live Light and Full | PASS (signed checkpoint, native live walkthrough) | BLOCKED (no automatic modes) | PASS (earlier corrected composer build); exact-revision live BLOCKED pending independent disposable login |

## Review and follow-up

- Independent packaging review found an invalid set literal, stale former plugin paths in release procedures, and missing checks for new docs/drivers. Fixed the literal, scoped the old directory recipe to published tags, and extended the checked paths. Scoped package tests, documentation check and Ruff pass.
- Independent Claude review found that the 2.1.332 runtime does not implement versioned `$.store` reads/writes even though newer declarations describe them. The adapter now uses the host's plain store, with one key per preference so a depth write cannot overwrite mode. The review also found miscounted split assistant rows and a late completion clearing a newer receipt. Source positions now count merged assistant rows, and old completion cannot erase a newer admission. Tests cover both and cancellation before sampling. An unsupported origin cannot get a soft-only fallback through the active adapter's explicit command; streams close their inner iterator on cancellation.
- OMP live preflight used the verified native archive in a fresh scratch project with read-only authorized configuration and credential database. OMP 19.3.0 stopped at `SQLITE_READONLY` before provider inference; no settings or credentials were changed. The previously published live evidence is not a result of this attempt.
- A later independently authenticated disposable profile passed the first live OMP Light and Full walkthroughs at `53b9b7d`, on OMP 19.3.0 with `openai-codex/gpt-6.2-sol`. Both appended distinct teaching to the handoff and omitted it on the ordinary follow-up, trivial question, exact JSON request, and explicit opt-out. Light used seven native inference completions overall (three on the handoff; Read and Edit); Full used eight (four on the handoff; two Reads and one Edit). Local mode/status used zero. These are native completion counts, not provider HTTP attempts. The sample did not distinguish borderline Light and Full decisions. Sanitized first outputs were retained outside the repository.
- First live Claude Code 2.1.332 / Sonnet 5.5 run: Full and Light had the correct mode receipt but neither showed a distinct supplement; neither saved system snapshot contained the methodology. Synthetic reports also included some unsupported claims about run history and queue guarantees. The original sanitized replies were retained locally. This was a real composer, not an SDK response or an output fixture.
- After switching to the current prompt attachment, the first Full and Light responses both included distinct causal supplements; the host recorded the canonical methodology on their user requests. Off, Manual, exact format, `No eliVibe.`, a trivial Light task and an ordinary Light follow-up had no extra supplement. The exact reply was `COMPOSER-42`. The corrected run used a fresh session in the same isolated profile, with the same authorized login and model. Native records show one substantive request per fixture and a separate host title request, not a packet capture. Some model claims still exceeded their fixtures; no efficacy claim is made.
- The original `$.ui.ask` picker opened and cancelled but could not confirm a selection. Its replacement native pane passed local-only terminal acceptance: Escape discarded selections, Save set Detailed without changing Light, same-ID resume restored Light/Detailed, and saving Off kept Detailed. The host made zero model requests. Direct mode/depth commands remain available if native policy cannot place the pane.
- A delta review found that retained policy also needs an inactive guard after a fork or superseded prompt, not just after a locally remembered teaching turn. The final guard no longer relies on a stored history flag. This adds a short non-teaching note to inactive requests; earlier attachments are not erased from the host's history.
- Before the source fix, native Claude compaction removed the original report while retaining its interpretation, but both bare `explain` and `more` still sent stale bindings. The adapter now requires the active host `after: uuid` cursor and counts retained assistant messages from that cursor, not an archival tail that can include omitted or duplicated rows. The native fixture now observes local refusal when the source is gone and successful normal Read afterward.
- Independent lifecycle review found that an unplaced settings pane can be queued by Claude even when the adapter reports it unavailable. The adapter now withdraws it so a later terminal resize cannot surface an empty pane. A unit test covers this fallback; the native pane acceptance exercised successful placement.
- Claude fork inspection on 2.1.332: vanilla native forks change session ID and retain only messages up to the requested boundary. The [classic `SessionStart` hook](https://github.com/anthropics/claude-code/blob/v2.1.332/mods/types/claude-code.d.ts#L17128-L17150) reports `source: "fork"` and the child ID but supplies neither parent ID nor an exact cutoff; the [Mod `session.start`](https://github.com/anthropics/claude-code/blob/v2.1.332/mods/types/claude-code.d.ts#L17153-L17171) supplies only working directory, surface and interactive status. The adapter deliberately does not guess lineage or copy the parent's latest store: that could import settings or source references from after a historical fork point. A supported host-stamped parent/child ID and fork cutoff with stable retained-message identity (or an equivalent boundary-scoped plugin-state snapshot) is required. The native regression checks that `explain` and `more` refuse locally even when the fork actually contains the parent report and lesson. This is a safe refusal, not inherited state.
- Claude's prior successful live Light/Full replies were recorded before the signed package and remain historical evidence, not exact-revision acceptance. The prior disposable workspace has no independently issued Claude credential; projecting the normal profile's OAuth file read-only is not independent authentication. Exact-revision live verification needs owner login in a disposable profile; no live request was attempted against the checkpoint.
- The first offline Codex terminal using a read-only login projection exited before showing the picker. A separate loopback-only disposable profile later verified that the real picker inserted both draft skills without submitting a prompt. This is discovery, not live inference. [Codex can refresh OAuth before persisting locally](https://github.com/openai/codex/blob/rust-v0.172.0/codex-rs/login/src/auth/manager.rs#L3744-L3791); do not project production credentials into a live trial.

## Release and remaining work

- The pinned semantic-release dry-run on the development history selected **3.0.0** from v2.0.0: the qualified name removal is breaking and has no supported hidden alias. The verifier stopped at the intentional 2.0.0 manifest mismatch. No manifest version was approved for release, and this is not an exact-candidate acceptance result.
- Codex needs both host-stamped skill selection available to a scoped tool hook and a supported successful local command result before inference or compaction. If upstream adds these, re-run the positive and negative cases, including literal and quoted tokens, ordinary next-turn tools, stale state, and normal trust. A separate launcher or a paid settings turn changes the product boundary and is not an equivalent implementation.
- All three hosts migrated from stable to draft and rolled back to exact v2.0.0 by native uninstall/reinstall without disturbing unrelated state. OMP's public Git check matched 61 stable, 86 draft and 61 restored tracked files and verified registration and skill disappeared on final removal. These checks do not qualify a release-to-release upgrade or an in-place change of a pinned ref.
- [Draft PR #13](https://github.com/taibenvenuti/elivibe/pull/13) remains **blocked; do not merge or release**. All three CLIs acquired signed `53b9b7d375c3e7b41e32609eeb5b6908291fcb22`; the [required hosted checks passed](https://github.com/taibenvenuti/elivibe/actions/runs/46260764429). The candidate rehearsal refused to reuse published v2.0.0 and emitted no files. The [published identities](status.md#v200-release-identity) are stable artifacts, not parity-candidate digests.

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
