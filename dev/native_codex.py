# SPDX-License-Identifier: GPL-3.0-only
# Copyright (c) 2026 Tai Benvenuti

"""Check Codex 0.172.0 through native stdio RPC and a private loopback model."""

import argparse
import itertools
import json
import os
import queue
import re
import shlex
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import threading
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

VERSION = "0.172.0"
LIMIT = 128 * 1024
WAIT = 12
SYNTHETIC = "PARITY_SYNTHETIC_SKILL_BODY"
DENY = "PARITY_DENY_SAME_TURN"
STOP = "PARITY_LOCAL_STOP"
DISPLAY = "PARITY_LOCAL_DISPLAY"
LOCAL = "$parity:elivibe local-only"
CONTEXT = "$elivibe model-context"
CONTROL = "parity scope control"
METHOD = (
    "Treat the original report as the source, not as something to rewrite or reissue."
)
ACTION_GUIDANCE = {
    "explain": "An earlier eliVibe explanation is not a handoff.",
    "more": "If either message is unavailable or the pairing is ambiguous, ask for the missing context",
}
PROMPT_KEYS = {
    "cwd",
    "hook_event_name",
    "model",
    "permission_mode",
    "prompt",
    "session_id",
    "transcript_path",
    "turn_id",
}


def hook(root):
    data = json.loads(sys.stdin.buffer.read(LIMIT))
    event = data["hook_event_name"]
    for key in ("session_id", "turn_id"):
        assert re.fullmatch(r"[0-9a-f-]{36}", data[key]), key
    assert data["cwd"] == str(root / "project") and data["transcript_path"] is None
    stamp = root / f"{data['session_id']}_{data['turn_id']}"
    record = {"event": event, "turn": data["turn_id"], "keys": sorted(data)}
    if event == "UserPromptSubmit":
        prompt = record["prompt"] = data["prompt"]
        if prompt in (CONTEXT, CONTROL):
            stamp.touch()
        answer = (
            {"continue": False, "stopReason": STOP, "systemMessage": DISPLAY}
            if prompt == LOCAL
            else {
                "hookSpecificOutput": {
                    "hookEventName": event,
                    "additionalContext": "PARITY_CONTEXT_" + data["turn_id"],
                }
            }
        )
    else:
        assert event == "PreToolUse"
        record["tool"] = data["tool_name"]
        answer = (
            {
                "hookSpecificOutput": {
                    "hookEventName": event,
                    "permissionDecision": "deny",
                    "permissionDecisionReason": DENY,
                }
            }
            if stamp.exists()
            else {}
        )
    line = json.dumps(record) + "\n"
    with (root / "hook.jsonl").open("a", encoding="utf-8") as log:
        assert log.tell() + len(line) < LIMIT, "fixture log exceeded cap"
        log.write(line)
    print(json.dumps(answer))


class Model(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *_):
        pass

    def do_POST(self):
        self.connection.settimeout(WAIT)
        fixture = self.server
        try:
            assert self.path == "/v1/responses"
            assert self.headers.get("Authorization") in (None, "Bearer fixture")
            size = int(self.headers["Content-Length"])
            assert 0 < size <= 2 * 1024 * 1024 and len(fixture.requests) < 32
            body = json.loads(self.rfile.read(size))
            assert body["model"] == "gpt-5.4"
            inputs = body["input"]
            texts = [
                (item.get("role"), part["text"])
                for item in inputs
                for part in item.get("content", [])
                if isinstance(part.get("text"), str)
            ]
            outputs = [
                str(item["output"])
                for item in inputs
                if item.get("type") == "function_call_output"
            ]
            last = outputs[-1] if outputs else ""
            assert sum(len(text) for _, text in texts) < LIMIT and len(last) < LIMIT
            fixture.requests.append((texts, last))
            index = len(fixture.requests)
            pending = last.partition("Process running with session ID ")[2].split(
                "\n", 1
            )[0]
            if fixture.target and (not fixture.sent_tool or pending.isdecimal()):
                if fixture.sent_tool:
                    name, args = (
                        "write_stdin",
                        {"session_id": int(pending), "chars": ""},
                    )
                else:
                    name, args = (
                        "exec_command",
                        {
                            "cmd": "/usr/bin/touch " + shlex.quote(str(fixture.target)),
                            "workdir": str(fixture.target.parent),
                        },
                    )
                    fixture.sent_tool = True
                assert name in {tool.get("name") for tool in body["tools"]}
                item = {
                    "id": f"fc_{index}",
                    "type": "function_call",
                    "name": name,
                    "call_id": f"call_{index}",
                    "arguments": json.dumps(args),
                    "status": "completed",
                }
            else:
                item = {
                    "id": f"msg_{index}",
                    "type": "message",
                    "role": "assistant",
                    "status": "completed",
                    "content": [
                        {
                            "type": "output_text",
                            "text": fixture.reply,
                            "annotations": [],
                        }
                    ],
                }
            response = {"id": f"resp_{index}", "output": [item], "status": "completed"}
            events = (
                {"type": "response.created", "response": {"id": response["id"]}},
                {"type": "response.output_item.added", "output_index": 0, "item": item},
                {"type": "response.output_item.done", "output_index": 0, "item": item},
                {"type": "response.completed", "response": response},
            )
            payload = "".join(
                f"event: {e['type']}\ndata: {json.dumps(e)}\n\n" for e in events
            ).encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.send_header("Content-Length", str(len(payload)))
            self.send_header("Connection", "close")
            self.end_headers()
            self.wfile.write(payload)
        except AssertionError, KeyError, TypeError, ValueError, OSError:
            fixture.invalid_request = True
            self.send_error(400, "invalid fixture request")


class Rpc:
    def __init__(self, host, env, project):
        self.project = project
        self.child = subprocess.Popen(
            [host, "app-server", "--listen", "stdio://"],
            cwd=project,
            env=env,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
        )
        self.queue = queue.Queue(maxsize=64)
        self.ids = itertools.count(1)
        self.events = []
        self.reader = threading.Thread(target=self.read, daemon=True)
        self.reader.start()

    def read(self):
        try:
            while line := self.child.stdout.readline(LIMIT + 1):
                assert len(line) <= LIMIT, "RPC message exceeded cap"
                self.queue.put(json.loads(line), timeout=WAIT)
        except AssertionError, ValueError, OSError, queue.Full:
            pass
        try:
            self.queue.put(None, timeout=WAIT)
        except queue.Full:
            pass

    def send(self, method, **fields):
        self.child.stdin.write(
            json.dumps({"method": method, **fields}).encode() + b"\n"
        )
        self.child.stdin.flush()

    def receive(self):
        try:
            message = self.queue.get(timeout=WAIT)
        except queue.Empty:
            raise RuntimeError("timed out waiting for native RPC") from None
        assert message is not None, "native RPC closed or returned invalid JSON"
        if "method" in message:
            assert "id" not in message, (
                f"unexpected native request: {message['method']}"
            )
            assert len(self.events) < 512, "RPC event log exceeded cap"
            self.events.append(message)
        return message

    def call(self, method, **params):
        request = next(self.ids)
        self.send(method, id=request, params=params)
        while (message := self.receive()).get("id") != request:
            pass
        if "error" in message:
            raise RuntimeError(
                f"native {method} failed: RPC error {message['error'].get('code')}"
            )
        return message["result"]

    def start_thread(self):
        result = self.call(
            "thread/start",
            cwd=str(self.project),
            ephemeral=True,
            sandbox="workspace-write",
            approvalPolicy="never",
        )
        return result["thread"]["id"]

    def turn(self, thread, prompt, skill=None):
        items = (
            []
            if prompt is None
            else [{"type": "text", "text": prompt, "text_elements": []}]
        )
        if skill is not None:
            items.append(
                {"type": "skill", "name": skill["name"], "path": skill["path"]}
            )
        start = len(self.events)
        turn = self.call("turn/start", threadId=thread, input=items)["turn"]["id"]
        while True:
            for event in self.events[start:]:
                params = event["params"]
                if event["method"] == "turn/completed" and params["turn"]["id"] == turn:
                    assert (
                        params["threadId"] == thread
                        and params["turn"]["status"] == "completed"
                    ), "turn failed"
                    return turn, self.events[start:]
            self.receive()

    def inventory(self, method):
        entries = self.call(method, cwds=[str(self.project)])["data"]
        assert len(entries) == 1 and not entries[0]["errors"], (
            f"{method} inventory errors"
        )
        return entries[0]

    def close(self):
        if self.child.poll() is None:
            os.killpg(self.child.pid, signal.SIGTERM)
            try:
                self.child.wait(timeout=2)
            except subprocess.TimeoutExpired:
                os.killpg(self.child.pid, signal.SIGKILL)
                self.child.wait(timeout=2)
        self.child.stdin.close()
        self.child.stdout.close()


@contextmanager
def native(host, env, project):
    rpc = Rpc(host, env, project)
    try:
        result = rpc.call(
            "initialize",
            clientInfo={"name": "elivibe_fixture", "version": "0.1.0"},
            capabilities={"experimentalApi": True},
        )
        assert result["codexHome"] == env["CODEX_HOME"], (
            "native profile is not disposable"
        )
        rpc.send("initialized")
        yield rpc
    finally:
        rpc.close()


def put(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def profile(root, host, model):
    project = root / "project"
    project.mkdir(parents=True)
    env = {
        "HOME": str(root / "home"),
        "CODEX_HOME": str(root / "codex"),
        "XDG_CONFIG_HOME": str(root / "config"),
        "XDG_DATA_HOME": str(root / "data"),
        "XDG_CACHE_HOME": str(root / "cache"),
        "XDG_STATE_HOME": str(root / "state"),
        "XDG_RUNTIME_DIR": str(root / "runtime"),
        "TMPDIR": str(root / "tmp"),
        "PATH": f"{host.parent}:/usr/local/bin:/usr/bin:/bin",
        "SHELL": "/bin/bash",
        "LANG": "C.UTF-8",
        "PARITY_API_KEY": "fixture",
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_CONFIG_GLOBAL": "/dev/null",
    }
    for key in ("HOME", "XDG_RUNTIME_DIR", "TMPDIR"):
        Path(env[key]).mkdir(mode=0o700)
    put(
        Path(env["CODEX_HOME"]) / "config.toml",
        f"""\
model = "gpt-5.4"
model_provider = "parity"
check_for_update_on_startup = false
[model_providers.parity]
name = "Parity loopback"
base_url = "http://127.0.0.1:{model.server_port}/v1"
env_key = "PARITY_API_KEY"
wire_api = "responses"
supports_websockets = false
request_max_retries = 0
stream_max_retries = 0
""",
    )
    return env, project


def replies(events):
    return [
        e["params"]["item"]["text"]
        for e in events
        if e["method"] == "item/completed"
        and e["params"]["item"]["type"] == "agentMessage"
    ]


def check_hooks(host, root, env, project, model):
    market = root / "market"
    plugin = market / "plugin"
    put(
        market / ".agents/plugins/marketplace.json",
        json.dumps(
            {
                "name": "parity-market",
                "plugins": [
                    {
                        "name": "parity",
                        "source": {"source": "local", "path": "./plugin"},
                        "policy": {
                            "installation": "AVAILABLE",
                            "authentication": "ON_INSTALL",
                        },
                    }
                ],
            }
        ),
    )
    put(
        plugin / ".codex-plugin/plugin.json",
        json.dumps(
            {
                "name": "parity",
                "version": "0.0.1",
                "description": "Synthetic parity fixture",
                "skills": "./skills/",
                "hooks": "./hooks/hooks.json",
            }
        ),
    )
    put(
        plugin / "skills/elivibe/SKILL.md",
        f"---\nname: elivibe\ndescription: Synthetic probe\n---\n\n{SYNTHETIC}\n",
    )
    driver = root / "hook_driver.py"
    shutil.copyfile(__file__, driver)
    handler = {
        "type": "command",
        "timeout": 5,
        "command": shlex.join(
            [sys.executable, str(driver), "--fixture-hook", str(root)]
        ),
    }
    put(
        plugin / "hooks/hooks.json",
        json.dumps(
            {
                "hooks": {
                    "UserPromptSubmit": [{"hooks": [handler]}],
                    "PreToolUse": [{"matcher": ".*", "hooks": [handler]}],
                }
            }
        ),
    )
    with native(host, env, project) as rpc:
        installed = rpc.call("marketplace/add", source=str(market))
        assert installed["marketplaceName"] == "parity-market"
        catalog = Path(installed["installedRoot"]) / ".agents/plugins/marketplace.json"
        assert catalog.is_file() and catalog.resolve().is_relative_to(root)
        rpc.call("plugin/install", marketplacePath=str(catalog), pluginName="parity")
        hooks = rpc.inventory("hooks/list")["hooks"]
        assert {h["eventName"] for h in hooks} == {
            "userPromptSubmit",
            "preToolUse",
        } and len(hooks) == 2
        assert all(
            h["enabled"]
            and h["trustStatus"] == "untrusted"
            and h["source"] == "plugin"
            and h["pluginId"] == "parity@parity-market"
            for h in hooks
        )
        trust = {h["key"]: {"trusted_hash": h["currentHash"]} for h in hooks}
        assert len(trust) == 2 and all(v["trusted_hash"] for v in trust.values())
        result = rpc.call(
            "config/batchWrite",
            edits=[
                {
                    "keyPath": "hooks.state",
                    "value": trust,
                    "mergeStrategy": "upsert",
                }
            ],
            reloadUserConfig=True,
        )
        assert result["status"] == "ok"
        assert {
            h["key"]: h["trustStatus"] for h in rpc.inventory("hooks/list")["hooks"]
        } == dict.fromkeys(trust, "trusted")
        print(
            "Codex hook trust: hooks/list found two untrusted fixture hooks; config/batchWrite approved their exact hashes."
        )

        [skill] = [
            s
            for s in rpc.inventory("skills/list")["skills"]
            if s["name"] == "parity:elivibe"
        ]
        assert skill["enabled"] and Path(skill["path"]).resolve().is_relative_to(root)
        thread = prior = None
        for label, text, explicit, inject, tool in (
            ("structured-local", LOCAL, True, False, None),
            ("raw-local", LOCAL, False, False, None),
            (
                "nested-quoted",
                'Quote: "nested $elivibe local-only"',
                False,
                False,
                None,
            ),
            ("raw-namespaced", "$parity:elivibe model-inspect", False, True, None),
            ("nested-namespaced", f'Quote: "nested {LOCAL}"', False, True, None),
            ("structured-context-scope", CONTEXT, True, True, "blocked"),
            ("raw-context-scope", CONTEXT, False, False, "blocked"),
            ("scope-positive-control", CONTROL, False, False, "blocked"),
            ("ordinary-after", "ordinary subsequent tool", False, False, "completed"),
            ("structured-only", None, True, True, None),
        ):
            if label != "ordinary-after":
                thread = rpc.start_thread()
            marker = project / (label + ".marker")
            model.target, model.sent_tool = (marker if tool else None), False
            model.reply = "PARITY_FIXTURE_REPLY"
            start = len(model.requests)
            turn, events = rpc.turn(thread, text, skill if explicit else None)
            assert not model.invalid_request, label
            requests = model.requests[start:]
            completed = [
                e["params"]["run"] for e in events if e["method"] == "hook/completed"
            ]
            log = (root / "hook.jsonl").read_text(encoding="utf-8").splitlines()
            records = [r for line in log if (r := json.loads(line))["turn"] == turn]
            assert records[0] == {
                "event": "UserPromptSubmit",
                "turn": turn,
                "keys": sorted(PROMPT_KEYS),
                "prompt": text or "",
            }, label
            assert len(records) == (2 if tool else 1), label
            if text == LOCAL:
                assert not requests and not replies(events) and len(completed) == 1, (
                    label
                )
                assert completed[0]["status"] == "stopped" and completed[0][
                    "entries"
                ] == [
                    {"kind": "warning", "text": DISPLAY},
                    {"kind": "stop", "text": STOP},
                ], label
                assert not any(
                    e["method"] == "item/completed"
                    and e["params"]["item"]["type"] == "userMessage"
                    for e in events
                ), label
                continue
            assert completed[0]["status"] == "completed" and replies(events) == [
                model.reply
            ], label
            assert (
                len(requests) >= 2
                if tool == "completed"
                else len(requests) == (2 if tool else 1)
            ), label
            for texts, _ in requests:
                assert any("PARITY_CONTEXT_" + turn in value for _, value in texts), (
                    label
                )
                assert any(SYNTHETIC in value for _, value in texts) == inject, label
            if tool:
                assert (
                    records[-1]["tool"] == "Bash"
                    and completed[-1]["eventName"] == "preToolUse"
                ), label
                assert completed[-1]["status"] == tool, label
            if tool == "blocked":
                assert DENY in requests[-1][1] and not marker.exists(), label
            if label == "scope-positive-control":
                prior = turn
            if label == "ordinary-after":
                texts, first_output = requests[0]
                assert any("PARITY_CONTEXT_" + prior in value for _, value in texts), (
                    label
                )
                assert any(
                    CONTROL in value for role, value in texts if role == "user"
                ), label
                assert any(
                    model.reply in value for role, value in texts if role == "assistant"
                ), label
                assert (
                    DENY in first_output
                    and marker.is_file()
                    and "Process exited with code 0" in requests[-1][1]
                ), label
    print(
        "Codex invocation: structured and raw prompts were indistinguishable to the hook; embedded namespaced text loaded the skill, unlike unqualified text."
    )
    print(
        "Codex local stop: host returned completed with a stopped hook and warning, but no accepted user item, assistant reply, or model call."
    )
    print(
        "Codex turn scope: added context reached inference; PreToolUse blocked Bash, then Bash ran on the next turn while old context and denial stayed in history."
    )


def plugin_cli(host, env, project, *args):
    result = subprocess.run(
        [host, "plugin", *args],
        env=env,
        cwd=project,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        timeout=WAIT,
        check=False,
    )
    assert result.returncode == 0, (
        f"native plugin {' '.join(args[:2])} exited {result.returncode}"
    )


def elivibe_skills(discovered):
    return {
        s["name"]: s
        for s in discovered
        if s.get("pluginId") == "elivibe@elivibe"
        or s["name"] == "elivibe"
        or s["name"].startswith("elivibe:")
    }


def marketplace_turn(rpc, model, thread, prompt, reply, history, skill=None):
    model.reply = reply
    start = len(model.requests)
    _, events = rpc.turn(thread, prompt, skill)
    assert not model.invalid_request and replies(events) == [reply], prompt
    [(texts, tool_output)] = model.requests[start:]
    assert ("user", prompt) in texts and not tool_output, prompt
    assert [text for role, text in texts if role == "assistant"] == history, prompt
    assert all(
        sum(text.count(earlier) for _, text in texts) == 1 for earlier in history
    ), prompt
    return texts


def check_context_pair(unmodified, installed):
    prior = []
    for phase, baseline, candidate in zip(
        ("handoff", "explain", "ordinary follow-up"), unmodified, installed, strict=True
    ):
        policy = [part for part in candidate if METHOD in part[1]]
        assert len(policy) == (0 if phase == "handoff" else 1), phase
        if phase == "explain":
            [(role, text)] = policy
            assert role == "user" and ACTION_GUIDANCE["explain"] in text, phase
            prior = policy
        elif phase == "ordinary follow-up":
            assert policy == prior, phase
        assert [part for part in candidate if part not in policy] == baseline, phase
        before, after = (
            sum(len(text.encode("utf-8")) for _, text in texts)
            for texts in (baseline, candidate)
        )
        print(
            f"Codex context pair {phase}: {before} -> {after} UTF-8 text bytes ({after - before:+})."
        )
    return prior


def check_marketplace(host, checkout, root, model):
    report, focus, followup = re.findall(
        r"^```text\n(.*?)\n```$",
        (checkout / "tests/fixtures/technical-handoff.md").read_text(encoding="utf-8"),
        re.MULTILINE | re.DOTALL,
    )
    prompts = ("Give the fixture handoff.", focus, followup)
    answers = [
        report,
        "The commit establishes two producer-side writes, not subscriber state or exactly-once effects.",
        "Idempotent processing avoids applying the effect twice; it was not checked here.",
    ]
    model.target = None
    captures = []
    for install in (False, True):
        env, project = profile(root, host, model)
        control = project / ".agents/skills/parity-unrelated/SKILL.md"
        content = "---\nname: parity-unrelated\ndescription: Unrelated synthetic skill\n---\n\nUnrelated control.\n"
        put(control, content)
        if install:
            plugin_cli(host, env, project, "marketplace", "add", str(checkout))
            plugin_cli(host, env, project, "add", "elivibe@elivibe")
        with native(host, env, project) as rpc:
            discovered = rpc.inventory("skills/list")["skills"]
            skills = elivibe_skills(discovered)
            assert sorted(skills) == (
                ["elivibe:explain", "elivibe:more"] if install else []
            )
            assert any(
                s["name"] == "parity-unrelated" and s["enabled"] for s in discovered
            )
            assert not rpc.inventory("hooks/list")["hooks"]
            for name, skill in skills.items():
                action = name.split(":")[1]
                path = Path(skill["path"]).resolve()
                assert skill["enabled"] and path.is_relative_to(Path(env["CODEX_HOME"]))
                source = checkout / "adapters/codex/skills" / action / "SKILL.md"
                assert path.read_bytes() == source.read_bytes(), action
            thread = rpc.start_thread()
            turns = zip(prompts, answers, strict=True)
            captures.append(
                [
                    marketplace_turn(
                        rpc,
                        model,
                        thread,
                        prompt,
                        answer,
                        answers[:index],
                        skills.get("elivibe:explain") if index == 1 else None,
                    )
                    for index, (prompt, answer) in enumerate(turns)
                ]
            )
            if install:
                prior = check_context_pair(*captures)
                texts = marketplace_turn(
                    rpc,
                    model,
                    thread,
                    "$elivibe:more focus on missing reader evidence",
                    "PARITY_DEPTH",
                    answers,
                    skills["elivibe:more"],
                )
                policy = [part for part in texts if METHOD in part[1]]
                current = [
                    part for part in policy if ACTION_GUIDANCE["more"] in part[1]
                ]
                assert len(current) == 1 and current[0][0] == "user", "more guidance"
                assert [part for part in policy if part not in current] in (
                    [],
                    prior,
                ), (
                    "more may retain the original explain guidance but must not add a copy"
                )
        if not install:
            shutil.rmtree(root)
    print(
        "Codex marketplace: local CLI install exposed exactly explain and more; loopback received explicit skill bodies, focus, and the original handoff."
    )

    plugin_cli(host, env, project, "remove", "elivibe@elivibe")
    with native(host, env, project) as rpc:
        discovered = rpc.inventory("skills/list")["skills"]
        assert not elivibe_skills(discovered)
        assert any(s["name"] == "parity-unrelated" and s["enabled"] for s in discovered)
        assert control.read_text(encoding="utf-8") == content
    print(
        "Codex removal: fresh discovery found neither action; the unrelated skill remained enabled and unchanged."
    )


def run(host, scratch, parent_net):
    assert os.readlink("/proc/self/ns/net") != parent_net, (
        "network namespace was not isolated"
    )
    assert [name for _, name in socket.if_nameindex()] == ["lo"], (
        "network namespace was not loopback-only"
    )
    with ThreadingHTTPServer(("127.0.0.1", 0), Model) as model:
        model.requests, model.invalid_request = [], False
        env, project = profile(scratch / "hooks", host, model)
        version = subprocess.run(
            [host, "--version"],
            env=env,
            cwd=project,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            timeout=WAIT,
            check=False,
        )
        version.check_returncode()
        if version.stdout.strip() != f"codex-cli {VERSION}":
            print(f"SKIP: requires Codex CLI {VERSION}.")
            return 77
        print(
            f"Codex {VERSION}: disposable profiles, loopback-only namespace, no provider credentials."
        )
        thread = threading.Thread(target=model.serve_forever, daemon=True)
        thread.start()
        try:
            check_hooks(host, project.parent, env, project, model)
            model.requests.clear()
            check_marketplace(
                host,
                Path(__file__).resolve().parents[1],
                scratch / "marketplace",
                model,
            )
        finally:
            model.shutdown()
            thread.join()
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--codex",
        default="codex",
        help="Codex executable or path (default: codex on PATH)",
    )
    args = parser.parse_args()
    bwrap = shutil.which("bwrap")
    codex = shutil.which(args.codex)
    if sys.platform != "linux" or not bwrap or not codex:
        print(f"SKIP: requires Linux, bubblewrap, and Codex CLI {VERSION}.")
        return 77
    checkout = Path(__file__).resolve().parents[1]
    inputs = Path("/tmp/elivibe-codex-inputs")
    # /tmp is masked below, so mount only the driver and its read-only inputs.
    mounts = [
        option
        for path in (
            "dev/native_codex.py",
            "tests/fixtures/technical-handoff.md",
            ".agents/plugins/marketplace.json",
            "adapters/codex",
        )
        for option in ("--ro-bind", str(checkout / path), str(inputs / path))
    ]
    with tempfile.TemporaryDirectory(prefix="elivibe-codex-") as temporary:
        sandbox = [
            bwrap,
            "--unshare-user",
            "--unshare-net",
            "--unshare-pid",
            "--die-with-parent",
            "--cap-drop",
            "ALL",
            "--clearenv",
            "--ro-bind",
            "/",
            "/",
            "--proc",
            "/proc",
            "--dev",
            "/dev",
            "--tmpfs",
            "/run",
            "--tmpfs",
            "/tmp",
            "--bind",
            temporary,
            temporary,
            "--chdir",
            temporary,
            "--setenv",
            "LANG",
            "C.UTF-8",
        ]
        checked = subprocess.run(
            [*sandbox, "--", "/usr/bin/true"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=WAIT,
            check=False,
        )
        if checked.returncode:
            print("SKIP: cannot create the restricted network and filesystem sandbox.")
            return 77
        parent_net = os.readlink("/proc/self/ns/net")
        return subprocess.run(
            [
                *sandbox,
                *mounts,
                "--",
                sys.executable,
                "-Iu",
                str(inputs / "dev/native_codex.py"),
                "--isolated",
                str(Path(codex).absolute()),
                temporary,
                parent_net,
            ],
            stdin=subprocess.DEVNULL,
            timeout=90,
            check=False,
        ).returncode


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--fixture-hook":
        hook(Path(sys.argv[2]))
    else:
        try:
            if not __debug__:
                raise RuntimeError("native evidence checks require active assertions")
            status = (
                run(Path(sys.argv[2]), Path(sys.argv[3]), sys.argv[4])
                if len(sys.argv) == 5 and sys.argv[1] == "--isolated"
                else main()
            )
        except (
            AssertionError,
            OSError,
            RuntimeError,
            subprocess.SubprocessError,
        ) as error:
            print(f"FAIL: {error or 'fixture assertion failed'}", file=sys.stderr)
            status = 1
        raise SystemExit(status)
