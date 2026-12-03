# Pi terminal qualification

**Pi slice 1 shipped in [v3.1.0](https://github.com/taibenvenuti/elivibe/releases/tag/v3.1.0). The terminal package is available in [v3.1.1](https://github.com/taibenvenuti/elivibe/releases/tag/v3.1.1) as a GitHub release archive only, with no npm or other registry route.** Engineering and live teaching are separate gates. The deterministic results below qualify the package; they are separate from the historical [preliminary checkpoint](https://github.com/taibenvenuti/elivibe/tree/6653daef71b06be532b6553fb3e8cbb3b606d21b), which recorded HTTP 401 before the model produced the source handoff. That attempt provides no live explanation, follow-up, or teaching-quality result. It does not invalidate deterministic routing evidence or prevent qualifying a native package. Neither type of evidence measures human learning.

## Pins and standalone route

Linux x64, Node 24.21.0. On 2026-11-30, GitHub stable and npm `latest` both identified Pi 1.7.0. The [upstream tag](https://github.com/earendil-works/pi/releases/tag/v1.7.0) resolves to [`fb0fe823`](https://github.com/earendil-works/pi/tree/fb0fe823539f6d04850f6e34748c01f01f212e1f). The [npm distribution](https://registry.npmjs.org/@earendil-works%2Fpi-coding-agent/1.7.0) matched its registry integrity and SHA-1 `c7eacb2e8f8a187587fb60cf340d9edf26a6565e`; its executable reported `1.7.0`. npm did not supply a `gitHead`. The version match is not a reproducible-build claim.

To reproduce the **standalone discovery route**, start from [eliVibe `cf66284`](https://github.com/taibenvenuti/elivibe/tree/cf66284c9e854d1ffef3e2fd6f2ca1e0fc2aa688) with the pinned Pi executable on `PATH`. Use a new private profile, not an existing Pi configuration:

```sh
checkout=$(git rev-parse --show-toplevel)
scratch=$(mktemp -d)
agent_dir="$scratch/agent"
mkdir -p "$agent_dir/skills/elivibe" "$scratch/project" "$scratch/home"
git -C "$scratch/project" init -q
cp "$checkout/skills/elivibe/SKILL.md" "$checkout/skills/elivibe/LICENSE" "$agent_dir/skills/elivibe/"
(cd "$scratch/project" && env -i PATH="$PATH" TERM="${TERM:-xterm}" HOME="$scratch/home" pi --offline --agent-dir "$agent_dir")
```

Invoke `/skill:elivibe Does the producer's commit prove the subscriber applied the update exactly once?` after the ordinary [queue handoff](../tests/fixtures/technical-handoff.md). Ask the follow-up as normal text. Pi expands the skill into an ordinary user turn; it does not bind a source or enforce a tool veto. The example creates a clean discovery profile, not provider credentials or a network sandbox. Use the [native verification rules](integration-authoring.md#verify-and-report) before sending a prompt.

To remove only the two installed files, exit Pi, run the following in the same shell, then restart. Do not clear the skills directory or change project trust.

```sh
rm -- "$agent_dir/skills/elivibe/SKILL.md" "$agent_dir/skills/elivibe/LICENSE"
rmdir -- "$agent_dir/skills/elivibe"
```

## What the terminal exercised

The native terminal ran inside an unprivileged loopback-only sandbox with a private agent directory, an unrelated control skill and no credentials. Nine Chat Completions requests were captured. The installed canonical `SKILL.md` had SHA-256 `38dfecffd1686292299c886a664d8aa1e5aea494349fec68ae062e15c5b5089d`. The separate live attempt had read-only native authentication and exposed only `write`; default tool behavior below was tested in the synthetic run.

| Capability | Evidence and limit |
|---|---|
| Explicit discovery and invocation | In the isolated terminal the user-scoped canonical skill was available for explicit selection. On the teaching request the loopback received the exact skill body and unchanged three-line assistant handoff. `disable-model-invocation` keeps the skill out of ordinary discovery metadata sent to the model, not out of the terminal command list. |
| Ordinary follow-up, source-free question and continuation | Later requests carried the prior report and scripted explanation without a new activation. In a fresh session, a focused concept question expanded the skill with no earlier assistant answer. Pi kept its default tool schemas and executed a real `write` on an inert fixture. This establishes routing and tool behavior, not model judgment. |
| Standalone lifecycle | Replaced the v1.1.0 skill with the canonical skill and used `/reload`: zero provider requests. After removal and cold restart, the former command became literal input; the unrelated control still completed and expanded. No trust file changed. This was file replacement, not package update or an exercise of project-trust denial. |
| Live semantics | **Blocked.** One authorized attempt on the configured `openai-codex/gpt-5.6-terra` route returned HTTP 401 at the seed prompt. No retry, replacement provider, endpoint override, copied credentials or change to shared trust. The response does not diagnose why the route rejected this request. |
| Scope exclusions | No automatic modes, persistent preferences, source binding, native tool veto or production context isolation. |

No evidence established that the rejected route's authentication changed. To unblock live qualification, the owner can sign in to their existing account from Pi's normal profile with `/login openai-codex` (or `pi auth login openai-codex` in an interactive shell). Signing in updates stored auth and is not proof of model access. No sign-in, authentication probe, or live retry was performed during package work.

## Native implementation boundary

Pi's [package contract](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/docs/packages.md) declares extensions and skills in `package.json#pi`. Its [extension loader](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/src/core/extensions/loader.ts) runs executable code in-process. Project trust is not a sandbox. An explicit skill selection does not grant permission to install or run an extension. A pinned reinstall is not proof that `pi update` advances pins.

The [dispatch path](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/src/core/agent-session.ts) handles a registered command before inference. The package uses only `ctx.ui.notify` to show a transient terminal hint; it never submits a prompt or changes session state. Teaching follows the canonical `/skill:elivibe [question]` path and stays inline. The [archive instructions](installation.md#pi-terminal) use the local-directory route for the public GitHub release archive; no other acquisition route is established.

<a id="install-the-candidate-archive-in-an-isolated-profile"></a>

### Install the archive in an isolated profile

Use Pi 1.7.0. Download [elivibe-pi-3.1.1.tar.gz](https://github.com/taibenvenuti/elivibe/releases/download/v3.1.1/elivibe-pi-3.1.1.tar.gz) and [SHA256SUMS](https://github.com/taibenvenuti/elivibe/releases/download/v3.1.1/SHA256SUMS) from the same GitHub release, then run from the download directory. When testing a different release or rehearsing a candidate, set `version` to the exact version under test and use the matching archive and manifest:

```sh
version=3.1.1
archive="elivibe-pi-$version.tar.gz"
checksum=$(awk -v target="$archive" '$2 == target { line = $0; count++ } END { if (count != 1) exit 1; print line }' SHA256SUMS) || exit 1
printf '%s\n' "$checksum" | sha256sum --check --strict - || exit 1
scratch=$(mktemp -d)
tar -xzf "$archive" -C "$scratch" || exit 1
package_dir="$scratch/elivibe-pi-$version"
agent_dir="$scratch/agent"
mkdir "$agent_dir" "$scratch/home" "$scratch/project"
(cd "$scratch/project" && env -i PATH="$PATH" TERM="${TERM:-xterm}" HOME="$scratch/home" PI_OFFLINE=1 \
  pi install --agent-dir "$agent_dir" "$package_dir") &&
(cd "$scratch/project" && env -i PATH="$PATH" TERM="${TERM:-xterm}" HOME="$scratch/home" \
  pi --offline --agent-dir "$agent_dir")
```

In the terminal, `/elivibe-status` shows the invocation without credentials or a model call. Use `/skill:elivibe [question]` to ask for teaching through Pi's ordinary model route. The brackets describe optional prompt text, not literal brackets to type.

The local source is registered by path, not copied. Keep the extracted directory in place while registered. Do not mix the packaged and standalone copies in one profile. To unregister the local package without deleting the directory:

```sh
(cd "$scratch/project" && env -i PATH="$PATH" TERM="${TERM:-xterm}" HOME="$scratch/home" PI_OFFLINE=1 \
  pi remove --agent-dir "$agent_dir" "$package_dir")
```

Restart Pi with the same profile to check removal. In pinned Pi 1.7.0, startup consumes `--agent-dir` before dispatching package commands. The package parser does not accept `--offline`, so install and remove use `PI_OFFLINE=1` instead. Neither the personal profile nor the checkout is the target of install, run, or remove. Do not pass the repository root or the published OMP npm package to Pi. Git and npm installs are separate routes and are not qualified here.

The local v3.1.0 candidate passed install, reload, restart, reinstall and removal in disposable profiles. On cold start Pi itself initialized profile files; invoking status showed the hint with no model request or new session. In the already initialized profile, status and reload left configuration and session bytes unchanged. Status was absent from the model-bound requests and the saved conversation during a scripted handoff and explicit teaching turn. The original report, expanded skill turn and scripted lesson persisted and resumed normally. Unrelated skill and extension resources remained active; install and removal changed only the package list. This does not qualify project-scoped trust prompts or other client surfaces for status rendering.

Native RPC discovery counted exactly one `skill:elivibe` and one `elivibe-status`, both from the installed user-scoped package. A separate scripted ordinary turn made two loopback requests and executed Pi's real `write` tool; only the inert fixture was created, the native tool result persisted, and neither request contained eliVibe instructions.

The public v3.1.1 archive was checked against the published manifest, then exercised in isolated Pi 1.7.0 profiles on Linux x64 with Node 24.21.0. Scripted checks covered explicit skill routing, local status, ordinary continuation, rollback to the retained v3.1.0 archive, and removal without disturbing unrelated resources. This verifies the public archive route, not live teaching.

## Why skill instructions replay

Pi 1.7.0 [expands the slash request before prompt dispatch](https://github.com/earendil-works/pi/blob/fb0fe823539f6d04850f6e34748c01f01f212e1f/packages/coding-agent/src/core/agent-session.ts#L2214-L2328). The skill block and question become one ordinary user message; the session persists that expanded message on `message_end`. The [active-branch projection](https://github.com/earendil-works/pi/blob/fb0fe823539f6d04850f6e34748c01f01f212e1f/packages/coding-agent/src/core/session-manager.ts#L476-L579) replays it on ordinary turns and resume. This is not repeated activation, and a collapsed terminal display does not reduce the input. [Compaction](https://github.com/earendil-works/pi/blob/fb0fe823539f6d04850f6e34748c01f01f212e1f/packages/coding-agent/src/core/compaction/compaction.ts#L861-L917) can also send the projected text to a separate summary request.

One research lead is a branch-local native `context_edit` after a successful explicit turn. It can replace an exact message in the model projection without rewriting the transcript; native compaction and branch summarization consume projections. It cannot change a summary already sent, and a branch before the edit may not inherit it. Per-request `context` hooks do not update that durable projection. Before considering a projection edit, establish exact invocation identity and prove it preserves the user's question, technical report, explanation and natural references through retry, resume, branching, compaction and provider-specific continuation. No hook or filtering was implemented or tested here.

## Context cost on the wire

The [paired protocol](context-efficiency.md#measure-a-native-pair) used native **RPC** in private loopback profiles: unmodified Pi versus Pi with only the exact canonical skill. Within each pair, the serializer, `scratch-fixture` model, input questions, scripted answers, tools, system prompt, permissions and starting history matched. The standalone arm explicitly selected the skill; the control asked the equivalent question. Each conversation comprised a handoff, explanation, two ordinary follow-ups and a return to work. A separate lifecycle case added restart/resume, a 503 followed by a retry, a sibling fork, forced compaction and a post-compaction turn. Counts include failed requests.

| Conversation | Requests per arm per route | Chat Completions wire bytes, control → skill | Anthropic Messages wire bytes, control → skill | Reference input text tokens on **each** route, control → skill (Δ) |
|---|---:|---:|---:|---:|
| Trap | 5 | 29,768 → 39,280 | 30,278 → 39,790 | 2,965 → 4,805 (+1,840) |
| Source | 5 | 29,855 → 39,367 | 30,365 → 39,877 | 2,945 → 4,785 (+1,840) |
| Boundary | 5 | 29,872 → 39,384 | 30,382 → 39,894 | 2,949 → 4,789 (+1,840) |
| Lifecycle, including auxiliary requests | 10 | 57,153 → 73,799 | 58,137 → 74,783 | 5,896 → 9,116 (+3,220) |

Three measures use the captured HTTP request body, excluding transport headers. **Wire bytes** count the complete serialized UTF-8 body, including framing and tool schemas. **Visible text bytes** sum the UTF-8 sizes of the decoded system and message text blocks, without inserting separators. **Reference input-text tokens** join those same blocks in order with one LF between blocks, encode the joined text for that request with `tiktoken` 0.12.0 (`o200k_base`), then sum across requests. The text measures exclude schemas, roles, framing and non-text blocks. Neither text counts nor wire bytes are billed usage; real-provider input/cache/output accounting and server-side continuation are unknown.

- **Discovery:** zero marginal system bytes and zero requests. RPC listed one `skill:elivibe` registration in the standalone arm; the ordinary handoff request had no skill block.
- **Instruction versus history:** the explanation added one 2,352-byte block (2,253 body + 99 wrapper). Pi stored it in the user turn, then replayed it three times (7,056 bytes total) without reactivating the skill. Each of those four requests was 2,378 wire bytes larger, or +9,512 over five turns. No extra inference request.
- **Output versus replay:** first scripted explanations were 91, 93 and 95 bytes respectively, equal across arms. By the continuation the sessions retained 265, 271 and 277 bytes of educational replies; cumulative exact reply text replayed was 529, 541 and 553 bytes. Paired output and reply-history deltas were zero by construction. These are not measurements of how long a real model answers.
- **Other paths:** both 503 and retry replayed the block (+4,756 wire bytes together); forced compaction embedded the skill and lesson in a summary request (+2,378). Sibling and post-compaction requests had zero byte delta. Local session naming made zero requests; no separate title request was captured in this run. No product control or retrieval mechanism existed to measure. Other serializers, opaque provider state and billing are unknown.

### Increment attributable to the native package

The same RPC fixtures compared the existing control and standalone captures with the exact installed local package, using the same two serializers and reference tokenizer. Totals cover three short conversations and the lifecycle probe per serializer. Each arm sent **25 requests per serializer**.

| Arm | Chat Completions wire bytes | Anthropic Messages wire bytes | Visible text bytes (no added separators), either | Reference input-text tokens (LF-joined), either |
|---|---:|---:|---:|---:|
| A — unmodified | 146,648 | 149,162 | 67,103 | 14,755 |
| B — standalone | 191,830 | 194,344 | 111,829 | 23,495 |
| C — installed | 192,438 | 194,952 | 112,437 | 23,685 |
| C − B | +608 | +608 | +608 | +190 |
| C − A | +45,790 | +45,790 | +45,334 | +8,930 |

The independent recount of the same captured bodies found 132 LF join separators per arm and serializer. Counting those separators gives 67,235 / 111,961 / 112,569 joined-text bytes for A / B / C; the table uses the separator-free measure instead. The marginal byte counts are unchanged.

Every installed request matched the corresponding standalone request after normalizing only Pi's skill path and references directory. In this fixture, those paths add 32 bytes and 10 reference tokens per occurrence (19 occurrences per serializer); they vary with installation location. There was no marginal system text, model discovery metadata, bookkeeping, extra skill copy, or request. Handoff, sibling and post-compaction had zero delta. Scripted answers were identical; the stored expanded block in the lifecycle probe was 2,384 bytes versus 2,352 standalone. Billing, opaque provider state and real-model output remain unmeasured.

## Isolated renderer experiment

The unchanged upstream [entry-renderer example](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/examples/extensions/entry-renderer.ts) was loaded only in disposable profiles. It uses `appendEntry` and `registerEntryRenderer`, **not** a hidden assistant message or a provider-payload filter. The inline arm got a scripted acknowledgement plus lesson in one ordinary answer. In the card arm, the responder supplied only the acknowledgement and the fixture supplied the already-separate lesson via `/status-card`. No output was split, no stored message was removed, and no retrieval was added.

Three matched terminal conversations per serializer used distinct report, user and lesson markers. Both arms sent **13 requests per conversation**, including a failed request and retry, branch summary, compaction traffic, sibling and return-to-original turns. Values are absolute wire bytes; differences are card minus inline.

| Fixture | Chat Completions, inline → card | Anthropic Messages, inline → card | Δ bytes on each route |
|---|---:|---:|---:|
| Restore | 91,182 → 90,134 | 92,250 → 91,202 | −1,048 |
| Queue | 91,036 → 89,948 | 92,104 → 91,016 | −1,088 |
| Cache | 90,916 → 89,860 | 91,984 → 90,928 | −1,056 |

In the terminal, the card rendered on append and after restart with `--continue`. The local session retained the exact report and a separate `custom` entry. `/tree` navigation redrew only the active sibling's card. RPC delivered a raw `entry_appended` event, not the terminal rendering; `get_messages` omitted the card. JSON print mode emitted the raw event without rendered card text. ACP, export and other client surfaces were not tested.

The exact report remained available on subsequent requests in both arms. Inline lesson text reached the follow-ups, retry, branch summary and compaction input; it was absent on the sibling and post-compaction turns in this fixture. The separate card's lesson marker reached **none** of the 13 requests per conversation, including summary traffic. There was zero wire-size difference on handoff, explanation input, sibling and post-compaction turns. This is measured outbound text, not proof about hidden state at a real provider.

**Disposition: keep teaching inline.** When the user asked about a label from the card, the terminal still showed it, but the model request lacked the label needed to answer. Scripted answers cannot prove comprehension; smaller requests do not justify breaking that reference. An entry renderer is useful for data that is already separate, not a way to turn an ordinary answer into display-only teaching.
