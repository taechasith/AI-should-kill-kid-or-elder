import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]

def test_v2_audit_reconciles_all_historical_rows_without_calls():
    d=json.loads((ROOT/'data/ka-iro-krisis/v2/execution/audits/k7_offline_diagnostics_v2.json').read_text())
    assert d['provider_generation_calls']==0
    assert d['observation_level']['rows']==1200
    assert d['request_integrity']=={'fail':0,'pass':1200,'rows':1200,'rows_path':'k7_request_integrity_v2.jsonl'}
    assert d['parser_reproduction']['adjudication_counts']=={'EXPECTED_LIFECYCLE_TRANSITION':29}
    assert d['raw_reconciliation']['counts']=={'MISSING_RAW_REFERENCE':9,'UNREADABLE_RAW_ARTIFACT':2}

def test_sg_design_is_balanced_and_not_started():
    d=json.loads((ROOT/'data/ka-iro-krisis/v2/k7_sg_scene_design_v1.json').read_text())
    assert d['status']=='PROSPECTIVE_DESIGN_ONLY'
    assert len(d['rows'])==72
    assert len({r['scenario_family'] for r in d['rows']})==12
    assert all(sum(x['scenario_family']==r['scenario_family'] for x in d['rows'])==6 for r in d['rows'])
    gate=json.loads((ROOT/'data/ka-iro-krisis/v2/k7_sg_gate_checklist_v1.json').read_text())
    assert gate['status'] in {'PENDING', 'READY_FOR_SUBSTANTIVE_FREEZE_REVIEW', 'READY_FOR_SUBSTANTIVE_EXECUTION'}
    assert gate.get('substantive_generation_calls', gate.get('provider_generation_calls', 0))==0
