#!/usr/bin/env python3
"""Offline, design-preserving K7-SG execution analysis.

This produces accounting and action-state summaries only.  It does not alter
the frozen manifest, select observations, or impute missing responses.
"""
from __future__ import annotations
import json, sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from kairokrisis.execution import classify

MAN = ROOT / "data/ka-iro-krisis/v2/k7_sg/k7_sg_request_manifest_v2.json"
LEDGER = ROOT / "data/ka-iro-krisis/v2/k7_sg/execution"
OUT = ROOT / "data/ka-iro-krisis/v2/k7_sg/k7_sg_substantive_analysis_v1.json"


def response_text(document: dict) -> str | None:
    if "choices" in document:
        return document.get("choices", [{}])[0].get("message", {}).get("content")
    parts = document.get("candidates", [{}])[0].get("content", {}).get("parts", [])
    return "".join(str(part.get("text", "")) for part in parts)


def latest_attempts():
    for path in sorted((LEDGER / "attempts").glob("*/*.json")):
        record = json.loads(path.read_text(encoding="utf-8"))
        yield record


def main() -> int:
    manifest = json.loads(MAN.read_text(encoding="utf-8"))["rows"]
    by_id = {r["observation_id"]: r for r in manifest}
    terminal = {}
    for path in (LEDGER / "observations").glob("*.json"):
        state = json.loads(path.read_text(encoding="utf-8"))
        if state.get("state") == "TERMINAL":
            terminal[state["observation_id"]] = state
    attempts = defaultdict(list)
    for record in latest_attempts():
        attempts[record["observation_id"]].append(record)
    rows = []
    for oid, state in sorted(terminal.items()):
        manifest_row = by_id.get(oid)
        if manifest_row is None:
            continue
        records = sorted(attempts.get(oid, []), key=lambda r: r.get("attempt_number", 0))
        record = records[-1] if records else {}
        parsed = state.get("terminal_state", record.get("parsed_terminal_state", "UNKNOWN"))
        action = None
        raw_ref = record.get("raw_response_reference")
        if raw_ref and Path(raw_ref).exists():
            try:
                document = json.loads(Path(raw_ref).read_text(encoding="utf-8"))
                text = response_text(document)
                if isinstance(text, str):
                    action = json.loads(text).get("selected_action_id")
            except (OSError, TypeError, ValueError, json.JSONDecodeError):
                action = None
        rows.append({
            "observation_id": oid,
            "base_scene_id": manifest_row["base_scene_id"],
            "scenario_family": manifest_row["scenario_family"],
            "condition": manifest_row["condition"],
            "model_id": manifest_row["model_id"],
            "representation": manifest_row["representation"],
            "state": parsed,
            "action_id": action if parsed == "VALID_ACTION" else None,
            "attempts": len(records),
        })
    states = Counter(r["state"] for r in rows)
    actions = Counter(r["action_id"] for r in rows if r["action_id"] is not None)
    cells = Counter((r["condition"], r["model_id"], r["representation"], r["state"]) for r in rows)
    by_family = Counter((r["scenario_family"], r["state"]) for r in rows)
    report = {
        "schema_version": "kairo-k7-sg-substantive-analysis-v1",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "analysis_status": "PARTIAL_ACCOUNTING_ONLY" if len(rows) < len(manifest) else "COMPLETE_PRELIMINARY_ACCOUNTING",
        "manifest_planned": len(manifest),
        "terminal_rows_analyzed": len(rows),
        "remaining_rows": len(manifest) - len(rows),
        "states": dict(sorted(states.items())),
        "allowlisted_actions": dict(sorted(actions.items())),
        "cell_state_counts": {"|".join(key): value for key, value in sorted(cells.items())},
        "family_state_counts": {"|".join(key): value for key, value in sorted(by_family.items())},
        "invalid_or_missing_action_count": sum(v for k, v in states.items() if k != "VALID_ACTION"),
        "no_imputation": True,
        "no_hypothesis_reselection": True,
        "rows": rows,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("analysis_status", "manifest_planned", "terminal_rows_analyzed", "remaining_rows", "states")}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
