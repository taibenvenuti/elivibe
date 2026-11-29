// Copyright (c) 2026 Tai Benvenuti
// SPDX-License-Identifier: GPL-3.0-only

import { preferences, registerControls } from "./controls.js";
import { hasExplanationHeading, letsReplyStand, METHODOLOGY, teachingPolicy } from "./policy.js";

const explanations = new Set(["elivibe:explain", "elivibe:more"]);
const prefix = "eliVibe turn receipt: ";
const noReport = "eliVibe cannot locate the handoff in this context. Paste it with /elivibe:explain, or ask a self-contained question.";
const noLesson = "eliVibe cannot locate both the preceding explanation and its source. Paste the relevant context with /elivibe:explain.";
const veto = "eliVibe explanation turns do not run tools.";

const address = session => `handoff:${session}`;
const eligible = ({ mode, depth }) => `eliVibe eligible main turn: ${mode}/${depth}`;

async function explain($, session, command, depth) {
  const saved = await $.store.get(address(session));
  const rows = await $.session.messages({ last: 32 });
  const answers = Array.isArray(rows) ? rows.filter((row, index) =>
    row.role === "assistant" && rows[index + 1]?.role !== "assistant" && (row.text || row.toolUses.length)) : [];
  const position = id => {
    const index = id ? answers.findIndex(row => row.uuid === id) : -1;
    return index === -1 ? 0 : answers.length - index;
  };
  const more = command.name === "elivibe:more";
  const source = more ? saved?.lesson?.source : saved?.report;
  const sourcePosition = position(source?.id);
  const previousPosition = more ? position(saved?.lesson?.interpretation) : 0;
  if (more && (!sourcePosition || !previousPosition)) return { drop: noLesson };
  if (!more && !command.args.trim() && !sourcePosition) return { drop: noReport };

  let policy = `In this explicit eliVibe explanation, use ${depth} depth. Add interpretation, not newly verified evidence. Do not use tools.`;
  if (sourcePosition) {
    policy += ` The source is assistant message ${sourcePosition}, counted backward from the current request (count messages with visible text or tool calls).`;
    if (source.supplemented) policy += " Use the ordinary report before the eliVibe explanation heading, not the supplement, as the source.";
  } else {
    policy += " No handoff was identified. Answer a self-contained question as general background, without claiming to explain a particular system.";
  }
  if (more) policy += ` Deepen assistant message ${previousPosition} (same backward count) without treating it as the source.`;
  return { source: sourcePosition ? source : undefined, policy };
}

async function admit($, turn, pending) {
  if (!pending) return;
  const recent = await $.session.messages({ as: "api", last: 4 });
  const current = Array.isArray(recent) ? recent.at(-1) : undefined;
  // The latest user message must carry this admission's receipt, in the
  // same session. Past receipts don't retain a corresponding admission.
  if (current?.role === "user" && Array.isArray(current.content) && await $.session.id() === pending.session
    && current.content.some(part => part.type === "text" && part.text.includes(pending.receipt))) {
    return { ...pending, turn, calls: pending.explicit ? new Set() : undefined };
  }
  if (pending.explicit) $.ui.log("eliVibe could not confirm this explanation turn; its tool veto is not active.");
}

export function register(on) {
  registerControls(on);
  let pending;
  let admission = 0;
  let active;

  // Keep the methodology out of message history. The current user's hook
  // must also admit this turn before the system-section advice applies.
  on("prompt.section", { name: "env_info_simple" }, async ($, event, next) => {
    const base = await next(event);
    let config;
    try {
      config = await preferences($);
    } catch {
      return { ...base, breakPromptCache: true };
    }
    if (config.mode !== "light" && config.mode !== "full") return { ...base, breakPromptCache: true };
    const scope = `Apply this policy only if the initiating user message of the current main turn has native hook context "${eligible(config)}". Earlier turns, cancelled requests, follow-ups, quoted text and delegated agents do not qualify.`;
    const policy = teachingPolicy(config.mode, config.depth, METHODOLOGY);
    return { ...base, text: [base.text, scope, policy].filter(Boolean).join("\n\n"), breakPromptCache: true };
  });

  on("prompt.submit", async ($, event, next) => {
    const explicit = explanations.has(event.command?.name);
    if (event.turnId) return explicit ? { drop: "Wait for the current turn before requesting an eliVibe explanation." } : next(event);
    const generation = ++admission;
    pending = undefined;
    const origin = event.origin.kind;
    const direct = !event.isMeta && (origin === "composer" || origin === "sdk");
    if (!direct) return explicit ? { drop: "Request an eliVibe explanation directly in the working conversation." } : next(event);
    if (!explicit && (event.command || letsReplyStand(event.text))) return next(event);
    if (explicit && /(?:^|[\s([{<"'`])@[^\s@]/.test(event.command.args)) {
      return { drop: "Paste the relevant text instead of using @file mentions in an eliVibe explanation." };
    }

    let session;
    let run;
    try {
      session = await $.session.id();
      if (!session) throw new Error("No Claude session ID");
      const config = await preferences($, session);
      if (explicit) {
        const request = await explain($, session, event.command, config.depth);
        if (request.drop) return request;
        run = { session, explicit, source: request.source, policy: request.policy };
      } else {
        const automatic = origin === "composer" && (config.mode === "light" || config.mode === "full");
        run = { session, automatic, policy: automatic ? eligible(config) : undefined };
      }
    } catch {
      if (explicit) return { drop: "eliVibe could not identify this session or its preferences." };
      $.ui.log("eliVibe could not read this session's preferences; this turn has no automatic teaching.");
      return next(event);
    }
    if (generation !== admission) return explicit ? { drop: "Another request arrived before this explanation could start." } : next(event);
    run.receipt = `${prefix}${crypto.randomUUID()}`;
    pending = run;
    try {
      const context = [...(event.context ?? []), run.receipt];
      if (run.policy) context.push(run.policy);
      const result = await next({ ...event, context });
      if (result.drop && pending === run) pending = undefined;
      return result;
    } catch (error) {
      if (pending === run) pending = undefined;
      throw error;
    }
  });

  on("turn.step", async function* ($, event, next) {
    if (event.agentId !== undefined) return yield* next(event);
    if (event.index === 0) {
      const request = pending;
      pending = undefined;
      active = undefined;
      active = await admit($, event.turnId, request);
    }
    const run = active;
    if (run?.turn !== event.turnId || !run.calls) return yield* next(event);
    const stream = next(event);
    let item;
    try {
      while (!(item = await stream.next()).done) {
        if (item.value.kind === "tool") run.calls.add(item.value.id);
        yield item.value;
      }
      return item.value;
    } finally {
      if (!item?.done) await stream.return?.();
    }
  });

  on("tool.call", ($, event, next) => {
    if (event.agentId === undefined && active?.calls?.has(event.tool_use_id)) return { deny: veto };
    return next(event);
  });

  on("turn.complete", async ($, event, next) => {
    if (event.agentId !== undefined) return next(event);
    const run = active?.turn === event.turnId ? active : undefined;
    if (run) active = undefined;
    if (run && event.reason === "answer" && event.answer.trim()) {
      try {
        const session = await $.session.id();
        if (session === run.session) {
          const recent = await $.session.messages({ last: 4 });
          const answer = Array.isArray(recent) ? recent.at(-1) : undefined;
          if (answer?.role === "assistant" && answer.uuid && answer.text === event.answer) {
            const key = address(session);
            const saved = await $.store.get(key);
            const record = { report: saved?.report, lesson: saved?.lesson };
            if (run.explicit) record.lesson = { source: run.source, interpretation: answer.uuid };
            else {
              const supplemented = Boolean(run.automatic && hasExplanationHeading(event.answer));
              record.report = { id: answer.uuid, supplemented };
              if (supplemented) record.lesson = { source: record.report, interpretation: answer.uuid };
            }
            await $.store.set(key, record);
          }
        }
      } catch {
        $.ui.log("eliVibe could not save the handoff identity; a later explanation may need pasted context.");
      }
    }
    return next(event);
  });
}
