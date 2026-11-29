# eliVibe compatibility

eliVibe v2.0.0 ships one teaching skill for Codex, Claude Code, and Oh My Pi (OMP). In that release, Codex and Claude Code use declarative plugins or a standalone skill; only OMP has an executable adapter. See [installation](installation.md) for version-specific routes and [status](status.md) for exact revisions and public acquisition evidence. The [host feature matrix](parity.md#current-feature-matrix) is authoritative for unreleased capabilities, evidence and limitations; it does not change published support.

The [published v2.0.0 release](https://github.com/taibenvenuti/elivibe/releases/tag/v2.0.0) is GPL-3.0-only. Its installation and lifecycle evidence is below; the MIT v1.1.0 and earlier results apply only to those revisions.

## Tested combinations at v2.0.0

These checks verified public installation, command discovery and lifecycle on Linux x64 only, with no model requests. See the [release acceptance record](status.md#v200-public-acceptance--linux-x64) for exact route counts and the separate OMP synthetic smoke.

| Host | Public routes and entry points | Lifecycle verified |
|---|---|---|
| OMP 19.2.1 | npm `elivibe@2.0.0`, GitHub tag `v2.0.0` and linked offline archive: `/elivibe` and `/skill:elivibe`. Standalone ZIP: `/skill:elivibe` only. | `omp plugin disable elivibe`, `omp plugin enable elivibe` and removal; npm pinned reinstalls with `--force` exercised update and rollback, not `omp plugin upgrade`. |
| Codex CLI 0.162.1 | Public Git marketplace `taibenvenuti/elivibe@v2.0.0`: `$elivibe:elivibe`. Standalone ZIP: `$elivibe`. | Session disable with `-c plugins.elivibe@elivibe.enabled=false`, discovery with the plugin enabled and removal. |
| Claude Code 2.1.291 | Public Git marketplace `taibenvenuti/elivibe#v2.0.0` at `--scope local`: `/elivibe:elivibe`. Standalone ZIP: `/elivibe`. | `claude plugin disable elivibe@elivibe-marketplace --scope local`, `claude plugin enable elivibe@elivibe-marketplace --scope local` and scoped removal. |

For each standalone ZIP, moving the skill folder out of discovery and back tested disable and enable. Every route preserved the unrelated control skill or plugin.

## Unreleased CLI work

As of 2026-11-29, scoped Linux x64 evidence exists for OMP 19.3.0, Codex CLI 0.172.0 and Claude Code CLI 2.1.332. The [PR #13 checkpoint](https://github.com/taibenvenuti/elivibe/blob/71ee19532f49fd5e16a8577ef7e9919f1d8b005e/docs/parity.md) is development evidence, not a released package or verification of every later candidate byte. See the [command guide](commands.md) for version-specific names.

- OMP keeps its native adapter; the bundled portable skill is a separate, guidance-only entry point.
- Codex gains two packaged prompt actions, not an adapter: conversational `explain` and `more`, without native source binding, preferences, automatic teaching or enforceable tool veto.
- Claude Code gains a Mod with native composer controls, same-session bindings and a scoped tool gate, subject to normal host admission. Disabled hooks leave prompt actions, not the Mod experience. Resume and fork are different: same-ID resume can restore preferences; a new fork does not inherit eliVibe settings or tracked sources even if it retains the conversation text.

For platform, acquisition, input, lifecycle and context evidence, see [acceptance by surface](parity.md#acceptance-by-surface). [Untested surfaces and possible routes](harness-roadmap.md) are backlog, not a compatibility claim.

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
- **Codex:** [Skills](https://developers.openai.com/codex/skills/) documents project and home `.agents/skills/` and the `agents/openai.yaml` policy `allow_implicit_invocation: false`. Keep that file with `SKILL.md`. The [plugin contract](https://developers.openai.com/codex/plugins/) and [pinned marketplace loader](https://github.com/openai/codex/blob/rust-v0.162.1/codex-rs/core-plugins/src/marketplace.rs) support this repo's `.agents/plugins/marketplace.json` → `./skills` → `.codex-plugin/plugin.json` layout. A registered directory remains a local marketplace even if the directory is a Git checkout; native Git marketplace upgrade is not the local reinstall tested here.
- **Claude Code:** [Skills](https://code.claude.com/docs/en/skills) documents project `.claude/skills/`, user `~/.claude/skills/`, and `disable-model-invocation: true`. The [plugin](https://code.claude.com/docs/en/plugins/create) and [marketplace contracts](https://code.claude.com/docs/en/plugin-marketplaces) describe this repo's `.claude-plugin/marketplace.json` → `./skills` → `.claude-plugin/plugin.json` layout and [scope controls](https://code.claude.com/docs/en/plugins/cli-reference). `--plugin-dir` exposed one qualified command with a host alias, not a second installed command. The tested `owner/repo#ref` shorthand requires a branch or tag; a raw commit SHA did not work there.

Each marketplace points to the narrow, licensed `skills/` package root. Both native plugin manifests lead to the same `elivibe/SKILL.md`. We rejected one portable root `plugin.json`: [Codex 0.162.1 recognizes a schema-qualified Agent Plugins manifest](https://github.com/openai/codex/blob/rust-v0.162.1/codex-rs/utils/plugins/src/plugin_namespace.rs), but that does not establish Claude Code's documented package and validation contract. The two small native manifests preserve each host's discovery and listing metadata without duplicating the skill or making the entire OMP checkout the plugin payload.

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
- **Future only:** See the [harness roadmap](harness-roadmap.md) for possible routes and the evidence still required on untested hosts and surfaces.

These results do not establish other host versions, platforms or providers, directory acceptance, security certification, or explanation effectiveness.
