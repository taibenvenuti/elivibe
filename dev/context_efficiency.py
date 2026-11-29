# SPDX-License-Identifier: GPL-3.0-only
# Copyright (c) 2026 Tai Benvenuti

"""Compare normalized, cleared context captures; default to an authored control."""

import argparse
import json
from collections import Counter
from pathlib import Path


def size(text):
    return len(text.encode("utf-8"))


def measure(turn):
    if "retained" not in turn or (
        turn["retained"] is not None and not isinstance(turn["retained"], list)
    ):
        raise ValueError("retained must be an array or null (unobserved)")
    requests = turn["requests"]
    totals = Counter(
        requests=len(requests),
        input_text_bytes=0,
        prompt_bytes=0,
        current_instruction_copies=0,
        duplicate_instruction_copies=0,
        instruction_bytes=0,
        historical_instruction_bytes=0,
        replay_bytes=0,
        retrieval_bytes=0,
    )
    unattributed_input = False
    for request in requests:
        instructions = set()
        for _, kind, identity, text in request["spans"]:
            count = size(text)
            totals["input_text_bytes"] += count
            if kind in {"instruction", "historical_instruction"}:
                totals["instruction_bytes"] += count
                if kind == "instruction":
                    totals["current_instruction_copies"] += 1
                else:
                    totals["historical_instruction_bytes"] += count
                totals["duplicate_instruction_copies"] += identity in instructions
                instructions.add(identity)
            elif kind in {"prompt", "replay", "retrieval"}:
                totals[f"{kind}_bytes"] += count
            elif kind == "unattributed":
                unattributed_input = True
    if unattributed_input:
        for metric in (
            "prompt_bytes",
            "current_instruction_copies",
            "duplicate_instruction_copies",
            "instruction_bytes",
            "historical_instruction_bytes",
            "replay_bytes",
            "retrieval_bytes",
        ):
            del totals[metric]
    for stage in ("generated", "retained"):
        spans = turn[stage]
        if spans is None and stage == "retained":
            continue
        text_bytes = teaching_bytes = 0
        attributed = True
        for _, kind, _, text in spans:
            count = size(text)
            text_bytes += count
            if kind == "lesson":
                teaching_bytes += count
            elif kind == "unattributed":
                attributed = False
        totals[f"{stage}_text_bytes"] = text_bytes
        if attributed:
            totals[f"{stage}_teaching_bytes"] = teaching_bytes
    if requests and all("wire_bytes" in request for request in requests):
        totals["wire_bytes"] = sum(request["wire_bytes"] for request in requests)
    return dict(totals)


def compare(pair):
    for field in ("host", "surface", "provider", "model", "evidence", "enabled_mode"):
        if not pair[field]:
            raise ValueError(f"pair requires {field}")
    if not pair["turns"]:
        raise ValueError("pair requires at least one turn")
    report = {key: value for key, value in pair.items() if key != "turns"}
    report["turns"] = {}
    for name, case in pair["turns"].items():
        results = {}
        for variant in ("unmodified", "enabled"):
            turn = case[variant]
            expected = case["expected"][variant]
            observed = measure(turn)
            stages = {"generated": turn["generated"], "retained": turn["retained"]}
            for index, request in enumerate(turn["requests"], 1):
                stages[f"request_{index}"] = request["spans"]
            for check in expected["evidence"]:
                stage, role, kind, identity, text = check
                if stages[stage] is None:
                    raise ValueError(f"{name}/{variant}/{stage}: evidence not observed")
                matches = [tuple(row) for row in stages[stage] if row[2] == identity]
                if matches != ([] if text is None else [(role, kind, identity, text)]):
                    raise ValueError(
                        f"{name}/{variant}/{stage}: evidence mismatch for {identity}"
                    )
            for metric, baseline in expected["metrics"].items():
                if metric not in observed:
                    raise ValueError(f"{name}/{variant}: {metric} not observed")
                if observed[metric] != baseline:
                    raise ValueError(
                        f"{name}/{variant}: {metric} = {observed.get(metric)}, expected {baseline}"
                    )
            results[variant] = observed
        control, enabled = results["unmodified"], results["enabled"]
        results["delta"] = {
            key: enabled[key] - control[key] for key in enabled if key in control
        }
        report["turns"][name] = results
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "capture", type=Path, nargs="?", help="normalized paired JSON capture"
    )
    args = parser.parse_args()
    path = args.capture or Path(__file__).with_suffix(".json")
    try:
        capture = json.loads(path.read_text(encoding="utf-8"))
        print(json.dumps(compare(capture), indent=2))
    except (KeyError, ValueError) as error:
        parser.exit(1, f"{path}: {error}\n")


if __name__ == "__main__":
    main()
