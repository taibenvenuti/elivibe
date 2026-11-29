# Copyright (c) 2026 Tai Benvenuti
# SPDX-License-Identifier: GPL-3.0-only
"""Run the Claude Code 2.1.332 SDK acceptance probe in a loopback-only namespace.

Usage: python3 dev/native_claude.py (with the installed claude on PATH).
Exit 77: prerequisite unavailable. Other nonzero exits fail the probe.
This is native host/hook evidence against a scripted endpoint, not model-quality
or terminal composer evidence.
"""

import hashlib
import json
import os
import re
import resource
import select
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import threading
import time
import uuid
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

PLUGIN = Path(__file__).resolve().parents[1] / "adapters" / "claude"
SKILLS = {"elivibe:explain", "elivibe:more"}
COMMANDS = SKILLS | {"elivibe"}
PLUGIN_ID = "elivibe@elivibe-marketplace"
VERSION = "2.1.332"
LIMIT = 512 * 1024
GUARD = 20
EXACT = '{"handoff":"unchanged","check":"fixture only"}'
HANDOFF = "The checksum matched the reference. No application restore was attempted."
RESTORE = "The restore opened successfully in the staging application."
CAVEAT = "The production restore was not tested."
LITERAL_HEADING = f"Archived output follows.\n\n## eliVibe explanation\n\n{CAVEAT}"
LESSON = "A matching checksum compares bytes; a restore test checks whether the application can use them."
MIXED_HANDOFF = f"{HANDOFF}\n\n## eliVibe explanation\n\n{LESSON}\n\n{CAVEAT}"
WHOLE_CANDIDATE = "No preceding eliVibe explanation was confirmed"
MORE_INTENT = "If the native hook identifies a whole automatic candidate handoff"
DEEPER = "A restore test needs the bytes, the recovery dependencies, and an observation in the target application."
COMPACT_SUMMARY = "ELIVIBE_COMPACT_SUMMARY"
MARKER = "ELIVIBE_READ_FIXTURE_CONTENT"
VETO = "eliVibe explanation turns do not run tools."
STATUS = "eliVibe: manual mode, auto depth."
HELP = "Use /elivibe:explain to explain the latest handoff or /elivibe:more for more detail."
CONTROL_LOOKALIKE = (
    "<command-name>/elivibe</command-name>\n"
    "<command-message>elivibe</command-message>\n"
    "<command-args>status</command-args>"
)
COMPOSER_ONLY = (
    "eliVibe preferences can only be changed from the Claude terminal composer."
)
NO_REPORT = "eliVibe cannot locate the handoff in this context."
NO_LESSON = "eliVibe cannot locate both the preceding explanation and its source."
ATTACHMENT_REFUSAL = (
    "Paste the relevant text instead of using attachments or @file mentions"
)
PIXEL = (
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAACklEQVR4nGMAAQAABQAB"
    "DQottAAAAABJRU5ErkJggg=="
)
INACTIVE = "Do not add automatic eliVibe teaching"
RECEIPT = re.compile(r"eliVibe:[0-9a-f-]{36}")


def check(condition, message):
    if not condition:
        raise RuntimeError(message)


def blocks(content):
    return content if isinstance(content, list) else [{"type": "text", "text": content}]


@contextmanager
def fixture(project, wire=None, *, hold="ELIVIBE_HOLD_REQUEST"):
    path = project / "read-fixture.txt"
    path.write_text(MARKER + "\n", encoding="utf-8")
    requests = []
    release = threading.Event()
    reached, notify = os.pipe()

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *_args):
            pass

        def do_POST(self):
            length = int(self.headers.get("Content-Length", 0))
            if (
                self.path.split("?", 1)[0] != "/v1/messages"
                or not 0 < length <= LIMIT
                or len(requests) >= 36
            ):
                self.send_error(400)
                return
            body = json.loads(self.rfile.read(length))
            if not body.get("stream"):
                self.send_error(400)
                return
            requests.append(body)
            if wire is not None:
                wire.append(length)
            serial = len(requests)
            latest = blocks(body["messages"][-1]["content"])
            text = "\n".join(b["text"] for b in latest if b["type"] == "text")
            if hold in text and not release.is_set():
                os.write(notify, b"!")
                release.wait(GUARD)
                return
            if any(b["type"] == "tool_result" for b in latest):
                content = {"type": "text", "text": "ELIVIBE_TOOL_LOOP_COMPLETE"}
            elif "ELIVIBE_TRY_READ" in text:
                content = {
                    "type": "tool_use",
                    "id": f"toolu_fixture_{serial}",
                    "name": "Read",
                    "input": {"file_path": str(path)},
                }
            elif "ELIVIBE_EXACT_REPORT" in text:
                content = {"type": "text", "text": EXACT}
            elif "ELIVIBE_TECHNICAL_HANDOFF" in text:
                content = {"type": "text", "text": HANDOFF}
            elif "ELIVIBE_RESTORE_REPORT" in text:
                content = {"type": "text", "text": RESTORE}
            elif "ELIVIBE_LITERAL_HEADING" in text:
                content = {"type": "text", "text": LITERAL_HEADING}
            elif "ELIVIBE_MIXED_HANDOFF" in text:
                content = {"type": "text", "text": MIXED_HANDOFF}
            elif WHOLE_CANDIDATE in text or "Deepen assistant message" in text:
                content = {"type": "text", "text": DEEPER}
            elif "In this explicit eliVibe explanation" in text:
                content = {"type": "text", "text": LESSON}
            elif "ELIVIBE_SDK_ATTACHMENT" in text:
                content = {"type": "text", "text": "ELIVIBE_ORDINARY_REPLY"}
            elif "summar" in text.lower():
                content = {
                    "type": "text",
                    "text": f"<summary>{COMPACT_SUMMARY}</summary>",
                }
            else:
                content = {"type": "text", "text": "ELIVIBE_ORDINARY_REPLY"}
            tool = content["type"] == "tool_use"
            message = {
                "type": "message",
                "id": f"msg_fixture_{serial}",
                "role": "assistant",
                "model": body["model"],
                "content": [],
                "stop_reason": None,
                "stop_sequence": None,
                "usage": {"input_tokens": 12, "output_tokens": 1},
            }
            stop = "tool_use" if tool else "end_turn"
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.end_headers()

            def event(kind, **data):
                payload = json.dumps({"type": kind, **data})
                self.wfile.write(f"event: {kind}\ndata: {payload}\n\n".encode())

            event("message_start", message=message)
            start = {**content, "input": {}} if tool else {**content, "text": ""}
            delta = (
                {
                    "type": "input_json_delta",
                    "partial_json": json.dumps(content["input"]),
                }
                if tool
                else {"type": "text_delta", "text": content["text"]}
            )
            event("content_block_start", index=0, content_block=start)
            event("content_block_delta", index=0, delta=delta)
            event("content_block_stop", index=0)
            event(
                "message_delta",
                delta={"stop_reason": stop, "stop_sequence": None},
                usage={"output_tokens": 4},
            )
            event("message_stop")

    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            yield server.server_port, requests, reached, release
        finally:
            release.set()
            server.shutdown()
            thread.join()
            os.close(notify)
            os.close(reached)


class Stream:
    def __init__(self, process):
        self.process = process
        self.buffer = bytearray()
        self.total = 0
        self.diagnostic = b""
        self.session = None

    def send(self, **row):
        self.process.stdin.write((json.dumps(row) + "\n").encode())
        self.process.stdin.flush()

    def control(self, method):
        self.send(
            type="control_request", request_id=method, request={"subtype": method}
        )

    def prompt(self, content):
        self.send(
            type="user",
            uuid=str(uuid.uuid4()),
            message={"role": "user", "content": content},
            parent_tool_use_id=None,
        )

    def receive(self, predicate, label, reached=None):
        deadline = time.monotonic() + GUARD
        fd = self.process.stdout.fileno()
        while True:
            while (end := self.buffer.find(b"\n")) != -1:
                line = bytes(self.buffer[:end])
                del self.buffer[: end + 1]
                if not line.startswith(b"{"):
                    if line:
                        self.diagnostic = line[-400:]
                    continue
                event = json.loads(line)
                if sid := event.get("session_id"):
                    uuid.UUID(sid)
                    check(
                        self.session in (None, sid), f"session changed during {label}"
                    )
                    self.session = sid
                if predicate(event):
                    return event
            fds = [fd] if reached is None else [fd, reached]
            ready, _, _ = select.select(
                fds, [], [], max(0, deadline - time.monotonic())
            )
            check(
                ready,
                f"no {label} before hang guard (last diagnostic: {self.diagnostic!r})",
            )
            if reached is not None and reached in ready:
                check(
                    os.read(reached, 1) == b"!",
                    "fixture did not enter the held request",
                )
                return None
            chunk = os.read(fd, 8192)
            check(
                chunk,
                f"Claude closed its output before {label} (last diagnostic: {self.diagnostic!r})",
            )
            self.total += len(chunk)
            check(self.total <= LIMIT, "Claude output exceeded the fixture cap")
            self.buffer.extend(chunk)

    def acknowledgement(self, method):
        event = self.receive(
            lambda e: (
                e["type"] == "control_response"
                and e["response"]["request_id"] == method
            ),
            f"{method} acknowledgement",
        )
        response = event["response"]
        check(response["subtype"] == "success", f"Claude rejected SDK {method}")
        return response.get("response", {})

    def result(self):
        return self.receive(lambda e: e["type"] == "result", "SDK result")


@contextmanager
def sdk(command, project, env, session=None, *, expected=COMMANDS):
    args = command + [
        "-p",
        "--verbose",
        "--input-format",
        "stream-json",
        "--output-format",
        "stream-json",
        "--replay-user-messages",
    ]
    if session:
        args += ["--resume", session]
    with subprocess.Popen(
        args,
        cwd=project,
        env=env,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        start_new_session=True,
    ) as process:
        stream = Stream(process)
        try:
            stream.control("initialize")
            response = stream.acknowledgement("initialize")
            names = [c["name"] for c in response["commands"]]
            check(
                {name for name in names if name in COMMANDS} == expected
                and sum(name in COMMANDS for name in names) == len(expected),
                f"candidate command discovery disagrees with the enabled scope: expected {sorted(expected)}",
            )
            yield stream
            process.stdin.close()
            check(
                process.wait(timeout=GUARD) == 0,
                "Claude SDK process did not exit successfully",
            )
        finally:
            if process.poll() is None:
                os.killpg(process.pid, signal.SIGKILL)
                process.wait(timeout=GUARD)


def turn(stream, requests, prompt, expected, calls):
    before = len(requests)
    stream.prompt(prompt)
    result = stream.result()
    content = result.get("result", "")
    check(
        result["subtype"] == "success" and expected in content,
        f"unexpected {prompt!r} result: {content[:300]!r}",
    )
    check(
        len(requests) == before + calls,
        f"{prompt!r} sent {len(requests) - before} requests instead of {calls}",
    )
    if not calls:
        check(
            result["duration_api_ms"] == 0 and result["num_turns"] == 0,
            f"{prompt!r} was not local",
        )
    return result, requests[before:]


def tool_loop(stream, requests, prompt, *, denied):
    _, (start, followup) = turn(
        stream, requests, prompt, "ELIVIBE_TOOL_LOOP_COMPLETE", 2
    )
    check(
        "Read" in {tool["name"] for tool in start["tools"]},
        "native Read was unavailable",
    )
    if denied:
        start_messages = json.dumps(start["messages"])
        check(
            "In this explicit eliVibe explanation" in start_messages
            and "self-contained question" in start_messages,
            "candidate did not bind the explicit policy",
        )
    results = [
        b
        for b in blocks(followup["messages"][-1]["content"])
        if b["type"] == "tool_result"
    ]
    check(len(results) == 1, "expected one native Read result")
    result = results[0]
    payload = json.dumps(result["content"])
    if denied:
        check(
            result.get("is_error") is True
            and VETO in payload
            and MARKER not in payload,
            "candidate did not veto native Read",
        )
    else:
        check(
            not result.get("is_error") and MARKER in payload and VETO not in payload,
            "ordinary native Read did not succeed",
        )


def interrupt_request(stream, requests, prompt, reached, release):
    before = len(requests)
    stream.prompt(prompt)
    barrier = stream.receive(lambda e: e["type"] == "result", "held request", reached)
    check(
        barrier is None and len(requests) == before + 1,
        "turn did not reach the interruption barrier",
    )
    stream.control("interrupt")
    stream.acknowledgement("interrupt")
    result = stream.result()
    check(
        result["is_error"] and result["subtype"] == "error_during_execution",
        "turn did not end as interrupted",
    )
    release.set()


def compaction(stream, requests, store_dir):
    turn(stream, requests, "Deliver the ELIVIBE_TECHNICAL_HANDOFF.", HANDOFF, 1)
    _, (request,) = turn(stream, requests, "/elivibe:explain", LESSON, 1)
    check(
        "source is assistant message 1" in json.dumps(request["messages"][-1]),
        "pre-compaction explanation did not bind the handoff",
    )
    # A queued local result drains the preceding answer's completion hook before store reads.
    turn(stream, requests, "/elivibe status", STATUS, 0)
    (store_file,) = store_dir.glob("elivibe_*.json")
    key = f"handoff:{stream.session}"
    before_help = json.loads(store_file.read_text())[key]
    source = before_help["report"]["id"]
    check(
        source == before_help["lesson"]["source"]["id"]
        and before_help["tail"] == before_help["lesson"]["interpretation"]
        and source != before_help["tail"],
        "compaction fixture did not start with a distinct source and interpretation",
    )
    turn(stream, requests, "/elivibe help", HELP, 0)
    after_help = json.loads(store_file.read_text())[key]
    check(
        all(
            after_help[field] == before_help[field]
            for field in ("report", "lesson", "tail")
        ),
        "display-only controls changed the compaction fixture's pair",
    )
    check_more(stream, requests)
    turn(stream, requests, "/elivibe status", STATUS, 0)
    values = json.loads(store_file.read_text())
    saved = values[key]
    proof_key = f"handoff-controls:{stream.session}"
    proof = values[proof_key]
    lesson = saved["lesson"]["interpretation"]
    check(
        saved["report"]["id"] == saved["lesson"]["source"]["id"] == source
        and saved["tail"] == lesson != before_help["tail"],
        "pair was not valid after controls and before compaction",
    )

    before = len(requests)
    stream.prompt("/compact")
    boundary = stream.receive(
        lambda e: e["type"] == "system" and e.get("subtype") == "compact_boundary",
        "native compact boundary",
    )
    result = stream.result()
    metadata = boundary["compact_metadata"]
    preserved = metadata["preserved_messages"]["all_uuids"]
    check(
        result["subtype"] == "success"
        and len(requests) == before + 1
        and metadata["trigger"] == "manual"
        and source not in preserved
        and lesson in preserved,
        "manual compaction did not omit the source and retain the interpretation",
    )
    (transcript,) = store_dir.parents[1].glob(f"projects/*/{stream.session}.jsonl")
    rows = [json.loads(line) for line in transcript.read_text().splitlines()]
    answer = next(i for i, row in enumerate(rows) if row.get("uuid") == lesson)
    local = next(
        row
        for row in rows[answer + 1 :]
        if row.get("type") == "system" and row.get("subtype") == "local_command"
    )
    visible = next(row for row in rows if row.get("uuid") == local["parentUuid"])
    control_id = visible["uuid"]
    stamp = hashlib.sha256(json.dumps([control_id]).encode()).hexdigest()
    check(
        visible["type"] == "user"
        and not visible.get("isMeta")
        and control_id in preserved
        and proof == {"tail": lesson, "end": control_id, "stamp": stamp},
        "trailing pre-compact status was not durably bound to the new interpretation",
    )
    after_compact = json.loads(store_file.read_text())
    check(
        after_compact[key] == saved and after_compact[proof_key] == proof,
        "compaction changed the stored pair or its control proof",
    )
    turn(stream, requests, "/elivibe:more", "Prompt dropped by a hook: " + NO_LESSON, 0)
    turn(
        stream,
        requests,
        "/elivibe:explain",
        "Prompt dropped by a hook: " + NO_REPORT,
        0,
    )
    before = len(requests)
    tool_loop(stream, requests, "ELIVIBE_TRY_READ after compact", denied=False)
    messages = json.dumps(requests[before]["messages"])
    check(
        COMPACT_SUMMARY in messages and HANDOFF not in messages and DEEPER in messages,
        "post-compaction request did not use the summary and retained interpretation",
    )
    print(
        f"      Native compact boundary: source omitted, interpretation among {len(preserved)} retained IDs."
    )


def check_local_not_in_history(request):
    messages = json.dumps(request["messages"])
    for local in (
        STATUS,
        HELP,
        COMPOSER_ONLY,
        NO_REPORT,
        NO_LESSON,
        "eliVibe Light teaching policy",
        "eliVibe Full teaching policy",
    ):
        check(
            local not in messages,
            f"display-only output or inactive teaching replayed into the endpoint: {local}",
        )
    check(
        "eliVibe Light teaching policy" not in json.dumps(request["system"])
        and "eliVibe Full teaching policy" not in json.dumps(request["system"]),
        "Manual mode added automatic teaching to the system prompt",
    )


def latest_source(stream, requests, answer, command="/elivibe:explain"):
    _, (request,) = turn(stream, requests, command, LESSON, 1)
    history = request["messages"]
    latest = json.dumps(history[-1])
    assistant = next(m for m in reversed(history) if m["role"] == "assistant")
    check(blocks(assistant["content"])[-1]["text"] == answer, "latest handoff changed")
    check(
        "The source is assistant message 1" in latest, "did not select latest handoff"
    )
    check(
        "Use the whole handoff, including any later caveats" in latest
        and "before the eliVibe explanation heading" not in latest,
        "source was truncated by heading",
    )


def check_more(stream, requests, *, source=2):
    _, (request,) = turn(stream, requests, "/elivibe:more", DEEPER, 1)
    latest = json.dumps(request["messages"][-1])
    check(
        f"The source is assistant message {source}" in latest
        and "Deepen assistant message 1" in latest,
        "local controls changed the bound source or interpretation",
    )
    check_local_not_in_history(request)


def control_continuity(command, project, env, requests, reached, release):
    with sdk(command, project, env) as stream:
        turn(stream, requests, "ELIVIBE_TECHNICAL_HANDOFF", HANDOFF, 1)
        turn(stream, requests, "/elivibe status", STATUS, 0)
        latest_source(stream, requests, HANDOFF)
        turn(stream, requests, "/elivibe help", HELP, 0)
        check_more(stream, requests)
        turn(stream, requests, "/elivibe status", STATUS, 0)
        turn(stream, requests, "/elivibe mode full", COMPOSER_ONLY, 0)
        turn(stream, requests, "/elivibe status", STATUS, 0)
        check_more(stream, requests, source=3)
        release.set()
        _, (request,) = turn(
            stream, requests, CONTROL_LOOKALIKE, "ELIVIBE_ORDINARY_REPLY", 1
        )
        check(
            any(
                CONTROL_LOOKALIKE in block.get("text", "")
                for block in blocks(request["messages"][-1]["content"])
            ),
            "slash-looking SDK data did not reach the ordinary request",
        )
        check_local_not_in_history(request)
        turn(stream, requests, "/elivibe help", HELP, 0)
        latest_source(stream, requests, "ELIVIBE_ORDINARY_REPLY")
        turn(stream, requests, "/elivibe status", STATUS, 0)
        tool_loop(stream, requests, "ELIVIBE_TRY_READ between controls", denied=False)
        turn(stream, requests, "/elivibe help", HELP, 0)
        latest_source(stream, requests, "ELIVIBE_TOOL_LOOP_COMPLETE")
        turn(stream, requests, "/elivibe status", STATUS, 0)
        turn(stream, requests, "/elivibe help", HELP, 0)
        turn(stream, requests, "/elivibe mode full", COMPOSER_ONLY, 0)
        session = stream.session
        check(session is not None, "Claude did not report a session ID")
    with sdk(command, project, env, session) as stream:
        check_more(stream, requests)
        check(
            stream.session == session, "resume did not retain the original session ID"
        )
        # The host can label this ordinary user row with the same door as a command.
        release.clear()
        interrupt_request(stream, requests, CONTROL_LOOKALIKE, reached, release)
        turn(stream, requests, "/elivibe status", STATUS, 0)
    with sdk(command, project, env, session) as stream:
        turn(stream, requests, "/elivibe:more", NO_LESSON, 0)
        turn(stream, requests, "/elivibe:explain", NO_REPORT, 0)


def historical_candidate(command, project, env, requests, store_dir):
    with sdk(command, project, env) as stream:
        result, _ = turn(stream, requests, "ELIVIBE_MIXED_HANDOFF", MIXED_HANDOFF, 1)
        check(result["result"] == MIXED_HANDOFF, "candidate handoff changed")
        session = stream.session
    # Seed only disposable fixture state: SDK origin cannot authorize Light/Full.
    # Exercise the native resume/deepen path without claiming a composer activation.
    (store_file,) = store_dir.glob("elivibe_*.json")
    store = json.loads(store_file.read_text(encoding="utf-8"))
    record = store[f"handoff:{session}"]
    record["lesson"] = {"candidate": record["report"]["id"]}
    store_file.write_text(json.dumps(store), encoding="utf-8")
    with sdk(command, project, env, session) as stream:
        _, (request,) = turn(stream, requests, "/elivibe:more", DEEPER, 1)
    latest = json.dumps(request["messages"][-1])
    assistant = next(
        m for m in reversed(request["messages"]) if m["role"] == "assistant"
    )
    check(
        blocks(assistant["content"])[-1]["text"] == MIXED_HANDOFF,
        "candidate lost caveat",
    )
    check(
        WHOLE_CANDIDATE in latest
        and MORE_INTENT in latest
        and "The source is assistant message 1" in latest
        and "Deepen assistant message" not in latest,
        "candidate was not deepened as one uncertain handoff",
    )


def ordinary_cost(command, project, env, *, enabled):
    wire = []
    with (
        fixture(project, wire) as (port, requests, _, _),
        sdk(
            command,
            project,
            {**env, "ANTHROPIC_BASE_URL": f"http://127.0.0.1:{port}"},
            expected=COMMANDS if enabled else set(),
        ) as stream,
    ):
        turn(stream, requests, "Deliver the ELIVIBE_TECHNICAL_HANDOFF.", HANDOFF, 1)
        turn(stream, requests, "Return only JSON. ELIVIBE_EXACT_REPORT", EXACT, 1)
        turn(stream, requests, "Continue normally.", "ELIVIBE_ORDINARY_REPLY", 1)
        session = stream.session
    result = []
    for size, request in zip(wire, requests, strict=True):
        entries = [request["system"], *(m["content"] for m in request["messages"])]
        text = "\n".join(
            b["text"] for entry in entries for b in blocks(entry) if b["type"] == "text"
        )
        result.append(
            [size, len(text.encode()), len(RECEIPT.findall(text)), text.count(INACTIVE)]
        )
    files = list(Path(env["CLAUDE_CONFIG_DIR"]).glob(f"projects/*/{session}.jsonl"))
    retained = None
    if len(files) == 1:
        text = files[0].read_text(encoding="utf-8")
        retained = [len(RECEIPT.findall(text)), text.count(INACTIVE)]
    return result, retained


def plugin_cli(binary, project, env, *args):
    subprocess.run(
        [binary, "plugin", *args, "--scope", "local"],
        cwd=project,
        env=env,
        timeout=GUARD,
        check=True,
    )


def probe(binary, root):
    for directory in ("home", "cfg", "tmp", "project"):
        (root / directory).mkdir()
    project = root / "project"
    env = {
        "PATH": os.defpath,
        "HOME": str(root / "home"),
        "CLAUDE_CONFIG_DIR": str(root / "cfg"),
        "XDG_CONFIG_HOME": str(root / "cfg"),
        "XDG_CACHE_HOME": str(root / "tmp"),
        "XDG_DATA_HOME": str(root / "home"),
        "XDG_STATE_HOME": str(root / "home"),
        "TMPDIR": str(root / "tmp"),
        "LANG": "C.UTF-8",
        "DISABLE_AUTOUPDATER": "1",
        "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1",
        "ANTHROPIC_API_KEY": "sk-ant-fixture-only",
    }
    version = subprocess.run(
        [binary, "--version"],
        cwd=project,
        env=env,
        capture_output=True,
        text=True,
        timeout=GUARD,
        check=True,
    )
    if version.stdout.split(maxsplit=1)[:1] != [VERSION]:
        print(f"SKIP: Claude Code {VERSION} required; found {version.stdout.strip()}")
        return 77

    subprocess.run(
        [binary, "plugin", "validate", str(PLUGIN), "--strict"],
        cwd=project,
        env=env,
        timeout=GUARD,
        check=True,
    )
    plugin_cli(binary, project, env, "marketplace", "add", str(PLUGIN.parents[1]))
    unrelated = project / "unrelated.txt"
    unrelated.write_text("Do not edit this consumer file.\n")
    resource.setrlimit(resource.RLIMIT_FSIZE, (4 * LIMIT, 4 * LIMIT))
    command = [
        binary,
        "--strict-mcp-config",
        "--model",
        "claude-sonnet-4-6",
        "--permission-mode",
        "dontAsk",
        "--allowedTools",
        "Read",
    ]
    baseline, retained_baseline = ordinary_cost(command, project, env, enabled=False)
    plugin_cli(binary, project, env, "install", PLUGIN_ID)
    enabled, retained_enabled = ordinary_cost(command, project, env, enabled=True)
    with fixture(project, hold=CONTROL_LOOKALIKE) as (
        port,
        control_requests,
        reached,
        release,
    ):
        env["ANTHROPIC_BASE_URL"] = f"http://127.0.0.1:{port}"
        control_continuity(command, project, env, control_requests, reached, release)
        check(
            len(control_requests) == 11, "unexpected control continuity request count"
        )
    with fixture(project) as (port, requests, reached, release):
        env["ANTHROPIC_BASE_URL"] = f"http://127.0.0.1:{port}"
        with sdk(command, project, env) as stream:
            turn(stream, requests, "/elivibe status", STATUS, 0)
            turn(stream, requests, "/elivibe help", HELP, 0)
            turn(stream, requests, "/elivibe mode full", COMPOSER_ONLY, 0)
            turn(stream, requests, "/elivibe depth detailed", COMPOSER_ONLY, 0)
            turn(stream, requests, "/elivibe settings", COMPOSER_ONLY, 0)
            turn(stream, requests, "/elivibe status", STATUS, 0)
            turn(
                stream,
                requests,
                "/elivibe:explain",
                "Prompt dropped by a hook: " + NO_REPORT,
                0,
            )
            turn(
                stream,
                requests,
                "/elivibe:more",
                "Prompt dropped by a hook: " + NO_LESSON,
                0,
            )
            turn(
                stream,
                requests,
                "/elivibe:explain @read-fixture.txt",
                ATTACHMENT_REFUSAL,
                0,
            )

            tool_loop(
                stream,
                requests,
                "/elivibe:explain What is a cache? ELIVIBE_TRY_READ",
                denied=True,
            )
            tool_loop(stream, requests, "ELIVIBE_TRY_READ ordinary read", denied=False)
            result, (request,) = turn(
                stream, requests, "Return only JSON. ELIVIBE_EXACT_REPORT", EXACT, 1
            )
            check(result["result"] == EXACT, "the exact ordinary report changed")
            check_local_not_in_history(request)
            turn(
                stream,
                requests,
                "/elivibe:more",
                "Prompt dropped by a hook: " + NO_LESSON,
                0,
            )
            latest_source(stream, requests, EXACT)
            turn(
                stream,
                requests,
                "Deliver ELIVIBE_RESTORE_REPORT. No eliVibe.",
                RESTORE,
                1,
            )
            latest_source(stream, requests, RESTORE)

            turn(stream, requests, "Deliver the ELIVIBE_TECHNICAL_HANDOFF.", HANDOFF, 1)
            _, (request,) = turn(stream, requests, "/elivibe:explain", LESSON, 1)
            check(
                "source is assistant message 1" in json.dumps(request["messages"][-1]),
                "bare explain did not bind the preceding handoff",
            )
            turn(
                stream,
                requests,
                "What check is still missing?",
                "ELIVIBE_ORDINARY_REPLY",
                1,
            )
            _, (request,) = turn(stream, requests, "/elivibe:more", DEEPER, 1)
            latest = json.dumps(request["messages"][-1])
            check(
                "source is assistant message 3" in latest
                and "Deepen assistant message 2" in latest,
                "more lost its original source across the ordinary follow-up",
            )
            check(
                HANDOFF in json.dumps(request["messages"])
                and LESSON in json.dumps(request["messages"]),
                "source or explanation changed or disappeared before deepening",
            )

            interrupt_request(
                stream,
                requests,
                "/elivibe:explain What is a cache? ELIVIBE_HOLD_REQUEST",
                reached,
                release,
            )
            tool_loop(
                stream, requests, "ELIVIBE_TRY_READ after interrupt", denied=False
            )
            turn(stream, requests, "/elivibe status", STATUS, 0)
            session = stream.session
            check(session is not None, "Claude did not report a session ID")

        with sdk(command, project, env, session) as stream:
            turn(stream, requests, "/elivibe status", STATUS, 0)
            _, (request,) = turn(
                stream,
                requests,
                "Continue normally with a short fixture reply.",
                "ELIVIBE_ORDINARY_REPLY",
                1,
            )
            check(
                stream.session == session,
                "resume did not retain the original session ID",
            )
            check_local_not_in_history(request)
            answers = [
                block["text"]
                for message in request["messages"]
                if message["role"] == "assistant"
                for block in blocks(message["content"])
                if block["type"] == "text"
            ]
            check(
                answers.count(EXACT) == 1,
                "resume did not preserve the byte-exact ordinary report once",
            )
        with sdk([*command, "--fork-session"], project, env, session) as stream:
            turn(stream, requests, "/elivibe:explain", NO_REPORT, 0)
            turn(stream, requests, "/elivibe:more", NO_LESSON, 0)
            _, (paste,) = turn(
                stream, requests, f"/elivibe:explain Handoff: {CAVEAT}", LESSON, 1
            )
            policy = json.dumps(paste["messages"][-1])
            check(
                CAVEAT in policy
                and "No handoff was identified" in policy
                and "The source is assistant message" not in policy,
                "plain text after fork did not remain user-supplied context",
            )
            turn(stream, requests, "/elivibe:more", NO_LESSON, 0)
            _, (request,) = turn(
                stream,
                requests,
                "Continue with a separate fixture task.",
                "ELIVIBE_ORDINARY_REPLY",
                1,
            )
            check(stream.session != session, "native fork reused the parent session ID")
            inherited = {
                block["text"]
                for message in request["messages"]
                if message["role"] == "assistant"
                for block in blocks(message["content"])
                if block["type"] == "text"
            }
            check(
                {EXACT, LESSON} <= inherited,
                "fork fixture did not retain the original report and explanation",
            )
            check(
                "Do not add automatic eliVibe teaching on this turn"
                in json.dumps(request["messages"][-1]),
                "fork did not explicitly treat previous automatic guidance as historical",
            )
        with sdk(command, project, env) as stream:
            compaction(stream, requests, root / "cfg" / "plugins" / "store")
        with sdk(command, project, env) as stream:
            result, _ = turn(
                stream, requests, "ELIVIBE_LITERAL_HEADING", LITERAL_HEADING, 1
            )
            check(
                result["result"] == LITERAL_HEADING, "literal heading or caveat changed"
            )
            turn(stream, requests, "/elivibe:more", NO_LESSON, 0)
            latest_source(stream, requests, LITERAL_HEADING)
        with sdk(command, project, env) as stream:
            result, _ = turn(
                stream, requests, "ELIVIBE_MIXED_HANDOFF", MIXED_HANDOFF, 1
            )
            check(result["result"] == MIXED_HANDOFF, "mixed heading or caveat changed")
            turn(stream, requests, "/elivibe:more", NO_LESSON, 0)
            latest_source(
                stream,
                requests,
                MIXED_HANDOFF,
                "/elivibe:explain --handoff What is missing?",
            )
            _, (request,) = turn(stream, requests, "/elivibe:more", DEEPER, 1)
            latest = json.dumps(request["messages"][-1])
            check(
                "The source is assistant message 2" in latest
                and "Deepen assistant message 1" in latest,
                "more did not bind distinct explicitly admitted lesson and source",
            )
            check(
                MORE_INTENT in latest,
                "generated native more action is missing whole-candidate semantics",
            )
            _, (request,) = turn(
                stream, requests, f"/elivibe:explain source: {CAVEAT}", LESSON, 1
            )
            latest = json.dumps(request["messages"][-1])
            check(
                "Use only the source pasted after source:" in latest
                and "The source is assistant message" not in latest,
                "pasted source did not override the current handoff",
            )
            turn(stream, requests, "/elivibe:more", NO_LESSON, 0)
        historical_candidate(
            command, project, env, requests, root / "cfg" / "plugins" / "store"
        )
        with sdk(command, project, env) as stream:
            _, (request,) = turn(
                stream,
                requests,
                [
                    {"type": "text", "text": "/elivibe:explain ELIVIBE_SDK_ATTACHMENT"},
                    {
                        "type": "image",
                        "source": {
                            "type": "base64",
                            "media_type": "image/png",
                            "data": PIXEL,
                        },
                    },
                ],
                "ELIVIBE_ORDINARY_REPLY",
                1,
            )
            current = blocks(request["messages"][-1]["content"])
            check(
                any(b["type"] == "image" for b in current)
                and "In this explicit eliVibe explanation" not in json.dumps(current),
                "host SDK content blocks did not remain an ordinary multimodal prompt",
            )
        with sdk(command, root / "tmp", env, expected=set()):
            pass
        with sdk(
            [*command, "--settings", '{"disableAllHooks":true}'],
            project,
            env,
            expected=SKILLS,
        ):
            pass
        plugin_cli(binary, project, env, "disable", PLUGIN_ID)
        with sdk(command, project, env, expected=set()):
            pass
        plugin_cli(binary, project, env, "enable", PLUGIN_ID)
        with sdk(command, project, env) as stream:
            turn(stream, requests, "/elivibe status", STATUS, 0)
        plugin_cli(binary, project, env, "uninstall", PLUGIN_ID)
        with sdk(command, project, env, expected=set()):
            pass
        check(
            unrelated.read_text() == "Do not edit this consumer file.\n",
            "consumer file changed",
        )
        check(len(requests) == 33, "unexpected total loopback message requests")

    print(
        "PAIRED ordinary wire/text bytes, replayed receipt/inactive counts (not tokens):"
    )
    print("  unmodified:", baseline, "enabled:", enabled)
    print(
        "  retained transcript receipt/inactive counts:",
        retained_baseline,
        retained_enabled,
    )

    print(
        "PASS: status preserved a report; help preserved an explicit pair; refused SDK mode "
        "and multiple controls preserved a same-ID resumed pair; slash-looking data and Read stayed ordinary. "
        "An interrupted slash-looking input did not revive a stale pair on resume."
    )
    print(
        "PASS: Claude Code SDK candidate admission, zero-call local controls, SDK mutation refusal, "
        "missing-source and @mention drops, SDK attachment dispatch, exact/opt-out source selection, "
        "whole candidate and "
        "precise explain/more, scoped Read veto, interrupt recovery, same-ID resume, fork/paste "
        "isolation, native compaction, exact report retention, and no local output replay."
    )
    print(
        "PASS: local marketplace install, project isolation, disabled hooks, plugin disable/enable and removal."
    )
    total_requests = (
        len(baseline) + len(enabled) + len(control_requests) + len(requests)
    )
    print(
        f"      {total_requests} synthetic /v1/messages requests; no paid or hosted requests."
    )
    print(
        "NOT CHECKED: composer preferences, settings picker, Light/Full, or model-generated teaching quality."
    )
    print(
        "Fresh disposable PTY onboarding requires service access before workspace trust."
    )
    return 0


def main():
    if len(sys.argv) == 3 and sys.argv[1] == "--loopback":
        check(
            {name for _, name in socket.if_nameindex()} == {"lo"},
            "refusing to run outside a loopback-only namespace",
        )
        with tempfile.TemporaryDirectory(prefix="elivibe-native-claude-") as scratch:
            return probe(sys.argv[2], Path(scratch))

    check(len(sys.argv) == 1, "usage: python3 dev/native_claude.py")
    binary, unshare, ip = map(shutil.which, ("claude", "unshare", "ip"))
    if not all((binary, unshare, ip)):
        print("SKIP: claude, unshare, and ip must be installed and on PATH")
        return 77
    namespace = [unshare, "--user", "--map-root-user", "--net"]
    loopback = [ip, "link", "set", "lo", "up"]
    if subprocess.run(
        namespace + loopback, capture_output=True, timeout=GUARD, check=False
    ).returncode:
        print("SKIP: cannot create an isolated network namespace with loopback")
        return 77
    return subprocess.run(
        namespace
        + [
            "/bin/sh",
            "-c",
            '"$1" link set lo up && shift && exec "$@"',
            "_",
            ip,
            sys.executable,
            __file__,
            "--loopback",
            os.path.abspath(binary),
        ],
        timeout=180,
        check=False,
    ).returncode


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (RuntimeError, subprocess.SubprocessError, OSError) as error:
        sys.exit(f"FAIL: {error}")
