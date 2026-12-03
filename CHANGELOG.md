# Changelog

## [v3.1.1](https://github.com/taibenvenuti/elivibe/releases/tag/v3.1.1) — 2026-12-02

- Fixed incorrect explanation refusals when OMP prepares a different history than it stores, including after `/clear` and when it omits an unpaired tool call. These cases were reproduced; the cause of the originally reported session failure was not established.
- `/elivibe more` now follows the specific completed answer whose request contained the selected report locator. A delayed end-of-run event can no longer clear a newer explanation or disable its scoped tool veto.
- Bare and focused explanations, `more`, and resume work on the qualified Codex Responses routes. After a vetoed tool call, a chained WebSocket explanation can finish without being eligible for native `more`. Ask an ordinary follow-up, or select SSE for a continuation that supports `more`.

Published the standalone, OMP and Pi archives with checksums on GitHub, the Codex and Claude Code catalogs at the signed tag, and the [OMP package `elivibe@3.1.1` on npm](https://www.npmjs.com/package/elivibe/v/3.1.1). See [installation and rollback](docs/installation.md) and the [release evidence](docs/status.md).

## [v3.0.0](https://github.com/taibenvenuti/elivibe/releases/tag/v3.0.0) — 2026-11-30

Published the GitHub release and archives, the repository marketplaces for Codex and Claude Code at the signed tag, and the [OMP package `elivibe@3.0.0` on npm](https://www.npmjs.com/package/elivibe/v/3.0.0). v2.0.0 remained available for rollback.

- **Breaking for packaged Codex and Claude Code users:** use `$elivibe:explain` or `/elivibe:explain` instead of the qualified `elivibe:elivibe` action. `more` requests a deeper explanation. Standalone skill and OMP commands keep their names; install one route per host.
- Claude Code adds local controls, source binding, optional in-turn teaching, and a veto on covered tool calls during explicit turns when the host admits its native mod. Same-session resume restores preferences; a new fork does not inherit preferences or a bound explanation source. Without admission, only the host-exposed explicit skills remain. Codex stays prompt-only: `more` cannot certify source identity or prevent tools.
- Native OMP and Claude deepening no longer treats a Markdown heading as evidence of where a lesson began. After a Light/Full handoff, `more` can discuss the entire answer, including caveats after a heading, without claiming a distinct lesson was generated. Separately identified explicit explanations still refer back to their source.
- Teaching stays inline in the ordinary host conversation, without a separate model or account. See the [capability matrix](https://github.com/taibenvenuti/elivibe/blob/v3.0.0/docs/parity.md#current-feature-matrix) and [context and privacy notes](https://github.com/taibenvenuti/elivibe/blob/v3.0.0/docs/privacy.md#does-elivibe-use-more-context).
- [Migration and rollback](https://github.com/taibenvenuti/elivibe/blob/v3.0.0/docs/installation.md#migrate-from-v200): record your current source and scope, remove the old registration or skill copy, and install one target version. Keep the previous verified source for rollback. On v2.0.0, restore the old packaged invocation names.

## [v2.0.0](https://github.com/taibenvenuti/elivibe/releases/tag/v2.0.0) — 2026-11-28

- eliVibe is free and open source. Current source and releases from v2.0.0 are GPL-3.0-only. Published v0.1.0, v1.0.0, and v1.1.0 remain MIT-licensed.
- When distributing covered work, comply with the GPL, including preserving notices and making Corresponding Source available as required. Keep `elivibe/LICENSE` with a copied skill.
- Personal, educational, internal and commercial use remain permitted. Internal use alone does not require publishing modifications. The installation routes and commands remain the same; use the new version pin.
- No intentional change to teaching instructions, invocation behavior or tool permissions. v2.0.0 adds two licensing lines (an SPDX `license` field and a copyright comment) to the skill's frontmatter; whether a host shows them to the model depends on the host and version. See [what reaches the model in v2.0.0](https://github.com/taibenvenuti/elivibe/blob/v2.0.0/docs/privacy.md).
- Refreshed the documentation to explain eliVibe's role as a learning companion, how to get started, and what the available evidence supports.

## [v1.1.0](https://github.com/taibenvenuti/elivibe/releases/tag/v1.1.0) — 2026-11-28

Explain a technical handoff without replacing it. All three hosts use the same teaching skill in the ordinary host conversation. Add a focus or a desired depth to the request, or ask a follow-up in chat. If a request needs a handoff that is not in view, provide it rather than asking eliVibe to reconstruct it.

- **Codex:** Install the repository-backed plugin and invoke `$elivibe:elivibe`, or use `$elivibe` with the standalone skill. Both are explicit-only.
- **Claude Code:** Install the repository-backed plugin and invoke `/elivibe:elivibe`, or use `/elivibe` with the standalone skill. Both are explicit-only.
- **Oh My Pi (OMP):** Use `/elivibe` with the native plugin, including source-bound `/elivibe more` and optional modes and depth settings. Use `/skill:elivibe` with the standalone skill. The native OMP plugin does not install the Codex or Claude Code plugins.

The standalone ZIP now ships Codex's explicit-only policy alongside the teaching file. The standalone ZIP and native OMP archive include the same consumer README. Neither skill-only plugin adds an inference client or needs separate eliVibe credentials or a permission grant. Neither enforces the native OMP adapter's explicit-turn tool veto.

**Upgrading from 1.0.0:** No OMP preference migration is required. Install only one copy per host. When updating a standalone installation, replace the whole skill directory, not just `SKILL.md`.

**Tested scope:** Linux x64 CLI: Codex 0.162.1, Claude Code 2.1.291, and OMP 19.2.1. Real host runs with scripted replies exercised invocation and follow-up, not live-provider compatibility or explanation quality. No desktop, IDE, web, or mobile support is asserted, and no official vendor directory listing is included.

[npm 1.1.0](https://www.npmjs.com/package/elivibe/v/1.1.0) · [Installation and removal](https://github.com/taibenvenuti/elivibe/blob/v1.1.0/docs/installation.md) · [Tested paths and limits](https://github.com/taibenvenuti/elivibe/blob/v1.1.0/docs/compatibility.md) · [Release status and evidence](https://github.com/taibenvenuti/elivibe/blob/v1.1.0/docs/status.md)

## [v1.0.0](https://github.com/taibenvenuti/elivibe/releases/tag/v1.0.0) — 2026-11-27

- **Breaking:** The ordinary conversation replaces v0.1.0's report-only routes. Manual and Light no longer use isolated requests; the host model can receive more than the report. Old route grants do not carry over. See [privacy and disclosure](https://github.com/taibenvenuti/elivibe/blob/v1.0.0/docs/privacy.md).
- Manual explanations, focused questions, and `/elivibe more` use the active OMP conversation. Manual stays the default; explicit explanations also work in Off and Full.
- Light and Full guide the ordinary task response, with no separate judgment or explanation transport. Light teaches selectively when a meaningful gap warrants it. Full asks for teaching with meaningful technical handoffs. The selected depth applies in both; neither replaces the report.
- Depth is `auto`, `brief`, or `detailed`; `adaptive` still means `auto`. The adapter's `model`, `judge`, `consent`, and `judge-consent` controls now show a migration notice. See [moving from a v0.1.0 linked install](https://github.com/taibenvenuti/elivibe/blob/v1.0.0/docs/installation.md#move-from-a-v010-linked-install).
- The same regular `skills/elivibe/SKILL.md` supplies explicit portable use and native teaching guidance. The standalone skill is not advertised for automatic model invocation.
- Published the standalone ZIP, offline native OMP archive, and checksums. [Install from the verified GitHub tag, npm version, or a release archive](https://github.com/taibenvenuti/elivibe/blob/v1.0.0/docs/installation.md).

## [v0.1.0](https://github.com/taibenvenuti/elivibe/releases/tag/v0.1.0)

- First public release: a portable skill and a native OMP plugin with Off, Manual, Light, and Full modes. In this version, Full runs in the ordinary conversation; Manual explanations and Light use separately authorized isolated routes, subject to [v0.1.0 routing limitations](https://github.com/taibenvenuti/elivibe/blob/v0.1.0/docs/compatibility.md).
- Published the licensed standalone ZIP, native OMP tarball, and SHA-256 manifest for `fe5ae8a9427b8d25a82b09c6186ab17b95b9882d`. See the [release notes](https://github.com/taibenvenuti/elivibe/releases/tag/v0.1.0) for the tested environment and evidence limits.
