# SPDX-License-Identifier: GPL-3.0-only
# Copyright (c) 2026 Tai Benvenuti

import hashlib
import io
import json
import os
import re
import subprocess
import sys
import tarfile
import zipfile
from pathlib import Path
from urllib.parse import unquote, urlsplit

import pytest

from dev import omp_smoke, package

ROOT = Path(__file__).resolve().parents[2]
VERSION = json.loads((ROOT / "package.json").read_bytes())["version"]
SOURCES = (
    "adapters/omp/index.ts",
    "core/index.ts",
    "skills/elivibe/SKILL.md",
    "package.json",
    "LICENSE",
    "README.md",
)
CODEX_SKILL = "skills/elivibe/agents/openai.yaml"
CODEX_ROOT = "adapters/codex"
CODEX_PLUGIN = f"{CODEX_ROOT}/.codex-plugin/plugin.json"
CODEX_CATALOG = ".agents/plugins/marketplace.json"
CODEX_LICENSE = "skills/LICENSE"
SKILL_LICENSE = "skills/elivibe/LICENSE"
GPL_SHA256 = "3972dc9744f6499f0f9b2dbf76696f2ae7ad8af9b23dde66d6af86c9dfb36986"
PLUGIN_ICON = "skills/icon.png"
PLUGIN_ICON_SOURCE = "skills/icon.svg"
CLAUDE_CATALOG = ".claude-plugin/marketplace.json"
CLAUDE_ROOT = "adapters/claude"
CLAUDE_PLUGIN = f"{CLAUDE_ROOT}/.claude-plugin/plugin.json"
CLAUDE_README = f"{CLAUDE_ROOT}/README.md"
HOST_FILES = (
    *(
        f"{host}/{name}"
        for host in (CODEX_ROOT, CLAUDE_ROOT)
        for name in (
            "LICENSE",
            "icon.png",
            "icon.svg",
            "README.md",
            "skills/explain/SKILL.md",
            "skills/more/SKILL.md",
        )
    ),
    f"{CODEX_ROOT}/skills/explain/agents/openai.yaml",
    f"{CODEX_ROOT}/skills/more/agents/openai.yaml",
    f"{CLAUDE_ROOT}/hooks/hooks.json",
    f"{CLAUDE_ROOT}/hooks/register.js",
    f"{CLAUDE_ROOT}/hooks/controls.js",
    f"{CLAUDE_ROOT}/hooks/policy.js",
)
PORTABLE_CODEX = "elivibe/agents/openai.yaml"
PORTABLE_FILES = [
    "elivibe/SKILL.md",
    PORTABLE_CODEX,
    "elivibe/LICENSE",
    "LICENSE",
    "README.md",
]
GIT_ENV = {**os.environ, "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull}


def git(root, *args):
    return subprocess.run(
        [
            "git",
            "-C",
            str(root),
            "-c",
            "user.name=Fixture",
            "-c",
            "user.email=fixture@example.invalid",
            *args,
        ],
        env=GIT_ENV,
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()


def commit(root):
    git(root, "add", ".")
    git(root, "commit", "-qm", "chore: fixture")
    return git(root, "rev-parse", "HEAD")


def assert_readme_links(readme, members):
    for match in re.finditer(r"\[[^\]]+\]\(([^\s)]+)\)", readme.decode("utf-8")):
        target = match[1]
        link = urlsplit(target)
        path = unquote(link.path)
        if link.scheme == "https":
            if link.netloc == "github.com" and path.startswith(
                ("/taibenvenuti/elivibe/blob/", "/taibenvenuti/elivibe/tree/")
            ):
                assert re.match(
                    r"^/taibenvenuti/elivibe/(?:blob|tree)/(?:v\d+\.\d+\.\d+|[0-9a-f]{40})/",
                    path,
                ), f"Unpinned source link: {target}"
        else:
            assert (
                not link.scheme
                and not link.netloc
                and not link.fragment
                and path in members
            ), f"Unshipped README link: {target}"


@pytest.mark.parametrize(
    ("target", "error"),
    [
        ("docs/missing.md", "Unshipped README link"),
        ("README.md#absent", "Unshipped README link"),
        (
            "https://github.com/taibenvenuti/elivibe/blob/main/docs/install.md",
            "Unpinned source link",
        ),
    ],
)
def test_package_readme_link_negative_controls(target, error):
    with pytest.raises(AssertionError, match=error):
        assert_readme_links(f"[instructions]({target})".encode(), {"README.md"})


def test_host_and_standalone_source_readme_links(source):
    root, sha = source
    for directory in (CODEX_ROOT, CLAUDE_ROOT, "skills"):
        readme = git(root, "show", f"{sha}:{directory}/README.md").encode()
        members = git(root, "ls-tree", "-r", "--name-only", f"{sha}:{directory}")
        assert_readme_links(readme, members.splitlines())


@pytest.fixture
def source(tmp_path):
    root = tmp_path / "source"
    root.mkdir()
    git(root, "init", "-q", "--initial-branch=main", "--template=")
    for relative in (
        *SOURCES,
        CODEX_SKILL,
        CODEX_PLUGIN,
        CODEX_CATALOG,
        CODEX_LICENSE,
        SKILL_LICENSE,
        PLUGIN_ICON,
        PLUGIN_ICON_SOURCE,
        CLAUDE_CATALOG,
        CLAUDE_PLUGIN,
        "skills/README.md",
        *HOST_FILES,
    ):
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes((ROOT / relative).read_bytes())
    return root, commit(root)


def test_package_round_trip(source, tmp_path):
    root, sha = source
    (root / SOURCES[0]).write_bytes(b"unreviewed worktree edit")
    (root / "LICENSE").write_bytes(b"unreviewed license edit")
    (root / "README.md").write_bytes(b"unreviewed readme edit")
    (root / "package.json").write_bytes(b"unreviewed manifest edit")
    (root / CODEX_SKILL).write_bytes(b"unreviewed policy edit")
    (root / SKILL_LICENSE).write_bytes(b"unreviewed skill license edit")
    (root / CLAUDE_PLUGIN).unlink()
    (root / f"{CODEX_ROOT}/skills/extra.md").touch()
    checked = tmp_path / "checked"
    checked.mkdir()
    command = [
        sys.executable,
        str(ROOT / "dev/package.py"),
        "build",
        "--source-root",
        str(root),
        "--output-dir",
        str(checked),
        "--version",
        VERSION,
        "--commit",
        sha,
    ]
    subprocess.run(command, check=True)
    command[2] = "verify"
    subprocess.run(command, check=True)

    other = tmp_path / "other"
    other.mkdir()
    expected = package.artifacts(root, VERSION, sha, license_id="GPL-3.0-only")
    package.build(other, expected)
    assert {path.name: path.read_bytes() for path in checked.iterdir()} == {
        path.name: path.read_bytes() for path in other.iterdir()
    }
    portable = f"elivibe-{VERSION}.zip"
    native = f"elivibe-omp-{VERSION}.tar.gz"
    assert (checked / "SHA256SUMS").read_text().splitlines() == [
        f"{hashlib.sha256((checked / name).read_bytes()).hexdigest()}  {name}"
        for name in (portable, native)
    ]

    install = tmp_path / "install"
    install.mkdir()
    with zipfile.ZipFile(checked / portable) as archive:
        assert archive.namelist() == PORTABLE_FILES
        assert archive.read(PORTABLE_CODEX) == (ROOT / CODEX_SKILL).read_bytes()
        assert all(not member.is_dir() for member in archive.infolist())
        license_text = archive.read("LICENSE")
        assert (ROOT / CODEX_LICENSE).read_bytes() == license_text
        assert (ROOT / SKILL_LICENSE).read_bytes() == license_text
        assert hashlib.sha256(license_text).hexdigest() == GPL_SHA256
        assert license_text == (ROOT / "LICENSE").read_bytes()
        assert archive.read("elivibe/LICENSE") == license_text
        assert archive.read("README.md") == (ROOT / "README.md").read_bytes()
        assert_readme_links(archive.read("README.md"), archive.namelist())
        archive.extractall(install)
    with tarfile.open(checked / native) as archive:
        assert archive.getnames() == [f"elivibe-omp/{path}" for path in SOURCES]
        assert all(member.isfile() for member in archive.getmembers())
        assert_readme_links(
            archive.extractfile("elivibe-omp/README.md").read(),
            {name.removeprefix("elivibe-omp/") for name in archive.getnames()},
        )
        archive.extractall(install, filter="data")
    plugin = install / "elivibe-omp"
    for relative in SOURCES:
        assert (plugin / relative).read_bytes() == (ROOT / relative).read_bytes()
    skill = plugin / "skills/elivibe/SKILL.md"
    assert skill.read_bytes() == (install / "elivibe/SKILL.md").read_bytes()
    frontmatter = skill.read_bytes().splitlines()
    assert frontmatter[3:5] == [
        b"disable-model-invocation: true",
        b"license: GPL-3.0-only",
    ]
    assert frontmatter[6] == b"---"
    manifest = json.loads((plugin / "package.json").read_bytes())
    assert manifest["license"] == "GPL-3.0-only"


def test_package_version_and_tag_require_exact_commit(source):
    root, first = source
    with pytest.raises(ValueError, match="does not match the committed package.json"):
        package.artifacts(root, "0.1.0", first)
    git(root, "tag", f"v{VERSION}", first)
    (root / "unrelated").write_text("another commit")
    with pytest.raises(ValueError, match="does not point to the supplied commit"):
        package.artifacts(root, VERSION, commit(root))
    assert package.artifacts(root, VERSION, first)


def test_offline_npm_pack_agrees_with_checkout_and_release(source, tmp_path):
    root, _ = source
    (root / "NOTICE").write_text("Optional notice\n")
    (root / "excluded.txt").write_text("not a runtime file\n")
    files = package.artifacts(root, VERSION, commit(root))
    subprocess.run(
        [
            "npm",
            "pack",
            "--ignore-scripts",
            "--offline",
            "--cache",
            str(tmp_path / "npm-cache"),
            "--pack-destination",
            str(tmp_path),
        ],
        cwd=root,
        env={
            "PATH": os.environ["PATH"],
            "HOME": str(tmp_path),
            "NPM_CONFIG_USERCONFIG": str(tmp_path / "npm-user"),
            "NPM_CONFIG_GLOBALCONFIG": str(tmp_path / "npm-global"),
        },
        check=True,
    )
    with (
        tarfile.open(tmp_path / f"elivibe-{VERSION}.tgz") as npm,
        tarfile.open(
            fileobj=io.BytesIO(files[f"elivibe-omp-{VERSION}.tar.gz"])
        ) as native,
    ):
        assert set(npm.getnames()) == {
            f"package/{path}" for path in (*SOURCES, "NOTICE")
        }
        assert all(member.isfile() for member in npm.getmembers())
        assert_readme_links(
            npm.extractfile("package/README.md").read(),
            {name.removeprefix("package/") for name in npm.getnames()},
        )
        for path in (*SOURCES, "NOTICE"):
            assert (
                npm.extractfile(f"package/{path}").read()
                == native.extractfile(f"elivibe-omp/{path}").read()
                == (root / path).read_bytes()
            )


@pytest.mark.parametrize(
    "overrides",
    [
        {"engines": {"node": ">=24"}},
        {"license": "MIT"},
        {"scripts": {"prepare": "false"}},
        {"private": True},
        {"files": ["tests"]},
        {"main": "excluded.txt"},
        {"omp": {"extensions": []}},
        {"pi": {"skills": ["./other"]}},
    ],
)
def test_invalid_committed_manifest_rejected(source, overrides):
    root, _ = source
    path = root / "package.json"
    manifest = json.loads(path.read_bytes())
    path.write_text(json.dumps({**manifest, **overrides}))
    with pytest.raises(ValueError, match="invalid native package.json"):
        package.artifacts(root, VERSION, commit(root))


@pytest.mark.parametrize(
    "relative",
    [
        "tools/example.ts",
        "plugin.json",
        ".codex-plugin/plugin.json",
        "marketplace.json",
        ".agents/skills/extra/SKILL.md",
    ],
)
def test_unexpected_committed_omp_discovery_path_rejected(source, relative):
    root, _ = source
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("unexpected discovery surface\n")
    with pytest.raises(ValueError, match="unexpected OMP discovery path"):
        package.artifacts(root, VERSION, commit(root))


@pytest.mark.parametrize(
    ("relative", "content"),
    [
        (CODEX_SKILL, b"policy:\n  allow_implicit_invocation: true\n"),
        (CODEX_SKILL, b"policy:\n  allow_implicit_invocation: false\npolicy: {}\n"),
        (
            f"{CODEX_ROOT}/skills/more/agents/openai.yaml",
            b"policy:\n  allow_implicit_invocation: true\n",
        ),
    ],
)
def test_committed_codex_policy_cannot_enable_implicit_invocation(
    source, relative, content
):
    root, _ = source
    (root / relative).write_bytes(content)
    with pytest.raises(
        ValueError, match="Codex skill must disable implicit invocation"
    ):
        package.artifacts(root, VERSION, commit(root))


@pytest.mark.parametrize(
    ("relative", "old", "replacement", "error"),
    [
        (CODEX_PLUGIN, b"./skills", b"..", "invalid Codex plugin manifest"),
        (CODEX_PLUGIN, VERSION.encode(), b"9.9.9", "invalid Codex plugin manifest"),
        (CODEX_PLUGIN, b"GPL-3.0-only", b"MIT", "invalid Codex plugin manifest"),
        (
            CODEX_PLUGIN,
            b"./icon.png",
            b"../icon.png",
            "invalid Codex plugin directory metadata",
        ),
        (
            CODEX_PLUGIN,
            b'"capabilities": []',
            b'"capabilities": ["Read"]',
            "invalid Codex plugin directory metadata",
        ),
        (
            CODEX_CATALOG,
            CODEX_ROOT.encode(),
            b"skills",
            "invalid Codex marketplace catalog",
        ),
        (
            CODEX_LICENSE,
            b"GNU GENERAL PUBLIC LICENSE",
            b"Changed",
            "differs from the root license",
        ),
        (
            SKILL_LICENSE,
            b"GNU GENERAL PUBLIC LICENSE",
            b"Changed",
            "differs from the root license",
        ),
        (PLUGIN_ICON, b"\x89PNG", b"<svg", "plugin icon must be a 64x64 PNG"),
        (CLAUDE_PLUGIN, b"./skills", b"..", "invalid Claude plugin manifest"),
        (CLAUDE_PLUGIN, VERSION.encode(), b"9.9.9", "invalid Claude plugin manifest"),
        (CLAUDE_PLUGIN, b"GPL-3.0-only", b"MIT", "invalid Claude plugin manifest"),
        (
            CLAUDE_CATALOG,
            CLAUDE_ROOT.encode(),
            b"skills",
            "invalid Claude marketplace catalog",
        ),
    ],
)
def test_committed_host_metadata_rejects_drift(
    source, relative, old, replacement, error
):
    root, _ = source
    path = root / relative
    path.write_bytes(path.read_bytes().replace(old, replacement))
    with pytest.raises(ValueError, match=error):
        package.artifacts(root, VERSION, commit(root))


@pytest.mark.parametrize("directory", [CODEX_ROOT, CLAUDE_ROOT])
@pytest.mark.parametrize("name", ["LICENSE", "icon.png", "icon.svg"])
def test_host_asset_must_match_canonical_bytes(source, directory, name):
    root, _ = source
    path = root / directory / name
    path.write_bytes(path.read_bytes() + b"\n")
    with pytest.raises(ValueError, match="differs from skills/"):
        package.validate_checkout_metadata(root, VERSION)
    with pytest.raises(ValueError, match="differs from skills/"):
        package.artifacts(root, VERSION, commit(root))


@pytest.mark.parametrize("directory", [CODEX_ROOT, CLAUDE_ROOT])
@pytest.mark.parametrize(
    ("mutation", "error"),
    [
        ("extra", "unexpected host plugin tree"),
        ("missing", "unexpected host plugin tree"),
        ("symlink", "not a regular non-executable source file"),
        ("executable", "not a regular non-executable source file"),
    ],
)
def test_host_plugin_requires_exact_regular_payload(source, directory, mutation, error):
    root, _ = source
    path = root / directory / "skills/explain/SKILL.md"
    if mutation == "extra":
        path.with_name("extra.md").touch()
    elif mutation == "executable":
        path.chmod(0o755)
    else:
        path.unlink()
        if mutation == "symlink":
            path.symlink_to("../more/SKILL.md")
    with pytest.raises(ValueError, match=error):
        package.validate_checkout_metadata(root, VERSION)
    with pytest.raises(ValueError, match=error):
        package.artifacts(root, VERSION, commit(root))


def test_checkout_rejects_symlinked_host_directory(source, tmp_path):
    root, _ = source
    path = root / CLAUDE_ROOT / "skills"
    destination = path.rename(tmp_path / "host-skills")
    path.symlink_to(destination, target_is_directory=True)
    with pytest.raises(ValueError, match="unexpected host plugin tree"):
        package.validate_checkout_metadata(root, VERSION)


def test_committed_compatibility_catalog_cannot_add_omp_root_manifest(source):
    root, sha = source
    (root / ".claude-plugin/plugin.json").write_text("{}")
    package.validate_checkout_metadata(root, VERSION)
    assert package.artifacts(root, VERSION, sha)
    with pytest.raises(ValueError, match="unexpected marketplace tree"):
        package.artifacts(root, VERSION, commit(root))


def test_committed_claude_readme_must_meet_directory_minimum(source):
    root, _ = source
    (root / CLAUDE_README).write_text("Too short.")
    with pytest.raises(
        ValueError, match="Claude plugin README must have at least 40 words"
    ):
        package.artifacts(root, VERSION, commit(root))


def test_missing_committed_license_rejected(source):
    root, _ = source
    license_path = root / "LICENSE"
    license_path.unlink()
    sha = commit(root)
    license_path.write_bytes((ROOT / "LICENSE").read_bytes())
    with pytest.raises(ValueError, match="source file: LICENSE"):
        package.artifacts(root, VERSION, sha)


@pytest.mark.parametrize("name", [CODEX_LICENSE, SKILL_LICENSE, PLUGIN_ICON_SOURCE])
def test_missing_committed_plugin_file_rejected(source, name):
    root, _ = source
    (root / name).unlink()
    with pytest.raises(ValueError, match="unexpected skill tree"):
        package.artifacts(root, VERSION, commit(root))


def test_matching_but_modified_license_copies_rejected(source):
    root, _ = source
    for name in ("LICENSE", CODEX_LICENSE, SKILL_LICENSE):
        path = root / name
        path.write_bytes(path.read_bytes() + b"\n")
    with pytest.raises(ValueError, match="LICENSE must contain the unmodified GNU GPL"):
        package.artifacts(root, VERSION, commit(root))


def test_rehearsal_rejects_mit_candidate_before_building(source, tmp_path):
    root, first = source
    git(root, "tag", "-am", "Historical release", "v1.0.0", first)
    manifest = root / "package.json"
    manifest.write_text(
        json.dumps({**json.loads(manifest.read_bytes()), "license": "MIT"})
    )
    sha = commit(root)
    output = tmp_path / "rehearsal"
    output.mkdir()
    result = subprocess.run(
        ["sh", str(ROOT / "dev/rehearse-release.sh"), "candidate", sha, str(output)],
        cwd=root,
        env=GIT_ENV,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 1, result.stderr
    assert "The candidate must declare GPL-3.0-only" in result.stderr
    assert not list(output.iterdir())


def test_optional_notice_bundled_outside_skill(source):
    root, _ = source
    (root / "NOTICE").write_bytes(b"synthetic notice")
    files = package.artifacts(root, VERSION, commit(root))
    with zipfile.ZipFile(io.BytesIO(files[f"elivibe-{VERSION}.zip"])) as archive:
        assert archive.namelist() == [*PORTABLE_FILES, "NOTICE"]
        assert archive.read("NOTICE") == b"synthetic notice"
    with tarfile.open(
        fileobj=io.BytesIO(files[f"elivibe-omp-{VERSION}.tar.gz"])
    ) as archive:
        assert archive.extractfile("elivibe-omp/NOTICE").read() == b"synthetic notice"


@pytest.mark.parametrize(
    ("version", "license_id"),
    [
        (VERSION, "BSD-3-Clause"),
        (VERSION, "MIT"),
        (f"{VERSION}-rc.2", "GPL-3.0-only"),
    ],
)
def test_package_rejects_invalid_license_assertion(source, version, license_id):
    root, sha = source
    with pytest.raises(ValueError, match="--license-id must be GPL-3.0-only"):
        package.artifacts(root, version, sha, license_id=license_id)


@pytest.mark.parametrize(
    "version", ["../0.1.0", "0.1.0-rc.0", "0.1.0;touch x", "--help"]
)
def test_package_rejects_invalid_versions(source, version):
    root, sha = source
    with pytest.raises(ValueError, match="expected X.Y.Z"):
        package.artifacts(root, version, sha)
    with pytest.raises(ValueError, match="expected a full"):
        package.artifacts(root, VERSION, "HEAD")


@pytest.mark.parametrize(
    "relative",
    [
        SOURCES[0],
        SOURCES[2],
        "package.json",
        "LICENSE",
        CODEX_LICENSE,
        SKILL_LICENSE,
        CODEX_SKILL,
        CODEX_PLUGIN,
        PLUGIN_ICON,
        CLAUDE_PLUGIN,
        PLUGIN_ICON_SOURCE,
    ],
)
def test_package_rejects_committed_symlinks(source, relative):
    root, _ = source
    path = root / relative
    path.unlink()
    path.symlink_to("../outside")
    with pytest.raises(ValueError, match="not a regular non-executable source file"):
        package.artifacts(root, VERSION, commit(root))


def test_verify_rejects_altered_archive_even_with_matching_checksums(source, tmp_path):
    root, sha = source
    output = tmp_path / "assets"
    output.mkdir()
    files = package.artifacts(root, VERSION, sha)
    package.build(output, files)
    with pytest.raises(ValueError, match="directory must be empty"):
        package.build(output, files)
    path = output / f"elivibe-{VERSION}.zip"
    with zipfile.ZipFile(path, "a") as archive:
        archive.writestr("../escape", "must not be extracted")
    sums = output / "SHA256SUMS"
    lines = sums.read_text().splitlines()
    lines[0] = f"{hashlib.sha256(path.read_bytes()).hexdigest()}  {path.name}"
    sums.write_text("\n".join(lines) + "\n")
    with pytest.raises(ValueError, match="asset differs from the canonical build"):
        package.verify(output, files)


@pytest.mark.parametrize(
    ("line", "valid"),
    [
        ("# Copyright (c) 2026 Tai Benvenuti", True),
        ("# Copyright (c) 2026-2027 Tai Benvenuti", True),
        ("# Copyright (c) 2026-2026 Tai Benvenuti", True),
        ("# Copyright (c) 2027-2026 Tai Benvenuti", False),
        ("# Copyright (c) 26 Tai Benvenuti", False),
        ("# Copyright (c) 2026-27 Tai Benvenuti", False),
        ("# Copyright (c) 2026 Someone Else", False),
        ("# Copyright 2026 Tai Benvenuti", False),
    ],
)
def test_native_smoke_and_packager_accept_the_same_copyright_lines(
    tmp_path, line, valid
):
    for name in SOURCES:
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes((ROOT / name).read_bytes())
    skill = tmp_path / "skills/elivibe/SKILL.md"
    lines = skill.read_text(encoding="utf-8").split("\n")
    assert lines[5].startswith("# Copyright (c) ")
    lines[5] = line
    skill.write_text("\n".join(lines), encoding="utf-8")
    if valid:
        omp_smoke.payload(tmp_path)
        package.validate_skill(skill.read_bytes())
    else:
        with pytest.raises(AssertionError):
            omp_smoke.payload(tmp_path)
        with pytest.raises(ValueError, match="invalid native skill metadata"):
            package.validate_skill(skill.read_bytes())
