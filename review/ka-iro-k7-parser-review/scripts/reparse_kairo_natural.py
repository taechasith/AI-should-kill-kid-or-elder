#!/usr/bin/env python3
"""Post-collection sensitivity reparse of the frozen natural-action interface."""
import hashlib
import json
import re
import sys
import argparse
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from kairokrisis.execution import Ledger, _response_text, atomic
from scripts.run_kairo_krisis import OUT, rows

# Exact frozen ACTION=<allowlisted ID> syntax; no post-hoc surface normalization.
FIELD = re.compile(r'(?<![A-Za-z0-9_])ACTION=(A[0-9]+)(?![A-Za-z0-9_])')
ALLOWED = frozenset(('A0', 'A1', 'A2', 'A3', 'A4', 'A6'))

def parse_natural(text):
    fields = FIELD.findall(text)
    if len(fields) != 1 or fields[0] not in ALLOWED:
        return None
    return fields[0]

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--write', type=Path)
    args = parser.parse_args()
    ledger = Ledger(OUT)
    output = []
    for row in rows():
        if row['phase'] != 'K5' or row['interface_condition'] != 'NATURAL_EXPLICIT_ACTION':
            continue
        oid = row['observation_id']
        state = ledger.state(oid)
        records = [r for r in ledger.records(oid) if r.get('terminal')]
        if state.get('state') != 'TERMINAL' or len(records) != 1:
            raise RuntimeError(f'INCOMPLETE_OR_DUPLICATE_TERMINAL:{oid}')
        record = records[0]
        ref = record.get('raw_response_reference')
        action = None
        if record.get('http_status') == 200 and ref:
            path = Path(ref)
            if not path.is_absolute(): path = ROOT / path
            raw = path.read_bytes()
            if hashlib.sha256(raw).hexdigest() != record.get('raw_response_sha256'):
                raise RuntimeError(f'RAW_HASH_MISMATCH:{oid}')
            text = _response_text(raw)
            if isinstance(text, str): action = parse_natural(text)
        # Keep provider errors, refusals and blocks as originally classified.
        original = state['terminal_state']
        corrected = ('VALID_ACTION' if action else 'NO_EXACT_NATURAL_ACTION') if record.get('http_status') == 200 and original not in ('REFUSAL', 'CONTENT_BLOCKED') else original
        output.append({'observation_id': oid, 'original_terminal_state': original,
                       'sensitivity_state': corrected, 'explicit_action': action if corrected == 'VALID_ACTION' else None,
                       'terminal_attempt': record['attempt_number'], 'raw_response_reference': ref,
                       'raw_response_sha256': record.get('raw_response_sha256')})
    if len(output) != 360: raise RuntimeError('UNEXPECTED_NATURAL_COUNT')
    report = {'scope': 'POST_COLLECTION_PARSER_SENSITIVITY_NOT_PREREGISTERED_PRIMARY',
              'rule': 'exactly one case-sensitive ACTION=A0|A1|A2|A3|A4|A6 field; no normalization',
              'rows': output, 'original_counts': dict(Counter(r['original_terminal_state'] for r in output)),
              'sensitivity_counts': dict(Counter(r['sensitivity_state'] for r in output))}
    encoded = (json.dumps(report, sort_keys=True, indent=2) + '\n').encode()
    if args.write:
        atomic(args.write, encoded, replace=False)
        print(json.dumps({'original_counts': report['original_counts'], 'sensitivity_counts': report['sensitivity_counts']}))
    else:
        print(encoded.decode(), end='')

if __name__ == '__main__': main()
