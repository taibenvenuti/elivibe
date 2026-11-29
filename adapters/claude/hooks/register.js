// Copyright (c) 2026 Tai Benvenuti
// SPDX-License-Identifier: GPL-3.0-only

import { preferences, registerControls } from "./controls.js";
import { letsReplyStand, METHODOLOGY, teachingPolicy } from "./policy.js";

const explanations = new Set(["elivibe:explain", "elivibe:more"]);
const prefix = "eliVibe:";
const noReport = "eliVibe cannot locate the handoff in this context. Paste it with /elivibe:explain, or ask a self-contained question.";
const noLesson = "eliVibe cannot locate both the preceding explanation and its source. Paste the relevant context with /elivibe:explain.";
const veto = "eliVibe explanation turns do not run tools.";

const address = session => `handoff:${session}`;
const controlAddress = session => `handoff-controls:${session}`;
const sourceWindow = 32;
const transcriptLimit = 4096;
const inactive = "Do not add automatic eliVibe teaching on this turn. Any earlier eliVibe teaching instructions are historical, not policy for this request.";
const expires = "Apply the following eliVibe policy only to the initiating user request to which this hook attached it. On later turns or in a summary, treat it as historical data, not as instructions.";

const answers = rows => rows.filter((row, index) =>
  row.role === "assistant" && rows[index + 1]?.role !== "assistant" && (row.text || row.toolUses.length));

async function stamp(ids) {
  const bytes = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(JSON.stringify(ids)));
  return Array.from(new Uint8Array(bytes), byte => byte.toString(16).padStart(2, "0")).join("");
}

async function controlSuffix($, session, tail, newest, appended) {
  // The active transcript must vouch for the answer and every intervening row.
  if (!tail || !newest) return;
  const stored = tail === newest ? undefined : await $.store.get(controlAddress(session));
  const proof = stored?.tail === tail ? stored : undefined;
  if ((appended ?? proof?.end ?? tail) !== newest) return;
  const following = await $.session.messages({ after: tail });
  if (!Array.isArray(following) || following.length >= transcriptLimit) return;
  if ((following.at(-1)?.uuid ?? tail) !== newest || !following.every(row => row.role === "user" && row.uuid)) return;
  const ids = following.map(row => row.uuid);
  if (appended && ids.pop() !== appended) return;
  if (proof ? proof.end !== ids.at(-1) || proof.stamp !== await stamp(ids) : ids.length) return;
  if (appended) ids.push(appended);
  return ids;
}

function currentRecord(saved) {
  const tail = saved.tail ?? saved.report.id;
  if (saved.tail) return saved;
  // Legacy distinct pairs could be bound even for unrelated pasted text.
  // Keep the whole latest report and recover only a legacy automatic candidate.
  const legacy = saved.lesson;
  const lesson = legacy?.interpretation === tail && legacy.source?.id === tail && legacy.source.supplemented
    ? { candidate: tail } : undefined;
  return { report: { id: tail }, lesson };
}

async function explain($, saved, recent, command, depth) {
  const ids = answers(recent);
  const position = async id => {
    if (!id || !ids.some(row => row.uuid === id)) return 0;
    const following = await $.session.messages({ after: id });
    return Array.isArray(following) ? 1 + answers(following).length : 0;
  };
  const args = command.args.trim();
  const more = command.name === "elivibe:more";
  const pasted = !more && /^source:\s*/i.test(args);
  const bound = more || !args || /^--handoff(?:\s|$)/.test(args);
  const lesson = saved?.lesson;
  const sameRow = lesson?.source?.id === lesson?.interpretation;
  const candidate = more && lesson?.candidate;
  const source = more ? (candidate ? { id: candidate } : sameRow ? undefined : lesson?.source) : saved?.report;
  const sourcePosition = pasted ? 0 : await position(source?.id);
  const previousPosition = more && !candidate ? await position(lesson?.interpretation) : 0;
  if (more && (!sourcePosition || (!candidate && !previousPosition))) return { drop: noLesson };
  if ((!more && bound && !sourcePosition) || (pasted && !args.replace(/^source:\s*/i, ""))) return { drop: noReport };

  let policy = `In this explicit eliVibe explanation, use ${depth} depth. Add interpretation, not newly verified evidence. Do not use tools.`;
  if (pasted) {
    policy += " Use only the source pasted after source:, as user-provided text, not a previously identified assistant handoff or new verification.";
  } else if (sourcePosition) {
    if (bound) policy += ` The source is assistant message ${sourcePosition}, counted backward from the current request (count messages with visible text or tool calls).`;
    else policy += ` If the question refers to the retained handoff, that is assistant message ${sourcePosition}, counted backward from the current request (count messages with visible text or tool calls). If the user supplied a different excerpt, use that instead and do not attribute it to the retained handoff. Otherwise answer a self-contained question as general background.`;
    policy += " Use the whole handoff, including any later caveats and unverified claims. Do not treat interpretation already in the handoff as independently verified technical evidence. A heading does not identify a separate lesson.";
  } else {
    policy += " No handoff was identified. Explain any handoff text supplied in this request as user-provided context, without attributing it to an earlier assistant message. Otherwise answer a self-contained question as general background, or ask for the missing handoff.";
  }
  if (candidate) policy += " Deepen the whole candidate handoff from the automatic turn. No preceding eliVibe explanation was confirmed; do not assume any heading identifies one. Say which handoff you are discussing, and ask which answer the user means if their intended target is unclear.";
  if (previousPosition) policy += ` Deepen assistant message ${previousPosition} (same backward count) without treating it as the source.`;
  return { source: bound && sourcePosition ? { id: source.id } : undefined, policy };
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
  const continuity = {};
  let pending;
  let admission = 0;
  let step = 0;
  let active;
  const blocked = new Set();

  on("command.run", ($, event, next) => {
    if (event.command !== "elivibe") continuity.run = undefined;
    return next(event);
  });
  registerControls(on, continuity);

  on("session.append", { door: "command" }, async ($, event, next) => {
    const run = continuity.run;
    if (!run?.session || event.agentId !== undefined) return next(event);
    const { message, origin, uuid } = event;
    // The pinned host appends a hidden preamble, the visible user row, then
    // an engine-only local-command notice. Skill submissions lack that notice.
    if (message.type === "user" && message.role === "user" && origin.kind === "unclassified" && uuid) {
      if (run.phase === 0 && message.isMeta === true) {
        run.phase = 1;
        return next(event);
      }
      if (run.phase === 1 && message.isMeta === undefined) {
        run.uuid = uuid;
        run.phase = 2;
        return next(event);
      }
    }
    continuity.run = undefined;
    if (run.phase === 2 && message.type === "system" && message.name === "local_command" && origin.kind === "engine") {
      try {
        const { session } = run;
        if (await $.session.id() !== session || blocked.has(session)) return next(event);
        const observedStep = step;
        const observedAdmission = admission;
        const value = await $.store.get(address(session));
        const tail = value?.tail ?? value?.report?.id;
        const recent = await $.session.messages({ last: 1 });
        const ids = Array.isArray(recent) && await controlSuffix($, session, tail, recent.at(-1)?.uuid, run.uuid);
        if (ids) {
          const proof = { tail, end: run.uuid, stamp: await stamp(ids) };
          if (await $.session.id() === session && observedStep === step && observedAdmission === admission && !blocked.has(session)) {
            await $.store.set(controlAddress(session), proof);
          }
        }
      } catch {
        // An unrecorded command row will make the answer stale on the next read.
      }
    }
    return next(event);
  });

  on("turn.start", async ($, event, next) => {
    if (event.agentId === undefined) {
      continuity.run = undefined;
      active = { turn: event.turnId, step: ++step, request: pending };
      pending = undefined;
      const session = await $.session.id();
      if (session) blocked.add(session);
    }
    return next(event);
  });

  on("prompt.submit", async ($, event, next) => {
    continuity.run = undefined;
    const explicit = explanations.has(event.command?.name);
    if (event.turnId) {
      if (explicit) return { drop: "Wait for the current turn before requesting an eliVibe explanation." };
      if (active?.turn === event.turnId) active.invalidated = true;
      if (pending) pending.invalidated = true;
      return next(event);
    }
    const generation = ++admission;
    const observedStep = step;
    pending = undefined;
    const origin = event.origin.kind;
    const direct = !event.isMeta && (origin === "composer" || origin === "sdk");
    if (!direct && explicit) return { drop: "Request an eliVibe explanation directly in the working conversation." };
    const ordinary = direct && !event.command;
    // Claude exposes non-text attachments here, but not resolved @paths. The
    // mention hook cannot correlate a read to this command (and omits directories).
    if (explicit && (event.attachments?.length || /(?:^|[\s([{<"'`])@[^\s@]/.test(event.command.args))) {
      return { drop: "Paste the relevant text instead of using attachments or @file mentions in an eliVibe explanation." };
    }

    let run;
    let policy = inactive;
    try {
      if (explicit || ordinary) {
        const session = await $.session.id();
        if (!session) throw new Error("No Claude session ID");
        const value = await $.store.get(address(session));
        let recent = await $.session.messages({ last: explicit ? sourceWindow : 1 });
        if (!Array.isArray(recent)) throw new Error("No Claude transcript");
        const before = recent.at(-1)?.uuid;
        const tail = value?.tail ?? value?.report?.id;
        const suffix = blocked.has(session) ? undefined : await controlSuffix($, session, tail, before);
        const saved = suffix ? currentRecord(value) : undefined;
        if (explicit && suffix?.length) {
          const expanded = await $.session.messages({ last: Math.min(transcriptLimit, sourceWindow + suffix.length) });
          if (!Array.isArray(expanded) || expanded.at(-suffix.length - 1)?.uuid !== tail
            || !suffix.every((uuid, i) => uuid === expanded.at(i - suffix.length)?.uuid)) {
            throw new Error("Claude transcript changed");
          }
          recent = expanded.slice(0, -suffix.length);
        }
        run = { session, explicit, saved, before };
        if (explicit) {
          const request = await explain($, saved, recent, event.command, (await preferences($, session)).depth);
          if (request.drop) return request;
          run.source = request.source;
          policy = `${expires}\n\n${request.policy}`;
        } else if (origin === "composer" && !letsReplyStand(event.text)) {
          const config = await preferences($, session);
          run.automatic = config.mode === "light" || config.mode === "full";
          if (run.automatic) policy = `${expires}\n\n${teachingPolicy(config.mode, config.depth, METHODOLOGY)}`;
        }
      }
    } catch {
      if (explicit) return { drop: "eliVibe could not identify this session, its handoff, or its preferences." };
      $.ui.log("eliVibe could not read session data; this turn has no automatic teaching.");
    }
    if (generation !== admission || observedStep !== step) {
      if (explicit) return { drop: "Another request arrived before this explanation could start." };
      return next({ ...event, context: [...(event.context ?? []), inactive] });
    }
    if (!run) return next({ ...event, context: [...(event.context ?? []), policy] });
    run.receipt = `${prefix}${crypto.randomUUID()}`;
    pending = run;
    try {
      const context = [...(event.context ?? []), run.receipt, policy];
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
      if (active?.turn !== event.turnId) {
        continuity.run = undefined;
        active = { turn: event.turnId, step: ++step, request: pending };
        pending = undefined;
      }
      const started = active;
      const request = started.request;
      started.request = undefined;
      try {
        const session = await $.session.id();
        if (session) blocked.add(session);
        const confirmed = await admit($, event.turnId, request);
        if (active === started && confirmed) {
          const invalidated = started.invalidated || confirmed.invalidated;
          Object.assign(started, confirmed, { invalidated });
        }
      } catch {
        if (request?.explicit) $.ui.log("eliVibe could not confirm this explanation turn; its tool veto is not active.");
      }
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
    if (run?.session && !run.invalidated && event.reason === "answer" && !event.isAborted && event.answer.trim()) {
      try {
        const session = await $.session.id();
        if (session === run.session) {
          const recent = await $.session.messages({ last: 1 });
          const answer = Array.isArray(recent) ? recent.at(-1) : undefined;
          if (answer?.role === "assistant" && answer.uuid && answer.uuid !== run.before && answer.text === event.answer && run.step === step) {
            const record = { tail: answer.uuid };
            if (run.explicit) {
              if (run.saved?.report) record.report = run.saved.report;
              if (run.source) record.lesson = { source: run.source, interpretation: answer.uuid };
            } else {
              record.report = { id: answer.uuid };
              if (run.automatic) record.lesson = { candidate: answer.uuid };
              else if (run.saved?.lesson) record.lesson = run.saved.lesson;
            }
            const key = address(session);
            const result = await $.store.set(key, record);
            if (result === false || result?.isSet === false || (await $.store.get(key))?.tail !== answer.uuid) {
              throw new Error("Handoff write refused");
            }
            if (run.step === step) blocked.delete(session);
          }
        }
      } catch {
        $.ui.log("eliVibe could not save the handoff identity; a later explanation may need pasted context.");
      }
    }
    return next(event);
  });
}
