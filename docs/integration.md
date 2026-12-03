# How eliVibe integrates with coding agents

See [ADR 0005](../design/adr/0005-host-managed-teaching-and-distribution.md) for the decision and [privacy](privacy.md) for what a normal host turn can disclose. This is a teaching layer, not a second agent that verifies the work.

The [portable skill](../skills/elivibe/SKILL.md) defines one teaching method. [ADR 0008](../design/adr/0008-capability-based-integrations.md) prioritizes coverage and the richest verified capabilities per surface. Use the [capability matrix](parity.md#current-feature-matrix) for behavior and limits, [compatibility](compatibility.md) for published routes, and the [roadmap](harness-roadmap.md) for research leads.

| Owner | Responsibility |
|---|---|
| [Portable skill](../skills/elivibe/SKILL.md) | How to teach: explain a mechanism, relationship or consequence without changing the evidence. It doesn't select modes or grant permissions. |
| [Core](../core/index.ts) | Interpret command arguments and preferences; compose guidance from the same skill. No provider, credential store, network client or file access. |
| [OMP adapter](../adapters/omp/index.ts) | Register one command, obtain the relevant branch's report, apply scoped teaching policy, restore preferences and let OMP deliver the answer. |
| OMP | Ordinary conversation, model/auth selection, prompt preparation, storage, compaction, tools, cancellation and host safeguards. Other extensions keep their own policy. |

The host owns authentication, inference, conversation, permissions and delivery on every route. An explicit explanation is an ordinary host turn. Where a native adapter supplies automatic teaching, it adds guidance to ordinary work rather than asking a separate model or judge to explain it.

## Explicit command

In the OMP adapter, use `/elivibe`, `/elivibe <question>`, or `/elivibe more`. Controls and missing-source cases that require a report are handled locally. For an explanation or focus request accepted while the host is idle, the adapter starts a normal OMP turn and forwards the user's own command as input. During `before_agent_start` it preserves the ordered host policy and appends a trusted teaching block for that preparation. This distinction matters: some Chat Completions routes serialize a *conversation* developer message as if the user had written it. OMP's top-level system policy is a separate path. `sendUserMessage` skips template/command expansion, so sending a literal `/skill:elivibe` is not a way to invoke the skill. Never interpolate report bytes, logs, prior interpretations or the focus question into system policy.

An existing handoff stays at its original message. The new assistant response is supplementary interpretation and remains in the host conversation so the reader can refer to what was actually shown. Repeated explicit requests are intentional. There is no side-client callback that can append a belated result to another branch. Don't queue a new explanation behind unrelated work; retry once the host is idle. Don't manufacture the missing source from an earlier interpretation or another branch.

Bare and `more` answer different questions. Bare selects the latest applicable completed ordinary answer. After a separately admitted explicit explanation, `more` uses that answer and **its own** retained source, not an unrelated intervening reply. In v3.0.0, an eligible Light/Full turn identifies a *whole answer*, not a separately identified lesson. Deepening that answer keeps the complete account, including caveats after any apparent lesson heading. The model must not assume teaching occurred, discard a suffix, or treat interpretation as proof.

OMP can replay fewer messages than it saves, for example after `/clear` or an unpaired tool call. With the [v3.1.1 OMP correction](status.md#omp-source-location-bug-fix), the adapter locates the selected message in the context OMP prepares for each request. If the message is missing or not uniquely identifiable, or a retry in the same turn would locate it differently, the request is refused before teaching. The adapter does not reconstruct missing evidence. Deliberate selection of an earlier retained report remains separate work.

With this correction, finding the source is not enough for `more`. The adapter must put its locator in the trusted system policy for the request that produced **that completed answer**. A tool call and its continuation can belong to the same explanation turn but produce different assistant messages. Confirmation from the first request does not carry over. Without proof for the completed answer, `more` refuses rather than selecting an older explanation. An unchanged placeholder asks the model not to guess; if something removed it, there is no evidence even that this fallback reached the model.

The OMP adapter saves and restores mode and depth through native `elivibe-settings` session entries on the current branch. It reads those two fields only; `adaptive` maps to `auto`, and old model, judge and approval fields have no effect. A content-free turn marker associates an interpretation with its source. It isn't the explanation and doesn't replace the assistant message. If compaction removes the source for a bare or deeper request, ask for a fresh handoff; don't silently treat the summary as the original. A focus question does not require a retained handoff: it can use one if relevant, or ask about a concept without claiming that a particular system uses it.

During an explicit explanation the adapter vetoes tools at OMP's `tool_call` hook; it doesn't replace the host's active tool list or hide every schema from the model. A model can ask for a tool and receive a refusal. Native policy and other extensions are not under eliVibe's control. The automatic modes leave ordinary task tools alone. Teaching instructions are not enforcement of output quality or format. See the [native checks](development.md#native-omp-smoke) for how to distinguish payload, tool execution and displayed output.

### OMP Codex WebSocket and `more`

In v3.1.1, a Codex explanation can arrive after a blocked tool call on WebSocket but still be ineligible for `/elivibe more`: OMP's chained continuation has the tool result, not the teaching instruction that locates the handoff. The tool is still blocked, ordinary follow-ups still work, and WebSocket explanations that finish without that continuation can still seed `more`. [Published v3.1.0 allowed `more` after that continuation](status.md#omp-source-location-bug-fix).

If you just want to go deeper, ask a follow-up in chat or use `/elivibe explain <question>` with the relevant non-sensitive facts. To use source-bound `/elivibe more` after a valid tool continuation, switch OMP's Codex transport to SSE. Add this to OMP's active agent `config.yml` (normally `~/.omp/agent/config.yml`; for a named profile, `~/.omp/profiles/<name>/agent/config.yml`). If that agent already uses `config.yaml`, edit it instead. Keep any existing `providers` entries:

```yaml
providers:
  openaiWebsockets: "off"
```

If your launch environment sets `PI_CODEX_WEBSOCKET`, clear that override before restarting OMP. With the original handoff still available, run a fresh `/elivibe` explanation for it, then use `/elivibe more`. Changing transport does not make the earlier WebSocket answer eligible. This is an OMP setting, not an eliVibe preference.

## In-turn teaching and discovery

Manual (default) and Off inject no automatic teaching. Light appends a selective policy to ordinary task preparation. Full asks the same model to teach with meaningful handoffs. Both preserve prior host instructions and put the source account first. If the task is trivial, opts out or requires a strict output format, the ordinary answer alone is appropriate. No second request judges or expands the answer automatically. The model can still misunderstand instructions: check generated examples separately from wiring.

Scoped policy can change a provider's cacheable prompt prefix. Reusing the active model does not guarantee a cached, free or fixed-latency explanation; provider billing and cache behavior vary. Keeping teaching instructions attached to every turn merely to improve cache reuse would change Off and Manual. See the [paired context measurements](parity.md#context-and-efficiency-matrix) for observed request text rather than an estimate of provider charges.

The package exposes one regular `skills/elivibe/SKILL.md`. OMP 19.2.1's `disable-model-invocation: true` excludes the bundled skill from the automatic catalog without disabling the interactive `/skill:elivibe` command when host skill commands are enabled. This explicit skill command is a host feature, not a second adapter registration; it does not set modes or carry the adapter's tool veto. Do not install a separate standalone copy alongside the native package. One package manifest identifies the OMP runtime for Git, npm and release archives.

## Codex and Claude Code in v2.0.0

| Host | Packaged skill | Standalone skill |
|---|---|---|
| Codex CLI | `$elivibe:elivibe` | `$elivibe` |
| Claude Code CLI | `/elivibe:elivibe` | `/elivibe` |

In v2.0.0 these were all explicit skill invocations. There was no dedicated `more`, adapter-managed source selection, preference restoration or automatic teaching on either host. Ask a follow-up in ordinary text, and name or paste the source if it is no longer clear from the conversation.

The skill asks the model not to use tools just to explain. It adds neither permissions nor a deterministic tool veto. The host's permissions, authentication and request policy remain authoritative. See [compatibility](compatibility.md) for the scope of the CLI evidence; successful skill loading isn't evidence of how a live model will answer.

<a id="unreleased-candidate-integrations"></a>

<a id="published-v310-integrations"></a>

## Published integrations

| Host | Packaged route | Boundary |
|---|---|---|
| OMP CLI | Native adapter and bundled portable skill. | Adapter-specific branch, settings and veto behavior does not apply to the bundled skill invocation. |
| Codex CLI | `$elivibe:explain [question]` and `$elivibe:more` are two explicit skills. | Uses available conversation context, not native report binding. No hooks, automatic teaching, persisted preferences or deterministic veto. The separate hook experiment is not part of the plugin. |
| Claude Code CLI | `/elivibe:explain [question]` and `/elivibe:more`; when admitted, the runtime mod adds local terminal settings, automatic guidance, retained source binding and an explicit-turn veto for covered host calls. | Skill discovery is not evidence of mod admission. Native policy may leave only the skills. Resume and fork are different: same-session settings restoration was observed, while forks start fresh and do not bind the parent report or lesson. The veto is not a sandbox. |

Standalone skills keep their v2.0.0 names and do not acquire adapter features. See [migration and rollback](installation.md#migrate-from-v200) for the breaking packaged names. The [evidence ledger](parity.md) separates pinned public acquisition, scripted replies, real pickers and live-model observations.

## Pi terminal package

The [Pi adapter](../adapters/pi/index.ts) registers `/elivibe-status` as a local terminal hint. Its [package manifest](../adapters/pi/package.json) also declares the unchanged canonical skill; `/skill:elivibe` uses Pi's normal conversation and model. This is native package registration for explicit prompt guidance and local help, not source binding, automatic teaching, persisted preferences or a scoped tool veto. See the [extracted-directory route](installation.md#pi-terminal) and [qualified surface](pi-terminal.md).

## Adding another host

Start with the smallest native route that helps users. Prove discovery, explicit invocation and removal on a pinned surface and version. Add executable integration only for a specific benefit the skill alone cannot deliver, with evidence for every capability claimed. Source identity, compaction, trust, persistence, cancellation, tools and ordinary-turn behavior each need checks if the integration depends on them. See the [compatibility matrix](compatibility.md), the [harness roadmap](harness-roadmap.md) and the [contributor guide](../CONTRIBUTING.md).
