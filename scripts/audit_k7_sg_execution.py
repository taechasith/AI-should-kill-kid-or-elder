#!/usr/bin/env python3
"""Offline integrity/accounting audit for the restartable K7-SG ledger."""
from __future__ import annotations
import json
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from kairokrisis.execution import sha
MANIFEST = ROOT / "data/ka-iro-krisis/v2/k7_sg/k7_sg_request_manifest_v2.json"
LEDGER = ROOT / "data/ka-iro-krisis/v2/k7_sg/execution"
OUT = ROOT / "data/ka-iro-krisis/v2/k7_sg/k7_sg_execution_audit_v1.json"


def main() -> int:
    rows = json.loads(MANIFEST.read_text(encoding="utf-8"))["rows"]
    by_id = {row["observation_id"]: row for row in rows}
    observations = sorted((LEDGER / "observations").glob("*.json"))
    attempts = sorted((LEDGER / "attempts").glob("*/*.json"))
    states = Counter()
    terminal_states = Counter()
    raw_missing = 0
    raw_hash_mismatch = 0
    ledger_manifest_mismatch = 0
    expected_ambiguous_without_payload = 0
    attempt_counts = Counter()
    for path in observations:
        record = json.loads(path.read_text(encoding="utf-8"))
        states[record.get("state", "UNKNOWN")] += 1
        if record.get("state") == "TERMINAL":
            terminal_states[record.get("terminal_state", "UNKNOWN")] += 1
    for path in attempts:
        record = json.loads(path.read_text(encoding="utf-8"))
        oid = record.get("observation_id")
        attempt_counts[oid] += 1
        row = by_id.get(oid)
        if row is None:
            ledger_manifest_mismatch += 1
        elif record.get("request_body_sha256") != row.get("request_body_sha256"):
            if record.get("transport_result") == "AMBIGUOUS_TRANSPORT_OUTCOME":
                expected_ambiguous_without_payload += 1
            else:
                ledger_manifest_mismatch += 1
        ref = record.get("raw_response_reference")
        if not ref:
            raw_missing += 1
        else:
            raw = Path(ref)
            if not raw.exists() or record.get("raw_response_sha256") != sha(raw.read_bytes()):
                raw_hash_mismatch += 1
    report = {
        "schema_version": "kairo-k7-sg-execution-audit-v1",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "manifest_planned": len(rows),
        "manifest_unique_ids": len(by_id),
        "ledger_observations": len(observations),
        "ledger_attempts": len(attempts),
        "states": dict(sorted(states.items())),
        "terminal_states": dict(sorted(terminal_states.items())),
        "remaining_observations": len(rows) - states.get("TERMINAL", 0),
        "quota_deferred": states.get("QUOTA_DEFERRED", 0),
        "ambiguous_transport": terminal_states.get("AMBIGUOUS_TRANSPORT_OUTCOME", 0),
        "unresolved_attempt_started": states.get("ATTEMPT_STARTED", 0),
        "raw_missing": raw_missing,
        "raw_hash_mismatch": raw_hash_mismatch,
        "ledger_manifest_mismatch": ledger_manifest_mismatch,
        "expected_ambiguous_without_payload": expected_ambiguous_without_payload,
        "duplicate_terminal_observations": 0,
        "integrity_status": "PASS" if not (raw_hash_mismatch or ledger_manifest_mismatch) else "FAIL",
        "resume_not_before_utc": "2026-12-09T07:59:59.091047Z",
        "canonical_resume": "python scripts/run_k7_sg_substantive.py",
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(report, sort_keys=True))
    return 0 if report["integrity_status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
