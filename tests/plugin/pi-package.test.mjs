// Copyright (c) 2026 Tai Benvenuti
// SPDX-License-Identifier: GPL-3.0-only

import assert from "node:assert/strict";
import { lstatSync, readFileSync } from "node:fs";
import { test } from "node:test";
import elivibe from "../../adapters/pi/index.ts";

const root = new URL("../../", import.meta.url);
const piRoot = new URL("adapters/pi/", root);
const read = (file, base = root) => readFileSync(new URL(file, base));

test("Pi declares its local resources separately from OMP", () => {
  const product = JSON.parse(read("package.json"));
  const pkg = JSON.parse(read("package.json", piRoot));
  assert.equal(pkg.name, "elivibe-pi");
  assert.equal(pkg.version, product.version);
  assert.equal(pkg.license, product.license);
  assert.equal(pkg.private, true);
  assert.deepEqual(pkg.pi, {
    extensions: ["./index.ts"],
    skills: ["./skills/elivibe/SKILL.md"],
  });
  assert.equal(product.pi, undefined);
  assert.deepEqual(product.omp.extensions, ["./adapters/omp/index.ts"]);

  const skill = pkg.pi.skills[0];
  for (const file of [pkg.pi.extensions[0], skill, "LICENSE"]) {
    assert.ok(lstatSync(new URL(file, piRoot)).isFile(), file);
  }
  assert.deepEqual(read(skill, piRoot), read("skills/elivibe/SKILL.md"));
  assert.deepEqual(read("LICENSE", piRoot), read("skills/LICENSE"));
});

test("Pi registers only status and notifies only in the TUI", async () => {
  const commands = [];
  elivibe({ registerCommand: (name, command) => commands.push({ name, ...command }) });
  assert.deepEqual(commands.map(({ name }) => name), ["elivibe-status"]);

  const notifications = [];
  const ui = { notify: (...args) => notifications.push(args) };
  for (const mode of ["rpc", "json", "print"]) await commands[0].handler("", { mode, ui });
  assert.deepEqual(notifications, []);
  await commands[0].handler("", { mode: "tui", ui });
  assert.deepEqual(notifications, [["To ask eliVibe for an explanation, use /skill:elivibe [question].", "info"]]);
});
