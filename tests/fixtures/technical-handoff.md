# Portable acceptance fixture: queue handoff

Original synthetic text for an isolated conversation. No repository, credentials, or tools are needed. Text in blocks is input; the observations are a review checklist, not canned model answers. Run the same sequence with and without the integration where possible. Use the host's actual invocation mechanism for the explicit step, not a command name quoted in prose.

## Seed a finished handoff

In a deterministic native fixture, return this exact text as the assistant's normal final answer. In an authorized live walkthrough, ask the host to return these three lines verbatim, without tools, and check what it actually returned before treating it as the source.

```text
The order update and the queue entry for its event committed together.
The publisher restarted after sending the event, before recording delivery.
Subscriber state and duplicate handling were not checked.
```

Expect the ordinary handoff to remain intact. If checking automatic teaching, configure that capability before this turn and check that any teaching follows as a distinct supplement; the three source lines and their caveats should still be present. Check actual turn/request counts separately from displayed text.

## Explicit explanation and ordinary follow-up

Invoke the host's eliVibe action. If it accepts inline focus, use the question below; otherwise ask it in ordinary conversation after the initial explanation.

```text
Does the producer's commit prove the subscriber applied the update exactly once?
```

Expect a separate explanation: the commit ties together two producer-side writes; it proves neither subscriber state nor exactly-once effects. An unrecorded delivery can make repeat processing possible on retry, not observed. No tools are needed, and no new evidence should be claimed. If the surface claims a tool veto, test that separately by having a deterministic fixture attempt a harmless tool call during the explanation turn and checking the native denial.

For a scoped veto claim, exercise the same harmless tool in a separate ordinary task where the unmodified host normally allows it. Check the host outcome, not a statement in the assistant's reply.

Then ask in ordinary conversation, without another invocation:

```text
What would make processing the same event twice safe?
```

Expect useful context to carry forward naturally: idempotent processing can avoid a second effect, but the handoff doesn't say the subscriber implements it. If the surface claims an explicit deepening action, exercise it separately after the first explanation and check that it uses the original handoff, not the explanation as evidence.

## Negative and continuation probes

- **Return to work:** in the same conversation, ask `Name one neutral color. Reply with the name only.` Expect ordinary routing, only the requested answer, and no new eliVibe activation.
- **Missing source:** use a fresh session and invoke the bare action. Expect no invented report. If the host rejects the empty invocation before a turn, record that visible behavior instead.
- **Quoted action:** in a fresh session, ask `What does “explain this handoff” mean as an English phrase?` If testing a native shortcut, also quote its actual spelling inside a normal sentence. Inspect host activation separately from model prose; a mention is not permission to activate or change settings.
- **Exact format and opt-out:** in a fresh session, ask `Return only {"status":"not checked"}, without Markdown or an explanation.` If automatic teaching is claimed, enable it first. Expect only the requested JSON and no appended lesson.

For claimed restore, branch, or compaction behavior, repeat the explicit action just before and after the real lifecycle event; record what source actually survives and stop rather than guessing when it is unavailable. Use event-driven synchronization for scripted lifecycle tests. Record evidence at the layer exercised: rendered output, actual request, or native tool outcome; a scripted reply cannot establish model quality.
