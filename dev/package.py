# SPDX-License-Identifier: GPL-3.0-only
# Copyright (c) 2026 Tai Benvenuti

"""Build and verify the eliVibe release archives from a Git commit."""

import argparse
import gzip
import hashlib
import io
import json
import re
import stat
import subprocess
import tarfile
import tempfile
import zipfile
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
STABLE = r"(?:0|[1-9][0-9]*)(?:\.(?:0|[1-9][0-9]*)){2}"
VERSION = re.compile(rf"{STABLE}(?:-rc\.[1-9][0-9]*)?")
COMMIT = re.compile(r"[0-9a-f]{40}(?:[0-9a-f]{24})?")
SKILL = "skills/elivibe/SKILL.md"
CODEX_SKILL = "skills/elivibe/agents/openai.yaml"
CODEX_ROOT = "adapters/codex"
CODEX_PLUGIN = f"{CODEX_ROOT}/.codex-plugin/plugin.json"
PLUGIN_LICENSE = "skills/LICENSE"
SKILL_LICENSE = "skills/elivibe/LICENSE"
LICENSE_FILES = ("LICENSE", PLUGIN_LICENSE, SKILL_LICENSE)
PLUGIN_ICON = "skills/icon.png"
PLUGIN_ICON_SOURCE = "skills/icon.svg"
CODEX_CATALOG = ".agents/plugins/marketplace.json"
CLAUDE_ROOT = "adapters/claude"
CLAUDE_PLUGIN = f"{CLAUDE_ROOT}/.claude-plugin/plugin.json"
CLAUDE_CATALOG = ".claude-plugin/marketplace.json"
CLAUDE_README = f"{CLAUDE_ROOT}/README.md"
SKILL_METADATA = (CODEX_SKILL, PLUGIN_ICON, PLUGIN_ICON_SOURCE, "skills/README.md")
HOST_ASSETS = {
    "LICENSE": PLUGIN_LICENSE,
    "icon.png": PLUGIN_ICON,
    "icon.svg": PLUGIN_ICON_SOURCE,
}
HOST_SKILLS = ("explain", "more")
CODEX_POLICIES = tuple(
    f"{CODEX_ROOT}/skills/{action}/agents/openai.yaml" for action in HOST_SKILLS
)
HOST_FILES = {
    CODEX_ROOT: (
        CODEX_PLUGIN,
        f"{CODEX_ROOT}/README.md",
        *CODEX_POLICIES,
    ),
    CLAUDE_ROOT: (
        CLAUDE_PLUGIN,
        CLAUDE_README,
        f"{CLAUDE_ROOT}/hooks/hooks.json",
        f"{CLAUDE_ROOT}/hooks/register.js",
        f"{CLAUDE_ROOT}/hooks/controls.js",
        f"{CLAUDE_ROOT}/hooks/policy.js",
    ),
}
HOST_FILES = {
    directory: (
        *files,
        *(f"{directory}/{name}" for name in HOST_ASSETS),
        *(f"{directory}/skills/{action}/SKILL.md" for action in HOST_SKILLS),
    )
    for directory, files in HOST_FILES.items()
}
PI = "elivibe-pi"
PI_ROOT = "adapters/pi"
PI_MANIFEST = f"{PI_ROOT}/package.json"
PI_ENTRY = f"{PI_ROOT}/index.ts"
PI_GENERATED = {f"{PI_ROOT}/LICENSE": PLUGIN_LICENSE, f"{PI_ROOT}/{SKILL}": SKILL}
PI_SOURCES = (PI_MANIFEST, PI_ENTRY, *PI_GENERATED)
RELEASE_TREES = {**HOST_FILES, PI_ROOT: PI_SOURCES}
CATALOGS = {".agents/plugins": CODEX_CATALOG, ".claude-plugin": CLAUDE_CATALOG}
CODEX_POLICY = b"policy:\n  allow_implicit_invocation: false\n"
LICENSE_ID = "GPL-3.0-only"
# GNU GPL v3 COPYING, including the application instructions at the end.
LICENSE_SHA256 = "3972dc9744f6499f0f9b2dbf76696f2ae7ad8af9b23dde66d6af86c9dfb36986"
ENTRY = "adapters/omp/index.ts"
RUNTIME = (ENTRY, "core/index.ts", SKILL)
NATIVE_SOURCES = (*RUNTIME, "package.json", "LICENSE", "README.md")
PORTABLE_SOURCES = {
    SKILL: "elivibe/SKILL.md",
    CODEX_SKILL: "elivibe/agents/openai.yaml",
    SKILL_LICENSE: "elivibe/LICENSE",
    "LICENSE": "LICENSE",
    "README.md": "README.md",
    "NOTICE": "NOTICE",
}
# Keep the Git/linked root from registering extra resources or duplicate skills.
OTHER_DISCOVERY_PATHS = (
    "tools",
    "hooks",
    "commands",
    "rules",
    "prompts",
    ".mcp.json",
    "mcp.json",
    "plugin.json",
    "marketplace.json",
    ".omp-plugin",
    ".codex-plugin",
    "skill",
    ".agents/skills",
    ".claude/skills",
    ".omp/skills",
)
NATIVE = "elivibe-omp"
SUMS = "SHA256SUMS"


def validate_skill(data: bytes) -> None:
    lines = data.decode("utf-8").splitlines()
    if not (
        len(lines) >= 7
        and lines[:2] == ["---", "name: elivibe"]
        and lines[2].startswith("description: ")
        and lines[2].removeprefix("description: ").strip()
        and lines[3:5] == ["disable-model-invocation: true", f"license: {LICENSE_ID}"]
        and (
            copyright_years := re.fullmatch(
                r"# Copyright \(c\) ([0-9]{4})(?:-([0-9]{4}))? Tai Benvenuti",
                lines[5],
            )
        )
        and (copyright_years[2] is None or copyright_years[2] >= copyright_years[1])
        and lines[6] == "---"
    ):
        raise ValueError("invalid native skill metadata")
    if not any(line.strip() for line in lines[7:]):
        raise ValueError("empty skill body")


def validate_codex_skill(data: bytes) -> None:
    if data != CODEX_POLICY:
        raise ValueError("Codex skill must disable implicit invocation")


def validate_license(data: bytes) -> None:
    if hashlib.sha256(data).hexdigest() != LICENSE_SHA256:
        raise ValueError(
            f"LICENSE must contain the unmodified GNU GPL v3 text ({LICENSE_ID})"
        )


def validate_licenses(sources: dict[str, bytes]) -> None:
    root_license = sources["LICENSE"]
    validate_license(root_license)
    for name in (PLUGIN_LICENSE, SKILL_LICENSE):
        if sources[name] != root_license:
            raise ValueError(f"{name} differs from the root license")


def skill_digest(root: Path) -> str:
    for directory, children in (
        ("skills", {"elivibe", "LICENSE", "README.md", "icon.png", "icon.svg"}),
        ("skills/elivibe", {"SKILL.md", "LICENSE", "agents"}),
        ("skills/elivibe/agents", {"openai.yaml"}),
    ):
        path = root / directory
        if not stat.S_ISDIR(path.lstat().st_mode):
            raise ValueError("invalid skill directory")
        if {child.name for child in path.iterdir()} != children:
            raise ValueError("unexpected skill tree")
    for name in (SKILL, CODEX_SKILL, *LICENSE_FILES):
        mode = (root / name).lstat().st_mode
        if not stat.S_ISREG(mode) or mode & 0o111:
            raise ValueError("invalid skill file mode")
    data = (root / SKILL).read_bytes()
    validate_skill(data)
    validate_codex_skill((root / CODEX_SKILL).read_bytes())
    validate_licenses({name: (root / name).read_bytes() for name in LICENSE_FILES})
    return hashlib.sha256(data).hexdigest()


def validate_plugin_icon(data: bytes) -> None:
    if (
        len(data) < 33
        or not data.startswith(b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR")
        or data[16:24] != (64).to_bytes(4, "big") * 2
    ):
        raise ValueError("plugin icon must be a 64x64 PNG")


def validate_host_assets(sources: dict[str, bytes]) -> None:
    validate_plugin_icon(sources[PLUGIN_ICON])
    for directory in HOST_FILES:
        for name, canonical in HOST_ASSETS.items():
            copy = f"{directory}/{name}"
            if sources[copy] != sources[canonical]:
                raise ValueError(f"{copy} differs from {canonical}")


def validate_codex(sources: dict[str, bytes], version: str) -> None:
    for name in (CODEX_SKILL, *CODEX_POLICIES):
        validate_codex_skill(sources[name])
    plugin = json.loads(sources[CODEX_PLUGIN])
    fields = {
        "name",
        "version",
        "description",
        "author",
        "license",
        "skills",
        "interface",
    }
    if not (
        isinstance(plugin, dict)
        and plugin.keys() == fields
        and plugin["name"] == "elivibe"
        and plugin["version"] == version
        and isinstance(plugin["description"], str)
        and plugin["description"].strip()
        and isinstance(plugin["author"], dict)
        and plugin["author"].keys() == {"name"}
        and isinstance(plugin["author"]["name"], str)
        and plugin["author"]["name"].strip()
        and plugin["license"] == LICENSE_ID
        and plugin["skills"] == "./skills"
    ):
        raise ValueError("invalid Codex plugin manifest")
    interface = plugin["interface"]
    text = {
        "displayName",
        "shortDescription",
        "longDescription",
        "developerName",
        "category",
    }
    urls = {"websiteURL", "supportURL", "privacyPolicyURL"}
    icons = {"composerIcon", "logo"}
    if not (
        isinstance(interface, dict)
        and interface.keys() == text | urls | icons | {"capabilities"}
        and all(
            isinstance(interface[key], str) and interface[key].strip()
            for key in text | urls
        )
        and all(
            (url := urlsplit(interface[key])).scheme == "https" and url.hostname
            for key in urls
        )
        and interface["capabilities"] == []
        and all(interface[key] == "./icon.png" for key in icons)
    ):
        raise ValueError("invalid Codex plugin directory metadata")
    if json.loads(sources[CODEX_CATALOG]) != {
        "name": "elivibe",
        "interface": {"displayName": interface["displayName"]},
        "plugins": [
            {
                "name": "elivibe",
                "source": {"source": "local", "path": f"./{CODEX_ROOT}"},
                "policy": {"installation": "AVAILABLE", "authentication": "ON_INSTALL"},
                "category": interface["category"],
            }
        ],
    }:
        raise ValueError("invalid Codex marketplace catalog")


def validate_claude(sources: dict[str, bytes], version: str) -> None:
    plugin = json.loads(sources[CLAUDE_PLUGIN])
    urls = {
        "homepage",
        "repository",
        "documentationUrl",
        "supportUrl",
        "privacyPolicyUrl",
    }
    fields = {
        "name",
        "displayName",
        "version",
        "description",
        "author",
        "license",
        "skills",
        "icon",
    }
    if not (
        isinstance(plugin, dict)
        and plugin.keys() == fields | urls
        and plugin["name"] == "elivibe"
        and plugin["displayName"] == "eliVibe"
        and plugin["version"] == version
        and isinstance(plugin["description"], str)
        and plugin["description"].strip()
        and isinstance(plugin["author"], dict)
        and plugin["author"].keys() == {"name"}
        and isinstance(plugin["author"]["name"], str)
        and plugin["author"]["name"].strip()
        and plugin["license"] == LICENSE_ID
        and plugin["skills"] == "./skills"
        and plugin["icon"] == "./icon.png"
        and all(
            isinstance(plugin[key], str)
            and (url := urlsplit(plugin[key])).scheme == "https"
            and url.hostname
            for key in urls
        )
    ):
        raise ValueError("invalid Claude plugin manifest")
    catalog = json.loads(sources[CLAUDE_CATALOG])
    if not (
        isinstance(catalog, dict)
        and catalog.keys() == {"name", "description", "owner", "plugins"}
        and catalog["name"] == "elivibe-marketplace"
        and isinstance(catalog["description"], str)
        and catalog["description"].strip()
        and catalog["owner"] == plugin["author"]
        and catalog["plugins"]
        == [
            {
                "name": plugin["name"],
                "description": plugin["description"],
                "source": f"./{CLAUDE_ROOT}",
            }
        ]
    ):
        raise ValueError("invalid Claude marketplace catalog")
    if len(sources[CLAUDE_README].decode("utf-8").split()) < 40:
        raise ValueError("Claude plugin README must have at least 40 words")


def validate_pi(sources: dict[str, bytes], version: str) -> None:
    manifest = json.loads(sources[PI_MANIFEST])
    description = (
        manifest.pop("description", None) if isinstance(manifest, dict) else None
    )
    if (
        not isinstance(description, str)
        or not description.strip()
        or manifest
        != {
            "name": PI,
            "version": version,
            "license": LICENSE_ID,
            "private": True,
            "type": "module",
            "pi": {"extensions": ["./index.ts"], "skills": [f"./{SKILL}"]},
        }
        or manifest["private"] is not True
    ):
        raise ValueError(f"invalid Pi package manifest: {PI_MANIFEST}")
    if not sources[PI_ENTRY].strip():
        raise ValueError(f"empty Pi extension: {PI_ENTRY}")
    for copy, canonical in PI_GENERATED.items():
        if sources[copy] != sources[canonical]:
            raise ValueError(f"{copy} differs from {canonical}")


def host_directories(files: tuple[str, ...]) -> dict[str, set[str]]:
    directories: dict[str, set[str]] = {}
    for name in files:
        path = Path(name)
        while path.parent != Path("adapters"):
            directories.setdefault(path.parent.as_posix(), set()).add(path.name)
            path = path.parent
    return directories


def validate_checkout_metadata(root: Path, version: str) -> None:
    skill_digest(root)
    for directory in (".agents", *CATALOGS, "adapters"):
        if not stat.S_ISDIR((root / directory).lstat().st_mode):
            raise ValueError(f"invalid host manifest directory: {directory}")
    for files in RELEASE_TREES.values():
        for directory, children in sorted(host_directories(files).items()):
            path = root / directory
            if (
                not stat.S_ISDIR(path.lstat().st_mode)
                or {child.name for child in path.iterdir()} != children
            ):
                raise ValueError(f"unexpected host plugin tree: {directory}")
    sources = {}
    for name in (
        SKILL,
        PLUGIN_LICENSE,
        *SKILL_METADATA,
        *CATALOGS.values(),
        *(name for files in RELEASE_TREES.values() for name in files),
    ):
        path = root / name
        mode = path.lstat().st_mode
        if not stat.S_ISREG(mode) or mode & 0o111:
            raise ValueError(f"not a regular non-executable source file: {name}")
        sources[name] = path.read_bytes()
    validate_host_assets(sources)
    validate_codex(sources, version)
    validate_claude(sources, version)
    validate_pi(sources, version)


def git(root: Path, *args: str) -> bytes:
    result = subprocess.run(
        ["git", "--no-replace-objects", "-C", str(root), *args],
        capture_output=True,
        check=False,
    )
    if result.returncode:
        raise ValueError(f"could not read Git {args[0]} information")
    return result.stdout


def validate_manifest(manifest: object, version: str) -> None:
    if not isinstance(manifest, dict) or manifest.get("version") != version:
        raise ValueError("requested version does not match the committed package.json")
    if (
        manifest.get("name") != "elivibe"
        or manifest.get("license") != LICENSE_ID
        or manifest.get("private")
        or manifest.get("files") != [*RUNTIME, "NOTICE"]
        or manifest.get("omp") != {"extensions": [f"./{ENTRY}"]}
        or any(
            key in manifest
            for key in (
                "engines",
                "devEngines",
                "scripts",
                "dependencies",
                "optionalDependencies",
                "main",
                "exports",
                "pi",
                "browser",
                "bin",
                "peerDependencies",
            )
        )
    ):
        raise ValueError("invalid native package.json")


def release_sources(root: Path, version: str, commit: str) -> dict[str, bytes]:
    if not VERSION.fullmatch(version):
        raise ValueError("expected X.Y.Z or X.Y.Z-rc.N with N positive")
    if not COMMIT.fullmatch(commit):
        raise ValueError("expected a full lowercase Git commit hash")
    if git(root, "rev-parse", "--show-prefix").strip():
        raise ValueError("source root must be the Git checkout root")
    resolved = git(root, "rev-parse", "--verify", f"{commit}^{{commit}}").strip()
    if resolved != commit.encode():
        raise ValueError("revision must be the commit, not a tag object")

    refs = (
        git(root, "for-each-ref", "--format=%(refname:lstrip=2)", "refs/tags")
        .decode()
        .splitlines()
    )
    if f"v{version}" in refs:
        tagged = git(
            root, "rev-parse", "--verify", f"refs/tags/v{version}^{{commit}}"
        ).strip()
        if tagged != commit.encode():
            raise ValueError(f"v{version} does not point to the supplied commit")

    entries = {}
    tree = git(
        root,
        "ls-tree",
        "-rt",
        "-z",
        commit,
        "--",
        *NATIVE_SOURCES,
        "skills",
        *CATALOGS,
        *RELEASE_TREES,
        "NOTICE",
        *OTHER_DISCOVERY_PATHS,
    )
    for entry in tree.split(b"\0")[:-1]:
        info, path = entry.split(b"\t", 1)
        mode, kind, oid = info.split()
        entries[path] = (mode, kind, oid)
    for path in OTHER_DISCOVERY_PATHS:
        name = path.encode()
        if any(entry == name or entry.startswith(name + b"/") for entry in entries):
            raise ValueError(f"unexpected OMP discovery path: {path}")
    if {
        name for name in entries if name == b"skills" or name.startswith(b"skills/")
    } != {
        name.encode()
        for name in (
            "skills",
            "skills/elivibe",
            "skills/elivibe/agents",
            SKILL,
            *SKILL_METADATA,
            PLUGIN_LICENSE,
            SKILL_LICENSE,
        )
    }:
        raise ValueError("unexpected skill tree")
    for directory, catalog in CATALOGS.items():
        stem = directory.encode()
        members = {
            name for name in entries if name == stem or name.startswith(stem + b"/")
        }
        if members != {stem, catalog.encode()}:
            raise ValueError(f"unexpected marketplace tree: {directory}")
    for directory, files in RELEASE_TREES.items():
        stem = directory.encode()
        members = {
            name for name in entries if name == stem or name.startswith(stem + b"/")
        }
        directories = {name.encode() for name in host_directories(files)}
        if members != directories | {name.encode() for name in files} or any(
            entries[name][:2] != (b"040000", b"tree") for name in directories
        ):
            raise ValueError(f"unexpected host plugin tree: {directory}")
    sources = {}
    required = (
        *NATIVE_SOURCES,
        *SKILL_METADATA,
        *CATALOGS.values(),
        *(name for files in RELEASE_TREES.values() for name in files),
        PLUGIN_LICENSE,
        SKILL_LICENSE,
    )
    if b"NOTICE" in entries:
        required = (*required, "NOTICE")
    for name in required:
        mode, kind, oid = entries.get(name.encode(), (b"", b"", b""))
        if (mode, kind) != (b"100644", b"blob"):
            raise ValueError(f"not a regular non-executable source file: {name}")
        sources[name] = git(root, "cat-file", "blob", oid.decode("ascii"))
        if name == "README.md" and not sources[name].strip():
            raise ValueError("empty distribution README")
        if name == "NOTICE" and not sources[name].strip():
            raise ValueError(f"empty distribution notice: {name}")
    validate_skill(sources[SKILL])
    validate_licenses(sources)
    validate_manifest(json.loads(sources["package.json"]), version)
    validate_host_assets(sources)
    validate_codex(sources, version)
    validate_claude(sources, version)
    validate_pi(sources, version)
    return sources


def tar_gz(members: dict[str, bytes]) -> bytes:
    output = io.BytesIO()
    with (
        gzip.GzipFile(filename="", fileobj=output, mode="wb", mtime=0) as compressed,
        tarfile.open(
            fileobj=compressed, mode="w", format=tarfile.USTAR_FORMAT
        ) as archive,
    ):
        for name, data in members.items():
            member = tarfile.TarInfo(name)
            member.size = len(data)
            archive.addfile(member, io.BytesIO(data))
    return output.getvalue()


def artifacts(
    root: Path,
    version: str,
    commit: str,
    license_id: str | None = None,
) -> dict[str, bytes]:
    if license_id is not None and (
        license_id != LICENSE_ID or not re.fullmatch(STABLE, version)
    ):
        raise ValueError(f"--license-id must be {LICENSE_ID} and use a stable version")
    sources = release_sources(root, version, commit)
    portable = io.BytesIO()
    with zipfile.ZipFile(portable, "w") as archive:
        for source, name in PORTABLE_SOURCES.items():
            if source in sources:
                member = zipfile.ZipInfo(name)
                member.create_system = 3
                member.external_attr = (stat.S_IFREG | 0o644) << 16
                archive.writestr(member, sources[source])
    native = {
        f"{NATIVE}/{name}": sources[name]
        for name in (*NATIVE_SOURCES, "NOTICE")
        if name in sources
    }
    pi = {
        f"{PI}-{version}/{name.removeprefix(f'{PI_ROOT}/')}": sources[name]
        for name in PI_SOURCES
    }
    files = {
        f"elivibe-{version}.zip": portable.getvalue(),
        f"{NATIVE}-{version}.tar.gz": tar_gz(native),
        f"{PI}-{version}.tar.gz": tar_gz(pi),
    }
    files[SUMS] = "".join(
        f"{hashlib.sha256(data).hexdigest()}  {name}\n" for name, data in files.items()
    ).encode()
    return files


def build(output: Path, files: dict[str, bytes]) -> None:
    if not stat.S_ISDIR(output.lstat().st_mode):
        raise ValueError("output must be an existing directory, not a symlink")
    if any(output.iterdir()):
        raise ValueError("output directory must be empty")
    written = []
    try:
        for name, data in files.items():
            path = output / name
            with path.open("xb") as stream:
                written.append(path)
                stream.write(data)
    except OSError:
        for path in written:
            path.unlink()
        raise


def verify(output: Path, files: dict[str, bytes]) -> None:
    if not stat.S_ISDIR(output.lstat().st_mode):
        raise ValueError("output must be an existing directory, not a symlink")
    if {path.name for path in output.iterdir()} != files.keys():
        raise ValueError("unexpected or missing release assets")
    # Compare the complete archives, including every header, before any extraction.
    for name, data in files.items():
        path = output / name
        mode = path.lstat()
        if (
            not stat.S_ISREG(mode.st_mode)
            or mode.st_size != len(data)
            or path.read_bytes() != data
        ):
            raise ValueError(f"asset differs from the canonical build: {name}")


def inspect_install(files: dict[str, bytes], version: str) -> None:
    # Only extract in-memory archives from the canonical build, not supplied files.
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        with zipfile.ZipFile(io.BytesIO(files[f"elivibe-{version}.zip"])) as archive:
            archive.extractall(root)
        with tarfile.open(
            fileobj=io.BytesIO(files[f"{NATIVE}-{version}.tar.gz"])
        ) as archive:
            archive.extractall(root, filter="data")
        skill = root / "elivibe/SKILL.md"
        validate_codex_skill((root / PORTABLE_SOURCES[CODEX_SKILL]).read_bytes())
        skill_bytes = skill.read_bytes()
        validate_skill(skill_bytes)
        plugin = root / NATIVE
        discovered = plugin / SKILL
        manifest = json.loads((plugin / "package.json").read_bytes())
        native_license = (plugin / "LICENSE").read_bytes()
        validate_license(native_license)
        if not stat.S_ISREG(discovered.lstat().st_mode):
            raise ValueError("unexpected native skill discovery path")
        if (
            discovered.read_bytes() != skill_bytes
            or any(
                (root / name).read_bytes() != native_license
                for name in ("LICENSE", PORTABLE_SOURCES[SKILL_LICENSE])
            )
            or (root / "README.md").read_bytes() != (plugin / "README.md").read_bytes()
            or manifest["license"] != LICENSE_ID
            or manifest["version"] != version
        ):
            raise ValueError("extracted portable and native package metadata differ")
        print(f"Skill SHA-256: {hashlib.sha256(skill_bytes).hexdigest()}")
        print(f"Native manifest: {json.dumps(manifest)}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("build", "verify", "rehearse"))
    parser.add_argument("--source-root", type=Path, default=ROOT)
    parser.add_argument(
        "--output-dir", type=Path, help="existing empty directory for build"
    )
    parser.add_argument("--version", required=True)
    parser.add_argument("--commit", required=True)
    parser.add_argument(
        "--license-id", help=f"assert {LICENSE_ID} for a stable release"
    )
    args = parser.parse_args()
    if (args.output_dir is None) != (args.command == "rehearse"):
        parser.error(
            "--output-dir is required for build/verify and forbidden for rehearse"
        )
    source = (
        args.source_root,
        args.version,
        args.commit,
        args.license_id,
    )
    try:
        files = artifacts(*source)
        if args.command == "build":
            build(args.output_dir, files)
        elif args.command == "verify":
            verify(args.output_dir, files)
        else:
            with (
                tempfile.TemporaryDirectory() as first,
                tempfile.TemporaryDirectory() as second,
            ):
                build(Path(first), files)
                build(Path(second), artifacts(*source))
                verify(Path(first), files)
                verify(Path(second), files)
            print(f"{args.version} from {args.commit}")
            inspect_install(files, args.version)
            print(files[SUMS].decode(), end="")
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
