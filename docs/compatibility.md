# eliVibe compatibility

eliVibe adapts to your coding agent, providing the richest learning experience its native capabilities support. [Installation](installation.md) uses the GPL-3.0-only [v3.1.1 release](https://github.com/taibenvenuti/elivibe/releases/tag/v3.1.1). See [status](status.md) for exact identities and the [host feature matrix](parity.md#current-feature-matrix) for capabilities and evidence limits.

## Tested combinations at v3.1.1

These public-release checks used Linux x64 and isolated profiles. Model requests went to scripted loopback fixtures, not live providers.

| Host | Public route and observed behavior |
|---|---|
| OMP 19.2.1 | The public npm package, pinned GitHub tag, and downloaded OMP archive passed native installation, discovery, representative invocation and removal. The standalone ZIP passed discovery, explicit skill use and removal in a separate project. |
| Codex CLI 0.172.0 | The signed-tag Git marketplace exposed `$elivibe:explain` and `$elivibe:more`. Both actions and ordinary continuation were exercised before scoped plugin and marketplace removal. |
| Claude Code CLI 2.1.332 | The local-scope signed-tag Git marketplace exposed both actions. With the Mod admitted, the SDK fixture exercised local `status`, bound `explain` and `more`, and ordinary continuation before scoped removal. This did not repeat terminal picker or managed-policy qualification. |
| Pi 1.7.0 terminal | The extracted GitHub release archive passed native registration, status, explicit skill routing, resume and removal. Reinstall and rollback by replacing the registration with the corresponding extracted directory were exercised; this is not `pi update` support. |

These checks do not qualify every feature again, Codex or Claude standalone ZIP installation, vendor-directory listings, other platforms or client surfaces, or live teaching.

**OMP source-location correction in v3.1.1:** after `/clear` or after returning to an unfinished tool call, v3.1.0 could refuse to explain a retained report with "The selected handoff changed during preparation". On v3.1.0, the workaround is to paste the report into an `/elivibe` question. v3.1.1 locates the report in the context OMP actually sends. See [the correction evidence](status.md#omp-source-location-bug-fix) for tested host and provider combinations and the [chained Codex WebSocket limitation](integration.md#omp-codex-websocket-and-more).

## v3.1.0 addition: Pi terminal

The [Pi 1.7.0 qualification](pi-terminal.md) is limited to Linux x64 and a user-scoped native local directory in an isolated profile. The package adds the explicit `/skill:elivibe [question]` invocation and `/elivibe-status`, a local terminal hint. Scripted requests exercised the inline explanation path, follow-up, ordinary tools and resume. There is no automatic teaching, native source binding, saved eliVibe preferences or scoped tool veto. A live provider attempt returned HTTP 401 before the initial handoff; no live Pi teaching or explanation was observed.

The [Pi archive route](installation.md#pi-terminal) verifies and extracts the versioned tarball into a persistent directory before passing it to `pi install`, and unregisters that directory before any change or removal. It is the only supported Pi route. No support is claimed for direct tarball or repository-root install, npm or Git installation, Pi package-manager upgrade/rollback, other platforms or client surfaces, or parity with the other hosts.

## Tested combinations at v3.0.0

Public verification on Linux x64 used the signed `v3.0.0` tag at [`a987d9ac`](https://github.com/taibenvenuti/elivibe/tree/a987d9acd50be7fad82694dac473dfa2e1d565cc) and the pinned npm package. Acquisition and lifecycle checks used disposable profiles (Claude: local project scope). The inference checks used scripted loopback replies, not live models.

| Host | Published routes and entry points | What was observed on the public release |
|---|---|---|
| OMP 19.3.0 | npm `elivibe@3.0.0`, GitHub `github:taibenvenuti/elivibe#v3.0.0`, or linked offline OMP archive: `/elivibe` and bundled `/skill:elivibe`. Standalone ZIP: `/skill:elivibe` only. | RPC discovered both plugin entry points and ran a focused `/elivibe` request with the retained handoff on each plugin route. The ZIP loaded its skill only on invocation. Uninstall or moving the standalone skill out of discovery preserved unrelated state. |
| Codex CLI 0.172.0 | Profile marketplace `taibenvenuti/elivibe@v3.0.0`: `$elivibe:explain` and `$elivibe:more`. Standalone ZIP: `$elivibe`. | Public marketplace install listed both packaged actions; a structured App Server `explain` selection included the action guidance and retained handoff. Plugin and marketplace removal preserved an unrelated control. |
| Claude Code CLI 2.1.332 | Local marketplace `taibenvenuti/elivibe#v3.0.0`: `/elivibe:explain`, `/elivibe:more`, and native `/elivibe` controls when the Mod is admitted. Standalone ZIP: `/elivibe`. | Public marketplace install exposed the actions and admitted the Mod in the SDK fixture: `status` made no model request and bare `explain` bound the retained report. Scoped plugin and marketplace removal preserved unrelated bytes and permissions. |

The public v3.0.0 checks did not invoke the marketplace `more` actions, exercise Codex/Claude standalone installs, test terminal pickers, repeat update/rollback, or run live models. Earlier evidence is identified by pin in the [feature matrix](parity.md#current-feature-matrix). No desktop, IDE, web or mobile support is implied.

<a id="unreleased-cli-work"></a>

- OMP's bundled skill is a separate, guidance-only entry point.
- Codex's two packaged actions are prompt-only, without native source binding, preferences, automatic teaching or an enforceable tool veto.
- Claude's Mod adds local controls, automatic teaching for eligible terminal composer requests, retained source binding and a covered-call veto only when admitted by host policy. With hooks disabled, only the prompt actions remain. Same-ID resume can restore preferences; a new fork does not inherit settings or tracked sources, even if the text remains visible.

See [commands](commands.md) for usage, [acceptance by surface](parity.md#acceptance-by-surface) for evidence requirements, and the [roadmap](harness-roadmap.md) for untested routes.

## Tested combinations at v2.0.0

The [v2.0.0 release](https://github.com/taibenvenuti/elivibe/releases/tag/v2.0.0) was GPL-3.0-only. These historical checks verified public installation, command discovery and lifecycle on Linux x64 only, with no model requests. See the [release acceptance record](status.md#v200-public-acceptance--linux-x64) for exact route counts and the separate OMP synthetic smoke.

| Host | Public routes and entry points | Lifecycle verified |
|---|---|---|
| OMP 19.2.1 | npm `elivibe@2.0.0`, GitHub tag `v2.0.0` and linked offline archive: `/elivibe` and `/skill:elivibe`. Standalone ZIP: `/skill:elivibe` only. | `omp plugin disable elivibe`, `omp plugin enable elivibe` and removal; npm pinned reinstalls with `--force` exercised update and rollback, not `omp plugin upgrade`. |
| Codex CLI 0.162.1 | Public Git marketplace `taibenvenuti/elivibe@v2.0.0`: `$elivibe:elivibe`. Standalone ZIP: `$elivibe`. | Session disable with `-c plugins.elivibe@elivibe.enabled=false`, discovery with the plugin enabled and removal. |
| Claude Code 2.1.291 | Public Git marketplace `taibenvenuti/elivibe#v2.0.0` at `--scope local`: `/elivibe:elivibe`. Standalone ZIP: `/elivibe`. | `claude plugin disable elivibe@elivibe-marketplace --scope local`, `claude plugin enable elivibe@elivibe-marketplace --scope local` and scoped removal. |

For each standalone ZIP, moving the skill folder out of discovery and back tested disable and enable. Every route preserved the unrelated control skill or plugin.

## Tested combinations at GitHub v1.1.0

These historical v1.1.0 release-time lifecycle checks used scripted model replies with Codex 0.162.1 and Claude Code 2.1.291. The [later live walkthroughs](#live-model-coverage-v110-historical) used Codex 0.172.0 and Claude Code 2.1.332 and the same OMP 19.2.1. The two sets of checks are not interchangeable evidence.

| Host tested (Linux x64) | Source and explicit entry point | Activation and follow-up | Lifecycle and inference evidence |
|---|---|---|---|
| Codex CLI 0.162.1 | Public GitHub marketplace `elivibe@elivibe`: `$elivibe:elivibe` (or the `$` picker). Public standalone ZIP: `$elivibe`. | Explicit only. Ordinary matching text omitted the skill; the appropriate explicit selection loaded it. Put focus or depth in the invocation, then follow up in ordinary chat. No persistent eliVibe modes. | The tag resolved to the release commit; all seven installed files matched. Scripted turns preserved the handoff and delivered explanation between two actual sandboxed coding changes. Both removals preserved the unrelated skill. Preview tests also covered refresh, disable/enable and fixture rollback. No live answer: the existing route had returned HTTP 401. |
| Claude Code CLI 2.1.291 | Public GitHub local-scope marketplace `elivibe@elivibe-marketplace`: `/elivibe:elivibe`. Public standalone ZIP: `/elivibe`. | Explicit only, inline in the current conversation. Focus or depth arrived as `ARGUMENTS` alongside the unmodified handoff. Ordinary follow-ups did not reinvoke the skill. No OMP controls. | All seven installed files matched the tagged source. Both routes exposed one command, passed the scripted conversation, allowed a later native `Read`, and removed cleanly. Earlier tests covered other scopes and version updates: use a [scoped reinstall](installation.md#claude-code-plugin) if a same-version update leaves stale installed bytes. No active login; no live model request. |
| [Oh My Pi (OMP) 19.2.1](https://github.com/can1357/oh-my-pi/releases/tag/v19.2.1) | Public npm `elivibe@1.1.0`, GitHub release tag, or linked public offline archive: `/elivibe`. Bundled skill or public standalone ZIP: `/skill:elivibe`. | Manual (default) and Off don't teach automatically; Light and Full guide the ordinary answer. Depth is independent. Use `/elivibe <question>`, source-bound `/elivibe more`, or ordinary chat. Skill alone has no adapter controls. | GitHub installed all 57 tracked files. Public npm and the offline archive each matched all six native files. Scripted turns exercised real writes, the explicit tool veto and scoped removal. Public npm pinned reinstall and rollback to 1.0.0 passed; this was not `omp plugin upgrade`. Earlier live OMP evidence is historical. |

For all three, the explanation supplements the handoff instead of replacing it. A bare request with no handoff in view needs the source; a self-contained concept question can get general background without a report. The OMP adapter handles missing source locally when the request needs a report. On Codex and Claude Code the distinction is skill guidance in an ordinary model turn, not a local check. Skill-only routes request no tools for explanation but do not impose the OMP adapter's explicit-turn tool veto. Unrelated work needs no new activation; previously invoked guidance may still be in conversation history. There is no second eliVibe inference client: explicit explanations and follow-ups can consume ordinary host requests and incur host costs; OMP automatic guidance adds no separate explanation request.

## Live model coverage (v1.1.0, historical)

The [published 1.1.0 live walkthroughs](product-qa.md#published-110-live-walkthroughs) are real four-turn sequences on a synthetic task, on Linux x64 with the v1.1.0 release bytes. They are separate from the scripted lifecycle rows above; the QA record holds the observations. No live-model walkthrough has been run on v2.0.0.

| Host (Linux x64) | Model | Route |
|---|---|---|
| OMP 19.2.1 | `openai-codex/gpt-6.2-sol` (GPT-6.2 Sol) | Session-only read-only mount of the extracted anonymous GitHub `elivibe-omp-1.1.0.tar.gz` over an existing linked plugin; `/elivibe`. Not an npm install or reinstall. |
| Codex CLI 0.172.0 | `gpt-6.2-sol`, high reasoning, provider `openai`, one-run approval | GitHub marketplace pin `taibenvenuti/elivibe@v1.1.0`, then `elivibe@elivibe`; `$elivibe:elivibe`. |
| Claude Code 2.1.332 | `claude-sonnet-5-5` (Claude Sonnet 5.5), first-party Claude.ai | Local-scope marketplace `taibenvenuti/elivibe#v1.1.0`, then `elivibe@elivibe-marketplace`; `/elivibe:elivibe`. |

These are first-use observations on one synthetic task per host. They do not add lifecycle checks on the newer CLI pins, and they do not establish provider generalization, other platforms or desktop surfaces, learning gains, or reader feedback.

## Published discovery and package contract

- **OMP:** Native `package.json` registers the extension; the package also ships `skills/elivibe/SKILL.md`. Standalone project discovery uses `.agents/skills/elivibe/SKILL.md`. OMP 19.2.1 also searches project ancestors for `.agents/skills` and `.claude/skills` even with an isolated `HOME`; see [troubleshooting](installation.md#troubleshooting). Host skill commands must be enabled for `/skill:elivibe`. See the [adapter contract](integration.md) and [OMP skill discovery](https://github.com/can1357/oh-my-pi/blob/v19.2.1/docs/skills.md).
- **Codex:** [Skills](https://developers.openai.com/codex/skills/) documents project and home `.agents/skills/` and the `agents/openai.yaml` policy `allow_implicit_invocation: false`. Keep that file with the standalone `SKILL.md`. The [plugin](https://developers.openai.com/codex/plugins/) marketplace is `.agents/plugins/marketplace.json`, pointing to `./adapters/codex`. A registered directory remains a local marketplace even if the directory is a Git checkout; native Git marketplace upgrade is not a local reinstall.
- **Claude Code:** [Skills](https://code.claude.com/docs/en/skills) documents project `.claude/skills/`, user `~/.claude/skills/`, and `disable-model-invocation: true`. The [plugin](https://code.claude.com/docs/en/plugins/create) and [marketplace contracts](https://code.claude.com/docs/en/plugin-marketplaces) govern `.claude-plugin/marketplace.json`, which points to `./adapters/claude`, and the host's [scope controls](https://code.claude.com/docs/en/plugins/cli-reference). Use the tested `owner/repo#tag` shorthand; the historical raw commit SHA trial did not work there.

In v3.0.0 each marketplace points to a separate, licensed host package. Its `explain` and `more` skills are generated from the same canonical teaching skill; only the Claude package includes the Mod. In v2.0.0, both marketplaces used `./skills` with separate native manifests leading to `elivibe/SKILL.md`. The [Codex 0.162.1 marketplace loader](https://github.com/openai/codex/blob/rust-v0.162.1/codex-rs/core-plugins/src/marketplace.rs) and [schema-qualified Agent Plugins manifest](https://github.com/openai/codex/blob/rust-v0.162.1/codex-rs/utils/plugins/src/plugin_namespace.rs) supported that historical layout on Codex, not a portable root `plugin.json` shared with Claude.

The historical Claude `--plugin-dir` trial exposed one qualified command with a host alias, not a second installed command.

The historical v1.1.0 Codex test used [App Server](https://developers.openai.com/codex/app-server/) turn execution (`turn/start` → `run_turn`) and the real TUI picker, not `debug prompt-input`, which bypasses turn-time injection ([#40600](https://github.com/openai/codex/issues/40600)). On 0.162.1 the picker inserted the correct lowercase qualified mention for the package and the turn contained the skill body ([#43727](https://github.com/openai/codex/issues/43727)). Literal `$elivibe:elivibe` and structured selection worked packaged; unqualified `$elivibe` did not. Fresh ordinary input did not expose the skill description or body. These are results for this skill and pin, not a claim that all reported upstream cases are fixed.

**CLI is the tested surface.** OpenAI's [skill guide](https://learn.chatgpt.com/docs/build-skills) documents standalone skills in Codex CLI, the ChatGPT desktop app and the IDE extension. Its [plugin guide](https://learn.chatgpt.com/docs/plugins) distinguishes the CLI browser from supported ChatGPT surfaces and explicitly says the **IDE extension does not support plugins**. The CLI marketplace command is not an IDE install recipe. Anthropic documents a [separate desktop customization UI](https://code.claude.com/docs/en/desktop); this trial used the Claude Code CLI, not that UI. These vendor capabilities do not verify eliVibe on desktop, IDE, web or mobile.

## CLI marketplaces versus vendor directories

Adding this project's marketplace source to a CLI is neither a tagged GitHub release nor npm publication, and none of those routes constitutes a vendor listing. eliVibe has no vendor-directory listing; whether either directory accepts GPL-3.0-only artifacts on compatible terms has not been established. The [status ledger](status.md) tracks actual distribution evidence separately; see the [distribution requirements](release.md#license-and-corresponding-source) before any submission.

| Directory | Documented path, separate from CLI install |
|---|---|
| OpenAI | [Submit a plugin](https://developers.openai.com/plugins/deploy/submission) via the [Plugins dashboard](https://platform.openai.com/plugins). Select the owning organization/project (owner or **Apps Management Write**), choose the verified individual or business developer identity displayed in the listing, and upload a supported plugin ZIP as **Skills only**. Resolve required metadata/skill checks, attest and submit for review; separately publish after approval. The standalone skill ZIP is not a directory submission package. |
| Anthropic | [Submit a plugin](https://claude.com/docs/plugins/submit#submit-a-plugin) in the [directory developer portal](https://claude.ai/directory/manage) from an [eligible paid account](https://claude.com/docs/directory/publish#confirm-you-can-submit-to-the-directory) (Team/Enterprise Owner or Enterprise **Directory** permission, where applicable). Provide the GitHub source, run strict local validation, and meet portal checks; published listings can [sync into Claude Code as `<name>@synced`](https://code.claude.com/docs/en/plugins/loading#synced-plugins). The [official Claude Code marketplace](https://github.com/anthropics/claude-plugins-official) does not take pull-request submissions; [its listing path](https://code.claude.com/docs/en/plugins/publish#submit-to-anthropics-directory) is separate from the directory portal. |

## Historical and future coverage

- [v0.1.0](https://github.com/taibenvenuti/elivibe/releases/tag/v0.1.0): OMP 19.2.1 on Linux x64, with synthetic lifecycle checks. Its [older routing limits](https://github.com/taibenvenuti/elivibe/blob/v0.1.0/docs/compatibility.md) apply to those archives, not the current ordinary-host architecture.
- [v1.0.0](https://github.com/taibenvenuti/elivibe/releases/tag/v1.0.0): OMP 19.2.1 on Linux x64. The exact GitHub tag, public npm package, native archive, and standalone ZIP passed discovery, first use, and removal with synthetic replies; registry update and rollback used fixtures. The v1.0.0 standalone ZIP did not ship Codex's explicit-only policy.
- Native Windows x64: local 0.2.0 build at `d412c3ca89d90cc6748c3ca3c10fb5542b6f76c5`, OMP 19.2.1. The archive linked and discovered both interfaces, then uninstalled without changing the extracted files. Disposable profile, not a sandbox; no registry install or live Windows inference checked. The [historical live OMP walkthrough](product-qa.md#observed-development-walkthrough) used an earlier revision on WSL Linux x64 at `b85ae4420cdb6a86ef99d45eab0be024c8a9f522`, not Windows or 1.1.0.
- **Pi 1.7.0, Linux terminal (v3.1.0 archive):** [standalone and native package evidence](pi-terminal.md). Deterministic host behavior is separate from the blocked live teaching walkthrough (HTTP 401) and from other acquisition routes.
- **Future only:** See the [harness roadmap](harness-roadmap.md) for possible routes and the evidence still required on untested hosts and surfaces.

These results do not establish other host versions, platforms or providers, directory acceptance, security certification, or explanation effectiveness.
