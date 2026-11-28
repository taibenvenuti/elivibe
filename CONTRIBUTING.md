# Contributing

Start with one concrete change:

- **Fix a confusing step.** Tell us which [install](docs/installation.md) or command step you followed, what happened, and what would have made the next step clear.
- **Improve an example.** Add an original synthetic handoff and show the smallest useful supplement. Point to one distinction it teaches and one claim it must not make. See [constructed examples](docs/qa-examples.md).
- **Cover a regression.** Add a synthetic case for one command, opt-out, lifecycle or provenance edge. Keep the report and its evidence intact.
- **Check a host.** Pick a gap in [compatibility](docs/compatibility.md), use a disposable project and synthetic input, and record the host version and what you actually observed.

No development setup is needed to [leave feedback](https://github.com/taibenvenuti/elivibe/issues/new?template=feedback.yml). A short invented example is enough to describe a concept that clicked, stayed confusing, or seemed misleading. For an installation or command issue, include the eliVibe version, installation source, host and version, operating system, exact invocation and observed result if known. For Oh My Pi, Codex CLI or Claude Code CLI, say whether you used the OMP adapter, a packaged skill or a standalone skill. Never paste raw transcripts or credentials. Use [private vulnerability reporting](SECURITY.md), not a public issue, for suspected data exposure.

For a PR, start with [repository guidance](AGENTS.md) and [development setup and focused checks](docs/development.md). Put changes to teaching guidance in the [canonical skill](skills/elivibe/SKILL.md). Keep executable integration in the OMP adapter and Codex and Claude Code packages declarative. Update the affected documentation. Use a Conventional Commit squash PR title (for example, `fix(omp): preserve the source handoff`), and follow the [release policy](docs/release.md) and [community standards](CODE_OF_CONDUCT.md).

Describe what changed, the relevant checks you ran, what they establish, and what remains unverified. Separate synthetic evidence from live behavior. Use original synthetic fixtures or material you have clear permission to contribute; leave out credentials, customer data, restricted source, and raw reports or transcripts.

## Licensing contributions

Current eliVibe source and releases from v2.0.0 are [GPL-3.0-only](LICENSE); the published v0.1.0, v1.0.0 and v1.1.0 releases remain MIT-licensed. There is no commercial licensing program. Feedback, issues and discussion are welcome.

Until a separate contributor-rights mechanism is approved, the maintainer will not merge externally authored copyrightable code, documentation, examples or artwork without separately verified rights adequate for the project's intended future licensing options. Small changes are not exempt. Record the rights basis for any approved exception.

A reviewed, nonexclusive contributor license agreement (CLA) is an option for future, separately owner-approved governance: contributors could retain copyright while granting separate relicensing rights. A Developer Certificate of Origin (DCO) attests to the right to submit; it does not grant proprietary relicensing rights. Inbound-equals-outbound licenses contributions on the project's existing terms and alone does not grant those rights either. Opening a PR is not assent to an agreement.

The maintainer's ownership confirmation and Git/PR authorship records are not independently verified provenance or professional legal clearance. AI-assisted output is not automatically copyrightable, and provider terms do not establish exclusivity. Professional ownership clearance has not been obtained and is required before consequential future commercial licensing transactions.
