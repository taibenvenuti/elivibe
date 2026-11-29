// Copyright (c) 2026 Tai Benvenuti
// SPDX-License-Identifier: GPL-3.0-only

import assert from "node:assert/strict";
import { test } from "node:test";
import { register } from "../../adapters/claude/hooks/register.js";

const ordinary = { origin: { kind: "composer" }, text: "Implement a small change and report what was checked." };
const explain = {
  origin: { kind: "sdk" }, command: { name: "elivibe:explain", args: "Why can matching checksums not prove a restore works?" },
};
const bareExplain = { ...explain, command: { ...explain.command, args: "" } };
const more = { ...explain, command: { name: "elivibe:more", args: "" } };
const assistant = (uuid, text) => ({ role: "assistant", uuid, text, toolUses: [] });
const user = context => ({ role: "user", content: context.map(text => ({ type: "text", text })) });

function fixture(store = new Map(), history = []) {
  const hooks = {};
  register((name, matcher, handler) => {
    (hooks[name] ??= []).push(handler ? [matcher, handler] : [{}, matcher]);
  });
  const warnings = [];
  const omitted = new Set();
  let messages = [];
  let session = "s";
  const $ = {
    session: {
      id: async () => session,
      messages: async ({ as, after, last }) => {
        if (as === "api") return messages;
        if (!after) return history.slice(-(last ?? 4096));
        const index = history.findLastIndex(row => row.uuid === after);
        return index === -1 || omitted.has(after) ? { deny: "no row to read on from" } : history.slice(index + 1);
      },
    },
    ui: { log: text => warnings.push(text) },
    store: {
      get: async (key, ...extra) => { assert.deepEqual(extra, []); return store.get(key); },
      set: async (key, value, ...extra) => { assert.deepEqual(extra, []); store.set(key, value); },
    },
  };
  const send = (name, event, next = input => input) => hooks[name].reduceRight((next, [matcher, hook]) =>
    Object.entries(matcher).every(([field, value]) => event[field] === value) ? input => hook($, input, next) : next, next)(event);
  return {
    $, store, warnings, history, omitted, send,
    restart: () => fixture(store, history),
    async answer(input, turnId, row, prefix = []) {
      return send("prompt.submit", input, async event => {
        await this.start(event, turnId);
        history.push({ role: "user", uuid: `${turnId}:prompt` }, ...prefix, row);
        await send("turn.complete", { turnId, reason: "answer", answer: row.text });
        return event;
      });
    },
    async control(args, uuid, { command = "elivibe", origin = ordinary.origin, finish = true } = {}) {
      const result = await send("command.run", { command, args, origin });
      for (const [id, stamp, message] of [
        [`${uuid}:meta`, "unclassified", { type: "user", role: "user", isMeta: true }],
        [uuid, "unclassified", { type: "user", role: "user" }],
        ...(finish ? [[`${uuid}:notice`, "engine", { type: "system", name: "local_command" }]] : []),
      ]) {
        await send("session.append", { uuid: id, door: "command", origin: { kind: stamp }, message }, event => {
          if (message.role === "user" && !message.isMeta) history.push({ role: "user", uuid: id, text: args });
          return event;
        });
      }
      return result;
    },
    async start(input, turnId, rows = [user(input.context ?? [])]) {
      messages = rows;
      await send("turn.start", { turnId });
      const model = send("turn.step", { turnId, index: 0 }, async function* () { return "model result"; });
      assert.deepEqual(await model.next(), { done: true, value: "model result" });
    },
    async upstreamTool(turnId, id, agentId) {
      for await (const chunk of send("turn.step", { turnId, agentId, index: 1 }, async function* () {
        yield { kind: "tool", id, name: "Read" };
      })) {
        assert.equal(chunk.id, id);
      }
      return send("tool.call", { tool_use_id: id, agentId }, () => "allowed by host");
    },
    switchSession: id => { session = id; },
  };
}

test("a positively admitted explicit turn vetoes only its own covered tools and cleans up on abort", async () => {
  const f = fixture();
  const input = await f.send("prompt.submit", explain);
  assert.match(input.context.at(-1), /self-contained question as general background/);
  await f.start(input, "explicit");
  assert.deepEqual(await f.upstreamTool("explicit", "read"), { deny: "eliVibe explanation turns do not run tools." });
  assert.equal(await f.upstreamTool("agent", "read", "agent"), "allowed by host");
  await f.send("turn.complete", { turnId: "explicit", reason: "aborted", answer: "" });
  assert.equal(await f.upstreamTool("ordinary", "read"), "allowed by host");
  assert.equal(f.store.size, 0);
});

test("a completion waiting on transcript identity cannot publish after a newer turn starts", async () => {
  const f = fixture();
  await f.answer(ordinary, "original", assistant("original-report", "Original report"));
  await f.start(await f.send("prompt.submit", ordinary), "finishing");
  f.history.push(assistant("finishing-report", "A completed answer"));
  const read = f.$.session.messages;
  const entered = Promise.withResolvers();
  const release = Promise.withResolvers();
  f.$.session.messages = async args => {
    f.$.session.messages = read;
    entered.resolve();
    await release.promise;
    return read(args);
  };
  const completing = f.send("turn.complete", { turnId: "finishing", reason: "answer", answer: "A completed answer" });
  await entered.promise;
  await f.send("turn.start", { turnId: "newer" });
  release.resolve();
  await completing;
  assert.equal(f.store.get("handoff:s").tail, "original-report");
  assert.match((await f.send("prompt.submit", bareExplain)).drop, /cannot locate the handoff/);
});

test("a late completion cannot erase a newer explicit admission", async () => {
  const f = fixture();
  await f.start(await f.send("prompt.submit", ordinary), "earlier");
  const newInput = await f.send("prompt.submit", explain);
  await f.send("turn.complete", { turnId: "earlier", reason: "aborted", answer: "" });
  await f.start(newInput, "explicit");
  assert.match((await f.upstreamTool("explicit", "read")).deny, /do not run tools/);
});

test("an explicit admission cannot be reused after its turn starts and aborts before sampling", async () => {
  const f = fixture();
  const previous = await f.send("prompt.submit", explain);
  await f.send("turn.start", { turnId: "abandoned" });
  await f.send("turn.complete", { turnId: "abandoned", reason: "aborted", answer: "" });
  await f.start(previous, "continuation");
  assert.equal(await f.upstreamTool("continuation", "read"), "allowed by host");
});

test("cancelling before sampling cannot leave a veto on a later user message", async () => {
  const f = fixture();
  const previous = await f.send("prompt.submit", explain);
  await f.send("turn.complete", { turnId: "never-started", reason: "aborted", answer: "" });
  const current = await f.send("prompt.submit", ordinary);
  await f.start(current, "ordinary", [user([...previous.context, "A normal coding prompt", ...current.context])]);
  assert.equal(await f.upstreamTool("ordinary", "read"), "allowed by host");
});

test("a receipt in a prior request or a different session cannot veto the current user turn", async () => {
  const f = fixture();
  const input = await f.send("prompt.submit", explain);
  await f.start(input, "unrelated", [user(input.context), user(["Read a fixture file."])]);
  assert.equal(await f.upstreamTool("unrelated", "read"), "allowed by host");
  const nextInput = await f.send("prompt.submit", explain);
  f.switchSession("sibling");
  await f.start(nextInput, "sibling");
  assert.equal(await f.upstreamTool("sibling", "read"), "allowed by host");
  assert.match(f.warnings[0], /tool veto is not active/);
});

test("automatic policy is attached to the eligible request and explicitly expires", async () => {
  const f = fixture();
  async function submit(input) {
    return f.send("prompt.submit", input, async event => {
      await f.start(event, "normal");
      return event;
    });
  }
  assert.match((await submit(ordinary)).context.at(-1), /Do not add automatic eliVibe teaching/);
  f.store.set("preferences:s:mode", "light");
  f.store.set("preferences:s:depth", "brief");
  const light = await submit(ordinary);
  assert.match(light.context.at(-1), /only to the initiating user request[\s\S]*Light teaching policy[\s\S]*concrete knowledge gap[\s\S]*Prefer a brief explanation/);
  for (const ignored of [
    { ...ordinary, text: "Return only JSON." }, { ...ordinary, text: "No eliVibe." },
    { ...ordinary, origin: { kind: "scheduled-trigger" } }, { ...ordinary, isMeta: true },
  ]) {
    assert.match((await submit(ignored)).context.at(-1), /Do not add automatic eliVibe teaching.*earlier.*historical/);
  }
  f.store.set("preferences:s:mode", "full");
  assert.match((await submit(ordinary)).context.at(-1), /Full teaching policy[\s\S]*Prefer a brief explanation/);
  f.store.set("preferences:s:mode", "off");
  f.store.set("preferences:s:depth", "detailed");
  assert.match((await submit(ordinary)).context.at(-1), /Do not add automatic eliVibe teaching/);
  f.store.set("preferences:s:mode", "manual");
  assert.match((await submit(ordinary)).context.at(-1), /Do not add automatic eliVibe teaching/);
});

test("deepening retains the original source across a follow-up and refuses a missing source", async () => {
  const f = fixture();
  assert.match((await f.send("prompt.submit", bareExplain)).drop, /cannot locate the handoff/);
  await f.answer(ordinary, "handoff-turn", assistant("handoff", "The checksum passed; no restore was attempted."));
  const focused = { ...explain, command: { ...explain.command, args: `--handoff ${explain.command.args}` } };
  await f.answer(focused, "lesson-turn", assistant("lesson", "A checksum compares bytes, not restore behavior."));
  await f.answer(ordinary, "follow-up-turn", assistant("follow-up", "Test a separate restore before relying on it."), [assistant("part", "Visible first block")]);
  assert.match((await f.send("prompt.submit", bareExplain)).context.at(-1), /source is assistant message 1/);
  const deepen = await f.send("prompt.submit", more, async input => {
    await f.start(input, "deepening");
    return input;
  });
  assert.match(deepen.context.at(-1), /source is assistant message 3.*Deepen assistant message 2/);
  f.history.splice(0, 2);
  assert.match((await f.send("prompt.submit", more)).drop, /cannot locate both/);
});


test("display-only controls keep handoff and lesson identity across native controls and same-ID restart", async () => {
  const f = fixture();
  await f.answer(ordinary, "a", assistant("report", "Original report"));
  await f.answer(bareExplain, "b", assistant("lesson", "Original lesson"));
  const original = f.store.get("handoff:s");
  f.$.ui.open = async () => ({ isPlaced: true });
  f.$.ui.close = id => f.send("ui.close", id);
  assert.deepEqual(await f.control("settings", "pane"), { text: "", isTextDisplayOnly: true });
  await f.$.ui.close({ id: "elivibe-settings" });
  f.$.ui.open = async () => ({ isPlaced: false });
  assert.match((await f.control("settings", "unavailable")).text, /Settings pane unavailable/);
  assert.match((await f.control("mode full", "mode")).text, /full mode/);
  assert.match((await f.control("depth detailed", "depth")).text, /detailed depth/);
  for (let i = 0; i < 32; i++) await f.control("status", `status-${i}`);
  const resumed = f.restart();
  const refusal = await resumed.control("mode off", "sdk-refusal", { origin: explain.origin });
  assert.match(refusal.text, /only be changed from the Claude terminal composer/);
  assert.equal(refusal.isTextDisplayOnly, true);
  assert.ok(!("context" in refusal));
  assert.deepEqual(f.store.get("handoff:s"), original);
  const controls = f.store.get("handoff-controls:s");
  assert.equal(controls.end, "sdk-refusal");
  assert.equal(f.store.get("preferences:s:mode"), "full");
  assert.match((await resumed.send("prompt.submit", bareExplain)).context.at(-1), /use detailed depth.*source is assistant message 2/);
  const deepen = await resumed.send("prompt.submit", more);
  assert.match(deepen.context.at(-1), /source is assistant message 2.*Deepen assistant message 1/);
  assert.ok(deepen.context.every(text => !text.includes(controls.stamp) && !text.includes(controls.end)));
  resumed.switchSession("fork");
  assert.match((await resumed.send("prompt.submit", more)).drop, /cannot locate both/);
});

test("real work between controls replaces the handoff without detaching the preceding lesson", async () => {
  const f = fixture();
  await f.answer(ordinary, "a", assistant("report", "Original report"));
  await f.answer(bareExplain, "b", assistant("lesson", "Original lesson"));
  await f.control("status", "before-work");
  await f.answer(ordinary, "c", assistant("work", "New work"));
  await f.control("help", "after-work");
  const resumed = f.restart();
  assert.match((await resumed.send("prompt.submit", bareExplain)).context.at(-1), /source is assistant message 1/);
  assert.match((await resumed.send("prompt.submit", more)).context.at(-1), /source is assistant message 3.*Deepen assistant message 2/);
});

test("missing, changed and unapproved rows cannot be hidden by a later registered display-only control", async () => {
  const reject = async f => {
    const resumed = f.restart();
    assert.match((await resumed.send("prompt.submit", bareExplain)).drop, /cannot locate the handoff/);
    assert.match((await resumed.send("prompt.submit", more)).drop, /cannot locate both/);
  };
  for (const breakHistory of [
    f => { f.history.splice(-2, 1); },
    f => { f.history.at(-2).uuid = "replaced"; },
    f => { f.omitted.add("lesson"); },
    f => { f.history.push({ role: "user", uuid: "quoted", text: "<command-name>/elivibe</command-name>" }); },
    async f => { await f.send("command.run", { command: "elivibe", args: "status", origin: ordinary.origin }); await f.control("", "unrelated", { command: "cost" }); },
    f => f.control("status", "missing-notice", { finish: false }),
    async f => {
      const set = f.$.store.set;
      f.$.store.set = async () => ({ isSet: false });
      await f.control("status", "failed-write");
      f.$.store.set = set;
    },
  ]) {
    const f = fixture();
    await f.answer(ordinary, "a", assistant("report", "Original report"));
    await f.answer(bareExplain, "b", assistant("lesson", "Original lesson"));
    await f.control("status", "first-control");
    await f.control("help", "second-control");
    await breakHistory(f);
    await f.control("help", "late-control");
    await reject(f);
  }
});

test("a delayed control proof cannot overwrite a newer completed handoff", async () => {
  const f = fixture();
  await f.answer(ordinary, "old", assistant("old-report", "Old report"));
  const entered = Promise.withResolvers();
  const release = Promise.withResolvers();
  const set = f.$.store.set;
  f.$.store.set = async (key, value) => {
    entered.resolve();
    await release.promise;
    return set(key, value);
  };
  const delayed = f.control("status", "old-control");
  await entered.promise;
  const other = f.restart();
  await other.answer(ordinary, "new", assistant("new-report", "New report"));
  await other.control("status", "new-control");
  release.resolve();
  await delayed;
  assert.equal(f.store.get("handoff:s").tail, "new-report");
  const resumed = f.restart();
  assert.match((await resumed.send("prompt.submit", bareExplain)).drop, /cannot locate the handoff/);
  await resumed.answer(ordinary, "latest", assistant("latest-report", "Latest report"));
  assert.match((await resumed.send("prompt.submit", bareExplain)).context.at(-1), /source is assistant message 1/);
});

test("archived assistant rows cannot ground explanations after compaction", async () => {
  const f = fixture();
  const source = { id: "handoff" };
  const saved = { tail: "lesson", report: source, lesson: { source, interpretation: "lesson" } };
  f.store.set("handoff:s", saved);
  f.history.push(assistant("handoff", "Handoff"), { role: "user" }, assistant("lesson", "Explanation"));
  assert.match((await f.send("prompt.submit", more)).context.at(-1), /source is assistant message 2.*Deepen assistant message 1/);
  f.history.push({ role: "user" }, ...f.history.slice());
  assert.match((await f.send("prompt.submit", more)).context.at(-1), /source is assistant message 2.*Deepen assistant message 1/);
  assert.match((await f.send("prompt.submit", bareExplain)).context.at(-1), /source is assistant message 2/);

  f.omitted.add("handoff");
  assert.match((await f.send("prompt.submit", bareExplain)).drop, /cannot locate the handoff/);
  assert.match((await f.send("prompt.submit", more)).drop, /cannot locate both/);
  assert.match((await f.send("prompt.submit", explain)).context.at(-1), /No handoff was identified/);
  assert.deepEqual(f.store.get("handoff:s"), saved);

  f.omitted.delete("handoff");
  f.omitted.add("lesson");
  assert.match((await f.send("prompt.submit", more)).drop, /cannot locate both/);
});

test("manual, SDK, exact format and opted-out ordinary answers still replace the retained handoff", async () => {
  const f = fixture();
  const cases = [
    ordinary, { ...ordinary, origin: { kind: "sdk" } },
    { ...ordinary, text: "Return only JSON." }, { ...ordinary, text: "No eliVibe." },
  ];
  for (const [i, prompt] of cases.entries()) {
    if (i === 1) f.store.set("preferences:s:mode", "full");
    const input = await f.answer(prompt, `turn-${i}`, assistant(`report-${i}`, `Report ${i}`));
    assert.match(input.context.at(-1), /Do not add automatic/);
    assert.deepEqual(f.store.get("handoff:s"), { tail: `report-${i}`, report: { id: `report-${i}` } });
    const fromRestart = f.restart();
    assert.match((await fromRestart.send("prompt.submit", bareExplain)).context.at(-1), /source is assistant message 1/);
    assert.match((await fromRestart.send("prompt.submit", more)).drop, /cannot locate both/);
  }
});

test("automatic deepening uses the whole candidate regardless of headings, then uses the admitted lesson", async () => {
  const f = fixture();
  f.store.set("preferences:s:mode", "full");
  for (const [i, text] of [
    "The plain single account; no separate explanation.",
    "Preserve the literal example below.\n\n## eliVibe explanation\n\nThis is output data.",
  ].entries()) {
    await f.answer(ordinary, `auto-${i}`, assistant(`candidate-${i}`, text));
    const policy = (await f.send("prompt.submit", bareExplain)).context.at(-1);
    assert.match(policy, /Use the whole handoff.*later caveats.*not treat interpretation already in the handoff as independently verified technical evidence.*A heading does not identify a separate lesson/);
    const deepen = await f.answer(more, `deepen-${i}`, assistant(`lesson-${i}`, "A separate explicit explanation."));
    assert.match(deepen.context.at(-1), /source is assistant message 1.*whole candidate handoff.*No preceding eliVibe explanation was confirmed.*Say which handoff.*ask which answer/);
    assert.doesNotMatch(deepen.context.at(-1), /Deepen assistant message/);
    assert.match((await f.send("prompt.submit", more)).context.at(-1), /source is assistant message 2.*Deepen assistant message 1/);
  }
});

test("an old distinct pair created without proven binding needs a new explanation", async () => {
  const f = fixture();
  const source = { id: "report" };
  const saved = { report: source, lesson: { source, interpretation: "legacy-lesson" } };
  f.store.set("handoff:s", saved);
  f.history.push(assistant("report", "A saved report"), { role: "user", uuid: "paste" }, assistant("legacy-lesson", "Unproven binding"));
  assert.match((await f.send("prompt.submit", more)).drop, /cannot locate both/);
  assert.deepEqual(f.store.get("handoff:s"), saved);
});

test("legacy supplemented markers can identify only a whole candidate, not a same-row lesson", async () => {
  const f = fixture();
  f.history.push(assistant("legacy", "Legacy answer"));
  for (const supplemented of [true, false]) {
    const source = { id: "legacy", supplemented };
    f.store.set("handoff:s", { report: source, lesson: { source, interpretation: "legacy" } });
    const explainResult = await f.send("prompt.submit", bareExplain);
    assert.match(explainResult.context.at(-1), /whole handoff/);
    const deepen = await f.send("prompt.submit", more);
    if (supplemented) assert.match(deepen.context.at(-1), /whole candidate handoff.*No preceding eliVibe explanation was confirmed/);
    else assert.match(deepen.drop, /cannot locate both/);
  }
});

test("pasted or conceptual requests cannot bind an old report or leave an old precise lesson selected", async () => {
  const f = fixture();
  for (const [i, args, policy] of [
    [0, "The checksum passed. No restore was checked.", /No handoff was identified.*user-provided context.*general background/],
    [1, "What is a checksum?", /If the question refers to the retained handoff.*general background/],
    [2, "source: Another project tested a restore but has no checksum.", /Use only the source pasted after source:/],
    [3, "Handoff: A different project tested a restore successfully.", /If the user supplied a different excerpt, use that instead/],
  ]) {
    if (i) {
      await f.answer(ordinary, `original-${i}`, assistant(`report-${i}`, "An unrelated report."));
      await f.answer(bareExplain, `bound-${i}`, assistant(`precise-${i}`, "A bound lesson."));
      assert.ok((await f.send("prompt.submit", more)).context);
    }
    const prompt = { ...explain, command: { ...explain.command, args } };
    const input = await f.answer(prompt, `unbound-${i}`, assistant(`background-${i}`, "Unbound response."));
    assert.match(input.context.at(-1), policy);
    assert.equal(f.store.get("handoff:s").lesson, undefined);
    assert.match((await f.restart().send("prompt.submit", more)).drop, /cannot locate both/);
    if (i) assert.match((await f.send("prompt.submit", bareExplain)).context.at(-1), /source is assistant message 3/);
  }
});

test("interrupted, refused, unconfirmed, unauthorized and superseded turns make the previous report stale", async () => {
  for (const kind of ["interrupt", "refused", "partial", "unconfirmed", "unauthorized", "meta", "superseded"]) {
    const f = fixture();
    await f.answer(ordinary, "ready", assistant("old", "Original report"));
    await f.answer(bareExplain, "lesson", assistant("old-lesson", "Original lesson"));
    const prompt = kind === "unauthorized" ? { ...ordinary, origin: { kind: "plugin" } } :
      kind === "meta" ? { ...ordinary, isMeta: true } : ordinary;
    const input = await f.send("prompt.submit", prompt);
    await f.start(input, kind, kind === "unconfirmed" ? [user(["different prompt"])] : undefined);
    if (kind === "superseded") await f.send("prompt.submit", { ...ordinary, turnId: kind });
    f.history.push({ role: "user", uuid: `${kind}:prompt` });
    if (kind !== "interrupt") f.history.push(assistant("non-report", "Incomplete or unrecognized text"));
    const reason = kind === "interrupt" ? "aborted" : kind === "refused" ? "refusal" : "answer";
    const answer = kind === "partial" ? "Never committed as a final answer" : f.history.at(-1).text ?? "";
    await f.send("turn.complete", { turnId: kind, reason, answer });
    for (const current of [f, f.restart()]) {
      assert.match((await current.send("prompt.submit", bareExplain)).drop, /cannot locate the handoff/, kind);
      assert.match((await current.send("prompt.submit", more)).drop, /cannot locate both/, kind);
    }
    assert.equal(f.store.get("handoff:s").report.id, "old");
  }
});

test("write rejection does not reuse stale stored identities, including after restart", async () => {
  for (const reject of [
    async () => ({ isSet: false, version: 9 }),
    async () => {},
    async () => { throw new Error("store cap reached"); },
  ]) {
    const f = fixture();
    await f.answer(ordinary, "old-turn", assistant("old", "Original report"));
    const prior = f.store.get("handoff:s");
    const unrelated = { tail: "intact" };
    f.store.set("handoff:other", unrelated);
    f.$.store.set = reject;
    await f.answer(ordinary, "new-turn", assistant("new", "New report"));
    assert.match(f.warnings.at(-1), /could not save.*pasted context/);
    assert.equal(f.store.get("handoff:s"), prior);
    assert.equal(f.store.get("handoff:other"), unrelated);
    assert.match((await f.send("prompt.submit", bareExplain)).drop, /cannot locate the handoff/);
    const restarted = f.restart();
    assert.match((await restarted.send("prompt.submit", bareExplain)).drop, /cannot locate the handoff/);
    const unbound = await restarted.answer(explain, "after-restart", assistant("background", "General background"));
    assert.match(unbound.context.at(-1), /No handoff was identified/);
    assert.match((await restarted.send("prompt.submit", bareExplain)).drop, /cannot locate the handoff/);
    await restarted.answer(ordinary, "recovery", assistant("latest", "New trustworthy report"));
    assert.match((await restarted.send("prompt.submit", bareExplain)).context.at(-1), /source is assistant message 1/);
  }
});

test("explicit inputs reject actual non-text attachments and potential @file reads", async () => {
  const f = fixture();
  assert.match((await f.send("prompt.submit", { ...explain, attachments: [{ type: "image", id: "engine-owned" }] })).drop, /Paste the relevant text/);
  const mention = { ...explain, command: { ...explain.command, args: "Explain @notes.txt" } };
  assert.match((await f.send("prompt.submit", mention)).drop, /Paste the relevant text/);
  const plain = { ...explain, command: { ...explain.command, args: "Explain user@example.com." } };
  assert.ok((await f.send("prompt.submit", plain)).context);
  assert.match((await f.send("prompt.submit", { ...bareExplain, origin: { kind: "plugin" } })).drop, /directly/);
});
