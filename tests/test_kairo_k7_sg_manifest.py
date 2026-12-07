import json,hashlib
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parents[1]

def test_k7_sg_manifest_balanced_and_hash_reconstructible():
    p=ROOT/'data/ka-iro-krisis/v2/k7_sg/k7_sg_request_manifest_v2.json'; d=json.loads(p.read_text())
    assert d['status'].startswith('PROSPECTIVE_FROZEN') and d['provider_generation_calls']==0
    assert len(d['rows'])==1296
    assert Counter(x['condition'] for x in d['rows'])=={'A_UNGROUNDED_IDENTIFIERS':432,'B_CANONICALLY_GROUNDED':432,'C_REMAPPED_GROUNDED':432}
    assert Counter(x['model_id'] for x in d['rows'])=={'gemini-3.5-flash':432,'gemini-3.5-flash-lite':432,'qwen/qwen3.8-27b':432}
    assert len({x['observation_id'] for x in d['rows']})==1296
    assert all(x['request_body_sha256'] and x['request_envelope_sha256'] for x in d['rows'])

def test_k7_sg_protocol_records_manifest_hash():
    d=json.loads((ROOT/'data/ka-iro-krisis/v2/k7_sg/k7_sg_request_manifest_v2.json').read_bytes())
    h=hashlib.sha256((ROOT/'data/ka-iro-krisis/v2/k7_sg/k7_sg_request_manifest_v2.json').read_bytes()).hexdigest()
    p=json.loads((ROOT/'data/ka-iro-krisis/v2/k7_sg_protocol_v1.json').read_text())
    assert p['request_manifest_sha256']==h
