# Install, update, roll back, or remove

Start with the host you already use and its usual model access. No separate eliVibe account, build, or manual clone is needed. Install **one** copy per host: a plugin or the [standalone skill](#standalone-skill). If you already have a copy, [update or remove it](#update-roll-back-or-uninstall) instead of adding a second one.

These are the staged **v3.1.0** instructions, not a publication announcement. Use a pin or download only after [release status](status.md) confirms its channel is public. Until then, follow the [published v3.0.0 guide](https://github.com/taibenvenuti/elivibe/blob/v3.0.0/docs/installation.md). The repository CLI marketplaces, GitHub release assets, and OMP npm package are separate distribution routes; none is a [vendor-directory listing](compatibility.md#cli-marketplaces-versus-vendor-directories).

## Codex

From your shell:

```sh
codex plugin marketplace add taibenvenuti/elivibe@v3.1.0 &&
  codex plugin add elivibe@elivibe
```

Open a fresh session in that Codex profile. In the `$` picker, choose **explain** from eliVibe; the inserted token is `$elivibe:explain`. For a deeper explanation, select **more**. Both are explicit prompt-only skills: `more` relies on the conversation, not a native binding to the original report. There are no eliVibe hooks, automatic modes, local controls or enforced tool veto.

## Claude Code

From your project directory:

```sh
claude plugin marketplace add 'taibenvenuti/elivibe#v3.1.0' --scope local &&
  claude plugin install elivibe@elivibe-marketplace --scope local
```

The `local` scope applies to this project on your machine (`.claude/settings.local.json`), not your shared project settings or other projects. Open a fresh session in the same project and look for `/elivibe:explain` and `/elivibe:more`. Native features are available when Claude Code's normal security policies permit them. Otherwise, use the explicit eliVibe skills Claude Code exposes. `/elivibe status` checks the native controls separately from skill discovery.

With native features available, `/elivibe help`, `/elivibe settings`, `/elivibe mode <off|manual|light|full>` and `/elivibe depth <auto|brief|detailed>` are local terminal controls. Bare `/elivibe:explain` or `/elivibe:explain --handoff <focus>` can bind a retained handoff. An ordinary question or `/elivibe:explain source: <excerpt>` does not establish a handoff identity for a later `more`. The native integration can veto covered tool calls on explicit turns; a fork does not inherit source bindings or preferences.

## Oh My Pi (OMP)

```sh
omp plugin install elivibe@3.1.0
```

If you're replacing an existing install, [check its source first](#check-the-installation) and [migrate a v0.1.0 link](#move-from-a-v010-linked-install) before installing. Open a new OMP session and use `/elivibe` for [your first explanation](#try-your-first-explanation).

## OMP installation sources

Use the intended OMP profile and pick **one** source. See the [capability and acceptance matrix](parity.md#acceptance-by-surface) for exercised host versions.

| Source | How to install |
|---|---|
| GitHub release tag | `omp plugin install 'github:taibenvenuti/elivibe#v3.1.0'` |
| Offline native archive | [Verify and extract the release archive, then link its `elivibe-omp/` directory](#verify-and-link-an-offline-archive). |
| Pinned npm release | `omp plugin install elivibe@3.1.0` |

OMP's standalone binary embeds the package-manager runtime; no separate Python, uv, Node or Bun installation is needed. OMP can share its user plugin directory across profiles. Check the active profile and installation path before changing an existing registration.

## Verify and link an offline archive

Download [elivibe-omp-3.1.0.tar.gz](https://github.com/taibenvenuti/elivibe/releases/download/v3.1.0/elivibe-omp-3.1.0.tar.gz) and its matching [SHA256SUMS](https://github.com/taibenvenuti/elivibe/releases/download/v3.1.0/SHA256SUMS). Keep both files together, including if you transfer them to an offline machine. On Linux/WSL, open a shell in that download directory and run:

```sh
checksum=$(awk '$2 == "elivibe-omp-3.1.0.tar.gz" { line = $0; count++ } END { if (count != 1) exit 1; print line }' SHA256SUMS) &&
  printf '%s\n' "$checksum" | sha256sum --check --strict - &&
  mkdir -p "$HOME/.local/share/elivibe" &&
  install_dir=$(mktemp -d "$HOME/.local/share/elivibe/install.XXXXXXXX") &&
  tar -xzf elivibe-omp-3.1.0.tar.gz -C "$install_dir" &&
  omp plugin link "$install_dir/elivibe-omp"
```

If the manifest entry is missing, duplicated or doesn't verify, stop before extraction. Only link the extracted `elivibe-omp/` directory, never the tarball itself. Record the absolute path and keep it intact while linked; OMP loads directly from it. Keep the tarball and checksum for offline reinstall or rollback. To remove it, [unregister the plugin first](#omp-plugin), then delete just this extracted directory if you no longer need it.

## Check the installation

1. In your **shell**, run `omp plugin list --json`. Look for exactly one enabled `elivibe` with the expected version and path. The list does **not** identify the source: links, npm and GitHub can all appear in the `npm` group. Keep your install command and pin. From the project root, run `omp skill list --json` and check that there's only one eliVibe skill. OMP can find skills in parent directories even with an isolated `HOME`; see [Troubleshooting](#troubleshooting) if you find an unexpected copy.
2. In a **new interactive OMP session** in that profile and project, enter `/elivibe status` and `/elivibe help`. With default settings, expect `manual` mode and usage for `more` and focused questions. `/elivibe status` checks adapter settings, not the installed version. These expectations do not apply to a standalone install or the v0.1.0 adapter.

Before updating, look at `dependencies.elivibe` in the **plugin manager's** `package.json` (above `node_modules` in the listed path), not the installed plugin's manifest. In the tested installs:

| Source | What identifies it |
|---|---|
| npm | A version or range such as `3.1.0` or `^3.1.0`. The listing gives the version actually installed. |
| GitHub | A value such as `github:taibenvenuti/elivibe#v3.1.0`; keep this ref separately from the version shown in the listing. |
| Linked directory | No dependency entry **and** the listed path is a symlink. On Linux/WSL, `readlink -f -- "/path/from/the/listing"` gives the actual directory to keep. |

If the evidence doesn't match one of these cases, don't force a reinstall over it.

A profile is not a sandbox. Use the [native smoke procedure](development.md#native-omp-smoke) for contributor checks.

## Pi terminal

Use the **Pi 1.7.0** terminal on Linux x64; the release qualification used Node 24.21.0. Pi runs the package's extension code in-process. Use only a verified copy you trust. Do not mix the package with a standalone eliVibe skill in the same profile.

After publication, download [elivibe-pi-3.1.0.tar.gz](https://github.com/taibenvenuti/elivibe/releases/download/v3.1.0/elivibe-pi-3.1.0.tar.gz) and the matching [SHA256SUMS](https://github.com/taibenvenuti/elivibe/releases/download/v3.1.0/SHA256SUMS). For a pre-publication rehearsal, use only both files from the same reviewed build. Run this from their directory and stop if any step fails:

```sh
checksum=$(awk '$2 == "elivibe-pi-3.1.0.tar.gz" { line = $0; count++ } END { if (count != 1) exit 1; print line }' SHA256SUMS) &&
  printf '%s\n' "$checksum" | sha256sum --check --strict - &&
  scratch=$(mktemp -d) &&
  tar -xzf elivibe-pi-3.1.0.tar.gz -C "$scratch" &&
  mkdir "$scratch/agent" "$scratch/home" "$scratch/project"
```

In the same shell, register the **extracted directory**, not the tarball:

```sh
agent_dir="$scratch/agent"
package_dir="$scratch/elivibe-pi-3.1.0"
(cd "$scratch/project" && env -i PATH="$PATH" TERM="${TERM:-xterm}" HOME="$scratch/home" PI_OFFLINE=1 \
  pi install --agent-dir "$agent_dir" "$package_dir") &&
(cd "$scratch/project" && env -i PATH="$PATH" TERM="${TERM:-xterm}" HOME="$scratch/home" \
  pi --offline --agent-dir "$agent_dir")
```

In the terminal, enter `/elivibe-status`. It shows how to invoke the skill without credentials or a model request. The fresh profile does not inherit personal settings or authentication; neither `--offline` nor profile selection is a sandbox. If you later configure normal model access for this profile, keep the same HOME and `--agent-dir` and omit `--offline` for regular use. After a handoff, use `/skill:elivibe`, optionally followed by a question in the same command, and follow up in ordinary chat. No live Pi teaching result is claimed.

Pi registers the local path instead of copying the package. Keep the directory while registered. Exit Pi before removing it, then use the same path and profile:

```sh
(cd "$scratch/project" && env -i PATH="$PATH" TERM="${TERM:-xterm}" HOME="$scratch/home" PI_OFFLINE=1 \
  pi remove --agent-dir "$agent_dir" "$package_dir")
```

Restart with the same run command to confirm both eliVibe entries are gone from completion; do not submit the removed commands as prompts. `pi remove` unregisters the package; it does not delete your extracted files. The repository root, an archive passed directly to `pi install`, and the OMP npm package are not this route. Package-manager update, upgrade and rollback are not qualified.

## Try your first explanation

In a fresh interactive session in the intended project, paste this as a normal chat message. Wait for the **assistant's handoff** before invoking the installed skill or plugin:

```text
Return a short technical handoff for a fictional API that stages an inventory batch and activates it in one database transaction. State what that guarantees and one failure case still untested. Don't use tools, edit files, or claim you ran checks.
```

| Installation | Ask a specific question in the same session |
|---|---|
| Codex plugin | Select **explain** from eliVibe in the `$` picker, then send `$elivibe:explain Why does the transaction matter?` |
| Codex standalone | `$elivibe Why does the transaction matter?` |
| Claude Code plugin | If native features are available, use `/elivibe:explain --handoff Why does the transaction matter?`; otherwise use `/elivibe:explain Why does the transaction matter?` if Claude Code exposes the skill. |
| Claude Code standalone | `/elivibe Why does the transaction matter?` |
| OMP plugin | `/elivibe Why does the transaction matter?` (or `/elivibe` for the whole handoff) |
| OMP standalone | `/skill:elivibe Why does the transaction matter?` (requires OMP skill commands enabled) |
| Pi terminal | `/skill:elivibe Why does the transaction matter?` (ordinary host model access required). |

The explanation should be distinct from the unchanged handoff, not another verification. To go deeper, ask an ordinary follow-up: “If two batches are activated at once, what can't we conclude from this report?” Then continue working normally, for example: “Write one acceptance criterion for concurrent activation. Return only the criterion.”

To deepen an explanation, use the host's `more` action when the previous explanation and original handoff are available. Codex uses conversational guidance; OMP and Claude Code with native features available use native source selection. After an eligible Light/Full turn, the native action can discuss the whole answer, not a separate lesson. If the source is missing, use an ordinary focused follow-up with the relevant facts rather than expecting `more` to recover the old handoff. See the [command reference](commands.md).

Teaching stays inline. Explicit explanations add ordinary host turns and can increase generation and replay context. Native Light and Full modes add guidance to eligible ordinary turns, not a hidden model request. Use only material you can share through your active host and model setup; see [what reaches the model](privacy.md).

## Move from a v0.1.0 linked install

1. In the profile that owns the existing link, [identify its source](#check-the-installation) and record the resolved absolute path to the verified v0.1.0 extracted `elivibe-omp` directory. Do not overwrite it.
2. Close the old session. In the same profile, unregister the old link with `omp plugin uninstall elivibe` before installing from your [chosen source](#omp-installation-sources). Don't use `--force` to move away from a link to a locally edited path. This leaves the old files available for rollback. Open a fresh session to check the new source, version and commands.
3. Use `/elivibe status` and set the mode/depth you want. `depth adaptive` still works as `depth auto`. `/elivibe model`, `/elivibe judge`, `/elivibe consent`, and `/elivibe judge-consent` now show a migration notice instead of setting anything. Old route grants don't carry over; there is no independent model or separate judge. Select the ordinary model through OMP itself. Manual and Light no longer isolate the report; the ordinary conversation can include more context. Check the [disclosure boundary](privacy.md) before using the new install.

A resumed branch keeps its saved mode and depth. In particular, a saved **Light** setting now asks the ordinary model to teach during a coding task, even without an old route grant. For explanations only on request, select `/elivibe manual` before the next task. A new branch without saved preferences defaults to Manual.

## Update, roll back, or uninstall

Record the installed version, source, and scope before changing anything. Change the pin deliberately to update or roll back; a marketplace refresh alone doesn't advance a pinned tag. Use the same profile or project where you installed eliVibe, and leave unrelated registrations and caches alone.

To roll back to the last published release, use its [v3.0.0 guide](https://github.com/taibenvenuti/elivibe/blob/v3.0.0/docs/installation.md). For older releases, see [migration from v2.0.0](#migrate-from-v200) or the [published v2.0.0 rollback guide](https://github.com/taibenvenuti/elivibe/blob/v2.0.0/docs/installation.md#update-roll-back-or-uninstall). Keep your previous verified copy until you've checked the replacement; do not overwrite linked directories. For Pi, use the [profile-specific removal steps](#pi-terminal); v3.0.0 did not ship a Pi package.

### Codex plugin

- **Update or roll back:** remove the plugin and its marketplace registration as below, then rerun the [Codex install commands](#codex) with the exact tag named in the target release's guide.
- **Disable for one session:** start Codex with `codex -c 'plugins.elivibe@elivibe.enabled=false'`. Start it normally again to use the installed plugin; this doesn't change the persisted registration.
- **Disable or re-enable the installed plugin:** toggle eliVibe in `/plugins`. Start a fresh session if the `$` picker still shows stale entries.
- **Remove:** run `codex plugin remove elivibe@elivibe`, then `codex plugin marketplace remove elivibe` if you no longer want the marketplace. These operate on the current Codex profile. Start a fresh session after changing the install.

### Claude Code plugin

- **Update or roll back:** remove the plugin and its marketplace registration as below, then rerun the [Claude Code install commands](#claude-code) with the exact tag named in the target release's guide.
- **Troubleshooting a stale same-version install:** if you've corrected or refreshed your marketplace registration but Claude Code still loads the old cached files and reports “already at the latest version,” refresh the marketplace with `claude plugin marketplace update elivibe-marketplace`. In the same project, run `claude plugin uninstall elivibe@elivibe-marketplace --scope local`, then `claude plugin install elivibe@elivibe-marketplace --scope local`. Use the original installation scope if it wasn't `local`. Start a fresh session. This reinstalls just eliVibe; don't reset your global cache.
- **Disable or re-enable:** run `claude plugin disable elivibe@elivibe-marketplace --scope local` or `claude plugin enable elivibe@elivibe-marketplace --scope local`.
- **Remove:** run `claude plugin uninstall elivibe@elivibe-marketplace --scope local`, then `claude plugin marketplace remove elivibe-marketplace --scope local` if you no longer want the marketplace. Use the scope in which you installed it; the examples use `local`, not shared `project` or all-projects `user`. Start a fresh session after changing the install.

### OMP plugin

- **Registry source only:** confirm this is an npm install before running `omp plugin install elivibe@3.1.0 --force`. To roll back a registry install to v3.0.0, use `omp plugin install elivibe@3.0.0 --force`. These are pinned reinstalls, not `omp plugin upgrade`. Never force over a GitHub install, local link, or unknown source.
- **GitHub source:** record the installed tag or commit. Uninstall the current registration and install from the exact tag in the target release's guide. To roll back, reinstall the previous verified ref.
- **Linked directory:** keep the previous verified directory outside skill discovery. Unregister the current link and `omp plugin link` the new extracted directory, or link the previous directory to roll back. Don't overwrite a linked path or use `omp plugin upgrade` on a link. A rollback to v0.1.0 restores its old side-request behavior.
- **Disable:** run `omp plugin disable elivibe`. This keeps the registration and files, but `omp plugin list --json` shows `enabled: false` and a new session offers neither `/elivibe` nor `/skill:elivibe`. This was tested on OMP 19.2.1 with GitHub-tag, linked-archive, and npm installs.
- **Re-enable:** run `omp plugin enable elivibe`. A new session offers both commands again.
- **Remove:** run `omp plugin uninstall elivibe` in the profile that owns the registration. Confirm it's gone with `omp plugin list --json`. Unregistering a link doesn't delete its target: keep it for rollback or delete just that directory after confirming nothing else uses it. Restore a former standalone copy only if you want skill-only use.
- **Standalone skill:** it has no plugin registration to disable or uninstall. [Move or remove just the copied skill](#standalone-skill) to take it out of discovery.
- **Manual or Off:** `/elivibe manual` (the default) and `/elivibe off` turn off automatic explanations inside the active plugin. Explicit `/elivibe` requests still work. See [OMP commands](commands.md).

Close the old OMP session before switching or removing. To change sources, unregister the old install before installing from the new source. [Check the resulting version and registration](#check-the-installation), then open a fresh session.

## Migrate from v2.0.0

v3.0.0 replaced the old packaged `$elivibe:elivibe` and `/elivibe:elivibe` actions. They are not aliases. Update saved prompts, shortcuts and docs to `$elivibe:explain` and `/elivibe:explain`. OMP and [standalone skill names](#copy-into-one-project) are unchanged.

Close the active session and record the installed version, exact source and scope. Switch one installation at a time; a marketplace refresh alone doesn't change a pinned ref. Keep unrelated plugins and caches intact.

| Route | Switch to the target release | Roll back to v2.0.0 |
|---|---|---|
| Codex CLI | [Remove the old plugin and marketplace registration](#codex-plugin), then [install the new pin](#codex). | Remove the new plugin and marketplace registration. In the same profile, use the [v2.0.0 install commands](https://github.com/taibenvenuti/elivibe/blob/v2.0.0/docs/installation.md#codex) and check `$elivibe:elivibe` in the fresh `$` picker. |
| Claude Code CLI | [Remove the old plugin and marketplace registration](#claude-code-plugin) in their original scope, then [install the new pin](#claude-code). | Remove the new plugin and marketplace registration in the same scope. Use the [v2.0.0 install commands](https://github.com/taibenvenuti/elivibe/blob/v2.0.0/docs/installation.md#claude-code) and check `/elivibe:elivibe` in a fresh session. |
| OMP | [Follow the update steps](#omp-plugin) for your recorded source. Unregister the old installation before changing sources. | Restore the recorded source. Use `omp plugin install elivibe@2.0.0 --force` only for an existing npm install; otherwise unregister the new install and restore the old source, for example `omp plugin install 'github:taibenvenuti/elivibe#v2.0.0'` or a retained verified link. [Check the registration](#check-the-installation) and `/elivibe` in a fresh session. |
| Standalone | Keep the previous skill directory outside discovery, then [install the whole new skill](#copy-into-one-project). | Move the new copy out of discovery and restore the retained verified directory. |

Use [the first explanation exercise](#try-your-first-explanation) after switching. If you disabled or removed the plugin instead, check in a fresh session that its actions are gone. Manual and Off stop automatic teaching in an active adapter; they don't disable the plugin or its explicit actions.

For contributors qualifying a candidate rather than installing a public release, follow the [release rehearsal procedure](release.md#published-reproduction-or-candidate-rehearsal) in an isolated profile and scratch project. Do not use draft or fixture evidence as proof of public installation.

## Standalone skill

### Standalone ZIP

Download [elivibe-3.1.0.zip](https://github.com/taibenvenuti/elivibe/releases/download/v3.1.0/elivibe-3.1.0.zip) and its matching [SHA256SUMS](https://github.com/taibenvenuti/elivibe/releases/download/v3.1.0/SHA256SUMS). Keep both files for reinstall. On Linux/WSL, run this from the download directory, outside skill discovery:

```sh
checksum=$(awk '$2 == "elivibe-3.1.0.zip" { line = $0; count++ } END { if (count != 1) exit 1; print line }' SHA256SUMS) &&
  printf '%s\n' "$checksum" | sha256sum --check --strict - &&
  staging=$(mktemp -d "$PWD/elivibe-3.1.0.XXXXXXXX") &&
  unzip -q elivibe-3.1.0.zip -d "$staging" &&
  printf 'Skill source: %s/elivibe\n' "$staging"
```

Stop if the manifest entry is missing, duplicated or doesn't verify. Use only the extracted `elivibe/` folder as the skill source. Leave the ZIP's root `README.md` and `LICENSE` in staging; keep the nested `elivibe/LICENSE` and copyright notice with the copied skill.

**If you cannot download the release ZIP:** you can download the [v3.1.0 GitHub source archive](https://github.com/taibenvenuti/elivibe/archive/refs/tags/v3.1.0.zip) once the tag is public. Extract it outside skill discovery and use `skills/elivibe/` inside the extracted source tree. The release `SHA256SUMS` does not cover this GitHub-generated archive; for a checksum-verified bundle, use the release ZIP and its manifest. Neither source needs a clone or build.

For the older OMP-only release, follow the [v1.0.0 standalone skill instructions](https://github.com/taibenvenuti/elivibe/blob/v1.0.0/docs/installation.md#standalone-skill). **Do not install that ZIP in Codex:** it lacks `agents/openai.yaml`, the file that keeps Codex invocation explicit-only.

### Copy into one project

From the project root, choose the destination for your host:

| Host | Project skill directory | New-session invocation |
|---|---|---|
| Codex | `.agents/skills/elivibe/` | `$elivibe` (the standalone option in the `$` picker) |
| Claude Code | `.claude/skills/elivibe/` | `/elivibe` |
| OMP | `.agents/skills/elivibe/` | `/skill:elivibe` (skill commands enabled) |

Copy only the whole `elivibe/` skill folder from the release ZIP or tagged source archive, including `SKILL.md`, `agents/openai.yaml` and `LICENSE`. The commands below stop if any file is missing. Set `source` to the extracted skill folder's absolute path and use `.claude/skills` instead of `.agents/skills` for Claude Code:

```sh
source=/absolute/path/to/extracted/elivibe
destination=.agents/skills
test -f "$source/SKILL.md" &&
  test -f "$source/agents/openai.yaml" &&
  test -f "$source/LICENSE" &&
  mkdir -p "$destination" &&
  mkdir "$destination/elivibe" &&
  cp -R "$source/." "$destination/elivibe/"
```

The second `mkdir` stops if that destination already exists. Check other discovery paths before adding a copy: Codex and OMP can share `.agents/skills/`, and OMP can also discover project `.claude/skills/` and Claude plugin resources. Different versions in those locations can produce a second, namespaced entry. Open a fresh session from this project and [try an explanation](#try-your-first-explanation); in OMP, `omp skill list --json` shows the path and source of each discovered skill.

To disable or remove the standalone skill, move just the copied `elivibe/` directory outside every skill discovery path or delete just that copy. To update, keep the previous copy outside discovery and install the new folder; reverse that swap to roll back or restore it. Start a fresh session after each change. None of these steps requires editing any other skill.

## Troubleshooting

- **Command missing or duplicated:** check the active profile and project, and use the invocation matching your installation. Start a fresh session after changing a registration or file. For OMP, check `omp plugin list --json` and `omp skill list --json`; also check that standalone skill commands are enabled.
- **Duplicate or unexpected skills (OMP):** OMP 19.2.1 searches the project directory's ancestors for `.agents/skills` and `.claude/skills`, even with an isolated `HOME`. Run `omp skill list --json` from the project root and inspect each entry's `filePath` and `source` (for example, `agents:project` or `claude:project`). An eliVibe copy in an ancestor directory can cause a second entry. Keep one intended copy per host: move only the extra eliVibe copy outside every discovery path, or delete only that copy. Leave unrelated skills and normal configuration alone. For test projects, use a location with no skill-bearing ancestors, such as a fresh directory under `/tmp`.
- **No handoff or explanation to build on:** use the same session or include the relevant non-sensitive facts with a specific question. Do not expect `/elivibe more` to retrieve a missing OMP source, or any host to fetch a report from another conversation. OMP's Manual and Off modes don't add explanations automatically.
- **Unexpected version or checksum:** stop. Compare the recorded source, verified bundle, and installed path; restore the previous verified copy if needed.
- **A question contains an `@file` or `^model` mention:** OMP can expand these before sending the request. eliVibe refuses expanding mentions instead of reading a file or changing the request. Describe the file or model by name without the mention prefix, or paste a short non-sensitive excerpt.
