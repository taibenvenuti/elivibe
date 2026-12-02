# Release status and evidence

**eliVibe v3.1.0 is published and publicly verified** on [GitHub](https://github.com/taibenvenuti/elivibe/releases/tag/v3.1.0) and [npm](https://www.npmjs.com/package/elivibe/v/3.1.0), under GPL-3.0-only. Start with [installation and migration](installation.md) and the [published compatibility matrix](compatibility.md). The Codex and Claude Code packaged actions are `elivibe:explain` and `elivibe:more`; standalone and OMP command names did not change. Pi 1.7.0 on Linux x64 is supported as a terminal extension installed from the extracted versioned GitHub release archive; only the separate context-isolation work remains experimental.

## v3.1.0 release identity

Signed annotated tag `v3.1.0`, object `35b342232ce851b9d14a861fd600416fd5763fd7`, peels to [protected main `f2022196`](https://github.com/taibenvenuti/elivibe/commit/f2022196d4f7f9b5c4cc765f76bf993cef33eb36) (`f2022196d4f7f9b5c4cc765f76bf993cef33eb36`), tree `9e72486d6b50e7b1d38cfbb2dc5c1c96d5702fab`; its parent is main `cf66284c9e854d1ffef3e2fd6f2ca1e0fc2aa688`. The tag was verified with a good SSH signature for the owner's GitHub noreply identity (RSA key `SHA256:UF6ZjHpgG1MKi+vsxDRzuJKydcssW5oDM4/RL0bn69g`); GitHub also reported the tag signature as verified. Tag creation used the owner-authorized existing administrator exception to creation ruleset `28233828`, the same mechanism as v3.0.0; immutability ruleset `28233825` was unchanged and the tag push created only `v3.1.0`.

[PR #15](https://github.com/taibenvenuti/elivibe/pull/15) was squash-merged at `2026-12-01T07:29:06Z`. The independently approved head `d90e562c8278658a7543f23fed312df80236e1fd` has the same tree `9e72486d6b50e7b1d38cfbb2dc5c1c96d5702fab` as the merged commit; its pull-request run was `46591970069`. The [actual main push run `46598723934`](https://github.com/taibenvenuti/elivibe/actions/runs/46598723934) for `f2022196d4f7f9b5c4cc765f76bf993cef33eb36` succeeded in both jobs, Product checks (Linux, Python 3.14, Node 24) and Native OMP smoke (Linux x64). Pull-request and actual-main runs are different evidence; the second is the release-commit result.

GitHub draft release `464679471` was created with the four assets below, inspected, then published unchanged as the stable (non-draft, non-prerelease) release at `2026-12-01T11:56:46Z`. Before and after publication the asset IDs, sizes and digests were identical. The [exact Corresponding Source](https://codeload.github.com/taibenvenuti/elivibe/tar.gz/refs/tags/v3.1.0) was accessible anonymously, and `LICENSE`, `docs/installation.md`, `adapters/pi/index.ts` and the Pi skill matched tagged blobs.

| Public asset | Asset ID | Bytes | Verified SHA-256 |
|---|---:|---:|---|
| `elivibe-3.1.0.zip` | 817138150 | 83,528 | `724121a2ea6b5781ceb899af173dfad5f6572c9868bca2d7ef3d7ce5223c00d9` |
| `elivibe-omp-3.1.0.tar.gz` | 817138146 | 25,683 | `09638ce34a955ac5629421c56872e3ae6353e8e2a6ff1d071aad77410092f7bd` |
| `elivibe-pi-3.1.0.tar.gz` | 817138145 | 13,987 | `770552602a4b20a4eee10b9577c703bb58e36e2a9e191f9c1773a50f29071ea0` |
| `SHA256SUMS` | 817138147 | 265 | `faa1cd088ec5d51b7ddad0fd486f4aa6812c2da1bc7c66b05dcc3a185d2d3005` |

The npm tarball is not a GitHub asset: `elivibe-3.1.0.tgz`, SHA-256 `50a44bb013a80edc4efccedbd424737c61390eeebf04028c2eac79781aaf24ac`, registry integrity `sha512-mjRCUBQpz+yY7yVWtgbQ3p3xic0vB2JS1CSNhPxQUurU3UZ9HMHexZTF4xPnEXBOhzaWk0X2B7ah/OOFJ+i5rw==`, six files (`LICENSE`, `package.json`, `README.md`, the canonical skill, the OMP adapter and core). The approved npm tarball bytes were checked separately against the registry download. The GitHub assets were compared separately with the retained approved binaries and anonymous downloads; neither comparison implies that the npm tarball matches any GitHub asset.

npm publisher and account: `twilightsaurus`, through one interactive `npm publish` that exited 0 with `+ elivibe@3.1.0`, public access, `latest`, and no separate dist-tag write. Immediate pre-write gates confirmed the account and that `3.1.0` was absent (registry 404, `latest` `3.0.0`). An earlier authentication check (`whoami`) failed with `E401` and wrote nothing. The registry records publication of `3.1.0` at `2026-12-01T12:52:29.438Z`. Anonymous polls returned 404 before that time; the first 200 followed, and `latest` then moved from `3.0.0` to `3.1.0`. There was one publish and no retry.

### v3.1.0 consumer routes and links

Each route was checked separately from public sources with empty isolated homes, no credentials or shared Git configuration. Replies were scripted loopback or fixture responses, so these results establish acquisition, discovery, routing, replay and removal, not live model quality, teaching efficacy or fresh interactive onboarding.

| Route | Result |
|---|---|
| OMP 19.2.1, public npm `elivibe@3.1.0` | Installed, discovered, invoked and removed; unrelated plugin and skill preserved |
| OMP, pinned GitHub tag | Same lifecycle passed; original report bound |
| OMP, downloaded `elivibe-omp-3.1.0.tar.gz` | Passed after checksum verification against `SHA256SUMS` |
| OMP, standalone `elivibe-3.1.0.zip` | Discovered as a project skill, skill body injected once, removal clean |
| Codex CLI 0.172.0, Git marketplace `v3.1.0` | `codex plugin marketplace add` then `plugin add`; both Git-matching skills enabled, no hooks; handoff unchanged, `explain` and `more` routed; plugin and marketplace removed |
| Claude Code 2.1.332, Git marketplace `taibenvenuti/elivibe@v3.1.0`, local scope | Installed, discovered, invoked and removed; not a vendor-directory listing |
| Pi 1.7.0, `elivibe-pi-3.1.0.tar.gz` | Checksum and pin verified; extracted directory registered in an isolated profile; the lifecycle receipt and scripted loopback routing and replay passed. The ordinary profile's contents were not read and its metadata was unchanged. No live inference was attempted |

Final link and source results: all 37 final URLs (36 GitHub documentation, archive and earlier-tag links plus `https://registry.npmjs.org/elivibe/3.1.0`) returned 200, and ten anchors were verified; 106 anonymous tagged-source file and link entries matched the local `v3.1.0` archive, including `LICENSE` and the exact host roots. Git marketplace acquisition is not a vendor-directory listing. [Deterministic qualification and context counts](pi-terminal.md) are separate from the earlier live Pi provider attempt that stopped at HTTP 401 before the source handoff; there is no live Pi teaching result.

### Evidence distinctions

- Tag and source identity (signature, peeled commit, tree, anonymous Corresponding Source) is separate from build identity (asset digests, npm tarball).
- Pull-request CI, actual-main CI, and public acquisition are distinct receipts; none substitutes for another.
- GitHub binary comparisons (the four release assets) and the npm tarball comparison (SHA-256 and registry SHA-512) are separate; the npm tarball is not a GitHub asset and was not compared with them.
- Scripted acquisition checks are not live-provider, context-saving or learning-efficacy evidence.
- Earlier releases below are historical and keep their own identities and digests.

## Unreleased: OMP source location (bug fix)

**Staged for v3.1.1 in [PR #17](https://github.com/taibenvenuti/elivibe/pull/17), not published.** The GitHub and npm release above remains v3.1.0. The evidence below qualifies the reviewed OMP correction, not a public v3.1.1 artifact.

**Observed in published v3.1.0 (OMP adapter only).** An explicit `/elivibe`, focus or `more` request could be refused with "The selected handoff changed during preparation" although the selected report was still in the conversation. The adapter predicted the report's position from the saved branch, then checked it against the context OMP actually prepared. OMP can replay fewer messages than it saves, so the positions disagreed. Two causes were reproduced with the official binaries, unmodified `elivibe@3.1.0`, isolated profiles and scripted loopback replies (OpenAI Chat Completions and Anthropic Messages):

| Condition | OMP versions | v3.1.0 | Corrected |
|---|---|---|---|
| Report after `/clear` (RPC `clear_context`); the reset boundary stays in the branch | 19.3.0, 19.4.0 (19.2.1 has no `clear_context`) | Refused, no teaching request | Admitted, correct report |
| Report after an unpaired tool call (navigating to a tool-call message whose result is off the branch) | 19.2.1, 19.3.0, 19.4.0 | Refused, no teaching request | Admitted, correct report |

OMP also drops aborted or error turns when it reloads a session. That is a plausible third cause with the same shape, but in these fixtures v3.1.0 still bound the correct report before and after reload, so it is **not** a confirmed failure. Installing eliVibe after exiting and resuming a session did not by itself cause a refusal. The cause in the originally reported session is not known.

**Correction.** The adapter now locates the selected report, and for `more` the selected explanation, in the context OMP prepares for each provider request. It requires one exact match on the message's timestamp, provider, model and text. It then fills that position into its own teaching instruction in the outgoing request through OMP's `before_provider_request` hook. If the report is absent or not uniquely identifiable, the turn is refused before any teaching request. If a retry or tool continuation in the same turn would locate it differently, the turn is refused. Bare, focus and `more` selection rules, the tool veto and busy admission are unchanged.

**Why a turn receipt is not enough.** Published v3.1.0 recorded local resolution. An earlier draft of this fix recorded the first successful substitution in the turn. Independent review reproduced a tool-veto continuation whose placeholder a diagnostic extension removed: the first request had a locator, the second did not, the second answer finished normally, and `more` incorrectly accepted it. The stock provider did not remove the placeholder. A separate diagnostic moved the placeholder to OpenAI's top-level `user` metadata; another made two serialized system entries share one in-memory object. Counting mutations anywhere in the payload could certify both.

**Trusted policy, not arbitrary request text.** On the exercised Chat Completions route the adapter looks in a leading system/developer message. When OMP joins its instructions into one such message, the complete eliVibe policy must be its distinct trailing section; the host's prefix stays untouched. On Anthropic Messages the adapter looks in the `system` text blocks. It matches its own instruction, not a locator-shaped string in conversation text, user metadata, tool arguments or a schema. It inspects occurrences before replacing anything: two serialized copies are ambiguous even if both refer to the same object. Missing, moved or duplicate placeholders are left alone and do not establish binding. A removed placeholder does not show that fallback guidance was delivered.

**What confirms an answer.** Each preparation of the main request starts without proof. For a selected source, the adapter observes its own substitution, a successful HTTP response on the same route, and OMP's awaited `assistant_message` for a normal, nonempty answer without a tool call. At terminal `agent_end`, that answer must match both the final assistant event and one persisted branch entry after the request anchor. The private receipt names the turn and that **entry ID**, not a message position. It is not sent to the model. A tool call, refusal, failure or missing callback cannot pass proof forward to a continuation. A newer completed but unconfirmed explicit answer blocks `more`; a cancelled request with no replacement answer does not erase the previous pair.

New source-bound markers require this answer-specific receipt; an old run-ID receipt cannot confirm them. Existing sessions are read, not migrated. A legacy source-bound receipt can still identify a single assistant answer, but cannot distinguish a tool call's request from its continuation and is not used across that boundary. Automatic teaching and source-free explanations still record admission once at context preparation, including automatic handoffs that use tools.

OMP exposes no universal request ID joining these events. The adapter compares HTTP request IDs when both sides expose one; OpenAI's streamed response ID is not that ID. A recognized native compaction summary is separate from the main request. An indistinguishable same-route callback during a pending request can instead be a reconstructed request and is not assumed harmless. If these observations disagree or are incomplete, the answer can still be displayed but cannot establish a new source-bound `more` target. Substitution is not evidence of provider acceptance; a successful HTTP response is not a completed answer; a completed answer is not evidence of comprehension.

**Provider scope.** The qualified routes are OpenAI Chat Completions, Anthropic Messages and, for the Codex route (`openai-codex-responses`), a developer or system `input` message whose single `input_text` part is the complete eliVibe policy; no other Responses item is searched or rewritten. The first RCPT-1 revision accepted only the first two and so regressed published v3.1.0 on the Codex route: bare and focused requests carried the unresolved placeholder and `more` refused. This was found by independent review in a native OMP 19.3.0 loopback fixture, then corrected here. Fixtures are scripted loopback evidence; whether a particular live Codex model uses this API was not established. Source inspection of OMP 19.2.1–19.4.0 found that `gitlab-duo-workflow` skips `before_provider_request`; it was not run. The Anthropic Bedrock compaction path does call the hook; that alone does not qualify the route. Hooks run in extension order: a later extension can change the payload after eliVibe inspects it. Only a capture establishes what actually went over the wire in a particular test.

**Codex transports.** OMP's `providers.openaiWebsockets` defaults to `auto`; Codex used WebSocket by default in the qualified fixtures, falling back to server-sent events (SSE) if the upgrade was refused. A WebSocket reports one `101` handshake for the connection, not an HTTP response or request ID for each turn. The adapter ignores the handshake as turn evidence. It accepts a normally stopped answer carrying the server's response ID after its own substitution in that attempt. That is weaker than an HTTP 2xx: it does not identify which frame the server answered. The response ID is not a request ID and is never compared as one. OMP 19.2.1 reports no response event on either Codex transport and uses the same response-ID fallback on SSE. Published v3.1.0 recorded the receipt before the request.

**Owner-accepted WebSocket limitation.** On all three pins, after the model asks to use a tool in a source-bound explanation, OMP chains a WebSocket frame with just the tool result and `previous_response_id`. Even when the scoped veto blocks the tool and a useful explanation arrives, that final answer has no locator of its own. `/elivibe more` refuses locally instead of using an older explanation. Published v3.1.0 allowed `more` in this case. Ordinary follow-ups and normal WebSocket `more` without that continuation still work, and a valid forced-SSE continuation carries its own locator. See [how to switch to SSE and start a fresh explanation](integration.md#omp-codex-websocket-and-more).

**Stale `agent_end`.** OMP does not wait for every `agent_end` handler before starting the next run. A delayed event from an earlier run could therefore clear a newer explicit run's state, its scoped tool veto and its receipt. In the reviewer's gated native fixture the veto was lost and a tool ran, on published v3.1.0 as well. The handler now acts only on an event whose messages contain the current run's turn marker. It no longer relies on the session, agent or prompt text. In all three pins the marker appears in every real terminal event for our runs.

**Evidence.** The native smoke passed on the official 19.2.1, 19.3.0 and 19.4.0 binaries; the same smoke fails on published v3.1.0 at the unpaired-tool step. A private native matrix covered both wire formats on all three versions: fresh and resumed sessions, install after exit, compaction, branch navigation, long tool histories, model and provider changes, repeated report text, aborted and error turns live and after reload, busy, steering and interrupted requests, and the tool veto. Negative controls (source removed, duplicated, or moved between requests) refused with no teaching request and no applied receipt. On matched successful sequences, request counts, wire bytes and `tiktoken` 0.12.0 `o200k_base` reference tokens were identical to v3.1.0; only Anthropic's per-session `metadata.user_id` differed. These are scripted requests, not live-model or billing evidence.

**Accepted Codex Responses evidence.** The independent review of `31d8bb8c524b6f9b4785c7494aa4aac6e329e8e7` used the same executable adapter as `525e88e84bdeff1351dfd6178982566f6e3a92a6`. It inspected retained SSE and WebSocket captures for OMP 19.2.1, 19.3.0 and 19.4.0 and reran **24 forced-SSE cases** (12 each) on checksum-matched official 19.2.1 and 19.3.0 binaries. Across the retained captures and these reruns, **428 checked requests** contained no internal turn or receipt markers. Official 19.4.0 coverage is retained only: its former binary path no longer resolves to the recorded checksum, so later runs labelled 19.4.0 do not count as official reruns. This is scripted loopback evidence, not live inference or billing evidence.

**Sources.** The configuration location and enum were checked against the embedded host sources (`packages/utils/src/dirs.ts`, `packages/coding-agent/src/config/settings.ts` and `packages/coding-agent/src/session/settings.ts`) in the checksum-matched 19.2.1 and 19.3.0 pins. The forced-SSE fixture wrote the nested `providers.openaiWebsockets` value to the isolated agent's `config.yml`; the captured route and compiled transport source (`packages/ai/src/providers/openai-codex-transport.ts`) corroborate it. See `pins/references.tsv` and `checks-final.txt` in the private `omp-compat-life.Thf4k1/codex/` evidence, and `Responses/sse.CuJOwF20/{assertions,proof-lanes,source-provenance}.log` and `Transport/cell.GcCW3w7X/provenance` in the independent `omp-compat-life-independent-31d8bb8c/` evidence.

**Deferred feature, not part of this fix.** A separate slice should define deliberate source selection: bare `/elivibe` explains the latest applicable report; a focused question is not bound to an unrelated latest report merely because one exists; the reader can deliberately choose an earlier retained report; pasted source text is used with honest provenance and no invented message identity; `more` deepens the correct prior explanation, with defined behavior after source-free and pasted-source explanations; and missing or ambiguous sources are reported without guessing. A notice naming the latest report is not by itself a sufficient fix for focused questions.

## v3.0.0 release identity

Signed annotated tag `v3.0.0`, object `c2a6918c1f8818c2d0a9ce969b91905de6dcec15`, peels to [protected main `a987d9ac`](https://github.com/taibenvenuti/elivibe/commit/a987d9acd50be7fad82694dac473dfa2e1d565cc), tree `017e270a68db6a422d8ab9c0b109f574ac62c9e5`. The [exact Corresponding Source](https://codeload.github.com/taibenvenuti/elivibe/tar.gz/a987d9acd50be7fad82694dac473dfa2e1d565cc) was accessible anonymously. Stable GitHub release `462998266` was published at `2026-11-30T06:39:47Z`; npm published at `2026-11-30T07:01:36.289Z`. At closure both `elivibe@3.0.0` and npm `latest` resolved to the approved GPL-3.0-only tarball.

| Public download | Bytes | Verified SHA-256 |
|---|---:|---|
| `elivibe-3.0.0.zip` | 82,725 | `7d164c4de21134cd40c67a54fad4f38d5915f153514e7b0c203528a32f123a5d` |
| `elivibe-omp-3.0.0.tar.gz` | 25,276 | `dfdae7f0d257c09c56ea36ab7df27d661907a2a1ed81c1fc89dd8b369927c337` |
| `SHA256SUMS` | 175 | `f069be9ca915b76930d7069355d8bd8ca9ae227f259e44b6c43171921c7ff37f` |
| `elivibe-3.0.0.tgz` (npm) | 25,087 | `5f1c6f91d030ab32ad9ec027a7817a310da5e4d346fa79f0cf0b3df7c861bf35` |

Registry integrity: `sha512-7xeDirYY2ENUAIdMyj5Rts5gLWt8t7EWcTwN37LxwoZoLltUSmmY287oD4pUX7cXug3EOuy7JpGoH49jBmJAuw==`. The earlier npm authentication stop was superseded by anonymous registry and download verification; all four public downloads matched the qualified bytes.

OMP 19.3.0 installed from public npm, the pinned GitHub repo, the downloaded offline archive and the standalone ZIP. Codex CLI 0.172.0 and Claude Code 2.1.332 acquired the pinned Git marketplaces. Fresh profiles verified discovery, representative invocation and removal while preserving unrelated files and plugins. Model replies in these public acquisition checks were scripted, not fresh live-provider or learning-efficacy evidence. Git marketplace acquisition is not a vendor-directory listing. See [host-specific capabilities and limits](parity.md#current-feature-matrix); Pi and OpenCode remain [roadmap items](harness-roadmap.md), not released integrations.

## v2.0.0 release identity

v2.0.0 was a licensing release, with no intentional change to teaching, invocation or tool permissions. Its two added skill frontmatter lines identify the SPDX license and copyright; [model visibility depends on the host](privacy.md#licensing-frontmatter). Earlier v0.1.0–v1.1.0 releases remain MIT-licensed.

Released source: [`a4a03c1aef44558dd27087fc31b5b61f0513870d`](https://github.com/taibenvenuti/elivibe/commit/a4a03c1aef44558dd27087fc31b5b61f0513870d), tree `5c7f8916d831f5da9d590400501f1704e6836535`. Signed annotated tag `v2.0.0`, object `96c6d6332b2b749ad12084d0753f0389a20679ed`, tagged `2026-11-28T21:30:08Z`. GitHub reported the SSH signature verified (reason `valid`).

`node dev/release-version.mjs a4a03c1aef44558dd27087fc31b5b61f0513870d` selected v1.1.0 (`13b0cb94f66f6f9aa7793737201a5f95e2674997`) → v2.0.0. semantic-release considers every commit since the last release tag; the highest classification wins. [PR #10](https://github.com/taibenvenuti/elivibe/pull/10), squashed as `636f7c3d244b16add110078cf1e3a2c684453f07` (`chore(license)!: relicense eliVibe under GPL-3.0-only`) at `2026-11-28T20:45:12Z`, carried the major signal with its `BREAKING CHANGE:` footer ([main CI](https://github.com/taibenvenuti/elivibe/actions/runs/46188031811)). [PR #11](https://github.com/taibenvenuti/elivibe/pull/11), squashed as `a4a03c1` (`docs: position eliVibe as a learning companion for v2.0.0`) at `2026-11-28T21:17:49Z`, had no breaking marker and needed none ([both required main CI jobs passed](https://github.com/taibenvenuti/elivibe/actions/runs/46190852166)).

[GitHub release “eliVibe v2.0.0”](https://github.com/taibenvenuti/elivibe/releases/tag/v2.0.0), ID `461875100`, was published at `2026-11-28T21:45:01Z` as stable and marked latest.

| GitHub asset | Asset ID | Bytes | SHA-256 |
|---|---:|---:|---|
| `elivibe-2.0.0.zip` | `806074370` | 81,203 | `bfee050bc48af18e4b7dd9430566d07039d274d70e0618e58f45f2d4832b35cc` |
| `elivibe-omp-2.0.0.tar.gz` | `806074371` | 24,733 | `a19009d34f92c527e77ee10c8c0f54ac0522cfb8e44a34057d9c396f5f842195` |
| `SHA256SUMS` | `806074373` | 175 | `a34053797b8d5733f4e49e091eb511b97a47b6d41a241f3ba72926754e182572` |

The package's sole maintainer published [npm `elivibe@2.0.0`](https://registry.npmjs.org/elivibe/2.0.0) (OMP) at `2026-11-28T22:45:00.003Z`, about one hour after GitHub. `latest` resolved to `2.0.0` at verification. The 24,545-byte tarball had SHA-256 `503be1f8b9ee0a407bd62f7f9ffb5504c1dcfea04526d90c68db1a52213dc2bd`, shasum `f465643395214a33f84d20889fc17560b62b38cc` and integrity `sha512-YMd6iyIOsvds0qVlqZ2ruFNRZ53BgGo6poDyKqH6c9B6Ma/WjmFuw+5AjOfuL+fiXZDJMy40DlqUHPwFi1ypwQ==`.

After publication, `sh dev/rehearse-release.sh published v2.0.0 "$replay"` printed `published: v2.0.0 from a4a03c1aef44558dd27087fc31b5b61f0513870d` and reproduced all three GitHub assets and the npm tarball byte for byte.

## v2.0.0 public acceptance — Linux x64

Acceptance used pinned hosts, fresh isolated profiles with an unrelated control skill or plugin, scratch projects with no skill-bearing ancestors, and anonymous HTTPS for public Git. The official OMP 19.2.1 binary had SHA-256 `e8b937f9bf023baa147bdd300ad5421af0a6ef8b1f350c47a9a93d5fca94feca`. No acceptance check called a live model.

| Evidence class | What was established | What it does not establish |
|---|---|---|
| A. Public packages and CLI marketplaces | GitHub routes passed 114/114 checks across the seven routes below, including one check that the operator's normal host registries were unchanged. Fresh and pinned npm installs passed separately. | Model behavior, vendor-directory listing or interactive TUI acceptance. |
| B. Artifact integrity and source correspondence | Anonymous downloads of all three GitHub assets via download URLs and the asset-ID API matched the approved bytes; `SHA256SUMS` and `dev/package.py verify --license-id GPL-3.0-only` passed on the public downloads. The public npm tarball (`curl` and anonymous `npm pack`) matched the approved bytes and registry shasum and integrity; registry metadata passed 29/29 checks. Both GitHub source archives contained exactly the 61 tracked files of the released commit, byte-identical. Final links passed 44/44 checks: all 26 version-pinned references resolved, including the asset and npm references that had returned 404 before publication; six checked GitHub-rendered anchors existed; ten linked raw files and both source archives matched. | Host discovery, invocation or inference. |
| C. Synthetic native smoke | `dev/omp_smoke.py` passed on OMP 19.2.1 in an isolated sandbox with no external route, loopback scripted replies, 28 ordinary streaming requests and a local registry fixture. It exercised the public offline archive, standalone ZIP and tag source, the retained npm tarball before npm publication, and the anonymous public npm tarball afterward. It checked request paths, payload placement, explicit explanation tool veto, report and follow-up context retention, and lifecycle on the fixture. | Live model behavior or public-registry behavior. |
| D. Actual model behavior | No v2.0.0 evidence. The [live walkthroughs](product-qa.md#published-110-live-walkthroughs) used v1.1.0. | A byte-identical teaching body does not show what a model would do on v2.0.0. |
| E. Teaching effectiveness | Not measured; no human-subject evaluation. | Improved learning, comprehension or retention. |

| Host (Linux x64) | Public route | Checks |
|---|---|---:|
| OMP 19.2.1 | GitHub tag: `omp plugin install 'github:taibenvenuti/elivibe#v2.0.0'` | 23/23 |
| OMP 19.2.1 | Verified offline archive: `omp plugin link` | 23/23 |
| OMP 19.2.1 | Standalone ZIP | 18/18 |
| Codex CLI 0.162.1 | Public Git marketplace: `taibenvenuti/elivibe@v2.0.0` | 12/12 |
| Codex CLI 0.162.1 | Standalone ZIP | 11/11 |
| Claude Code 2.1.291 | Public Git marketplace: `taibenvenuti/elivibe#v2.0.0`, `--scope local` | 16/16 |
| Claude Code 2.1.291 | Standalone ZIP | 10/10 |
| OMP 19.2.1 | Fresh npm install: `omp plugin install elivibe@2.0.0` | 32/32 |
| OMP 19.2.1 | Pinned npm install → update → rollback → update → uninstall | 46/46 |

Each GitHub route checked v2.0.0 identity (marketplace checkouts resolved to `a4a03c1`), exact installed bytes, one eliVibe skill, expected command discovery, GPL-3.0-only metadata and official GPLv3 text, `elivibe/LICENSE` beside the standalone skill, and `icon.svg` wherever `icon.png` shipped. Disable, enable and removal preserved the unrelated control. Claude Code strict validation of the public catalog and plugin root passed. See [tested combinations](compatibility.md#tested-combinations-at-v200) for the commands and lifecycle controls.

The npm checks used the public registry, an empty `HOME` with no npm or Bun registry config, fresh caches and a clean plugin registry. The fresh install recorded the registry version spec and lock integrity, matched the tarball bytes and exposed one skill and both OMP commands once each. Disabling hid the commands, enabling and starting a new session restored them, and uninstalling removed them without affecting the control. The pinned sequence installed `elivibe@1.1.0`, reinstalled `elivibe@2.0.0`, `elivibe@1.1.0` and `elivibe@2.0.0` with `--force`, then uninstalled `elivibe`. Each installed version matched its public bytes and `bun.lock` integrity; v1.1.0 was still MIT and v2.0.0 was GPL-3.0-only. `omp plugin upgrade` was not exercised.

Historical publication records were unchanged: v0.1.0, v1.0.0 and v1.1.0 tag objects and targets, GitHub release IDs `460616780`, `461018452` and `461446368` respectively, and all nine asset digests. npm `0.0.0-stage`, `1.0.0` and `1.1.0` retained their bytes, shasum, integrity, publish times and licenses.

**Not established:** v2.0.0 acceptance on Windows or macOS, on newer host versions, in an interactive TUI, or in either vendor directory; live-model behavior and teaching effectiveness were not tested. The npm website returned Cloudflare 403 to scripted requests; verification used the registry API and npm CLI, not the website in a browser.

## v1.1.0 release record (historical)

**eliVibe 1.1.0 was published on [GitHub](https://github.com/taibenvenuti/elivibe/releases/tag/v1.1.0) and [npm](https://www.npmjs.com/package/elivibe/v/1.1.0).** The three GitHub release assets and npm tarball were downloaded anonymously and matched the reviewed build. npm's [pinned version](https://registry.npmjs.org/elivibe/1.1.0) and `latest` both resolved to `1.1.0` at verification.

The owner accepted the independent pre-promotion audit. Fresh anonymous downloads of all four published files matched the approved digests and the published-mode rebuild byte for byte. The [live walkthroughs on all three hosts](product-qa.md#published-110-live-walkthroughs) were completed. The walkthroughs are not reader feedback or evidence of measured comprehension or market demand.

### Release identity and reproducibility

[PR #6](https://github.com/taibenvenuti/elivibe/pull/6) merged from signed head `2839a896862fee1749883f4b3166a1f5edb61ce4` onto protected parent `15d6d849677b1509396352ff3e5348a4bff33852`. The [corrected review receipt](https://github.com/taibenvenuti/elivibe/pull/6#issuecomment-7237293390) supersedes the preview ledger below. Both the head and [actual squash](https://github.com/taibenvenuti/elivibe/commit/13b0cb94f66f6f9aa7793737201a5f95e2674997) have tree `0a51a47c8f8660c80652399677333587eafe09d8`. The pinned release policy classified the real `feat(skills): support Codex and Claude Code` history as a minor after `v1.0.0`. [PR checks](https://github.com/taibenvenuti/elivibe/actions/runs/46130713434), [ready-for-review checks](https://github.com/taibenvenuti/elivibe/actions/runs/46130862875), the [exact-head rehearsal](https://github.com/taibenvenuti/elivibe/actions/runs/46130710117) and [release commit main CI](https://github.com/taibenvenuti/elivibe/actions/runs/46130969389) passed. The release commit's five clean-export artifacts matched the independently reviewed bytes.

Annotated tag object `f0ccf09c0acb486941c03a6dbf11163e496a15aa` peels to release commit `13b0cb94f66f6f9aa7793737201a5f95e2674997`. The owner's SSH signature verified locally and through GitHub; the existing tags were unchanged. GitHub release ID **461446368** was published on **2026-11-28** after downloading and comparing all three draft assets by ID. The public release retained those IDs, exact notes, checksums and bytes. All 14 distinct GitHub destinations in the shipped readmes and plugin metadata were reachable, including rendered anchors; the feedback form requires sign-in.

The GitHub-first [documentation closure](https://github.com/taibenvenuti/elivibe/pull/7) and [its main CI](https://github.com/taibenvenuti/elivibe/actions/runs/46131958194) preceded npm availability. The owner then used normal npm authentication and interactive approval to publish the reviewed tarball once. The registry initially served a cached 404. When it propagated, both public metadata endpoints named the same tarball with SHA-1 `49ee40a9fa137354b2df9b435cc94c1bb5ebd662` and SRI `sha512-hoofI0mh+vINH0mtIHbvagAtYDT+V+jjIRueL7ntZNLYmOgDQU8e1EVrg+timGS3iDbeNZ2oooN/chwE4hgRCQ==`. These are checks on this version's bytes, not a promise that `latest` will never move.

| Artifact | Destination / asset ID | SHA-256 |
|---|---|---|
| [elivibe-1.1.0.zip](https://github.com/taibenvenuti/elivibe/releases/download/v1.1.0/elivibe-1.1.0.zip) | Standalone skill, `804017187` | `40f36eb3277e1123000e39e360e07ae65fd59d4635691c4184fabfca23c41151` |
| [elivibe-omp-1.1.0.tar.gz](https://github.com/taibenvenuti/elivibe/releases/download/v1.1.0/elivibe-omp-1.1.0.tar.gz) | Offline native package, `804017189` | `15fd430a7fa7e0a3c3b91d89b6733be33d3f798a5bd159ccb10096044e829b58` |
| [SHA256SUMS](https://github.com/taibenvenuti/elivibe/releases/download/v1.1.0/SHA256SUMS) | Two archive digests, `804017188` | `03e4c27b73dbadf3063cd8256340e3067f090ce0cc8089d4a90fc309779a174e` |
| [elivibe-1.1.0.tgz](https://registry.npmjs.org/elivibe/-/elivibe-1.1.0.tgz) | Public npm tarball, not a GitHub release asset | `50d5b467fc5ce467dd4a0f69e1e3573d38fa288fb0a9865cc2289ab76de20bbb` |
| `elivibe-codex-1.1.0.zip` | Directory preparation only, not submitted | `480de24645eee6c81a1c9f2a64c97b5b6db6d7aacf7b1350f91243cd7d84fef9` |

To reproduce, use [published mode](release.md#published-reproduction-or-candidate-rehearsal) with tag `v1.1.0` and the separate [directory ZIP recipe](release.md#directory-preparation--local-only). All skill copies share SHA-256 `4f9f9238e6d4f5e4209da38cde055595cf535171698044970d8325f29bf40e4f`. npm and the offline native archive each have six regular files, all `0644`. A preliminary local npm pack with `0600` member modes was rejected; do not substitute it. The shipped README describes the release commands and links here for availability. A change on `main` does not change the tagged guides, assets or registry bytes.

### v1.1.0 public consumer acceptance — Linux x64

These release-time checks used real hosts and scripted model replies. They establish installation and lifecycle behavior on the versions listed, separately from the later live teaching samples.

| Host | Public acquisition, invocation and removal | Evidence boundary |
|---|---|---|
| Codex CLI 0.162.1 | GitHub marketplace resolved the release tag and installed all seven exact files. The public ZIP supplied identical skill and policy bytes. Each route discovered one skill. Seven native selection turns distinguished ordinary input, `$elivibe:elivibe` (plugin) and `$elivibe` (ZIP). Removal kept the unrelated skill. | Six packaged conversation turns with scripted inference: actual coding changes before and after, exact handoff and delivered supplement in follow-up, unchecked outcome and missing source. No live answer. |
| Claude Code 2.1.291 | `--scope local` marketplace checkout matched the release SHA, and all seven installed files matched. ZIP had all four exact members. Each route exposed one command: `/elivibe:elivibe` or standalone `/elivibe`. Scoped removal preserved unrelated skills and scratch files. | Scripted turns carried focused arguments and source inline, followed up without reinvocation, and later completed a real `Read`. No authenticated live route. |
| Oh My Pi 19.2.1 | The GitHub tag installed all 57 tracked files; public npm and the linked public offline archive each matched all six reviewed files. Each exposed one extension and one skill. The ZIP exposed only the skill. All removals preserved unrelated registrations and files. Both retained offline rollback and public npm pinned rollback restored 1.0.0. | Nine scripted requests on public npm, eight each on GitHub and offline native, and five on the standalone ZIP. Native routes exercised Manual, source-bound `more`, explicit tool veto and real ordinary writes. No inference credentials or extra endpoints were used. The npm dependency and installed lock integrity matched the actual public tarball; the registry test used pinned reinstall, not `upgrade`. |

The public GitHub source ZIP fallback also identified the release SHA and contained the same skill and policy. No official directory listing was requested. See the [compatibility matrix](compatibility.md) for which versions and routes were exercised in each kind of check.

## Historical cross-harness candidate evidence

Base: `15d6d849677b1509396352ff3e5348a4bff33852`, [green main CI](https://github.com/taibenvenuti/elivibe/actions/runs/46066913459). Branch: `feat/cross-harness-skills`. The pinned analyzer evaluated the three docs commits since `v1.0.0` plus the proposed squash `feat(skills): support Codex and Claude Code`: **minor → 1.1.0**. These checks concern the candidate, not verification of a subsequently published route.

| Gate | Current evidence |
|---|---|
| Baseline | Remote `main` and the peeled tag matched the revisions above; GitHub listed the three v1.0.0 assets and npm `latest` resolved to 1.0.0. |
| Codex | CLI 0.162.1, Linux x64. At `e13eb23`, installed ZIP and local marketplace, tested actual picker and turn delivery: `$elivibe` standalone, `$elivibe:elivibe` packaged. Ordinary input omitted the skill; explicit input included its complete body. Six synthetic turns covered prior answer, focus, missing evidence/source and return to coding. Fixture update/rollback and removal preserved an unrelated skill. Independent review repeated installation and the policy-negative control; corrected listing wording, icon checks and npm keywords. Existing host route returned HTTP 401 **before its first model answer**. No live explanation or quality claim. |
| Claude Code | CLI 2.1.291, Linux x64. At product checkpoint `d038ddf`, both strict validations passed; one packaged `/elivibe:elivibe` (standalone `/elivibe`). A real CLI with loopback replies delivered working sample code, carried the focus and earlier answer inline, and later used an ordinary read tool. Source, update, scope, disable/enable and removal checks preserved unrelated files. Independent review checked scoped discovery, including overlapping user/project registrations. No Claude login was available; no live request or answer. |
| Shared distribution | `d038ddf` has the narrow licensed `skills/` plugin root, inert PNG, two compatibility manifests and one teaching file. The portable ZIP adds Codex policy, and both release archives now carry the root README. 60 packaging tests passed during integration. This is not yet evidence for a public 1.1.0 tag, npm package or directory listing. |
| Co-installation | With both skill plugins installed and the full OMP package linked in one disposable home at `2391a87`, `omp skill list --json` reported one hidden `elivibe` from `omp-plugins:user`; the registration reported one native extension. Unregistering OMP removed its skill, leaving both other hosts' packages enabled. This does not cover deliberately installing additional standalone copies. |
| Release rehearsal | `2391a87a101e5c4ed662a89340dbac09932de05f`: full proposed squash history selected `v1.0.0` → **1.1.0** (synthetic commit `84ef049b18bb2f1596f79a213c9449ca2a7d7d6c`, not a merge). On post-release main `15d6d84`, published mode reproduced all four v1.0.0 hashes below; candidate mode refused its already released manifest version. The public npm version endpoint for 1.1.0 returned 404, `latest` was 1.0.0 and `npm whoami` matched a listed maintainer. No publication was attempted. |
| Local checks | `sh dev/check`: 85 Python tests, 22 Node tests and 11 pinned release-rule fixtures. OMP 19.2.1: full Git source export, linked native archive, npm tarball and standalone ZIP; 28 ordinary scripted streaming requests. The explicit tool veto held, normal work retained its tools, and registry fixture update and rollback preserved an unrelated registration. The driver and workflow both require a matching Git source archive. |
| Review | Independent product/privacy review found a missing source-archive argument in the candidate release recipe; fixed without changing the historical driver. Release-integrity review compared all five digests and archive members to the source, repeated the directory ZIP, and checked the no-publication workflow and npm ownership/integrity gates. Both the bootstrap v0.1.0 and v1.0.0 artifacts reproduced without moving their tags. |
| Remote acquisition | At `40e1db2e793a33dca26e10333cdde5af74327891`, both marketplace checkouts resolved the public preview branch to the reviewed SHA. Codex's seven cache files matched, and Claude's catalog, manifest and skill matched. Both ran explicit and ordinary follow-ups with scripted responses, refreshed the same ref, and disabled/re-enabled/removed the plugin without touching an unrelated skill. Both also exercised the reviewed standalone ZIP. OMP's GitHub install matched all 57 tracked regular files, plus its own `.bun-tag` marker; it exposed one skill and one extension and preserved an unrelated registration on removal. |
| Moving preview | `40e1db2` → `7de7e81`, both version 1.1.0: Codex marketplace upgrade refreshed the installed files immediately; re-add kept the seven exact files. Claude refreshed the marketplace clone, but `plugin update` left the old installed commit and cache. The independent reviewer updated it with a local-scope uninstall/install, preserving the marketplace and unrelated skills. Fresh Codex and Claude installations and both standalone routes passed on these bytes. |
| Hosted checks | [Draft PR #6](https://github.com/taibenvenuti/elivibe/pull/6). On the [first reviewed push](https://github.com/taibenvenuti/elivibe/actions/runs/46073149895), **product** and **native** passed. Both initially fetched synthetic merge `6ad1314d398f26213be1a275db67e0c50a2eee53`, then checked out and tested the identical-tree head `40e1db2e793a33dca26e10333cdde5af74327891`. Use [current-head checks](https://github.com/taibenvenuti/elivibe/pull/6/checks) for later revisions; don't attach an older run to a new commit. |
| Previous audit A–F | A: inspected the packed npm README; all 13 final-input destinations at `7de7e81` resolved, including anchors (feedback requires GitHub sign-in). B: documented and exercised pinned npm reinstalls and rollback, not an untested `upgrade`. C: separated published replay and candidate rehearsal. D: subsequent npm procedure checks ownership, exact bytes, integrity, `latest` and already-matching publication; read-only reconciliation matched v1.0.0. E: documented the original-source requirement on `more`. F: expanded Oh My Pi, corrected package keywords and separated historical evidence from current guidance. |
| Newcomer walkthroughs | Three reviewers started independently at the README. The Codex reviewer installed the ZIP and GitHub plugin, selected the qualified skill in the TUI, inspected the actual request and checked follow-up and removal. The Claude reviewer installed both routes, observed namespaced command discovery and inline `ARGUMENTS` with the original handoff, resumed without reinvoking, and removed only the local registration. The OMP reviewer installed the public unversioned npm command (`1.0.0`), exercised controls, pinned reinstall, GitHub SHA, linked archive and standalone removal. The guidance now distinguishes npm specs, Git refs and actual symlink targets; the OMP reviewer confirmed the correction. Readers also identified obsolete links to preview status and an earlier guide. These are technical walkthroughs, not reader outcomes. |

### Superseded preview builds — not release digests

Signed distribution inputs: `0b28b8fea5ce76b4f240e35b780e71f02d98b5b7`; local output `results/1.1.0/0b28b8fea5ce76b4f240e35b780e71f02d98b5b7/` (ignored, not a public download). [Rebuild from the reviewed commit](release.md#version-and-contents). The standalone ZIP contains the canonical skill, explicit Codex policy, README and license. Native and npm each contain the OMP adapter, core, skill, manifest, README and license. A directory ZIP is separate: Codex manifest, skill and policy, inert icon, plugin README and license. All ship the same skill bytes; no portal validation or submission.

The directory recipe uses UTC to eliminate timezone-dependent ZIP timestamps. The preview guide at `5012233` included the verified Claude same-version reinstall. The [preview receipt](https://github.com/taibenvenuti/elivibe/pull/6#issuecomment-7229106181) records that earlier head. **Do not use the hashes below to verify v1.1.0 downloads.** The final onboarding correction replaced the preview branch, variable setup and development-document permalinks with direct versioned commands and release guides. This intentionally changes the packaged README/metadata, not the teaching skill or executable integration. See [PR #6](https://github.com/taibenvenuti/elivibe/pull/6) for the superseding reviewed build.

| File | SHA-256 |
|---|---|
| `github/elivibe-1.1.0.zip` | `c2eb83005123dfb34080e20be722a180ed2fb808e1c3a8c9d5e0959989beba5e` |
| `github/elivibe-omp-1.1.0.tar.gz` | `ee9f3646d6e0416c7b7acad04c2712880e47b722865f2a89fcc52920b817654a` |
| `github/SHA256SUMS` | `192a758a40302d18f3313bd546ab1ef14688c28de1e7a2cd5853a08854c52685` |
| `npm/elivibe-1.1.0.tgz` | `04fc6665e6db3ac3298f8c587a5285e3abf70045488b6ddcce060dcfe7788e52` |
| `directory/elivibe-codex-1.1.0.zip` (not a GitHub release asset) | `0df433dee8d6523ead12a74f5cd27dd202c81d22ff37fce60123f9ce42d687b7` |

## v1.0.0 release record

**Breaking change:** v1.0.0 uses the ordinary host conversation for teachable handoffs and no longer offers v0.1.0's isolated report routes, independent model/judge selection or route grants. This changes what can reach the model. The pinned analyzer selected `major` for the reviewed squash subject `feat(omp)!: explain handoffs in the host conversation`. See [privacy](privacy.md) and [migration](installation.md#move-from-a-v010-linked-install).

**Previous release:** [v0.1.0](https://github.com/taibenvenuti/elivibe/releases/tag/v0.1.0), commit `fe5ae8a9427b8d25a82b09c6186ab17b95b9882d`. Its [accepted hosted run](https://github.com/taibenvenuti/elivibe/actions/runs/45996234687) applies to that version and its isolated model routes. Its tag and assets remain unchanged.

## Release checks

| Gate | Evidence |
|---|---|
| Scope and migration | [ADR 0005](../design/adr/0005-host-managed-teaching-and-distribution.md) preserves the original report, teaches alongside it, and supersedes the side client. Use [installation](installation.md) to migrate; see [privacy](privacy.md) before using ordinary conversation on a report. |
| Independent review | Fresh code and product/package reviews examined the baseline-to-candidate changes. Review identified the breaking version and time-sensitive install instructions embedded in the npm README. Migration explains resumed Light mode. A fresh reader reviewed the install, fictional handoff, follow-up, migration and feedback journey; that is not a reader outcome study. |
| Test responsibilities | [Development](development.md#what-survived-the-removal-of-the-side-client) maps the old suite's responsibilities to current command, replay and native checks. New regressions distinguish a missing durable explanation marker from a new ordinary handoff. |
| Protected merge and hosted CI | [PR #2](https://github.com/taibenvenuti/elivibe/pull/2) was squash-merged from `577aca73e8f5a09e5b03c1a9161e2b162bc65a0f` with an identical tree. Both the product and native jobs passed on the [actual release commit's main push](https://github.com/taibenvenuti/elivibe/actions/runs/46060633972). |
| Real model and reader evidence | [Actual synthetic-input model walkthrough](product-qa.md#observed-development-walkthrough): OMP 19.2.1 ACP / `openai-codex/gpt-6.2-astra` at `b85ae4420c`; three same-model turns, no observed tools. No independent reader outcomes. [Earlier Windows archive scope](compatibility.md) does not establish Windows registry or Git-source support. |
| GitHub source | Fresh OMP 19.2.1 on Linux x64 installed both the full release SHA and exact public `v1.0.0` tag. The tagged archive matched the reviewed files. Discovery, ordinary first use, `more`, and clean removal passed with synthetic replies. |
| Public archives | Independent anonymous downloads matched the verified draft assets and checksum manifest. On OMP 19.2.1, Linux x64, both the linked native archive and the standalone skill passed discovery, first use and removal, preserving unrelated registrations and files. The native and fixture registry checks exercised 27 isolated ordinary synthetic requests; this was not a live-provider trial. |
| Public npm | Anonymous pinned and `latest` lookups resolved to `1.0.0`. Registry integrity and the canonical download matched the approved tarball. A fresh unauthenticated profile on OMP 19.2.1, Linux x64, passed installation, command and skill discovery, Manual/Light/Full behavior, bare `/elivibe`, `more`, and removal without disturbing an unrelated plugin. The run used 21 synthetic requests, not a live provider. Fixture update and rollback passed separately in a disposable registry. |

## Verified artifacts

The three public GitHub assets and the public npm tarball were built from the exact release commit, not the later documentation closure. All distributions use the same regular canonical skill and MIT license. The native archive includes the manifest, core and adapter; the npm tarball also includes the release commit's README. The npm tarball is not a GitHub asset.

| File | SHA-256 |
|---|---|
| [elivibe-1.0.0.zip](https://github.com/taibenvenuti/elivibe/releases/download/v1.0.0/elivibe-1.0.0.zip) | `450cf51dbf2feae055cdeedacac333270d7a9540744a7a63abe138f566b69059` |
| [elivibe-omp-1.0.0.tar.gz](https://github.com/taibenvenuti/elivibe/releases/download/v1.0.0/elivibe-omp-1.0.0.tar.gz) | `3b5a4a21b8f22cee6d9b76b0ac8fb2982e833c5305ea2bb4fed6d28954cd0840` |
| [SHA256SUMS](https://github.com/taibenvenuti/elivibe/releases/download/v1.0.0/SHA256SUMS) | `8dbfc1d120874d7ace6ed0bfb2a704fa1e6feb22457259bb6e5d748b685d4f8b` |
| [elivibe-1.0.0.tgz](https://registry.npmjs.org/elivibe/-/elivibe-1.0.0.tgz) | `5954851ee4f7a621eda8ed5d4bffbc63e3e945cabeb807bf7432ffb49947db5c` |

The v1.0.0 evidence above is historical; it does not extend the coverage of the published 1.1.0 walkthroughs.
