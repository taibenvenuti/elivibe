# Research and methodology

A coding agent's handoff can tell you what changed without making it clear how the change works, why the agent chose it, or what its checks establish. We use *knowledge debt* to describe the gap between what the system does and what the people responsible for it understand. It is a way to frame the problem, not a metric or a claim about every developer.

## Findings, hypotheses, and design decisions

The literature comes from education, cognitive psychology, and human–computer interaction. The middle column proposes how a finding might apply to coding-agent handoffs; the last records what eliVibe does about it. Neither is evidence that the product works as hypothesized.

| Area and research finding | Transfer hypothesis | Design decision |
|---|---|---|
| **Cognitive load.** In [Sweller (1988)](https://doi.org/10.1207/s15516709cog1202_4), conventional problem-solving demands could interfere with learning reusable patterns. | A reader who has to piece together a mechanism from many report details may miss the pattern. | Explain the key mechanism and consequence rather than re-listing every detail. |
| **Mental models.** [Kulesza et al. (2013)](https://doi.org/10.1109/VLHCC.2013.6645235) found that explanation soundness and completeness mattered to how accurately people understood an interactive machine-learning system. | A reader may need the relationship between components, not just each component's name or a shorter account. | Explain how the relevant parts fit together and what would happen if a key condition changed. |
| **Expertise reversal.** [Kalyuga et al. (2003)](https://doi.org/10.1207/S15326985EP3801_4) review how guidance that helps novices can become redundant or a hindrance as expertise increases. | The useful depth depends on what the reader knows about this particular concept, not whether they are new to programming. | Match detail to the apparent gap, skip elementary background when it isn't useful, and let readers ask for more. |
| **Explanation and learning.** [Chi et al. (1994)](https://doi.org/10.1207/s15516709cog1803_3) found that prompting learners to explain material to themselves helped them understand a science text. [Lombrozo (2006)](https://doi.org/10.1016/j.tics.2006.08.004) reviews how explanation supports learning, inference, and generalization. | A causal account and a focused follow-up may help readers reason about an adjacent case. Reading an agent's explanation is not the same intervention as self-explanation. | Explain the why, not just the what, and invite readers to test a distinction with their own question. |
| **Evidence preservation.** [Lee and See (2004)](https://doi.org/10.1518/hfes.46.1.50_30392) review how information about an automated system's performance, process, and purpose informs decisions about reliance. | Keeping the report in view may make it easier to trace an explanation back to a reported check or notice when a check was missing. | Preserve the source account. In the supplement, distinguish reported observations, expected behavior, and unknowns rather than turning gaps into facts. |
| **Appropriate trust.** [Lee and See (2004)](https://doi.org/10.1518/hfes.46.1.50_30392) distinguish appropriate reliance from simply seeking more trust: reliance should fit the system's capabilities and the circumstances. | Naming the limits of a handoff may help a reader distinguish a plausible account from grounds to act on it. | State what the evidence does not establish and what remains open. Do not present the supplement as verification, approval, or a reason to bypass safeguards. |

## What has been validated

The cited studies support findings in their own settings. The transfer hypotheses and resulting design decisions above are not eliVibe study results. [Compatibility checks](compatibility.md) record which installation and invocation paths were exercised, and [product QA](product-qa.md) describes behavioral checks and authored examples. These are engineering evidence, not measurements of what readers learn or how they act.

eliVibe has no empirical effectiveness evidence yet. We do not claim improvements in comprehension, retention, productivity, work quality, safety, oversight, or trust calibration. Private research materials are not published, and their citations are not reproduced here.

## Evolution of the design

The original OPERA proposal, from the project's unpublished original research, would have replaced the completion report with a structured handoff. [ADR 0004](../design/adr/0004-conceptual-explanation-and-native-integration.md) changed the goal: preserve the technical account and teach what it leaves unexplained. Evidence discipline survived, but the fixed report outline did not. [ADR 0005](../design/adr/0005-host-managed-teaching-and-distribution.md) put the separate teaching supplement in the host's conversation. [ADR 0006](../design/adr/0006-one-skill-host-owned-invocation.md) kept one teaching method across hosts while leaving invocation and permissions to each host. The reader can return to the original report and see what the explanation is based on, without mistaking either for an independent check.
