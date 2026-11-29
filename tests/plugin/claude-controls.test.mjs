// Copyright (c) 2026 Tai Benvenuti
// SPDX-License-Identifier: GPL-3.0-only

import assert from "node:assert/strict";
import { test } from "node:test";
import { preferences, registerControls } from "../../adapters/claude/hooks/controls.js";

const composer = { kind: "composer" };

function harness() {
  const entries = new Map();
  const hooks = {};
  const registrations = [];
  const asks = [];
  const writes = [];
  const reads = [];
  let session = "one";
  registerControls((name, matcher, handler) => {
    if (name === "command.run") assert.deepEqual(matcher, { command: "elivibe" });
    hooks[name] = handler ?? matcher;
  });
  const $ = {
    command: { register: async spec => registrations.push(spec) },
    session: { id: async () => session },
    ui: {
      invalidate: name => assert.equal(name, "prompt.section"),
      ask: async (question, choices) => {
        const [expected, answer] = asks.shift();
        assert.match(question, /\?$/);
        assert.deepEqual(choices, expected);
        if (answer instanceof Error) throw answer;
        return typeof answer === "function" ? answer() : answer;
      },
    },
    store: {
      get: async (key, ...extra) => {
        assert.deepEqual(extra, []);
        reads.push(key);
        return entries.get(key);
      },
      set: async (key, value, ...extra) => {
        assert.deepEqual(extra, []);
        writes.push({ key, value });
        entries.set(key, value);
      },
    },
  };
  return {
    $, asks, reads, writes, registrations,
    start: (event, next) => hooks["session.start"]($, event, next),
    switchTo: id => { session = id; },
    run: async (args, origin = composer) => {
      const result = await hooks["command.run"]($, { args, origin });
      assert.deepEqual(result, { text: result.text, isTextDisplayOnly: true });
      return result.text;
    },
  };
}

const fields = ["mode", "depth"];
const modes = ["off", "manual", "light", "full"];
const depths = ["auto", "brief", "detailed"];

test("Claude registers a local preference command and applies only exact controls", async () => {
  const { start, registrations, run, reads, writes } = harness();
  const event = {};
  assert.equal(await start(event, forwarded => forwarded), event);
  assert.equal(registrations[0].name, "elivibe");
  assert.match(registrations[0].argumentHint, /mode.*depth.*settings.*status.*help/);
  assert.match(await run(""), /\/elivibe:explain.*\/elivibe:more/);
  assert.match(await run("status"), /manual mode, auto depth/);
  assert.match(await run("depth detailed"), /manual mode, detailed depth/);
  assert.match(await run("light"), /light mode, detailed depth/);
  assert.match(await run("mode\tfull"), /full mode, detailed depth/);
  for (const invalid of ["mode", "mode FULL", "depth", "depth adaptive", "depth brief now", "off now", "settings all", "explain this"]) {
    assert.match(await run(invalid), /^\/elivibe \[/);
  }
  assert.deepEqual(writes, [
    { key: "preferences:one:depth", value: "detailed" },
    { key: "preferences:one:mode", value: "light" },
    { key: "preferences:one:mode", value: "full" },
  ]);
});

test("only engine-stamped composer commands can write preferences or open the picker", async () => {
  const { $, run, reads, writes } = harness();
  $.ui.ask = async () => assert.fail("non-composer opened the picker");
  for (const origin of [{ kind: "sdk" }, { kind: "bridge" }, { kind: "plugin", name: "elivibe" }, { kind: "unclassified" }, {}]) {
    for (const args of ["off", "mode full", "depth brief", "settings"]) {
      assert.match(await run(args, origin), /only be changed/);
    }
  }
  assert.deepEqual(reads, []);
  assert.deepEqual(writes, []);
  assert.match(await run("status", { kind: "sdk" }), /manual mode, auto depth/);
  assert.match(await run("help", { kind: "sdk" }), /\/elivibe:explain/);
});

test("settings accepts exact picker labels; dismissal and invalid answers never write", async () => {
  const { asks, run, writes } = harness();
  for (const answers of [
    [[fields, new Error("dismissed")]], [[fields, "other"]],
    [[fields, "depth"], [depths, new Error("dismissed")]],
    [[fields, "mode"], [modes, "manual please"]],
  ]) {
    asks.push(...answers);
    assert.match(await run("settings"), /unchanged/);
    assert.deepEqual(asks, []);
  }
  assert.deepEqual(writes, []);
  asks.push([fields, "mode"], [modes, "off"]);
  assert.match(await run("settings"), /off mode, auto depth/);
  asks.push([fields, "depth"], [depths, "brief"]);
  assert.match(await run("settings"), /off mode, brief depth/);
});

test("settings never writes across a session change and preferences stay session-local", async () => {
  const { $, asks, run, switchTo, writes } = harness();
  await run("depth detailed");
  asks.push([fields, "mode"], [modes, () => {
    switchTo("two");
    return "full";
  }]);
  assert.match(await run("settings"), /session changed.*not saved/);
  assert.equal(writes.length, 1);
  assert.deepEqual(await preferences($), { mode: "manual", depth: "auto" });
  await run("light");
  switchTo("one");
  assert.deepEqual(await preferences($), { mode: "manual", depth: "detailed" });
  switchTo("two");
  assert.deepEqual(await preferences($), { mode: "light", depth: "auto" });
});

test("a pending mode picker does not overwrite a concurrent depth change", async () => {
  const { $, asks, run } = harness();
  asks.push([fields, "mode"], [modes, async () => {
    assert.match(await run("depth brief"), /manual mode, brief depth/);
    return "full";
  }]);
  assert.match(await run("settings"), /full mode, brief depth/);
  assert.deepEqual(await preferences($), { mode: "full", depth: "brief" });
});

test("store failures never report that preferences were saved", async () => {
  const { $, run, writes } = harness();
  $.store.set = async () => { throw new Error("store locked"); };
  assert.match(await run("off"), /could not save/);
  assert.match(await run("status"), /manual mode, auto depth/);
  $.store.get = async () => { throw new Error("store unreadable"); };
  assert.match(await run("light"), /could not save/);
  assert.match(await run("status"), /could not read/);
  await assert.rejects(preferences($), /store unreadable/);
  assert.deepEqual(writes, []);
});
