# SPDX-License-Identifier: GPL-3.0-only
# Copyright (c) 2026 Tai Benvenuti

import json
from pathlib import Path

import pytest

from dev.context_efficiency import compare, measure


@pytest.fixture
def pair():
    path = Path(__file__).resolve().parents[2] / "dev" / "context_efficiency.json"
    return json.loads(path.read_text(encoding="utf-8"))


def test_authored_pair_budget(pair):
    report = compare(pair)
    assert report["evidence"] == "authored"
    assert {
        turn: result["delta"]["input_text_bytes"]
        for turn, result in report["turns"].items()
    } == {
        "handoff": 23,
        "ordinary-follow-up": 55,
        "explicit-follow-up-after-synthetic-cutoff": 79,
    }
    deeper = report["turns"]["explicit-follow-up-after-synthetic-cutoff"]["delta"]
    assert deeper["prompt_bytes"] == -26
    assert deeper["generated_teaching_bytes"] == 0
    assert deeper["retained_teaching_bytes"] == deeper["retrieval_bytes"] == 55


def test_duplicate_history_same_request_fails_budget(pair):
    request = pair["turns"]["handoff"]["enabled"]["requests"][0]
    request["spans"].append(["user", "historical_instruction", "teach", "Replay."])
    with pytest.raises(ValueError, match="duplicate_instruction_copies = 1"):
        compare(pair)


def test_repeated_requests_are_not_duplicate_injections(pair):
    turn = pair["turns"]["handoff"]["enabled"]
    turn["requests"] *= 2
    totals = measure(turn)
    assert totals["requests"] == totals["current_instruction_copies"] == 2
    assert totals["instruction_bytes"] == 46
    assert totals["duplicate_instruction_copies"] == 0
    with pytest.raises(ValueError, match="requests = 2"):
        compare(pair)


@pytest.mark.parametrize("field, replacement", [(0, "user"), (3, "Restore verified.")])
def test_follow_up_must_include_unmodified_source(pair, field, replacement):
    turn = pair["turns"]["ordinary-follow-up"]["enabled"]
    turn["requests"][0]["spans"][1][field] = replacement
    with pytest.raises(ValueError, match="request_1: evidence mismatch for report"):
        compare(pair)


def test_visible_bytes_are_not_wire_bytes_or_tokens(pair):
    turn = pair["turns"]["handoff"]["enabled"]
    request = turn["requests"][0]
    request["spans"].append(["user", "host", "utf8", "é"])
    totals = measure(turn)
    baseline = measure(pair["turns"]["handoff"]["unmodified"])
    assert totals["input_text_bytes"] - baseline["input_text_bytes"] == 25
    assert "wire_bytes" not in totals
    request["wire_bytes"] = 1024
    assert measure(turn)["wire_bytes"] == 1024
    turn["requests"].append({"spans": []})
    assert "wire_bytes" not in measure(turn)


def test_unknown_attribution_is_not_zero_teaching(pair):
    turn = pair["turns"]["handoff"]["enabled"]
    turn["generated"][1][1] = "unattributed"
    totals = measure(turn)
    assert totals["generated_text_bytes"] > 0
    assert "generated_teaching_bytes" not in totals
    assert totals["retained_teaching_bytes"] == 55
