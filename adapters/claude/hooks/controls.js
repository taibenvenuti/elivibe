// Copyright (c) 2026 Tai Benvenuti
// SPDX-License-Identifier: GPL-3.0-only

import { DEPTHS, MODES, parseConfig } from "./policy.js";

const options = { mode: MODES, depth: DEPTHS };
const argumentHint = `[${MODES.join("|")} | mode <${MODES.join("|")}> | depth <${DEPTHS.join("|")}> | settings | status | help]`;
const help = `/elivibe ${argumentHint}\nUse /elivibe:explain to explain the latest handoff or /elivibe:more for more detail.\nUse /elivibe:explain --handoff <focus> to focus on that handoff, or /elivibe:explain source: <text> to supply your own.`;
const status = ({ mode, depth }) => `eliVibe: ${mode} mode, ${depth} depth.`;
const settingsPane = "elivibe-settings";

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

async function save($, session, { field, value }) {
  const key = `preferences:${session}:${field}`;
  if (await sessionId($) !== session) return "Claude session changed; eliVibe settings were not saved.";
  // Keep mode and depth in separate keys so changing one cannot overwrite the other.
  const result = await $.store.set(key, value);
  const config = await preferences($, session);
  if (result === false || result?.isSet === false || config[field] !== value) throw new Error("Preference write refused");
  return status(config);
}

async function run($, { args, origin }, pane) {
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
  if (value === undefined && MODES.includes(word)) change = { field: "mode", value: word };
  if (rest.length === 0 && (word === "mode" || word === "depth") && options[word].includes(value)) {
    change = { field: word, value };
  }
  if (!settings && !change) return help;
  if (origin?.kind !== "composer") return "eliVibe preferences can only be changed from the Claude terminal composer.";

  try {
    const session = await sessionId($);
    if (!settings) return await save($, session, change);
    const draft = { session, config: await preferences($, session) };
    pane.draft = draft;
    try {
      const opened = await $.ui.open({ id: settingsPane, title: "eliVibe settings", focus: true, closeOnEscape: true });
      if (opened.isPlaced) return "";
      if (pane.draft === draft) await $.ui.close({ id: settingsPane });
    } catch {
      // A refused or unplaced pane must not block the direct local controls.
    }
    if (pane.draft === draft) pane.draft = undefined;
    return `Settings pane unavailable.\n${help}`;
  } catch {
    return "eliVibe could not save preferences.";
  }
}

export function registerControls(on, continuity) {
  const pane = {};
  on("session.start", async ($, event, next) => {
    await $.command.register({ name: "elivibe", description: "Show or change eliVibe preferences for this session", argumentHint });
    return next(event);
  });
  on("command.run", { command: "elivibe" }, async ($, event) => {
    const control = { phase: 0 };
    continuity.run = control;
    if (event.origin?.kind === "composer" || event.origin?.kind === "sdk") {
      try {
        control.session = await $.session.id();
      } catch {
        // Unconfirmed sessions cannot extend a saved answer.
      }
    }
    return { text: await run($, event, pane), isTextDisplayOnly: true };
  });

  on("ui.close", async ($, event, next) => {
    if (event.id === settingsPane) pane.draft = undefined;
    return next(event);
  });

  on("ui.render", { component: "Pane" }, ($, event, next) => {
    const draft = pane.draft;
    if (event.requestId !== settingsPane || event.surface !== "terminal" || !draft) return next(event);
    const { Box, Text, Button } = $.ui.resolve(event);
    const rows = Object.entries(options).flatMap(([field, values], row) => [
      Text({ children: [field === "mode" ? "Mode" : "Depth"] }),
      Box({ flexWrap: "wrap", children: values.map((value, index) => Button({
        key: `${field}-${value}`,
        label: draft.config[field] === value ? `${value} (current)` : value,
        hotkey: String(row * MODES.length + index + 1),
        onPress: () => {
          if (pane.draft !== draft || draft.saving) return;
          draft.change = { field, value };
          $.ui.invalidate("ui.render");
        },
      })) }),
    ]);
    return Box({ flexDirection: "column", children: [
      Text({ children: [status(draft.config)] }),
      ...rows,
      Text({ children: [draft.change ? `Selected: ${draft.change.field} ${draft.change.value}` : "Choose a setting. Escape cancels."] }),
      Button({ key: "save", label: "Save selection", hotkey: "s", variant: "primary", onPress: async () => {
        if (pane.draft !== draft || draft.saving || !draft.change) return;
        draft.saving = true;
        try {
          $.ui.log(await save($, draft.session, draft.change));
          await $.ui.close({ id: settingsPane });
        } catch {
          $.ui.log("eliVibe could not save preferences.");
        } finally {
          draft.saving = false;
        }
      } }),
    ] });
  });
}
