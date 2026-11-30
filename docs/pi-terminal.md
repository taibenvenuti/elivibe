# Pi terminal qualification: standalone skill only

**No native eliVibe package was built or published.** The first live prompt on the authorized Pi account returned HTTP 401 before the model produced the source handoff. There is no live explanation, follow-up, or teaching-quality result. Scripted provider responses do not close that gate. Do not install the OMP package in Pi or expect `/elivibe-status`.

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
| Pi package, native status, installed-artifact lifecycle | **Not implemented or tested.** No inference, transcript-mutation, restart, update, removal or performance claim for a product command. No automatic modes, persistent preferences, source binding, native tool veto or production context isolation. |

## Native implementation boundary

Pi's [package contract](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/docs/packages.md) declares extensions and skills in `package.json#pi`. Its [extension loader](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/src/core/extensions/loader.ts) runs executable code in-process. Project trust is not a sandbox. An explicit skill selection does not grant permission to install or run an extension. A pinned reinstall is not proof that `pi update` advances pins.

The [dispatch path](https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/src/core/agent-session.ts) can handle a registered command before inference. `ctx.ui.notify` is a candidate for a terminal hint; source inspection is not installed-command acceptance. Keep teaching on the canonical skill. After independent review, the next bounded step is to repeat **only** the portable live fixture on a functioning, authorized ordinary Pi route. Revisit a native package only if that gate passes.

## Context cost on the wire

The [paired protocol](context-efficiency.md#measure-a-native-pair) used native **RPC** in private loopback profiles: unmodified Pi versus Pi with only the exact canonical skill. Within each pair, the serializer, `scratch-fixture` model, input questions, scripted answers, tools, system prompt, permissions and starting history matched. The standalone arm explicitly selected the skill; the control asked the equivalent question. Each conversation comprised a handoff, explanation, two ordinary follow-ups and a return to work. A separate lifecycle case added restart/resume, a 503 followed by a retry, a sibling fork, forced compaction and a post-compaction turn. Counts include failed requests.

| Conversation | Requests per arm per route | Chat Completions wire bytes, control → skill | Anthropic Messages wire bytes, control → skill | Reference input text tokens on **each** route, control → skill (Δ) |
|---|---:|---:|---:|---:|
| Trap | 5 | 29,768 → 39,280 | 30,278 → 39,790 | 2,965 → 4,805 (+1,840) |
| Source | 5 | 29,855 → 39,367 | 30,365 → 39,877 | 2,945 → 4,785 (+1,840) |
| Boundary | 5 | 29,872 → 39,384 | 30,382 → 39,894 | 2,949 → 4,789 (+1,840) |
| Lifecycle, including auxiliary requests | 10 | 57,153 → 73,799 | 58,137 → 74,783 | 5,896 → 9,116 (+3,220) |

Reference count: `tiktoken` 0.12.0, `o200k_base`. For each captured HTTP body, take system then message content in wire order, join text blocks with one LF, encode the whole text, then sum across requests. This excludes tool schemas, roles, framing and non-text blocks. Wire bytes include the actual envelope. Neither measure is billed usage; input/cache/output usage at a real provider and server-side continuation are unknown.

- **Discovery:** zero marginal system bytes and zero requests. RPC listed one `skill:elivibe` registration in the standalone arm; the ordinary handoff request had no skill block.
- **Instruction versus history:** the explanation added one 2,352-byte block (2,253 body + 99 wrapper). Pi stored it in the user turn, then replayed it three times (7,056 bytes total) without reactivating the skill. Each of those four requests was 2,378 wire bytes larger, or +9,512 over five turns. No extra inference request.
- **Output versus replay:** first scripted explanations were 91, 93 and 95 bytes respectively, equal across arms. By the continuation the sessions retained 265, 271 and 277 bytes of educational replies; cumulative exact reply text replayed was 529, 541 and 553 bytes. Paired output and reply-history deltas were zero by construction. These are not measurements of how long a real model answers.
- **Other paths:** both 503 and retry replayed the block (+4,756 wire bytes together); forced compaction embedded the skill and lesson in a summary request (+2,378). Sibling and post-compaction requests had zero byte delta. Local session naming made zero requests; no separate title request was captured in this run. No product control or retrieval mechanism existed to measure. Other serializers, opaque provider state and billing are unknown.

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
