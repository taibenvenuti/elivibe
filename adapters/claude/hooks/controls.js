// Copyright (c) 2026 Tai Benvenuti
// SPDX-License-Identifier: GPL-3.0-only

import { DEPTHS, MODES, parseConfig } from "./policy.js";

const options = { mode: MODES, depth: DEPTHS };
const argumentHint = `[${MODES.join("|")} | mode <${MODES.join("|")}> | depth <${DEPTHS.join("|")}> | settings | status | help]`;
const help = `/elivibe ${argumentHint}\nUse /elivibe:explain to explain the latest handoff or /elivibe:more for more detail.`;
const status = ({ mode, depth }) => `eliVibe: ${mode} mode, ${depth} depth.`;

async function sessionId($) {
  const id = await $.session.id();
  if (!id) throw new Error("No Claude session ID");
  return id;
}

export async function preferences($, session) {
  session ??= await sessionId($);
  return parseConfig({
    mode: await $.store.get(`preferences:${session}:mode`),
    depth: await $.store.get(`preferences:${session}:depth`),
  });
}

async function pick($, session) {
  // The native picker rejects on dismissal.
  const field = await $.ui.ask("Which eliVibe preference would you like to change?", ["mode", "depth"]).catch(() => undefined);
  if (field !== "mode" && field !== "depth") return;
  if (await sessionId($) !== session) return;
  const value = await $.ui.ask(`Which eliVibe ${field}?`, options[field]).catch(() => undefined);
  if (options[field].includes(value)) return { [field]: value };
}

async function run($, { args, origin }) {
  const [word, value, ...rest] = args.trim().split(/\s+/);
  if (value === undefined) {
    if (!word || word === "help") return help;
    if (word === "status") {
      try {
        return status(await preferences($));
      } catch {
        return "eliVibe could not read preferences.";
      }
    }
  }

  const settings = word === "settings" && value === undefined;
  let change;
  if (value === undefined && MODES.includes(word)) change = { mode: word };
  if (rest.length === 0 && (word === "mode" || word === "depth") && options[word].includes(value)) {
    change = { [word]: value };
  }
  if (!settings && !change) return help;
  if (origin?.kind !== "composer") return "eliVibe preferences can only be changed from the Claude terminal composer.";

  try {
    const session = await sessionId($);
    if (settings) {
      change = await pick($, session);
      if (!change) return "eliVibe settings unchanged.";
    }
    const next = { ...await preferences($, session), ...change };
    if (await sessionId($) !== session) return "Claude session changed; eliVibe settings were not saved.";
    // One stored key per setting; changing depth never overwrites mode.
    const field = "mode" in change ? "mode" : "depth";
    await $.store.set(`preferences:${session}:${field}`, change[field]);
    $.ui.invalidate("prompt.section");
    return status(next);
  } catch {
    return "eliVibe could not save preferences.";
  }
}

export function registerControls(on) {
  on("session.start", async ($, event, next) => {
    await $.command.register({ name: "elivibe", description: "Show or change eliVibe preferences for this session", argumentHint });
    return next(event);
  });
  on("command.run", { command: "elivibe" }, async ($, event) => ({ text: await run($, event), isTextDisplayOnly: true }));
}
