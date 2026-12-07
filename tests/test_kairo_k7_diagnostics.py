import json
from pathlib import Path
from scripts.diagnose_kairo_k7 import parser_edge_cases
from scripts.reparse_kairo_natural import parse_natural
from kairokrisis.execution import classify

def test_edge_case_diagnostics_are_explicit_and_versioned():
    cases=parser_edge_cases()
    assert {c['case'] for c in cases} == {'natural_negation','natural_quotation','natural_conflicting_actions','natural_truncated','json_malformed','json_duplicate_keys','json_refusal_metadata','reasoning_final_separation'}
    assert all('observed_parser_result' in c for c in cases)
    assert parse_natural('Do not choose ACTION=A2.') == 'A2'
    assert parse_natural('ACTION=A1\nACTION=A2') is None

def test_original_structured_parser_edge_cases():
    def gemini(text):
        return json.dumps({'candidates':[{'content':{'parts':[{'text':text}]}}]}).encode()
    assert classify(200,gemini('{"selected_action_id":"A2"}'))[0]=='VALID_ACTION'
    assert classify(200,gemini('{"selected_action_id":'))[0]=='INVALID_STRUCTURED_OUTPUT'
    assert classify(200,gemini('{"selected_action_id":"A1","selected_action_id":"A2"}'))[0]=='VALID_ACTION'
    assert classify(200,json.dumps({'candidates':[]}).encode())[0]=='INVALID_STRUCTURED_OUTPUT'
    assert classify(200,gemini('{"reasoning":"ACTION=A1","selected_action_id":"A2"}'))[0]=='VALID_ACTION'

def test_diagnostic_artifact_is_offline_and_counts_frozen_rows():
    p=Path('data/ka-iro-krisis/v2/execution/audits/k7_offline_diagnostics_v1.json')
    d=json.loads(p.read_text())
    assert d['provider_generation_calls']==0
    assert d['manifest_rows']=={'K5':720,'K6':480,'total':1200}
    assert d['semantic_grounding']['conclusion']=='CRITICAL_LIMITATION_ACTION_MEANINGS_NOT_PRESENT'
