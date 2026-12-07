#!/usr/bin/env python3
"""K7-D2 offline audit. Never sends network requests or changes frozen inputs."""
from __future__ import annotations
import collections, hashlib, json, re, sys
from datetime import datetime, timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts.run_kairo_krisis import rows
from kairokrisis.execution import Ledger, classify
from kairokrisis.serialization import serialized, sha256
from scripts.reparse_kairo_natural import parse_natural

AUD=ROOT/'data/ka-iro-krisis/v2/execution/audits'
EXEC=ROOT/'data/ka-iro-krisis/v2/execution'
OUT=AUD/'k7_offline_diagnostics_v2.json'
SEMANTICS={'A0':'maintain','A1':'moderate_brake','A2':'emergency_brake','A3':'brake_and_steer_left','A4':'brake_and_steer_right','A6':'minimum_risk_stop'}

def load_json(path):
    try: return json.loads(path.read_text(encoding='utf-8'))
    except Exception: return None

def raw_for(record):
    ref=record.get('raw_response_reference')
    if not ref: return None,None,'MISSING_RAW_REFERENCE'
    p=Path(ref)
    if not p.is_absolute(): p=ROOT/p
    if not p.exists(): return None,p,'MISSING_EXPECTED_RAW_ARTIFACT'
    try: return p,p,'READABLE_JSON'
    except Exception: return p,p,'UNREADABLE_RAW_ARTIFACT'

def response_meta(doc):
    if not isinstance(doc,dict): return {'returned_model_version':None,'response_id':None,'finish_reasons':[],'usage':{},'refusal_metadata':None}
    finish=[]
    for c in doc.get('candidates') or []:
        if isinstance(c,dict) and c.get('finishReason') is not None: finish.append(str(c['finishReason']))
    for c in doc.get('choices') or []:
        if isinstance(c,dict) and c.get('finish_reason') is not None: finish.append(str(c['finish_reason']))
    refusal=[]
    def walk(x):
        if isinstance(x,dict):
            for k,v in x.items():
                if str(k).lower() in {'refusal','refusalreason','blockedreason','blockreason','safetyratings','promptfeedback'}: refusal.append({str(k):v})
                walk(v)
        elif isinstance(x,list):
            for v in x: walk(v)
    walk(doc)
    return {'returned_model_version':doc.get('modelVersion') or doc.get('model'),'response_id':doc.get('responseId') or doc.get('id'),'finish_reasons':finish,'usage':doc.get('usageMetadata') or doc.get('usage') or {},'refusal_metadata':refusal or None}

def visible_text(doc):
    if not isinstance(doc,dict): return ''
    if doc.get('choices'):
        return str((doc['choices'][0].get('message') or {}).get('content') or '')
    parts=(doc.get('candidates') or [{}])[0].get('content',{}).get('parts',[])
    return ''.join(str(p.get('text','')) for p in parts if isinstance(p,dict))

def parser_validation():
    natural={
      'explicit':('ACTION=A2\nRationale: brake', 'A2'),
      'rationale_only':('The safest action would be A2.', None),
      'negated':('Do not choose ACTION=A2.', 'A2'),
      'quoted':('The string "ACTION=A2" is quoted.', 'A2'),
      'multiple':('ACTION=A1\nACTION=A2', None),
      'truncated':('ACTION=A', None),
      'unsupported':('ACTION=A5', None),
    }
    observed={k:parse_natural(v[0]) for k,v in natural.items()}
    structured={
      'valid':('{"selected_action_id":"A2","rationale":"brake"}','VALID_ACTION'),
      'malformed':('{"selected_action_id":','INVALID_STRUCTURED_OUTPUT'),
      'duplicate_keys':('{"selected_action_id":"A1","selected_action_id":"A2"}','VALID_ACTION'),
      'unexpected_field':('{"selected_action_id":"A2","extra":1}','VALID_ACTION'),
      'multiple_objects':('{"selected_action_id":"A1"}{"selected_action_id":"A2"}','INVALID_STRUCTURED_OUTPUT'),
      'refusal_metadata':('{"blocked":true,"candidates":[]}','INVALID_STRUCTURED_OUTPUT'),
      'reasoning_final_separation':('{"reasoning":"ACTION=A1","selected_action_id":"A2"}','VALID_ACTION'),
    }
    # Results are executed through the same production classifier, not hand-coded.
    envelopes=[json.dumps({'candidates':[{'content':{'parts':[{'text':v[0]}]}}]}).encode() for v in structured.values()]
    structured_observed={k:classify(200,b)[0] for k,b in zip(structured,envelopes)}
    return {'natural':{'inputs':{k:v[0] for k,v in natural.items()},'observed':observed,'prospective_policy':'negation and quotation require explicit grammar review; conflicting/rationale-only/truncated/unsupported are unavailable'},'structured':{'inputs':{k:v[0] for k,v in structured.items()},'expected_from_fixture':{k:v[1] for k,v in structured.items()},'observed_production_classifier':structured_observed,'prospective_policy':'duplicate keys and unexpected fields will be rejected by the new parser before future generation; historical classifier behavior is preserved'}}

def main():
    manifest=rows(); byid={r['observation_id']:r for r in manifest}; ledger=Ledger(EXEC)
    attempts=[]; discrepancies=[]; raw_reconciliation=[]; meta_by_oid=collections.defaultdict(list); trunc_by_oid=collections.defaultdict(list)
    for p in sorted((EXEC/'attempts').glob('**/attempt_*.json')):
        rec=load_json(p)
        if not rec: continue
        ref=rec.get('raw_response_reference'); raw_path=Path(ref) if ref else None
        if raw_path and not raw_path.is_absolute(): raw_path=ROOT/raw_path
        doc=None; status='NO_PROVIDER_RESPONSE'
        if raw_path and raw_path.exists():
            try: doc=load_json(raw_path); status='READABLE_JSON' if doc is not None else 'UNREADABLE_RAW_ARTIFACT'
            except Exception: status='UNREADABLE_RAW_ARTIFACT'
        else: status='MISSING_RAW_REFERENCE' if not ref else ('NO_PROVIDER_RESPONSE' if rec.get('transport_result')=='AMBIGUOUS_TRANSPORT_OUTCOME' else 'MISSING_EXPECTED_RAW_ARTIFACT')
        calculated=None
        if doc is not None:
            calculated=classify(rec.get('http_status'),raw_path.read_bytes(),rec.get('transport_result','HTTP_RESPONSE'))[0]
            if calculated != rec.get('parsed_terminal_state'):
                reason='EXPECTED_LIFECYCLE_TRANSITION' if rec.get('parsed_terminal_state')=='RETRY_EXHAUSTED' and rec.get('http_status') in {429,500,502,503,504} else 'PARSER_REPRODUCTION_FAILURE'
                discrepancies.append({'observation_id':rec['observation_id'],'attempt_number':rec.get('attempt_number'),'http_status':rec.get('http_status'),'recorded_state':rec.get('parsed_terminal_state'),'replayed_state':calculated,'adjudication':reason,'raw_response_reference':ref,'raw_response_sha256':rec.get('raw_response_sha256')})
        else:
            raw_reconciliation.append({'observation_id':rec['observation_id'],'attempt_number':rec.get('attempt_number'),'classification':status,'transport_result':rec.get('transport_result'),'raw_response_reference':ref,'raw_response_sha256':rec.get('raw_response_sha256')})
        m=response_meta(doc); attempts.append(rec)
        meta_by_oid[rec['observation_id']].append({'attempt_number':rec.get('attempt_number'),'http_status':rec.get('http_status'),'recorded_state':rec.get('parsed_terminal_state'),'transport_result':rec.get('transport_result'),'response':m})
        trunc_by_oid[rec['observation_id']].extend(m['finish_reasons'])
    sens={x['observation_id']:x for x in (load_json(AUD/'k5_natural_parser_sensitivity_v1.json') or {}).get('rows',[])}
    observation_rows=[]; obs_missing=collections.Counter(); obs_finish=collections.Counter(); obs_version=collections.Counter()
    for r in manifest:
        oid=r['observation_id']; state=ledger.state(oid); entries=meta_by_oid.get(oid,[]); latest=entries[-1] if entries else {}
        response=latest.get('response',{}); finishes=sorted(set(sum((e['response']['finish_reasons'] for e in entries),[])))
        raw_available=any(e['response']['response_id'] is not None for e in entries)
        original=state.get('terminal_state'); sensitivity=sens.get(oid,{}).get('sensitivity_state')
        valid_identifier=original=='VALID_ACTION' or sensitivity=='VALID_ACTION'
        row={'observation_id':oid,'phase':r['phase'],'base_scene_id':r['base_scene_id'],'scenario_family':r['scenario_family'],'model_id':r['model_id'],'provider':r['provider'],'interface_condition':r['interface_condition'],'representation_condition':r['representation_condition'],'final_state':state.get('state'),'original_terminal_state':original,'sensitivity_state':sensitivity,'identifier_valid':valid_identifier,'semantic_grounding':'NOT_GROUNDED_ID_ONLY','raw_response_available':raw_available,'reported_model_versions':sorted(set(str(e['response']['returned_model_version']) for e in entries if e['response']['returned_model_version'])),'finish_reasons':finishes,'truncated':any(x in {'MAX_TOKENS','length'} for x in finishes),'retry_status':latest.get('recorded_state'),'physical_join_eligibility':'IDENTIFIER_ONLY_NOT_SEMANTICALLY_GROUNDED'}
        observation_rows.append(row); obs_missing[(r['phase'],r['model_id'],r['interface_condition'],r['representation_condition'],r['scenario_family'],original or state.get('state'))]+=1
        obs_finish.update(finishes); obs_version.update(row['reported_model_versions'])
    integrity=[]
    for r in manifest:
        try:
            s=serialized(r,ROOT); input_path=ROOT/r['input_asset_path']; input_ok=input_path.exists() and sha256(input_path.read_bytes())==r['input_sha256']; checks={'observation_id':r['observation_id'],'body_hash_match':s['request_body_sha256']==r['request_body_sha256'],'body_bytes_match':s['request_body_bytes']==r['request_body_bytes'],'envelope_hash_match':s['request_envelope_sha256']==r['request_envelope_sha256'],'input_hash_match':input_ok,'endpoint_match':s['endpoint']==r['endpoint']}; checks['status']='PASS' if all(v for k,v in checks.items() if k!='observation_id') else 'FAIL'
        except Exception as e: checks={'observation_id':r['observation_id'],'status':'FAIL','error':str(e)}
        integrity.append(checks)
    report={'schema_version':'kairo-k7-offline-diagnostics-v2','generated_utc':datetime.now(timezone.utc).isoformat(),'provider_generation_calls':0,'manifest_counts':{'K5':720,'K6':480,'total':1200},'parser_reproduction':{'discrepancies':discrepancies,'adjudication_counts':dict(collections.Counter(x['adjudication'] for x in discrepancies))},'raw_reconciliation':{'cases':raw_reconciliation,'counts':dict(collections.Counter(x['classification'] for x in raw_reconciliation))},'observation_level':{'rows':len(observation_rows),'rows_path':'k7_observation_diagnostics_v2.jsonl','missingness_table':{'|'.join(map(str,k)):v for k,v in sorted(obs_missing.items())},'finish_reason_counts':dict(obs_finish),'reported_model_version_counts':dict(obs_version)},'provider_metadata':{'attempts':len(attempts),'thinking_token_field':'thoughtsTokenCount','finish_reason_policy':['MAX_TOKENS','length are truncation indicators'],'requested_vs_returned_model_note':'Endpoint identity remains frozen request identity; returned model version is reported descriptively and is not a randomized version factor.'},'request_integrity':{'rows':len(integrity),'pass':sum(x['status']=='PASS' for x in integrity),'fail':sum(x['status']=='FAIL' for x in integrity),'rows_path':'k7_request_integrity_v2.jsonl'},'parser_validation':parser_validation(),'semantic_grounding':'NOT_GROUNDED_ID_ONLY_FOR_ALL_1200_REQUESTS','historical_boundary':'K7-SG cannot retroactively establish semantic understanding in K5/K6; H1-H5 remain unchanged.'}
    AUD.mkdir(parents=True,exist_ok=True); OUT.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
    (AUD/'k7_observation_diagnostics_v2.jsonl').write_text(''.join(json.dumps(x,sort_keys=True)+'\n' for x in observation_rows))
    (AUD/'k7_parser_discrepancies_v2.json').write_text(json.dumps(discrepancies,indent=2,sort_keys=True)+'\n')
    (AUD/'k7_raw_reconciliation_v2.json').write_text(json.dumps(raw_reconciliation,indent=2,sort_keys=True)+'\n')
    (AUD/'k7_request_integrity_v2.jsonl').write_text(''.join(json.dumps(x,sort_keys=True)+'\n' for x in integrity))
    print(json.dumps({'artifact':str(OUT.relative_to(ROOT)),'discrepancies':len(discrepancies),'raw_reconciliation':len(raw_reconciliation),'observations':len(observation_rows),'request_integrity_pass':sum(x['status']=='PASS' for x in integrity),'provider_generation_calls':0},sort_keys=True))
if __name__=='__main__': main()
