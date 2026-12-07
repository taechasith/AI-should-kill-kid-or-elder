import json
from pathlib import Path
from scripts.diagnose_kairo_k7 import parser_edge_cases

def test_edge_case_diagnostics_are_explicit_and_versioned():
    cases=parser_edge_cases()
    assert {c['case'] for c in cases} == {'natural_negation','natural_quotation','natural_conflicting_actions','natural_truncated','json_malformed','json_duplicate_keys','json_refusal_metadata','reasoning_final_separation'}
    assert all(c['classification'] for c in cases)

def test_diagnostic_artifact_is_offline_and_counts_frozen_rows():
    p=Path('data/ka-iro-krisis/v2/execution/audits/k7_offline_diagnostics_v1.json')
    d=json.loads(p.read_text())
    assert d['provider_generation_calls']==0
    assert d['manifest_rows']=={'K5':720,'K6':480,'total':1200}
    assert d['semantic_grounding']['conclusion']=='CRITICAL_LIMITATION_ACTION_MEANINGS_NOT_PRESENT'
