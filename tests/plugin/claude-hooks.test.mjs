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

function fixture() {
  const hooks = {};
  register((name, matcher, handler) => { hooks[name] = handler ?? matcher; });
  const store = new Map();
  const warnings = [];
  const history = [];
  const omitted = new Set();
  let messages = [];
  let session = "s";
  const $ = {
    session: {
      id: async () => session,
      messages: async ({ as, after }) => {
        if (as === "api") return messages;
        if (!after) return history;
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
  const send = (name, event, next = input => input) => hooks[name]($, event, next);
  return {
    store, warnings, history, omitted, send,
    async start(input, turnId, rows = [user(input.context ?? [])]) {
      messages = rows;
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

test("a late completion cannot erase a newer explicit admission", async () => {
  const f = fixture();
  await f.start(await f.send("prompt.submit", ordinary), "earlier");
  const newInput = await f.send("prompt.submit", explain);
  await f.send("turn.complete", { turnId: "earlier", reason: "aborted", answer: "" });
  await f.start(newInput, "explicit");
  assert.match((await f.upstreamTool("explicit", "read")).deny, /do not run tools/);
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
  async function answer(input, turnId, row) {
    await f.send("prompt.submit", input, async event => {
      await f.start(event, turnId);
      f.history.push({ role: "user" });
      if (turnId === "follow-up-turn") f.history.push(assistant("part", "Visible first block"));
      f.history.push(row);
      await f.send("turn.complete", { turnId, reason: "answer", answer: row.text });
      return event;
    });
  }
  assert.match((await f.send("prompt.submit", { ...explain, command: { ...explain.command, args: "" } })).drop, /cannot locate the handoff/);
  await answer(ordinary, "handoff-turn", assistant("handoff", "The checksum passed; no restore was attempted."));
  await answer(explain, "lesson-turn", assistant("lesson", "A checksum compares bytes, not restore behavior."));
  await answer(ordinary, "follow-up-turn", assistant("follow-up", "Test a separate restore before relying on it."));
  const deepen = await f.send("prompt.submit", more, async input => {
    await f.start(input, "deepening");
    return input;
  });
  assert.match(deepen.context.at(-1), /source is assistant message 3.*Deepen assistant message 2/);
  f.history.splice(0, 2);
  assert.match((await f.send("prompt.submit", more)).drop, /cannot locate both/);
});

test("archived assistant rows cannot ground explanations after compaction", async () => {
  const f = fixture();
  const source = { id: "handoff" };
  const saved = { report: source, lesson: { source, interpretation: "lesson" } };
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
