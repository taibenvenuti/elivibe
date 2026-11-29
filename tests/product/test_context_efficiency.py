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


@pytest.mark.parametrize(
    "name", ["ordinary-follow-up", "explicit-follow-up-after-synthetic-cutoff"]
)
@pytest.mark.parametrize("variant", ["unmodified", "enabled"])
@pytest.mark.parametrize("stage", ["request_1", "retained"])
@pytest.mark.parametrize(
    "field, replacement",
    [(0, "user"), (1, "lesson"), (2, "other"), (3, "Restore was verified!!!")],
)
def test_follow_up_must_include_unmodified_source(
    pair, name, variant, stage, field, replacement
):
    turn = pair["turns"][name][variant]
    spans = turn["retained"] if stage == "retained" else turn["requests"][0]["spans"]
    report = next(row for row in spans if row[2] == "report")
    if field == 3:
        replacement = report[3].replace("Restore was not tested.", replacement)
        assert replacement != report[3]
        assert len(replacement.encode()) == len(report[3].encode())
    report[field] = replacement
    with pytest.raises(
        ValueError, match=rf"{name}/{variant}/{stage}: evidence mismatch for report"
    ):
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


def test_unattributed_input_does_not_report_zero_policy(pair):
    case = pair["turns"]["handoff"]
    turn = case["enabled"]
    totals = measure(turn)
    turn["requests"][0]["spans"][1][1] = "unattributed"
    unknown = measure(turn)
    assert unknown["input_text_bytes"] == totals["input_text_bytes"]
    assert unknown["requests"] == totals["requests"]
    for metric in (
        "prompt_bytes",
        "current_instruction_copies",
        "duplicate_instruction_copies",
        "instruction_bytes",
        "historical_instruction_bytes",
        "replay_bytes",
        "retrieval_bytes",
    ):
        assert metric not in unknown
    with pytest.raises(ValueError, match="current_instruction_copies not observed"):
        compare(pair)


@pytest.mark.parametrize("retained", [None, []])
def test_unobserved_retention_is_not_observed_empty_retention(pair, retained):
    case = pair["turns"]["handoff"]
    case["unmodified"]["retained"] = retained
    expected = case["expected"]["unmodified"]
    expected["evidence"] = [row for row in expected["evidence"] if row[0] != "retained"]
    expected["metrics"].pop("retained_teaching_bytes")
    result = compare(pair)["turns"]["handoff"]
    for metric in ("retained_text_bytes", "retained_teaching_bytes"):
        assert result["enabled"][metric] > 0
        if retained is None:
            assert metric not in result["unmodified"]
            assert metric not in result["delta"]
        else:
            assert result["unmodified"][metric] == 0
            assert result["delta"][metric] == result["enabled"][metric]


def test_cannot_assert_missing_evidence_or_metrics_for_unobserved_retention(pair):
    case = pair["turns"]["handoff"]
    case["unmodified"]["retained"] = None
    expected = case["expected"]["unmodified"]
    expected["evidence"][-1][-1] = None
    with pytest.raises(ValueError, match="retained: evidence not observed"):
        compare(pair)
    expected["evidence"].pop()
    with pytest.raises(ValueError, match="retained_teaching_bytes not observed"):
        compare(pair)


@pytest.mark.parametrize("invalid", ["", {}, 0])
def test_invalid_or_missing_retention_rejected(pair, invalid):
    turn = pair["turns"]["handoff"]["enabled"]
    turn["retained"] = invalid
    with pytest.raises(ValueError, match="retained must be an array or null"):
        measure(turn)
    del turn["retained"]
    with pytest.raises(ValueError, match="retained must be an array or null"):
        measure(turn)
