// Copyright (c) 2026 Tai Benvenuti
// SPDX-License-Identifier: GPL-3.0-only

type PiStatusHost = {
  registerCommand(name: string, command: {
    description: string;
    handler: (args: string, ctx: {
      mode: string;
      ui: { notify(message: string, type: "info"): void };
    }) => Promise<void>;
  }): void;
};

export default function elivibe(pi: PiStatusHost): void {
  pi.registerCommand("elivibe-status", {
    description: "Show how to ask eliVibe for an explanation",
    async handler(_args, ctx) {
      if (ctx.mode === "tui") {
        ctx.ui.notify("To ask eliVibe for an explanation, use /skill:elivibe [question].", "info");
      }
    },
  });
}
