# Install, update, roll back, or remove

Start with the host you already use and its usual model access. No separate eliVibe account, build, or manual clone is needed. Install **one** copy per host: a plugin or the [standalone skill](#standalone-skill). If you already have a copy, [update or remove it](#update-roll-back-or-uninstall) instead of adding a second one.

The stable commands below install [published v2.0.0](status.md#v200-release-identity). For the unreleased build, see [candidate installation](#unreleased-candidate). A repository CLI marketplace, a tagged GitHub release and publication to npm are separate; none is a [vendor-directory listing](compatibility.md#cli-marketplaces-versus-vendor-directories).

## Codex

From your shell:

```sh
codex plugin marketplace add taibenvenuti/elivibe@v2.0.0 &&
  codex plugin add elivibe@elivibe
```

Open a fresh session in that Codex profile. In the `$` picker, choose **elivibe (elivibe)**; the inserted token is `$elivibe:elivibe`. Use it in [your first explanation](#try-your-first-explanation).

## Claude Code

From your project directory:

```sh
claude plugin marketplace add 'taibenvenuti/elivibe#v2.0.0' --scope local &&
  claude plugin install elivibe@elivibe-marketplace --scope local
```

The `local` scope applies to this project on your machine (`.claude/settings.local.json`), not your shared project settings or other projects. Open a fresh session in the same project and use `/elivibe:elivibe` for [your first explanation](#try-your-first-explanation).

## Oh My Pi (OMP)

```sh
omp plugin install elivibe@2.0.0
```

If you're replacing an existing install, [check its source first](#check-the-installation) and [migrate a v0.1.0 link](#move-from-a-v010-linked-install) before installing. Open a new OMP session and use `/elivibe` for [your first explanation](#try-your-first-explanation).

## OMP installation sources

Use OMP 19.2.1 in the intended profile and pick **one** source.

| Source | How to install |
|---|---|
| GitHub release tag | `omp plugin install 'github:taibenvenuti/elivibe#v2.0.0'` |
| Offline native archive | [Verify and extract the release archive, then link its `elivibe-omp/` directory](#verify-and-link-an-offline-archive). |
| Pinned npm release | `omp plugin install elivibe@2.0.0` |

OMP's standalone binary embeds the package-manager runtime; no separate Python, uv, Node or Bun installation is needed. OMP can share its user plugin directory across profiles. Check the active profile and installation path before changing an existing registration.

## Verify and link an offline archive

Download [elivibe-omp-2.0.0.tar.gz](https://github.com/taibenvenuti/elivibe/releases/download/v2.0.0/elivibe-omp-2.0.0.tar.gz) and its matching [SHA256SUMS](https://github.com/taibenvenuti/elivibe/releases/download/v2.0.0/SHA256SUMS). Keep both files together, including if you transfer them to an offline machine. On Linux/WSL, open a shell in that download directory and run:

```sh
checksum=$(awk '$2 == "elivibe-omp-2.0.0.tar.gz" { line = $0; count++ } END { if (count != 1) exit 1; print line }' SHA256SUMS) &&
  printf '%s\n' "$checksum" | sha256sum --check --strict - &&
  mkdir -p "$HOME/.local/share/elivibe" &&
  install_dir=$(mktemp -d "$HOME/.local/share/elivibe/install.XXXXXXXX") &&
  tar -xzf elivibe-omp-2.0.0.tar.gz -C "$install_dir" &&
  omp plugin link "$install_dir/elivibe-omp"
```

If the manifest entry is missing, duplicated or doesn't verify, stop before extraction. Only link the extracted `elivibe-omp/` directory, never the tarball itself. Record the absolute path and keep it intact while linked; OMP loads directly from it. Keep the tarball and checksum for offline reinstall or rollback. To remove it, [unregister the plugin first](#omp-plugin), then delete just this extracted directory if you no longer need it.

## Check the installation

1. In your **shell**, run `omp plugin list --json`. Look for exactly one enabled `elivibe` with the expected version and path. The list does **not** identify the source: links, npm and GitHub can all appear in the `npm` group. Keep your install command and pin. From the project root, run `omp skill list --json` and check that there's only one eliVibe skill. OMP can find skills in parent directories even with an isolated `HOME`; see [Troubleshooting](#troubleshooting) if you find an unexpected copy.
2. In a **new interactive OMP session** in that profile and project, enter `/elivibe status` and `/elivibe help`. With default settings, expect `manual` mode and usage for `more` and focused questions. `/elivibe status` checks adapter settings, not the installed version. These expectations do not apply to a standalone install or the v0.1.0 adapter.

Before updating, look at `dependencies.elivibe` in the **plugin manager's** `package.json` (above `node_modules` in the listed path), not the installed plugin's manifest. In the tested installs:

| Source | What identifies it |
|---|---|
| npm | A version or range such as `2.0.0` or `^2.0.0`. The listing gives the version actually installed. |
| GitHub | A value such as `github:taibenvenuti/elivibe#v2.0.0`; keep this ref separately from the version shown in the listing. |
| Linked directory | No dependency entry **and** the listed path is a symlink. On Linux/WSL, `readlink -f -- "/path/from/the/listing"` gives the actual directory to keep. |

If the evidence doesn't match one of these cases, don't force a reinstall over it.

A profile is not a sandbox. Use the [native smoke procedure](development.md#native-omp-smoke) for contributor checks.

## Try your first explanation

In a fresh interactive session in the intended project, paste this as a normal chat message. Wait for the **assistant's handoff** before invoking the installed skill or plugin:

```text
Return a short technical handoff for a fictional API that stages an inventory batch and activates it in one database transaction. State what that guarantees and one failure case still untested. Don't use tools, edit files, or claim you ran checks.
```

| Installation | Ask a specific question in the same session |
|---|---|
| Codex plugin | Select **elivibe (elivibe)** in the `$` picker, then send `$elivibe:elivibe Why does the transaction matter?` |
| Codex standalone | `$elivibe Why does the transaction matter?` |
| Claude Code plugin | `/elivibe:elivibe Why does the transaction matter?` |
| Claude Code standalone | `/elivibe Why does the transaction matter?` |
| OMP plugin | `/elivibe Why does the transaction matter?` (or `/elivibe` for the whole handoff) |
| OMP standalone | `/skill:elivibe Why does the transaction matter?` (requires OMP skill commands enabled) |

The explanation should be distinct from the unchanged handoff, not another verification. To go deeper, ask an ordinary follow-up: “If two batches are activated at once, what can't we conclude from this report?” Then continue working normally, for example: “Write one acceptance criterion for concurrent activation. Return only the criterion.”

OMP's `/elivibe more` is an alternative when the preceding explanation **and its original handoff** are still available. If the original is gone, use a self-contained question, such as `/elivibe explain The fictional handoff says staging and activation occur in one database transaction; it doesn't report a concurrent activation test. Why does that distinction matter?` Then ask another focused question in the same conversation; `more` does not retrieve the old handoff. See [OMP modes and commands](commands.md).

These are ordinary host turns. Use only material you can share through your active host and model setup; see [what reaches the model](privacy.md).

## Move from a v0.1.0 linked install

1. In the profile that owns the existing link, [identify its source](#check-the-installation) and record the resolved absolute path to the verified v0.1.0 extracted `elivibe-omp` directory. Do not overwrite it.
2. Close the old session. In the same profile, unregister the old link with `omp plugin uninstall elivibe` before installing from your [chosen source](#omp-installation-sources). Don't use `--force` to move away from a link to a locally edited path. This leaves the old files available for rollback. Open a fresh session to check the new source, version and commands.
3. Use `/elivibe status` and set the mode/depth you want. `depth adaptive` still works as `depth auto`. `/elivibe model`, `/elivibe judge`, `/elivibe consent`, and `/elivibe judge-consent` now show a migration notice instead of setting anything. Old route grants don't carry over; there is no independent model or separate judge. Select the ordinary model through OMP itself. Manual and Light no longer isolate the report; the ordinary conversation can include more context. Check the [disclosure boundary](privacy.md) before using the new install.

A resumed branch keeps its saved mode and depth. In particular, a saved **Light** setting now asks the ordinary model to teach during a coding task, even without an old route grant. For explanations only on request, select `/elivibe manual` before the next task. A new branch without saved preferences defaults to Manual.

## Update, roll back, or uninstall

Record the installed version, source, and scope before changing anything. Change the pin deliberately to update or roll back; a marketplace refresh alone doesn't advance a pinned tag. Use the same profile or project where you installed eliVibe, and leave unrelated registrations and caches alone.

To roll back from v2.0.0, remove its registration or copied skill, then restore your retained, verified v1.1.0 copy or follow the [v1.1.0 guide](https://github.com/taibenvenuti/elivibe/blob/v1.1.0/docs/installation.md). Start a fresh session and check the restored version, source and invocation. Keep the old copy until you've checked the replacement; do not overwrite linked directories. v1.1.0 remains MIT-licensed.

### Codex plugin

- **Update or roll back:** remove the plugin and its marketplace registration as below, then rerun the [Codex install commands](#codex) with the exact tag named in the target release's guide.
- **Disable for one session:** start Codex with `codex -c 'plugins.elivibe@elivibe.enabled=false'`. Start it normally again to use the installed plugin; this doesn't change the persisted registration.
- **Remove:** run `codex plugin remove elivibe@elivibe`, then `codex plugin marketplace remove elivibe` if you no longer want the marketplace. These operate on the current Codex profile. Start a fresh session after changing the install.

### Claude Code plugin

- **Update or roll back:** remove the plugin and its marketplace registration as below, then rerun the [Claude Code install commands](#claude-code) with the exact tag named in the target release's guide.
- **Troubleshooting a stale same-version install:** if you've corrected or refreshed your marketplace registration but Claude Code still loads the old cached files and reports “already at the latest version,” refresh the marketplace with `claude plugin marketplace update elivibe-marketplace`. In the same project, run `claude plugin uninstall elivibe@elivibe-marketplace --scope local`, then `claude plugin install elivibe@elivibe-marketplace --scope local`. Use the original installation scope if it wasn't `local`. Start a fresh session. This reinstalls just eliVibe; don't reset your global cache.
- **Disable or re-enable:** run `claude plugin disable elivibe@elivibe-marketplace --scope local` or `claude plugin enable elivibe@elivibe-marketplace --scope local`.
- **Remove:** run `claude plugin uninstall elivibe@elivibe-marketplace --scope local`, then `claude plugin marketplace remove elivibe-marketplace --scope local` if you no longer want the marketplace. Use the scope in which you installed it; the examples use `local`, not shared `project` or all-projects `user`. Start a fresh session after changing the install.

### OMP plugin

- **Registry source only:** confirm this is an npm install before running `omp plugin install elivibe@2.0.0 --force`. To roll back, run `omp plugin install elivibe@1.1.0 --force`. These are pinned reinstalls, not `omp plugin upgrade`, which was not tested. Never force over a GitHub install, local link, or unknown source.

  Tested on OMP 19.2.1 against the public npm registry: `omp plugin install elivibe@1.1.0` → `omp plugin install elivibe@2.0.0 --force` → `omp plugin install elivibe@1.1.0 --force` → `omp plugin install elivibe@2.0.0 --force` → `omp plugin uninstall elivibe`. v1.1.0 remains MIT; v2.0.0 is GPL-3.0-only.
- **GitHub source:** record the installed tag or commit. Uninstall the current registration and install from the exact tag in the target release's guide. To roll back, reinstall the previous verified ref.
- **Linked directory:** keep the previous verified directory outside skill discovery. Unregister the current link and `omp plugin link` the new extracted directory, or link the previous directory to roll back. Don't overwrite a linked path or use `omp plugin upgrade` on a link. A rollback to v0.1.0 restores its old side-request behavior.
- **Disable:** run `omp plugin disable elivibe`. This keeps the registration and files, but `omp plugin list --json` shows `enabled: false` and a new session offers neither `/elivibe` nor `/skill:elivibe`. This was tested on OMP 19.2.1 with GitHub-tag, linked-archive, and npm installs.
- **Re-enable:** run `omp plugin enable elivibe`. A new session offers both commands again.
- **Remove:** run `omp plugin uninstall elivibe` in the profile that owns the registration. Confirm it's gone with `omp plugin list --json`. Unregistering a link doesn't delete its target: keep it for rollback or delete just that directory after confirming nothing else uses it. Restore a former standalone copy only if you want skill-only use.
- **Standalone skill:** it has no plugin registration to disable or uninstall. [Move or remove just the copied skill](#standalone-skill) to take it out of discovery.
- **Manual or Off:** `/elivibe manual` (the default) and `/elivibe off` turn off automatic explanations inside the active plugin. Explicit `/elivibe` requests still work. See [OMP commands](commands.md).

Close the old OMP session before switching or removing. To change sources, unregister the old install before installing from the new source. [Check the resulting version and registration](#check-the-installation), then open a fresh session.

## Unreleased candidate

Use a disposable profile and scratch project without an existing eliVibe skill or plugin, unless you're explicitly testing migration. The [compatibility matrix](compatibility.md) and [development ledger](parity.md) distinguish observed capabilities and tested revisions. The Linux x64 candidate checks used OMP 19.3.0, Codex CLI 0.172.0 and Claude Code 2.1.332; they do not establish support in the hosts' other surfaces.

### Install and discover

The commands below show the Git acquisition route exercised for draft PR #13. `feat/cross-harness-parity` is a moving branch, **not** a release pin. Confirm the ref resolves to the exact reviewed commit you intend to exercise before installing; don't use a previously tested commit's evidence for a newer checkout. The candidate is not an npm release or a published archive; `elivibe@2.0.0` and the v2.0.0 checksums still identify the stable product.

**OMP** — from the intended profile:

```sh
omp plugin install 'github:taibenvenuti/elivibe#feat/cross-harness-parity'
```

[Check the registration and skill](#check-the-installation), then try `/elivibe status` or `/elivibe help` in a new session. `/elivibe [question]` and `/elivibe more` work as in the native adapter; see [OMP commands](commands.md).

**Codex CLI** — from the intended profile:

```sh
codex plugin marketplace add 'taibenvenuti/elivibe@feat/cross-harness-parity' &&
  codex plugin add elivibe@elivibe
```

In a fresh session, use the `$` picker to select **explain** or **more** from eliVibe. Send `$elivibe:explain [question]` or `$elivibe:more`. `more` relies on the ordinary conversation, not a native binding to the earlier report. These are explicit prompt-only skills: no hooks, automatic mode, local controls or enforced tool veto.

**Claude Code CLI** — from the intended project:

```sh
claude plugin marketplace add 'taibenvenuti/elivibe#feat/cross-harness-parity' --scope local &&
  claude plugin install elivibe@elivibe-marketplace --scope local
```

In a fresh session, look for `/elivibe:explain [question]` and `/elivibe:more`. Check `/elivibe status` separately: seeing a skill in the picker does **not** establish that the runtime mod was admitted. When admitted, `/elivibe help`, `/elivibe settings`, `/elivibe mode <off|manual|light|full>` and `/elivibe depth <auto|brief|detailed>` are local terminal controls. The admitted mod binds explanations to retained source context and can veto covered tool calls on explicit turns; a fork does not inherit those bindings or preferences. Follow normal workspace, plugin, hook and managed policy decisions. If the mod is not admitted, only the host-exposed explicit skills remain; do not expect automatic teaching, local controls or a veto, and do not bypass policy.

**Breaking names:** v2.0.0's packaged `$elivibe:elivibe` and `/elivibe:elivibe` are not aliases in the candidate. Replace them with `$elivibe:explain` and `/elivibe:explain` in saved prompts, shortcuts and docs. OMP's commands and the [standalone skill names](#copy-into-one-project) are unchanged. To try the candidate, use the same [fictional handoff](#try-your-first-explanation) and the new invocation in the same session.

### Upgrade, roll back, disable or remove

Record the existing source, exact ref and scope before switching. Native uninstall/reinstall was exercised from v2.0.0 to a checked draft and back to the exact v2.0.0 tag, not as an in-place update or a release-to-release upgrade. For any switch, close the active session, remove the old registration, install from the intended ref and reopen. A marketplace refresh alone doesn't change a pinned ref. Keep unrelated plugins and cache entries.

| Host | Upgrade to the draft or roll back | Disable without uninstalling | Remove the candidate |
|---|---|---|---|
| OMP | Uninstall before using the candidate Git command. To roll back, uninstall again and restore the recorded source; the tested Git rollback uses `omp plugin install 'github:taibenvenuti/elivibe#v2.0.0'`. See the [stable source routes](#omp-installation-sources) for npm or link restores. | `omp plugin disable elivibe`; restore with `omp plugin enable elivibe`. Check with `omp plugin list --json` in the same profile and start a fresh session. | `omp plugin uninstall elivibe`. Check both `omp plugin list --json` and `omp skill list --json` from the intended project. |
| Codex CLI | Remove the plugin and its old marketplace registration before adding the new Git ref. For rollback, rerun the [v2.0.0 commands](#codex) and check `$elivibe:elivibe` in a fresh picker. | Toggle eliVibe off or on in `/plugins`; restart after changing it if the `$` picker still shows stale entries. | `codex plugin remove elivibe@elivibe`, then `codex plugin marketplace remove elivibe` if no longer needed. |
| Claude Code CLI | Uninstall the plugin and unregister the old Git ref from the same scope before reinstalling. For rollback, use the [v2.0.0 commands](#claude-code) in the same project and check `/elivibe:elivibe`. | `claude plugin disable elivibe@elivibe-marketplace --scope local`; restore with `claude plugin enable elivibe@elivibe-marketplace --scope local`. | `claude plugin uninstall elivibe@elivibe-marketplace --scope local`, then `claude plugin marketplace remove elivibe-marketplace --scope local` if no longer needed. |

After disabling or removing, open a fresh session and check that the candidate commands are gone. A separately copied standalone skill remains discoverable until you move or remove that copy. Manual and Off stop automatic teaching in an active adapter; they do not disable the plugin or its explicit commands.

## Standalone skill

### Standalone ZIP

Download [elivibe-2.0.0.zip](https://github.com/taibenvenuti/elivibe/releases/download/v2.0.0/elivibe-2.0.0.zip) and its matching [SHA256SUMS](https://github.com/taibenvenuti/elivibe/releases/download/v2.0.0/SHA256SUMS). Keep both files for reinstall. On Linux/WSL, run this from the download directory, outside skill discovery:

```sh
checksum=$(awk '$2 == "elivibe-2.0.0.zip" { line = $0; count++ } END { if (count != 1) exit 1; print line }' SHA256SUMS) &&
  printf '%s\n' "$checksum" | sha256sum --check --strict - &&
  staging=$(mktemp -d "$PWD/elivibe-2.0.0.XXXXXXXX") &&
  unzip -q elivibe-2.0.0.zip -d "$staging" &&
  printf 'Skill source: %s/elivibe\n' "$staging"
```

Stop if the manifest entry is missing, duplicated or doesn't verify. Use only the extracted `elivibe/` folder as the skill source. Leave the ZIP's root `README.md` and `LICENSE` in staging; keep the nested `elivibe/LICENSE` and copyright notice with the copied skill.

**If the release ZIP isn't available:** use the pinned plugin path for your host, or, if the tag is available, download the [v2.0.0 GitHub source archive](https://github.com/taibenvenuti/elivibe/archive/refs/tags/v2.0.0.zip). Extract it outside skill discovery and use `skills/elivibe/` inside the extracted source tree. The release `SHA256SUMS` does not cover this GitHub-generated archive; if you require a checksum-verified bundle, wait for the release ZIP and its manifest. Neither source needs a clone or build.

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
