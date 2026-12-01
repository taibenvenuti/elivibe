# eliVibe

**Build with AI. Understand what you build.**

AI coding agents can produce software faster than we can understand it. Code gets written, tests pass, and features ship. But can you explain how the change works, why a decision was made, or what a passing test actually establishes?

eliVibe is an open-source learning companion for AI coding agents. It turns everyday coding work into opportunities to learn by explaining concepts, how parts fit together, and what follows from a decision. It adds a separate explanation instead of summarizing or simplifying the original report.

**Delegate the implementation, not the understanding.**

**Report:** “The restored archive's checksum matched. We haven't opened it in the application.”

**eliVibe supplement:** “A checksum is a fingerprint of the bytes. Matching one is evidence that the copy matches the reference, not that the application can use those bytes. A restore test checks the missing link: can the application actually open and use the restored data?”

This is an authored illustration, not model output, an observation from a real restore, or evidence of teaching effectiveness. The v3.1.0 guide has a [longer handoff and deeper questions](https://github.com/taibenvenuti/elivibe/blob/v3.1.0/docs/qa-examples.md#9-a-full-handoff-with-follow-up-questions).

## Try it

Use a coding agent you already have working. eliVibe uses that agent's ordinary conversation and model, with no separate account, key, or build. Install **one** copy per host.

These instructions are pinned to **v3.1.0**, the current published release, tested with OMP 19.2.1, Claude Code 2.1.332 and Codex 0.172.0 on Linux x64. Its routes are the [tagged source on GitHub](https://github.com/taibenvenuti/elivibe/blob/v3.1.0/README.md) for Git installs, the [GitHub release](https://github.com/taibenvenuti/elivibe/releases/tag/v3.1.0) for downloadable assets, and the [npm registry version](https://registry.npmjs.org/elivibe/3.1.0) for OMP's npm install. To roll back, use the [v3.0.0 guide](https://github.com/taibenvenuti/elivibe/blob/v3.0.0/docs/installation.md).

Codex and Claude Code use this repository's catalogs; eliVibe is not listed in their vendor directories. The OMP command uses npm, separate from the tagged GitHub release.

### Codex

```sh
codex plugin marketplace add taibenvenuti/elivibe@v3.1.0 &&
  codex plugin add elivibe@elivibe
```

In a new Codex session, finish a task. Type `$`, choose **explain** from eliVibe, and send `$elivibe:explain` on its own. Use `$elivibe:more` to go deeper if the previous explanation and its original handoff are both clear in the conversation. These skills guide the model; they do not bind a source, add local settings or enforce a tool veto.

### Claude Code

```sh
claude plugin marketplace add 'taibenvenuti/elivibe#v3.1.0' --scope local &&
  claude plugin install elivibe@elivibe-marketplace --scope local
```

Run this from the project where you want eliVibe; `local` keeps the registration out of shared project settings. In a new Claude Code session, finish a task and enter `/elivibe:explain` on its own. Try `/elivibe:more` for a deeper explanation. Native features such as local `/elivibe` controls, source binding, automatic teaching and an explicit-turn tool veto are available when Claude Code's normal security policies permit them. Otherwise, use the explicit eliVibe skills Claude Code exposes.

### Oh My Pi (OMP)

```sh
omp plugin install elivibe@3.1.0
```

In a new OMP session, finish a task and enter `/elivibe` on its own. Prefer GitHub or an offline archive? [Choose one installation source](https://github.com/taibenvenuti/elivibe/blob/v3.1.0/docs/installation.md#omp-installation-sources). If you already have a copy, [check its source](https://github.com/taibenvenuti/elivibe/blob/v3.1.0/docs/installation.md#check-the-installation) before switching.

### Pi terminal

On Pi **1.7.0** (Linux x64 only), [verify and extract the published v3.1.0 Pi archive, then register its persistent extracted directory with Pi](https://github.com/taibenvenuti/elivibe/blob/v3.1.0/docs/installation.md#pi-terminal). The archive is the only Pi route: do not use `pi install` with npm or Git sources, the tarball, the repository root or the OMP npm package. To change or remove it, unregister the old directory first. `/skill:elivibe [question]` is an ordinary Pi model turn, and `/elivibe-status` is local help with no model request. There is no automatic teaching, native source binding or tool veto. Scripted checks establish routing and lifecycle; the live Pi teaching attempt returned HTTP 401, so no live Pi teaching has been observed.

For any host, add a focused follow-up in the same conversation. For the example above, ask “What would opening the restored archive actually prove?” Adapt the question to your report's evidence, then continue coding without invoking eliVibe again. No report handy? [Try a copyable fictional handoff](https://github.com/taibenvenuti/elivibe/blob/v3.1.0/docs/installation.md#try-your-first-explanation).

## Moving from v2.0.0

Replace `$elivibe:elivibe` and `/elivibe:elivibe` in saved prompts and shortcuts with `$elivibe:explain` and `/elivibe:explain`, respectively. The old packaged names are not aliases; OMP and standalone skill names stay the same. [Follow the migration and rollback guide](https://github.com/taibenvenuti/elivibe/blob/v3.1.0/docs/installation.md#migrate-from-v200) to switch pins without leaving duplicate installations.

## Why it exists

When a system changes faster than the people responsible for it can learn how it works, the gap can grow. We call that *knowledge debt*: a way to describe the gap, not a score eliVibe measures. The idea is to learn inside ordinary work while the decisions and evidence are still in view, not to take a separate course first.

That can be useful whether you build with AI and don't program professionally, are a student, or are an experienced developer learning unfamiliar technology or architecture. Teams adopting AI workflows can use it in their own coding conversations; there are no team administration, assessment, monitoring, or learner profiles.

## What makes it different

- An ELI5 prompt or plain-language rewrite changes the wording. A summary condenses the report; a glossary defines terms. eliVibe leaves the report in place and explains the concept or relationship that matters to this handoff.
- Code review and verification or audit tools examine work and gather evidence. eliVibe explains what the reported evidence does and doesn't establish. The original report remains the source account; the explanation is not independent verification or approval.
- Courses and tutorials teach a topic in a separate sequence. eliVibe starts with the change you just made and leaves room for focused follow-up questions.

eliVibe adapts to your coding agent, providing the richest learning experience its native capabilities support. OMP and admitted Claude Code can deepen a source-bound explanation and veto covered tool calls on explicit turns. After eligible automatic teaching turns, `more` can deepen the whole answer, not a separately identified lesson. Claude Code starts a new fork without inherited source bindings or settings. Codex, Pi teaching and standalone skills offer prompt guidance, not native enforcement.

Teaching stays in the host conversation. Explicit requests are ordinary turns; native Light and Full modes add guidance to eligible ordinary turns, not a hidden model request. Explanations can add generation and replay context, and a missing handoff may need to be supplied again. Share only material suitable for your host and model setup. See the [capability matrix](https://github.com/taibenvenuti/elivibe/blob/v3.1.0/docs/parity.md#current-feature-matrix) and [context and privacy notes](https://github.com/taibenvenuti/elivibe/blob/v3.1.0/docs/privacy.md#does-elivibe-use-more-context).

## Research-informed

The design draws on research about cognitive load, explanation, mental models, and appropriate reliance on automation. These findings inform what eliVibe asks an agent to explain; they do not establish that eliVibe improves learning or oversight. The [research and methodology notes](https://github.com/taibenvenuti/elivibe/blob/v3.1.0/docs/research.md) separate the findings from the product's hypotheses and checks.

## Learn more

- [Commands and modes](https://github.com/taibenvenuti/elivibe/blob/v3.1.0/docs/commands.md)
- [Installation, standalone skill, and removal](https://github.com/taibenvenuti/elivibe/blob/v3.1.0/docs/installation.md)
- [Compatibility and tested surfaces](https://github.com/taibenvenuti/elivibe/blob/v3.1.0/docs/compatibility.md) and [what reaches the model](https://github.com/taibenvenuti/elivibe/blob/v3.1.0/docs/privacy.md)
- [Constructed teaching examples](https://github.com/taibenvenuti/elivibe/blob/v3.1.0/docs/qa-examples.md)

## License

Copyright (c) 2026 Tai Benvenuti.

eliVibe is free and open source. This copy and releases from v2.0.0 are [GPL-3.0-only](LICENSE). The v0.1.0, v1.0.0, and v1.1.0 releases remain MIT-licensed.

Personal, educational, internal, and commercial use are permitted. Internal use alone does not require publishing modifications. If you redistribute covered copies, including modified versions, the GPL requires preserving notices and providing corresponding source as applicable. The license does not automatically apply to your code, inputs, or generated explanations. If an output contains protected material from the project or elsewhere, the applicable rights and terms still matter.

## Feedback and contributions

[Reader feedback](https://github.com/taibenvenuti/elivibe/issues/new?template=feedback.yml), issues, and discussion are welcome. The [contribution guide](https://github.com/taibenvenuti/elivibe/blob/v3.1.0/CONTRIBUTING.md) covers licensing, synthetic examples and focused checks. To add a host, [start with the portable skill](https://github.com/taibenvenuti/elivibe/blob/v3.1.0/docs/integration-authoring.md), then demonstrate any additional native capability on the specific surface. For development, follow the guidance in the source checkout you intend to modify.
