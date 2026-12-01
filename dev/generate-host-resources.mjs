// Copyright (c) 2026 Tai Benvenuti
// SPDX-License-Identifier: GPL-3.0-only

import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { stripTypeScriptTypes } from "node:module";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const root = fileURLToPath(new URL("../", import.meta.url));
const read = file => readFileSync(resolve(root, file));
const check = process.argv[2] === "--check";
if (process.argv.length !== (check ? 3 : 2)) throw new Error("Usage: node dev/generate-host-resources.mjs [--check]");

function generated(file, value) {
  const path = resolve(root, file);
  const bytes = Buffer.from(value);
  if (check) {
    if (!read(file).equals(bytes)) throw new Error(`${file} is out of date; run node dev/generate-host-resources.mjs`);
  } else {
    mkdirSync(dirname(path), { recursive: true });
    writeFileSync(path, bytes);
  }
}

const canonical = read("skills/elivibe/SKILL.md");
const [, frontmatter, methodology] = /^---\n([\s\S]*?)\n---\n([\s\S]*)$/.exec(canonical.toString("utf8")) ?? [];
if (!frontmatter?.includes("name: elivibe\n") || !methodology?.trim()) throw new Error("Invalid canonical teaching skill");

generated("adapters/pi/skills/elivibe/SKILL.md", canonical);
generated("adapters/pi/LICENSE", read("skills/LICENSE"));

for (const host of ["claude", "codex"]) {
  const plugin = `adapters/${host}`;
  for (const file of ["LICENSE", "icon.png", "icon.svg"]) generated(`${plugin}/${file}`, read(`skills/${file}`));
  for (const action of ["explain", "more"]) {
    const header = frontmatter.replace(/^name: elivibe$/m, `name: ${action}`);
    const description = action === "more" ? header.replace(/^description:.*$/m,
      "description: Deepen the preceding eliVibe explanation without treating it as new evidence. Use only on request.") : header;
    const intent = host === "codex"
      ? action === "more"
        ? "\nDeepen the preceding eliVibe explanation using its original technical handoff. Use the requested focus only if the conversation makes that pair identifiable. Do not substitute a newer unrelated reply, a summary, or the explanation itself for the handoff. If either message is unavailable or the pairing is ambiguous, ask for the missing context instead of answering as if this were `explain`.\n"
        : "\nExplain the handoff the reader identifies, or the latest clearly applicable ordinary technical handoff if none is named. An earlier eliVibe explanation is not a handoff. If no applicable report is identifiable, ask for it unless the reader supplied a self-contained conceptual question; answer that as general background.\n"
      : action === "more"
        ? "\nIf the native hook identifies a whole automatic candidate handoff, deepen that whole account while preserving its evidence, caveats, and uncertainty. Do not assume a separate lesson or infer its boundaries. Otherwise deepen the preceding eliVibe explanation using its original technical handoff only when both are identifiable. If not, ask for the missing context.\n"
        : "";
    const skill = `${plugin}/skills/${action}`;
    generated(`${skill}/SKILL.md`, `---\n${description}\n---\n${methodology}${intent}`);
    if (host === "codex") generated(`${skill}/agents/openai.yaml`, read("skills/elivibe/agents/openai.yaml"));
  }
}

const policy = stripTypeScriptTypes(read("core/index.ts").toString("utf8"));
generated("adapters/claude/hooks/policy.js", `// Generated from core/index.ts and skills/elivibe/SKILL.md.\n${policy}\nexport const METHODOLOGY = ${JSON.stringify(methodology.trim())};\n`);
