# Reviewing and releasing eliVibe

The [v3.1.1 release record](status.md#v311-release-identity) identifies the signed tag, exact source and verified distribution bytes for the stable release published on 2026-12-02 on [GitHub](https://github.com/taibenvenuti/elivibe/releases/tag/v3.1.1) and [npm](https://registry.npmjs.org/elivibe/3.1.1).

Current source and releases from v2.0.0 are GPL-3.0-only. Historical releases [v1.1.0](https://github.com/taibenvenuti/elivibe/releases/tag/v1.1.0), [v1.0.0](https://github.com/taibenvenuti/elivibe/releases/tag/v1.0.0) and [v0.1.0](https://github.com/taibenvenuti/elivibe/releases/tag/v0.1.0) each shipped two archives and `SHA256SUMS` under MIT. Keep all release terms, tags, bytes and evidence unchanged; project policy forbids replacing tags or assets. This is not a claim that GitHub's immutable-release feature is enabled. Source on `main`, a tagged GitHub release, and npm publication are separate; none is vendor-directory acceptance. eliVibe has no vendor-directory listing.

## Version and contents

`package.json` is the product manifest for Git, npm and the native archive. Keep its version, lockfiles, tag and archive names aligned. The [explicit semantic-release policy](../dev/release-policy.mjs) uses `fix` → patch, `feat` → minor and `!`/`BREAKING CHANGE` → major, including before 1.0. Never run semantic-release with its default plugins or mistake the untagged fixture result for a decision on this repository.

The host-managed **v1.0.0 release** broke the v0.1.0 contract: it replaced report-only inference with ordinary OMP conversation and retired isolated model, judge and route-approval controls. The reviewed squash subject was `feat(omp)!: explain handoffs in the host conversation`; the disclosure change was recorded in the squash body, release notes and migration guide. Always check the policy decision on the actual final main history before tagging.

**v2.0.0** changes the license for newly distributed eliVibe copies to GPL-3.0-only, not the terms of older copies. No intentional change to teaching instructions, invocation behavior or tool permissions. v2.0.0 adds two licensing lines (an SPDX `license` field and a copyright comment) to the skill's frontmatter; whether a host shows them to the model depends on the host and version. See [what reaches the model](privacy.md#licensing-frontmatter). For a license change, record it in the approved squash message and release notes, including how to roll back to the previous release (v1.1.0 for v2.0.0). A manifest version or fixture result alone is not a release-policy decision or publication approval.

**v3.0.0 ([PR #13](https://github.com/taibenvenuti/elivibe/pull/13)):** the [protected squash](https://github.com/taibenvenuti/elivibe/commit/a987d9acd50be7fad82694dac473dfa2e1d565cc) used `feat(hosts)!: add native Claude controls and rename packaged actions` and an explicit `BREAKING CHANGE:` footer naming the `elivibe:elivibe` → `elivibe:explain` migration on both packaged hosts. Standalone and OMP commands were unchanged. Individual feature branches are not the protected squash history: evaluate the pinned policy on the final SHA and again on the actual main commit after an authorized merge. A version prediction does not authorize version preparation, building against a different manifest, or publication.

During v3.0.0 preparation, the owner approved this migration and local qualification after independent disposition **A — approve for version preparation** on [`4a322885`](https://github.com/taibenvenuti/elivibe/commit/4a322885e45913629b52b991ee8c61d35a2c1bd3), which closed CTRL-1. The signed topic and simulated protected squash both selected 3.0.0 against base `21556e1c244216ea5ad00e397947629f194e8de8`. Before any future publication, recheck the actual protected main SHA, squash subject and footer, signature, CI, policy result, reviewed tree and Corresponding Source. Rebuild and compare every artifact from that actual commit; branch digests and smoke results are candidate evidence, not approved publication bytes. Merge, tag, npm, GitHub release and marketplace publication remain separate gates.

### Finalize consumer links during approved version preparation

Candidate development READMEs should not name a future release tag or advertise an exact development build as a public package. Only in the separately approved version-preparation change, replace development guidance in `README.md`, `skills/README.md` and the two host README files with the approved version's staged commands and installation, compatibility and privacy links. Update the host manifest documentation/privacy URLs and `docs/installation.md` in the same change. Label future pins and downloads as staged until public acquisition is confirmed for their channel. Keep clearly labeled historical references at their original tags or commits. For release-specific links use the intended signed tag, not `main`, a development branch or a guessed future commit SHA.

Before tagging, resolve every intended new tag link against the exact reviewed commit **locally**: check the target path in that commit and the fragment against the Markdown heading there. Check old tag/SHA links against their own revisions. Rehearse the final text and link checks on temporary fixture packages during development; do not materialize a guessed final version or add tags to the product checkout. Fixtures do not approve consumer links or establish public acquisition. A missing target, missing fragment, wrong version, retained development-only install guidance or checkout-relative link to an unshipped file stops release.

In the dedicated Bash shell (`set -euo pipefail`), require the final README's three versioned install commands and reject the development notices on the reviewed revision. The positive checks prevent the gate from succeeding just because a candidate heading was removed:

```bash
: "${sha:?approved full main SHA}" "${version:?approved manifest version}"
version_re=${version//./[.]}
for install_ref in "taibenvenuti/elivibe@v$version_re" "taibenvenuti/elivibe#v$version_re" "elivibe@$version_re"; do
  git grep -qE -e "(^|[[:space:]'\"\`])$install_ref([[:space:]'\"\`]|$)" "$sha" -- README.md
done
if leftovers=$(git grep -nE '^## Unreleased candidate$|^This is the development Git plugin[.]|For development, use .*exact reviewed source checkout' "$sha" -- README.md skills/README.md adapters/codex/README.md adapters/claude/README.md); then
  printf '%s\n' "$leftovers" >&2
  exit 1
else
  test "$?" -eq 1
fi
```

Check the four README views where users actually get them: the root README in the standalone ZIP, npm tarball and native archive; the README inside each marketplace plugin root; and `skills/README.md` where distributed with the skill source. A relative link must resolve within that distribution. For each path, retain a source-link inventory showing the delivery route, link, resolved target/ref and fragment. Do not rely on the repository Markdown checker alone: a file present in Git can still be missing from an archive, and HTTP success does not validate a fragment.

### Build from the reviewed commit

From a **clean checkout of the exact reviewed main commit** with its hosted checks complete, prepare artifacts outside the repository. The steps below use the same dedicated Bash shell (`set -euo pipefail`) and pinned tools from [development](development.md); stop on any failed command or unexpected remote result. Fill in review inputs from the approval record, not from a moving ref or an earlier build. Build before tagging and retain those exact artifacts for approval and any retry.

```bash
: "${sha:?approved full main SHA}" "${version:?approved manifest version}"
test -z "$(git status --porcelain)"
test "$(git rev-parse HEAD)" = "$sha"
test "$(node -p 'require("./package.json").version')" = "$version"
test "$(node -p 'require("./package-lock.json").version')" = "$version"
test "$(node -p 'require("./package-lock.json").packages[""].version')" = "$version"
output=$(mktemp -d)
assets="$output/github"
zip="elivibe-$version.zip"
native="elivibe-omp-$version.tar.gz"
pi_archive="elivibe-pi-$version.tar.gz"
npm_tarball="$output/elivibe-$version.tgz"
review=$(mktemp -d)
mkdir "$review/source"
git archive --format=tar -o "$review/source.tar" "$sha"
tar -xf "$review/source.tar" -C "$review/source"
(cd "$review/source" && node dev/generate-host-resources.mjs --check)
git ls-tree -rt --full-tree "$sha" > "$review/install-tree"
diff -u "${approved_install_tree:?independently approved Git tree inventory}" "$review/install-tree"
sh dev/rehearse-release.sh candidate "$sha" "$output"
tar -tzf "$npm_tarball"
for member in README.md LICENSE; do
  git show "$sha:$member" | cmp - <(unzip -p "$assets/$zip" "$member")
  git show "$sha:$member" | cmp - <(tar -xOzf "$assets/$native" "elivibe-omp/$member")
  git show "$sha:$member" | cmp - <(tar -xOzf "$npm_tarball" "package/$member")
done
git show "$sha:LICENSE" | cmp - <(git show "$sha:skills/LICENSE")
git show "$sha:LICENSE" | cmp - <(git show "$sha:skills/elivibe/LICENSE")
git show "$sha:LICENSE" | cmp - <(unzip -p "$assets/$zip" elivibe/LICENSE)
git show "$sha:skills/elivibe/SKILL.md" | cmp - <(unzip -p "$assets/$zip" elivibe/SKILL.md)
git show "$sha:skills/elivibe/SKILL.md" | cmp - <(tar -xOzf "$assets/$native" elivibe-omp/skills/elivibe/SKILL.md)
git show "$sha:skills/elivibe/SKILL.md" | cmp - <(tar -xOzf "$npm_tarball" package/skills/elivibe/SKILL.md)
for member in LICENSE index.ts package.json skills/elivibe/SKILL.md; do
  git show "$sha:adapters/pi/$member" | cmp - <(tar -xOzf "$assets/$pi_archive" "elivibe-pi-$version/$member")
done
sha256sum "$assets/$zip" "$assets/$native" "$assets/$pi_archive" "$assets/SHA256SUMS" "$npm_tarball" > "$output/approved.sha256"
```

Record and independently review that install-tree inventory during version preparation, including exact roots, path allowlists, Git modes and blob IDs. Do not regenerate the expected inventory from the tree being qualified. The catalogs must resolve to `adapters/codex` and `adapters/claude`; OMP's Git install resolves to the repository root via `package.json`, so the inventory covers the full Git tree. Compare each installed root's paths and bytes to its approved delivery allowlist and verify discovery uses only those entry points. Extra files, missing/modified resources, stale generated bytes and alternate discovery roots stop release, even if the host permits installation. Build and check the exact committed bytes; do not regenerate artifacts in place after review.

The Pi asset, beginning with v3.1.0, is a separate delivery route. Its only files are the signed `adapters/pi` manifest, extension, LICENSE and canonical skill, under `elivibe-pi-$version/`. The command above compares all four to the exact Git blobs; the builder verifies the archive and checksum manifest. Keep Pi out of the root OMP npm payload and do not move Pi registration to the repository root.

Inspect the **actual** npm `.tgz`: manifest (including `GPL-3.0-only`), version, entry point, runtime, regular canonical skill, public README with copyright attribution, and full GPLv3 text. The same notices and license must reach recipients of the native archive. The standalone ZIP has a root license and another in `elivibe/` so a copied skill directory keeps the license; the Git marketplace package ships its own root license, attributed README, and the same licensed skill directory. The npm pack runs offline with scripts disabled from a clean `git archive` of the approved SHA. Exclude lifecycle scripts, runtime dependencies, development files, credentials, private research and raw transcripts. Do not rebuild historical releases with the current builder. Keep the npm tarball separate from the GitHub asset directory. Approve exact names and digests; a changed source tree, squash SHA, package or dependency invalidates the corresponding evidence.

Use the helper's private export for npm. Both Git's archive mask and the extraction mask are pinned to `0022`: `npm pack` includes file permissions in the tar headers. With an inherited `0077` and otherwise identical source, the files would be `0600` instead of `0644`, changing registry integrity. An unexpected digest stops publication even when file contents match.

### License and corresponding source

Apply the [project's license policy](../README.md#license) to each actual delivery route, not just the project repository. When conveying source, preserve its license, copyright and other required notices. When conveying any covered file in a form other than its preferred form for modification, GPLv3 §6 also requires a compliant way for recipients to get the Corresponding Source for that exact copy, including scripts needed to generate, install and run the object code or modify the work. The shipped TypeScript and Markdown are source. The GPL Git marketplace package and directory ZIP also ship `icon.svg`, the editable source corresponding to `icon.png`. Check the whole delivered package, including what the destination actually lets recipients obtain.

For a public download using GPLv3 §6(d), offer equivalent access to the exact Corresponding Source at no further charge. If hosted separately, put clear directions next to the download, check the link without credentials, and keep the source available as needed to satisfy the license. An unpushed SHA, moving branch, unrelated version, or generic repository URL is not that offer. Ensure the chosen channel preserves notices, source access and recipients' GPL rights without incompatible terms or technical restrictions. Record this for each destination before approval. Approval of local artifacts does not authorize sending them elsewhere; even a private upload may convey a copy to another party.

### Published reproduction or candidate rehearsal

The [read-only rehearsal workflow](../.github/workflows/release-rehearsal.yml) fetches full history and tags and uploads nothing. Its default **published** mode selects the highest stable annotated version tag reachable from the dispatch checkout and uses that tag's peeled commit, manifest, license and builder. Leave `candidate_sha` blank; optionally name another already published annotated `published_tag`. For the MIT `v0.1.0` tag, the helper uses the tag's `tools/package.py` to reproduce its three GitHub assets only, without applying the pre-tag `--bootstrap` guard. Check the tag signature with existing trust and compare the build output with the recorded digests or anonymous downloads; a tag by itself is not proof of publication.

For **candidate** mode, select the reviewed branch and enter its full `candidate_sha`, with `published_tag` blank. The workflow requires the selected checkout to match that SHA. The helper uses the candidate's own builder and manifest and rejects any existing `v<version>` tag. If a docs-only checkout still carries an already tagged version, use published mode for reproduction; do not substitute `HEAD` for the tag's commit or call the rebuilt tag a candidate.

To reproduce **published v3.0.0** locally, run from the repository root of a full clone with all release tags and the [pinned tools](development.md). The helper requires an existing empty output directory and uses the tagged revision's committed manifest and `npm@11.19.0`; there is no need to switch the checkout or install `node_modules` to run it. The hosted policy checks use the committed lock separately.

```bash
replay=$(mktemp -d)
sh dev/rehearse-release.sh published v3.0.0 "$replay"
```

Expect `published: v3.0.0 from a987d9acd50be7fad82694dac473dfa2e1d565cc`. Compare the three files in `$replay/github` and `$replay/elivibe-3.0.0.tgz` with the [v3.0.0 digests](status.md#v300-release-identity). A rebuild is not a download from the registry. Replay older tags the same way using their own recorded digests; the historical v2.0.0 published-mode replay reproduced all three GitHub assets and the npm tarball byte for byte from `a4a03c1aef44558dd27087fc31b5b61f0513870d`.

For a pre-tag GPL build, follow [Version and contents](#version-and-contents) with the approved version and SHA and a new empty output directory. The helper takes `candidate SHA EMPTY_OUTPUT_DIR` and refuses an existing `v<version>` tag even if the SHA differs from the tag's commit. Keep pre-tag digests separate from published records.

### Smoke the intended distribution

For a pre-tag build, follow the reviewed checkout's [native OMP smoke](development.md#native-omp-smoke) with its pinned binary and the three exact packages plus a source archive of the same SHA, not the npm `latest` release. The packaging smoke pin is separate from the OMP capability evidence in the [host feature matrix](parity.md#current-feature-matrix) and the public acquisition evidence in [status](status.md).

For Pi, follow the [isolated archive procedure](pi-terminal.md#install-the-archive-in-an-isolated-profile) using the candidate archive from the reviewed build's `github` output on Linux x64 and Pi 1.7.0. Verify `/elivibe-status` without a model call, explicit teaching routing and ordinary continuation with scripted offline fixtures, and removal without changes to the personal profile or unrelated controls. This smoke check is not permission for live authentication, publishing, or treating a local route as public.

For published **1.0.0**, use that tag's own smoke driver and the **public** `elivibe-1.0.0.zip`, `elivibe-omp-1.0.0.tar.gz`, `SHA256SUMS` and `elivibe-1.0.0.tgz`. First compare each download to the corresponding published-mode rebuild (or the recorded SHA-256), then verify the archive manifest. The current smoke driver expects newer archive contents; it is not a substitute for the tagged driver.

```bash
stable=v1.0.0
stable_replay=$(mktemp -d)
sh dev/rehearse-release.sh published "$stable" "$stable_replay"
stable_dir=$(mktemp -d)
mkdir "$stable_dir/source"
git archive --format=tar -o "$stable_dir/source.tar" "$stable"
tar -xf "$stable_dir/source.tar" -C "$stable_dir/source"
for file in elivibe-1.0.0.zip elivibe-omp-1.0.0.tar.gz SHA256SUMS; do
  curl -q -fsSL "https://github.com/taibenvenuti/elivibe/releases/download/$stable/$file" -o "$stable_dir/$file"
  cmp "$stable_replay/github/$file" "$stable_dir/$file"
done
curl -q -fsS https://registry.npmjs.org/elivibe/-/elivibe-1.0.0.tgz -o "$stable_dir/elivibe-1.0.0.tgz"
cmp "$stable_replay/elivibe-1.0.0.tgz" "$stable_dir/elivibe-1.0.0.tgz"
(cd "$stable_dir" && sha256sum -c SHA256SUMS)
python3.14 "$stable_dir/source/dev/omp_smoke.py" --omp "$(command -v omp)" \
  --archive "$stable_dir/elivibe-omp-1.0.0.tar.gz" --skill-archive "$stable_dir/elivibe-1.0.0.zip" \
  --npm-archive "$stable_dir/elivibe-1.0.0.tgz"
```

The OMP packaging smoke uses controlled loopback inference and a disposable registry; actual public acquisition and first use are separate checks. For candidate Codex and Claude Code use the [reviewed checkout's native drivers](development.md#codex-and-claude-code-package-checks) and their pins, not the v2.0.0 skill-only recipe. A native fixture is not the marketplace lifecycle check. For each route, exercise the reviewed ZIP or exact Git source in a fresh profile on the [pinned host and client for that surface](parity.md#acceptance-by-surface). Compare the installed root, allowlist, resource and license bytes, verify explicit discovery and removal, and record the route/ref and resolved SHA. For an unpushed candidate use a detached local checkout at the reviewed SHA; for public acquisition use the published ZIP and signed tag (Claude's `#ref` syntax requires a branch or tag). See [installation](installation.md). Label fixture-only and live output, hosted and local results, and untested routes separately.

### Directory preparation — local only

OpenAI's [submission workflow](https://developers.openai.com/plugins/deploy/submission) has a skills-only ZIP path. This historical recipe reproduces the **published v1.1.0 or v2.0.0** layout from the corresponding reviewed tag using Git supporting `archive --mtime`. The inspection ZIP is **not upload-approved**, not the standalone GitHub release ZIP, not a fourth GitHub asset and not the npm tarball. Do not use it for v3.0.0 or future releases; any new directory preparation requires a review of the relevant host root and submission contract.

Set `version` and `sha` to the approved version and full release commit. For an existing tag, the recipe requires its peeled commit. The directory ZIP includes `icon.svg` and the skill's nested `LICENSE` when present in that revision, so the historical v1.1.0 member list remains unchanged.

```bash
dir=$(mktemp -d)
prep="$dir/elivibe-codex-$version.zip"
directory_paths=(.codex-plugin elivibe LICENSE README.md icon.png)
git show "$sha:package.json" | jq -e --arg version "$version" '.version == $version' >/dev/null
tag_ref="refs/tags/v$version"
if git show-ref --verify --quiet "$tag_ref"; then
  test "$sha" = "$(git rev-parse --verify "$tag_ref^{commit}")"
fi
if git cat-file -e "$sha:skills/icon.svg"; then
  directory_paths+=(icon.svg)
fi
TZ=UTC git archive --format=zip --mtime=1980-01-01T00:00:00Z -o "$prep" \
  "$sha:skills" "${directory_paths[@]}"
python3.14 - "$prep" "$sha" <<'PY'
import subprocess
import sys
from zipfile import ZipFile

expected = [
    ".codex-plugin/plugin.json", "elivibe/SKILL.md", "elivibe/agents/openai.yaml",
    "LICENSE", "README.md", "icon.png",
]
for name in ("elivibe/LICENSE", "icon.svg"):
    if subprocess.run(["git", "cat-file", "-e", f"{sys.argv[2]}:skills/{name}"]).returncode == 0:
        expected.append(name)
with ZipFile(sys.argv[1]) as archive:
    assert sorted(item.filename for item in archive.infolist() if not item.is_dir()) == sorted(expected)
    assert all(item.date_time == (1980, 1, 1, 0, 0, 0) for item in archive.infolist())
    for name in expected:
        assert archive.read(name) == subprocess.check_output(["git", "show", f"{sys.argv[2]}:skills/{name}"])
    if "elivibe/LICENSE" in expected:
        assert archive.read("LICENSE") == archive.read("elivibe/LICENSE")
PY
sha256sum "$prep"
```

For the historical v2.0.0 [Claude Code submission portal](https://code.claude.com/docs/en/plugins/publish) preparation, the plugin path was `skills` **at the v2.0.0 tag**, not the repository root or either ZIP. Do not apply that recipe to the [v3.0.0 packages](parity.md#current-feature-matrix). Require separate owner approval and review the destination's submission, hosting and redistribution terms, including GPLv3 rights, notices and access to Corresponding Source. Neither vendor acceptance of GPL-3.0-only uploads nor compatibility with those terms has been established. If the destination cannot meet those obligations, do not submit. Local CLI validation or ZIP construction is not directory approval, listing or publication.

#### Plugin icon

`skills/icon.svg` is the editable source and was the earlier committed icon (`8ce5a31`). The committed `skills/icon.png` is 64×64 RGBA (1,211 bytes, `d038ddf`, 2026-11-27). The original export command and tool are not recorded. Rendering the SVG with librsvg 2.61.3 (Ubuntu `librsvg2-2` `2.61.3+dfsg-3ubuntu0.1`) and cairo 1.18.4 to a 64×64 ARGB32 surface produced identical decoded premultiplied pixels to the committed PNG, not necessarily identical PNG bytes. The independent review's resvg render differed, consistent with rasterizer antialiasing differences. To change the icon, edit the SVG, export a 64×64 PNG, and review both.

## Destination gates — do not conflate them

### Protected squash merge and Git source

The owner separately authorizes the merge of the reviewed PR head. Require a ready, current PR targeting protected `main`, resolved review threads, the Conventional Commit title and passing required jobs: **Product checks (Linux, Python 3.14, Node 24)** and **Native OMP smoke (Linux x64)**. Document review; sole-maintainer review is not independent approval. Do not use admin bypass, auto-merge, force-push or branch deletion.

Before merging, calculate the version on the **proposed squash history**, not the topic branch's individual commits or the fixtures. semantic-release considers every commit on `main` since the last release tag plus the proposed squash; the highest classification wins. A breaking commit already on `main` since that tag makes the next release major even if the final squash is `docs:`. A later non-breaking squash needs no additional breaking marker.

Install the pinned development dependencies in the reviewed checkout (`npm ci --ignore-scripts --no-audit --no-fund`). Get the intended base from `origin/main`, verify it and the PR head are the reviewed inputs, and use the actual approved subject and body (including any breaking footer). This constructs one disposable commit with the proposed parent, message and reviewed tree. It makes no remote call for semantic-release and never publishes or tags.

```bash
: "${base:?approved full main parent SHA}" "${head:?approved full PR head SHA}"
: "${subject:?approved squash subject}" "${squash_body:?approved absolute squash body path}"
git fetch --tags origin main
test "$(git rev-parse FETCH_HEAD)" = "$base"
git merge-base --is-ancestor "$base" "$head"
review=$(mktemp -d)
policy="$PWD/dev/release-version.mjs"
git clone --quiet --no-hardlinks -- "$PWD" "$review/source"
(
  cd "$review/source"
  git switch --detach "$head"
  proposed=$(git -c user.name='Release rehearsal' -c user.email=rehearsal@example.invalid \
    commit-tree "$head^{tree}" -p "$base" -m "$subject" -F "$squash_body")
  git show -s --format='%H%n%P%n%T%n%B' "$proposed"
  node "$policy" "$proposed"
)
```

The helper runs the lockfile-pinned semantic-release and explicit policy on a disposable `main` and local upstream, enforces the proposed commit's manifest version and checks that the dry-run leaves refs unchanged. Record the base tag and commit selected by the policy, proposed parent/tree/message, version and synthetic SHA. Confirm that the selected version matches the approved manifest version. If the base, reviewed head, subject or body changes, repeat this calculation before merging.

For **v2.0.0**, the relicensing squash `636f7c3` carried both `!` and a `BREAKING CHANGE:` footer. The later positioning squash `a4a03c1` was `docs:` and had neither. On the final `a4a03c1` history, `node dev/release-version.mjs` with that commit's full SHA selected v2.0.0 from v1.1.0.

```bash
repo=taibenvenuti/elivibe
: "${pr:?approved PR number}" "${head:?approved full PR head SHA}"
: "${subject:?approved Conventional Commit squash subject}" "${squash_body:?approved squash body file}"
gh pr view "$pr" -R "$repo" --json baseRefName,headRefOid,isDraft,title,mergeStateStatus |
  jq -e --arg head "$head" --arg title "$subject" \
    '.baseRefName == "main" and .headRefOid == $head and .title == $title and
     (.isDraft | not) and .mergeStateStatus == "CLEAN"'
gh pr checks "$pr" -R "$repo" --required
gh pr merge "$pr" -R "$repo" --squash --match-head-commit "$head" \
  --subject "$subject" --body-file "$squash_body"
```

Read the resulting commit from `gh pr view "$pr" -R "$repo" --json state,mergedAt,mergeCommit`; only use its full SHA once merged. In the release checkout fetch it, confirm it is the intended `main` tip and its tree and subject match the review, and check out that exact SHA. Record the successful `main` **push** run URL for that SHA, not the PR run:

```bash
: "${sha:?approved squash SHA}"
git fetch origin main
test "$(git rev-parse FETCH_HEAD)" = "$sha"
test "$(git rev-parse "$sha^")" = "$base"
test "$(git show -s --format=%s "$sha")" = "$subject"
test "$(git rev-parse "$sha^{tree}")" = "$(git rev-parse "$head^{tree}")"
gh run list -R "$repo" --workflow ci.yml --branch main --event push --commit "$sha" --status success
```

Inspect the run's two required jobs. Compare the final squash body to the approved message (including any breaking footer), then repeat the decision **before tagging** from a clean checkout of the final SHA with its locked dependencies: `node dev/release-version.mjs "$sha"`. Record the final SHA and confirmed version; the synthetic decision is not proof of the final main history. Prepare the artifacts above. If the approved SHA is reachable at the intended GitHub source, install `omp plugin install "github:$repo#$sha"` in a clean consumer environment; a local detached checkout proves a different route. Record version, source, skill/command discovery and actual first use and removal; verify rollback with the retained previous release installation or verified artifact for that route. If trust, SSH or isolation blocks the test, report it rather than bypassing it. Authenticated preview is separate; do not activate the [parked privileged workflow](../.github/release-workflow.yml).

### Signed tag and GitHub draft

Require explicit owner approval for the exact `sha` and `version`, license, digests, release title and notes before creating the protected tag or draft. Only a repository admin can create a `v*` tag; nobody can move or delete one. Do not alter global Git configuration or bypass a failed signature check.

**Signing trust.** The only approved signer is GitHub account `taibenvenuti` (ID `15929385`), principal `15929385+taibenvenuti@users.noreply.github.com`, GitHub SSH signing key ID `95849`, fingerprint `SHA256:UF6ZjHpgG1MKi+vsxDRzuJKydcssW5oDM4/RL0bn69g`. Trust is established per release and per command, never globally:

1. The reviewer builds `allowed_signers` at a reviewer-controlled absolute path outside the checkout, containing exactly one line for that principal and the key fetched from the official GitHub endpoint for that key ID. The endpoint alone is not trust: the key must also match the approved ID and fingerprint above, and the reviewer keeps the durable record (endpoint response digest, key ID, fingerprint, file digest) independently of the candidate branch, PR and release materials.
2. Continuity check: that file must validate the exact approved historical signed tag, `v3.0.0` (tag object `c2a6918c1f8818c2d0a9ce969b91905de6dcec15`, commit `a987d9acd50be7fad82694dac473dfa2e1d565cc`), reporting a `Good "git" signature` for the **matching principal**. A different principal, key, object or an invalid signature stops the gate.
3. Pass the file only through `-c gpg.ssh.allowedSignersFile="$allowed_signers"` on each verification. For OpenPGP, `git verify-tag "$tag"` with the approved trusted key remains the equivalent.
4. Any additional signer, key or trust anchor (including a rotated key) needs separate explicit owner approval before use. Do not add one to make a failed check pass.

```bash
(
  set -euo pipefail
  : "${allowed_signers:?reviewer-controlled absolute path outside the checkout}"
  principal=15929385+taibenvenuti@users.noreply.github.com
  fingerprint=SHA256:UF6ZjHpgG1MKi+vsxDRzuJKydcssW5oDM4/RL0bn69g
  anchor=c2a6918c1f8818c2d0a9ce969b91905de6dcec15
  anchor_commit=a987d9acd50be7fad82694dac473dfa2e1d565cc
  test ! -e "$allowed_signers"
  keydir=$(mktemp -d)
  test "$(curl -q -fsS https://api.github.com/users/taibenvenuti | jq -er '.id')" = 15929385
  curl -q -fsS https://api.github.com/users/taibenvenuti/ssh_signing_keys > "$keydir/keys.json"
  jq -er '.[] | select(.id == 95849) | .key' "$keydir/keys.json" > "$keydir/key.pub"
  test "$(ssh-keygen -lf "$keydir/key.pub" | cut -d' ' -f2)" = "$fingerprint"
  printf '%s namespaces="git" %s\n' "$principal" "$(cat "$keydir/key.pub")" > "$allowed_signers"
  test "$(git rev-parse refs/tags/v3.0.0)" = "$anchor"
  test "$(git rev-parse 'refs/tags/v3.0.0^{commit}')" = "$anchor_commit"
  verification=$(git -c gpg.ssh.allowedSignersFile="$allowed_signers" verify-tag v3.0.0 2>&1)
  case "$verification" in
    *"Good \"git\" signature for $principal with "*" key $fingerprint"*) ;;
    *) printf '%s\n' "$verification" >&2; exit 1 ;;
  esac
  sha256sum "$keydir/keys.json" "$allowed_signers"
)
```

**Administrator tag-creation exception.** Tag creation is the one step the protected `v*` tag rules reserve to a repository admin. When the owner's approval names the exact `sha`, `version` and signer above, that admin may create and push only that one signed tag, once, as a release-specific exception; it is not standing permission. Do not modify, disable or add to any ruleset, bypass list or repository setting to do so, and do not use admin rights for anything else (merge, branch, release-note or asset changes follow their own gates). If the push is rejected, stop and report; never retry through a settings change.

```bash
: "${release_title:?approved title}" "${notes:?approved release notes file}"
tag="v$version"
test -z "$(git ls-remote --tags origin "refs/tags/$tag")"
test "$(git ls-remote origin refs/heads/main | cut -f1)" = "$sha"
sha256sum -c "$output/approved.sha256"
git tag -s "$tag" "$sha" -m "eliVibe $tag"
git -c gpg.ssh.allowedSignersFile="$allowed_signers" verify-tag "$tag"
test "$(git rev-parse "$tag^{}")" = "$sha"
git push origin "refs/tags/$tag"
test "$(git ls-remote origin "refs/tags/$tag" | cut -f1)" = "$(git rev-parse "$tag")"
test "$(git ls-remote origin "refs/tags/$tag^{}" | cut -f1)" = "$sha"
gh release create "$tag" -R "$repo" --verify-tag --draft --title "$release_title" \
  --notes-file "$notes" "$assets/$zip" "$assets/$native" "$assets/$pi_archive" "$assets/SHA256SUMS"
```

Confirm before any write that `origin` is the expected GitHub repository. If tag or draft creation fails, inspect remote state before retrying; do not replace a tag or clobber assets. Record the numeric release ID and the asset IDs, names and sizes:

```bash
gh api "repos/$repo/releases" --paginate \
  --jq ".[] | select(.tag_name == \"$tag\") | {id,tag_name,draft,prerelease,name,body,assets:[.assets[]|{id,name,size}]}"
```

Set `release_id` to the inspected numeric ID. Compare title and body with the approved copy. Download each asset independently by ID into an empty directory; verify the exact four names, bytes and manifest before seeking publication approval.

```bash
: "${release_id:?verified numeric draft ID}"
release_api="repos/$repo/releases/$release_id"
gh api "$release_api" | jq -S '{id,tag_name,draft,prerelease,name,body,
  assets: [.assets[] | {id,name,size,digest}] | sort_by(.name)}' > "$output/draft.json"
jq -e --arg tag "$tag" --arg title "$release_title" --arg zip "$zip" --arg native "$native" --arg pi "$pi_archive" '
  .draft and (.prerelease | not) and .tag_name == $tag and .name == $title and
  ([.assets[].name] | sort) == (["SHA256SUMS", $zip, $native, $pi] | sort)
' "$output/draft.json"
draft_assets=$(mktemp -d)
for name in "$zip" "$native" "$pi_archive" SHA256SUMS; do
  asset_id=$(jq -er --arg name "$name" '.assets[] | select(.name == $name) | .id' "$output/draft.json")
  gh api "repos/$repo/releases/assets/$asset_id" -H 'Accept: application/octet-stream' > "$draft_assets/$name"
  cmp "$assets/$name" "$draft_assets/$name"
done
(cd "$draft_assets" && sha256sum -c SHA256SUMS)
python3.14 dev/package.py verify --commit "$sha" --version "$version" --license-id GPL-3.0-only --output-dir "$draft_assets"
```

### Publish the verified GitHub draft

Only after separate approval of that draft ID, notes and asset digests, compare the current draft to the approved snapshot. Publish by ID, without re-uploading anything. Then use a fresh anonymous consumer environment to confirm the same public release and download all four assets without credentials.

```bash
gh api "$release_api" | jq -S '{id,tag_name,draft,prerelease,name,body,
  assets: [.assets[] | {id,name,size,digest}] | sort_by(.name)}' | cmp "$output/draft.json" -
test "$(git ls-remote origin "refs/tags/$tag^{}" | cut -f1)" = "$sha"
gh api --method PATCH "$release_api" -F draft=false --jq '{id,tag_name,draft,prerelease,html_url}'
```

```bash
public_assets=$(mktemp -d)
curl -q -fsS "https://api.github.com/repos/$repo/releases/tags/$tag" |
  jq -e --argjson id "$release_id" --arg tag "$tag" \
    '.id == $id and .tag_name == $tag and (.draft or .prerelease | not)'
for name in "$zip" "$native" "$pi_archive" SHA256SUMS; do
  curl -q -fsSL "https://github.com/$repo/releases/download/$tag/$name" -o "$public_assets/$name"
  cmp "$assets/$name" "$public_assets/$name"
done
(cd "$public_assets" && sha256sum -c SHA256SUMS)
python3.14 dev/package.py verify --commit "$sha" --version "$version" --license-id GPL-3.0-only --output-dir "$public_assets"
```

Use the exact public assets in fresh profiles to try the standalone skill, link the native OMP archive and install the extracted Pi directory, following the [installation guide](installation.md) for the released version. Record the verified public URL, source-access evidence where required, and observed consumer results in [status](status.md).

Publishing affects only the approved GitHub draft and its four existing assets. A subsequent docs-only closure records observed results and remaining gates without changing the tag, assets, runtime or npm package; it still follows the [ordinary protected-main PR requirements](#protected-squash-merge-and-git-source). Independently audit the published bytes and consumer journeys before promotion. npm publication and directory submission each require separate authority and evidence.

### First npm publication

The [first npm version, `elivibe@1.0.0`](https://www.npmjs.com/package/elivibe/v/1.0.0), is public and [consumer-verified](status.md). The bootstrap steps below are retained for reference; do not rerun them for `elivibe`.

This was a separate write to the public registry under the exact `elivibe` identity from the reviewed tarball. The package and `/latest` returned 404 during review; that was not a reservation or proof of ownership. The first-version preflight required both still to return 404 immediately before the decision; a 200, conflicting owner or unexpected status meant stop and investigate. The authorized publisher had to match `npm whoami` to the approved account; identity alone did not establish permission to claim an unpublished name. Never read or print npm credentials or change auth settings to force a release.

```bash
registry=https://registry.npmjs.org
for path in elivibe elivibe/latest; do
  test "$(curl -q -sS -o /dev/null -w '%{http_code}' "$registry/$path")" = 404
done
: "${publisher:?approved npm account}"
test "$(npm whoami --registry="$registry")" = "$publisher"
tar -xOzf "$npm_tarball" package/package.json |
  jq -e --arg version "$version" '.name == "elivibe" and .version == $version and
    .repository.url == "git+https://github.com/taibenvenuti/elivibe.git"'
sha256sum -c "$output/approved.sha256"
```

[npm Trusted Publishing](https://docs.npmjs.com/trusted-publishers/) is configured in **existing package settings**; [first-version OIDC support](https://github.com/npm/cli/issues/8544) is not available for this bootstrap. The repository's active workflows are **Product checks** and **Release rehearsal (no publication)**, neither with `id-token: write`. A later trusted publisher needs a separately approved workflow under `.github/workflows/`, matching npm's owner/repository/workflow filename and environment (if configured), `id-token: write`, a GitHub-hosted runner, npm ≥ 11.5.1 and Node ≥ 22.14.0. Do not bootstrap with placeholder bytes or enable automated publication here.

After explicit approval of the account, exact tarball, version, public visibility and `latest` tag, the authorized owner publishes with normal npm authentication and [interactive 2FA](https://docs.npmjs.com/creating-and-publishing-unscoped-public-packages/). If that path isn't available, stop.

```bash
npm publish "$npm_tarball" --ignore-scripts --access public --tag latest --registry="$registry"
```

### Subsequent npm publications

This is an independent write to the existing public package. Use the final main SHA and policy result, package bytes and SHA-256 digests already approved above. Use the exact retained, approved tarball by absolute path from an empty working directory outside the checkout. Never repack from `main` or publish the repository directory. Confirm the `origin` repository and recheck that the target Git tag is either **absent** or the **same signed annotated tag at the approved SHA**. Check the unpeeled and peeled remote refs (`git ls-remote` below) and verify a matching tag with the [signing trust and continuity check](#signed-tag-and-github-draft) above. A local or remote conflict, lightweight tag, missing matching local tag, or bad signature stops the gate; never create or repair a tag to get past npm preflight.

```bash
tag="v$version"
remote_tag=$(git ls-remote --sort=refname origin "refs/tags/$tag" "refs/tags/$tag^{}")
if test -n "$remote_tag"; then
  tagged=$(git rev-parse --verify "refs/tags/$tag^{tag}")
  test "$(git rev-parse "refs/tags/$tag^{commit}")" = "$sha"
  test "$remote_tag" = "$(printf '%s\trefs/tags/%s\n%s\trefs/tags/%s^{}' "$tagged" "$tag" "$sha" "$tag")"
  git -c gpg.ssh.allowedSignersFile="$allowed_signers" verify-tag "$tag"
else
  test -z "$(git for-each-ref --format='%(refname)' "refs/tags/$tag")"
fi
```

Separately inspect the registry anonymously. Set `npm_latest_before` to the previous release's npm version from the approved rollout baseline, not from this lookup (`2.0.0` before v3.0.0, `1.1.0` before v2.0.0 and `1.0.0` before v1.1.0). A 404 at the **version endpoint** is required before the first publish attempt; the existing package and `latest` are expected to resolve.

```bash
registry=https://registry.npmjs.org
: "${npm_latest_before:?approved pre-publication latest version}"
sha256sum -c "$output/approved.sha256"
tar -xOzf "$npm_tarball" package/package.json |
  jq -e --arg version "$version" '.name == "elivibe" and .version == $version and
    .license == "GPL-3.0-only" and .repository.url == "git+https://github.com/taibenvenuti/elivibe.git"'
probe=$(mktemp -d)
status=$(curl -q -sS -H 'Cache-Control: no-cache' -o "$probe/target.json" -w '%{http_code}' \
  "$registry/elivibe/$version")
latest=$(curl -q -fsS -H 'Cache-Control: no-cache' "$registry/elivibe/latest" |
  jq -er 'select(.name == "elivibe") | .version')
case "$status" in
  404) test "$latest" = "$npm_latest_before" ;;
  200) test "$latest" = "$version" ;;
  *) printf 'Unexpected npm status: %s\n' "$status" >&2; exit 1 ;;
esac
```

- **404 and expected previous `latest`:** continue to the publisher checks below.
- **200 and target is `latest`:** go straight to [public verification](#verify-public-npm-bytes-and-first-use). If both manifest responses, registry integrity and downloaded bytes match the approved artifact, record *already published*; do not publish again.
- **Anything else:** stop. This includes different bytes, a moved `latest`, a missing package, or unexpected registry status. Do not republish, unpublish, move `latest`, retry on a different version, or widen permissions to work around a failed gate.

For the absent target, in the authorized publisher's environment, check the account against the approval and the current [npm owners](https://docs.npmjs.com/cli/v11/commands/npm-owner/) for `elivibe`. Confirm that the account can publish under the package's current policy and that the intended interactive 2FA path is available. Owner membership is not a substitute for 2FA, package policy or explicit release authorization. Do not print, copy or change credentials. If the identity, rights or required authentication do not match, stop.

```bash
: "${publisher:?approved npm account}"
test "$(npm whoami --registry="$registry")" = "$publisher"
npm owner ls elivibe --registry="$registry" |
  awk -v publisher="$publisher" '$1 == publisher { found = 1 } END { exit !found }'
```

After separate approval for this account, package/version, exact tarball digest, public visibility and `latest`, serialize the publish with other maintainers. Recheck the tag state, version absence and unchanged prior `latest` immediately before the write, and rehash the tarball. The registry does not offer an atomic compare-and-set of `latest`; a competing publish means stop and inspect. Authentication can expire after preparation, so re-run `npm whoami` immediately before publishing. If npm no longer authenticates, the authorized publisher must sign in interactively and run **all** pre-write gates again, including the tag, registry, digest and owner checks.

In WSL or another environment without a configured browser, use `npm login --browser=false` and the `--browser=false` publish option shown below. npm prints the login or authentication URL for the operator to open manually. With npm 11.19.0, pressing Enter at the prompt to open a browser aborted login when no browser was configured. Omit the option when using npm's normal browser flow. Keep the account's interactive 2FA prompt as part of the write; do not create or use tokens that bypass 2FA. Run only the approved interactive publish; no `dist-tag add`, auth bypass, or parked-workflow activation.

```bash
test "$(curl -q -sS -H 'Cache-Control: no-cache' -o /dev/null -w '%{http_code}' \
  "$registry/elivibe/$version")" = 404
test "$(curl -q -fsS -H 'Cache-Control: no-cache' "$registry/elivibe/latest" |
  jq -er 'select(.name == "elivibe") | .version')" = "$npm_latest_before"
sha256sum -c "$output/approved.sha256"
(
  publish_dir=$(mktemp -d)
  cd "$publish_dir"
  test "$(npm whoami --registry="$registry")" = "$publisher"
  npm publish "$npm_tarball" --ignore-scripts --access public --tag latest --registry="$registry" --browser=false
)
```

**After an ambiguous or interrupted response, determine the registry state before any retry.** If npm accepts the tarball **for processing**, record that the write was accepted. An immediate public 404 or the previous `latest` does not authorize a second publish. Wait for the public registry to serve the version, then verify it below. If it remains unavailable, leave the distribution gate open and have the maintainer check npm's publication status.

### Verify public npm bytes and first use

From a fresh unauthenticated consumer, using the approved tarball as a byte reference only, confirm the pinned version and `latest` resolve to the same public package. Verify registry `dist.integrity` and compare an independent tarball download to the approved bytes. Use the same verification for an already-published exact target and for recovery after an ambiguous publish response; never retry blindly.


```bash
registry=https://registry.npmjs.org
integrity="sha512-$(openssl dgst -sha512 -binary "$npm_tarball" | openssl base64 -A)"
for ref in "$version" latest; do
  curl -q -fsS -H 'Cache-Control: no-cache' "$registry/elivibe/$ref" |
    jq -e --arg version "$version" --arg integrity "$integrity" \
      --arg url "$registry/elivibe/-/elivibe-$version.tgz" \
      '.name == "elivibe" and .version == $version and .license == "GPL-3.0-only" and
       .repository.url == "git+https://github.com/taibenvenuti/elivibe.git" and
       .dist.integrity == $integrity and .dist.tarball == $url'
done
npm_download=$(mktemp -d)
curl -q -fsS "$registry/elivibe/-/elivibe-$version.tgz" -o "$npm_download/elivibe-$version.tgz"
cmp "$npm_tarball" "$npm_download/elivibe-$version.tgz"
omp plugin install "elivibe@$version"
omp plugin list --json
```
In a clean OMP environment using the approved pin for the release under verification, record the registry source and pinned install command alongside the observed plugin name, version, installed path and extension; the listing does not itself prove the source. Start a fresh session, confirm `/elivibe` discovery and try a synthetic handoff with normal authorized access if available. Then remove the plugin and confirm absence in another fresh session:

```bash
omp plugin uninstall elivibe
omp plugin list --json
```

Record any blocked first-use step rather than claiming success from the byte comparison or the isolated fixture. Only then update [installation](installation.md), [compatibility](compatibility.md) and [status](status.md) with observed results. A published npm name/version cannot be reused for different bytes. A GitHub release does not publish to npm; neither destination grants marketplace acceptance.

## Publication sequence

- Independently review the release PR. After merge, verify the final `main` SHA and successful `main` push CI. Select the version on that exact history with `node dev/release-version.mjs "$sha"` and verify it matches the approved version. See [protected squash merge and Git source](#protected-squash-merge-and-git-source).
- From that SHA, [qualify the consumer links](#finalize-consumer-links-during-approved-version-preparation) and [build and approve the exact archives and digests](#build-from-the-reviewed-commit). Run the [native OMP packaging smoke and candidate lifecycle checks](#smoke-the-intended-distribution) with the reviewed packages and pins for each surface. Results on other host versions are separate evidence. Confirm the copied standalone skill retains `elivibe/LICENSE`.
- Verify [Corresponding Source](#license-and-corresponding-source) for each destination: GitHub assets identify the exact signed tag and matching source archive; the actual npm tarball ships source; the narrow Git marketplace roots are source and include the editable icon. Where source is offered separately, check exact-version access anonymously and put the directions with the download.
- Obtain [approval for the signed tag and GitHub draft](#signed-tag-and-github-draft), then separate approval to [publish the verified GitHub draft](#publish-the-verified-github-draft). Obtain independent authorization for the [npm publication](#subsequent-npm-publications). Do not activate the parked release workflow. Installation docs pin both destinations: keep the interval from merging version-pinned docs to pushing the signed tag short, since pinned `blob/v…` links return 404 until the tag exists.
- After GitHub publication, verify its public bytes and perform fresh consumer installs, invocation and removal using the release pins: Codex and Claude Code marketplace installs, the standalone ZIP, and OMP's GitHub and offline routes. Then publish the approved npm tarball and [verify OMP's npm route](#verify-public-npm-bytes-and-first-use). Keep the interval from GitHub publication to npm publication short, since the pinned npm install fails before the version is published there. Verify each destination before moving on; record the observed results in [status](status.md) after both.
- For Pi, acquire the published `elivibe-pi-<version>.tar.gz` and matching `SHA256SUMS` anonymously, compare the bytes with the approved release, then [verify the checksum, extract, and register the directory in a fresh isolated Pi profile](pi-terminal.md#install-the-archive-in-an-isolated-profile). Check `/elivibe-status` without credentials or provider requests, explicit `/skill:elivibe` routing with a synthetic loopback fixture, discovery after restart, and disappearance after native unregistration and another restart. Remove the extracted files only after unregistering. Record synthetic routing separately from any live teaching observation; successful live authentication is not a publication gate.
- After both publications, rerun the source-link inventory against anonymous downloads and endpoints from the released checkout. The loop checks release-specific and retained immutable project source URLs as well as public endpoints behind the versioned install shorthands; the fresh installs confirm the hosts actually accept those pins. Check rendered Markdown anchors separately, since URL fragments are not sent to the server.

  ```bash
  (
    set -euo pipefail
    shopt -s dotglob nullglob
    : "${version:?approved released version}"
    version_re=${version//./[.]}
    grep -hEo "https://github[.]com/taibenvenuti/elivibe/(blob|tree)/([0-9a-f]{40}|v[0-9.]+)/[^[:space:]<>\"')\`]+|https://[^[:space:]<>\"')\`]*(v${version_re}|elivibe/(v/)?${version_re})[^[:space:]<>\"')\`]*|taibenvenuti/elivibe[#@]v${version_re}|elivibe@${version_re}" \
      README.md skills/README.md adapters/*/README.md adapters/*/.*-plugin/plugin.json docs/installation.md |
      sort -u |
      while IFS= read -r ref; do
        case "$ref" in
          https://*) url=$ref ;;
          taibenvenuti/elivibe[#@]"v$version") url="https://github.com/taibenvenuti/elivibe/releases/tag/v$version" ;;
          elivibe@"$version") url="https://registry.npmjs.org/elivibe/$version" ;;
          *) continue ;;
        esac
        status=$(curl -q -sSL -o /dev/null -w '%{http_code}' -- "$url")
        printf '%s %s\n' "$status" "$url"
        test "$status" = 200
      done
  )
  ```

- Before any vendor-directory submission, obtain separate approval and review the then-current [directory terms and source obligations](#directory-preparation--local-only). No submission or listing is implied by CLI marketplace installation.

v2.0.0 followed this sequence on 2026-11-28. See [status](status.md) for the observed results.

v3.0.0 is also complete on GitHub and npm. See the [v3.0.0 release record](status.md#v300-release-identity) for public verification and consumer checks. That closure does not authorize another release or a vendor-directory submission.

See the [v3.1.0 release record](status.md#v310-release-identity) and the [v3.1.1 release record](status.md#v311-release-identity) for publication and qualification results. Their docs-only closures record observed results without changing the tags, assets, runtime or npm packages. Neither closure authorizes another release or a vendor-directory submission.

