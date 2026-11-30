# Which host should we try next?

Only the [compatibility matrix](compatibility.md) describes eliVibe support. This is a research and contribution queue, not an installation guide or a list of certifications. Upstream versions, adoption signals, source dates, distribution and trust boundaries are in the linked investigations. A release number establishes availability, not that eliVibe works. Marketplace installs, repository stars and downloads count different things; none counts active eliVibe readers.

v3.0.0 shipped the verified OMP, Codex CLI and Claude Code routes in [release status](status.md#v300-release-identity). Pi, then OpenCode, are the first proposed post-v3.0.0 investigations, not released integrations or a commitment to a particular version. Review each implementation slice separately. OMP is the reference for context experiments; that research role does not change its published support. The remaining candidates are deferred.

| Order | Candidate and first useful contribution | Why spend verification effort here? |
|---|---|---|
| 1 | **Pi**, terminal package: explicit invocation and one deterministic local control | Closest concrete comparison with OMP. Reuse pure policy and fixtures; verify package discovery, native event signatures and session semantics on Pi rather than importing the OMP adapter unchanged. |
| 2 | **OpenCode**, terminal plugin: explicit invocation plus the smallest evidenced native enhancement | A different extension model tests whether the contributor path works beyond OMP's family. Separate client/TUI APIs from the server plugin. Do not implement Kilo in the same slice. |
| Next portable cohort | **GitHub Copilot CLI**, Copilot in VS Code, then **Cursor**. Verify one client/route at a time. | Strong reach signals and a cheap test of native skill discovery. A successful CLI package is not an IDE result; an IDE extension or remote agent would require a new scope and trust review. |
| Contributor-led portable routes | **Antigravity**, **Cline**, **Qwen Code**. Consider **Gemini CLI** on a confirmed maintained distribution. | Require one clean install/use/remove case and a genuine ordinary follow-up before adding a supported row. Favor a contributor with the client over making every reviewer install every IDE. Migration or account availability can make a former distribution a poor new target. |
| Next executable investigations (after Pi/OpenCode) | **Factory Droid**, then **Crush** and **Goose**; follow with **Mistral Vibe** or **Amp** when there is a maintainer for the pinned client. | Probe a model-free command and one ordinary follow-up before building mode state. A native hook on paper is not permission to install it, and an experimental plugin or fast-moving CLI raises the retest cost. |
| Family follow-ons | **Kilo Code** after OpenCode; compare **Gemini/Qwen** and the **Cline/Roo family** only at an exact release/surface. | Reuse fixtures first. Share runtime code only after two exercised adapters need the same semantics; a fork's ancestry does not establish event compatibility or maintenance. Do not target archived Roo Code as a new supported release. |
| Watch rather than implement | Kiro, Junie, Devin/Windsurf, Warp/Oz and ForgeCode; reassess community successors independently. | IDE/CLI, hosted/local and successor products each need their own admission and lifecycle evidence. See the [additional candidates](roadmap-other.md) before relying on an old product name. |

- [Pi, OpenCode, Kilo: interfaces, reuse limits and bounded implementation slices](roadmap-native.md)
- [Copilot CLI and IDEs, Cursor, Antigravity, Gemini, Qwen, Cline and Roo: per-surface evidence](roadmap-clients.md)
- [Mistral Vibe, Goose, Amp, Factory Droid, Crush and other candidates: per-host evidence and priorities](roadmap-other.md)

## Admission to the queue

A new suggestion should identify a maintained upstream and a user-facing client, present one credible reach signal, name the smallest useful native distribution/invocation route, and explain how a volunteer could reproduce it without changing shared trust. Prefer an inexpensive portable install now to an unverified promise of a deep integration later. Prioritize executable work by the value of a real native feature, cost of testing lifecycle and safety, likely maintenance across host updates, and whether contributors can run deterministic checks without subscriptions. Unknown capability is a probe to design, not a zero-cost assumption. See [integration authoring](integration-authoring.md).

## Context experiments alongside the first two slices

Use **OMP as the reference, Pi and OpenCode as independent experimental targets**. Start with an unmodified host and the same input/model/surface, then enable only the reviewed integration. Capture actual request boundaries, marginal input and output, instruction multiplicity and the later ordinary follow-up. Include a source with a literal lesson heading; its presence never authorizes removal. Compare explicit and automatic paths separately. Run compaction, resume/fork, tool recovery and relevant provider continuation paths before drawing conclusions about retained context. A locally visible notice must reach the intended client as well as survive reload; a missing sentinel in one HTTP body is not proof of exclusion from provider replay. Follow the [paired fixture procedure](context-efficiency.md) and [prior evidence](privacy.md#research-evidence).

The first Pi and OpenCode slices must leave ordinary teaching inline. Their outcome may be a smaller verified capability set or a documented negative result. Structural lesson separation, retrieval UX changes or provider replay changes require a separate design and explicit owner approval; none blocks a useful portable integration.
