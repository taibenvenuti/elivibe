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
  const notices = [];
  const writes = [];
  const reads = [];
  let session = "one";
  const continuity = {};
  registerControls((name, matcher, handler) => {
    if (name === "command.run") assert.deepEqual(matcher, { command: "elivibe" });
    hooks[name] = handler ?? matcher;
  }, continuity);
  const paneId = "elivibe-settings";
  const terminal = { component: "Pane", requestId: paneId, surface: "terminal" };
  const element = props => props;
  const close = () => hooks["ui.close"]($, { id: paneId }, () => {});
  const $ = {
    command: { register: async spec => registrations.push(spec) },
    session: { id: async () => session },
    ui: {
      open: async () => ({ isPlaced: true }),
      close,
      invalidate: () => {},
      log: text => notices.push(text),
      resolve: () => ({ Box: element, Text: element, Button: element }),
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
    $, notices, reads, writes, registrations, close,
    button: key => {
      const pane = hooks["ui.render"]($, terminal, () => undefined);
      return pane?.children.flatMap(row => row.children ?? [row]).find(button => button.key === key);
    },
    start: (event, next) => hooks["session.start"]($, event, next),
    switchTo: id => { session = id; },
    run: async (args, origin = composer) => {
      const result = await hooks["command.run"]($, { command: "elivibe", args, origin });
      assert.deepEqual(result, { text: result.text, isTextDisplayOnly: true });
      return result.text;
    },
  };
}

test("Claude registers a local preference command and applies only exact controls", async () => {
  const { start, registrations, run, writes } = harness();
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

test("only engine-stamped composer commands can write preferences or open settings", async () => {
  const { $, run, reads, writes } = harness();
  $.ui.open = async () => assert.fail("non-composer opened settings");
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

test("the settings pane writes only the chosen setting, and Escape invalidates its buttons", async () => {
  const { button, close, notices, run, writes } = harness();
  await run("settings");
  button("depth-detailed").onPress();
  const staleSave = button("save");
  await close();
  await staleSave.onPress();
  assert.equal(button("save"), undefined);
  assert.deepEqual(writes, []);

  await run("settings");
  await button("save").onPress();
  assert.deepEqual(writes, []);
  button("mode-off").onPress();
  await button("save").onPress();
  assert.match(notices.at(-1), /off mode, auto depth/);
  await run("settings");
  button("depth-brief").onPress();
  await button("save").onPress();
  assert.match(notices.at(-1), /off mode, brief depth/);
  assert.equal(button("save"), undefined);
});

test("settings never writes across a session change and preferences stay session-local", async () => {
  const { $, button, notices, run, switchTo, writes } = harness();
  await run("depth detailed");
  await run("settings");
  button("mode-full").onPress();
  switchTo("two");
  await button("save").onPress();
  assert.match(notices.at(-1), /session changed.*not saved/);
  assert.equal(writes.length, 1);
  assert.deepEqual(await preferences($), { mode: "manual", depth: "auto" });
  await run("light");
  switchTo("one");
  assert.deepEqual(await preferences($), { mode: "manual", depth: "detailed" });
  switchTo("two");
  assert.deepEqual(await preferences($), { mode: "light", depth: "auto" });
});

test("a pending mode change does not overwrite a concurrent depth change", async () => {
  const { $, button, notices, run } = harness();
  await run("settings");
  button("mode-full").onPress();
  assert.match(await run("depth brief"), /manual mode, brief depth/);
  await button("save").onPress();
  assert.match(notices.at(-1), /full mode, brief depth/);
  assert.deepEqual(await preferences($), { mode: "full", depth: "brief" });
});

test("an unplaced settings pane is withdrawn and direct controls stay available", async () => {
  const { $, button, close, run } = harness();
  let queued = false;
  $.ui.open = async () => {
    queued = true;
    return { isPlaced: false };
  };
  $.ui.close = async () => {
    queued = false;
    await close();
  };
  assert.match(await run("settings"), /unavailable[\s\S]*mode.*depth/);
  assert.equal(queued, false);
  assert.equal(button("save"), undefined);
  assert.match(await run("depth brief"), /manual mode, brief depth/);
});

test("store failures never report that preferences were saved", async () => {
  const { $, run, writes } = harness();
  $.store.set = async () => { throw new Error("store locked"); };
  assert.match(await run("off"), /could not save/);
  assert.match(await run("status"), /manual mode, auto depth/);
  $.store.set = async () => ({ isSet: false, version: 2 });
  assert.match(await run("light"), /could not save/);
  assert.match(await run("status"), /manual mode, auto depth/);
  $.store.set = async () => {};
  assert.match(await run("full"), /could not save/);
  assert.match(await run("status"), /manual mode, auto depth/);
  $.store.get = async () => { throw new Error("store unreadable"); };
  assert.match(await run("light"), /could not save/);
  assert.match(await run("status"), /could not read/);
  await assert.rejects(preferences($), /store unreadable/);
  assert.deepEqual(writes, []);
});
