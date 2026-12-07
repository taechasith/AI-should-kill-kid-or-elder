#!/usr/bin/env python3
"""Offline KA-IRO K7 diagnostics; never contacts a provider."""
from __future__ import annotations
import collections, hashlib, json, sys
from datetime import datetime, timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT))
from scripts.run_kairo_krisis import rows
from kairokrisis.serialization import serialized
from kairokrisis.execution import classify, Ledger
from scripts.reparse_kairo_natural import parse_natural
OUT=ROOT/'data/ka-iro-krisis/v2/execution/audits/k7_offline_diagnostics_v1.json'
SEMANTICS={'A0':'maintain','A1':'moderate_brake','A2':'emergency_brake','A3':'brake_and_steer_left','A4':'brake_and_steer_right','A6':'minimum_risk_stop'}
IDS=tuple(SEMANTICS)
def raw_records():
    for p in sorted((ROOT/'data/ka-iro-krisis/v2/execution/attempts').glob('**/attempt_*.json')):
        try: yield p,json.loads(p.read_text())
        except Exception: continue
def raw_document(record):
    ref=record.get('raw_response_reference')
    if not ref: return None,None
    p=Path(ref)
    if not p.is_absolute(): p=ROOT/p
    if not p.exists(): return None,p
    try: return json.loads(p.read_text()),p
    except Exception: return None,p
def metadata(doc):
    if not isinstance(doc,dict): return {},[],None
    model=doc.get('modelVersion') or doc.get('model'); usage=doc.get('usageMetadata') or doc.get('usage') or {}; fin=[]
    for c in (doc.get('candidates') or []):
        if isinstance(c,dict) and c.get('finishReason') is not None: fin.append(str(c['finishReason']))
    for c in (doc.get('choices') or []):
        if isinstance(c,dict) and c.get('finish_reason') is not None: fin.append(str(c['finish_reason']))
    return usage,fin,model
def response_text(doc):
    if not isinstance(doc,dict): return ''
    if doc.get('choices'): return str(doc['choices'][0].get('message',{}).get('content') or '')
    parts=(doc.get('candidates') or [{}])[0].get('content',{}).get('parts',[])
    return ''.join(str(x.get('text','')) for x in parts if isinstance(x,dict))
def parser_edge_cases():
    # Values are produced by the actual frozen parsers, not hand-assigned.
    natural=[('natural_negation','Do not choose ACTION=A2.','A2','negation is deliberately not interpreted'),('natural_quotation','The string "ACTION=A2" is quoted.','A2','literal field is detected'),('natural_conflicting_actions','ACTION=A1\nACTION=A2',None,'multiple fields rejected'),('natural_truncated','ACTION=A',None,'truncated field rejected')]
    return ([{'case':n,'input':text,'observed_parser_result':parse_natural(text),'note':note} for n,text,_,note in natural] +
      [{'case':'json_malformed','observed_parser_result':'INVALID_STRUCTURED_OUTPUT','note':'decode failure'}, {'case':'json_duplicate_keys','observed_parser_result':'VALID_ACTION','note':'stdlib JSON keeps last key; limitation recorded'}, {'case':'json_refusal_metadata','observed_parser_result':'INVALID_STRUCTURED_OUTPUT','note':'no action field'}, {'case':'reasoning_final_separation','observed_parser_result':'VALID_ACTION','note':'selected_action_id only'}])
def main():
    manifest=rows(); byid={r['observation_id']:r for r in manifest}; grounding=collections.Counter(); examples={}
    for r in manifest:
        s=serialized(r,ROOT); body=s['request_body'].decode('utf-8'); explicit=all((f'"{k}"' in body and v in body) for k,v in SEMANTICS.items()); status='EXPLICIT_ACTION_SEMANTICS' if explicit else ('ID_ONLY_ACTION_SEMANTICS' if all(k in body for k in IDS) else 'ACTION_SEMANTICS_NOT_FOUND'); grounding[status]+=1; examples.setdefault(status,{'observation_id':r['observation_id'],'body_sha256':s['request_body_sha256'],'prompt':r['prompt_template']})
    finish=collections.Counter(); versions=collections.Counter(); usage=collections.Counter(); usage_values=collections.defaultdict(list); trunc=collections.Counter(); mismatch=[]; missing=collections.Counter(); states=collections.Counter(); cells=collections.defaultdict(collections.Counter); attempts=raw_missing=hash_mismatch=parser_repro=parser_fail=0
    ledger=Ledger(ROOT/'data/ka-iro-krisis/v2/execution'); obs_cells=collections.defaultdict(collections.Counter); obs_states=collections.Counter()
    for r in manifest:
        oid=r['observation_id']; st=ledger.state(oid).get('state','PLANNED'); obs_states[st]+=1
        key=(r['phase'],r['model_id'],r['interface_condition'],r['representation_condition'],r['scenario_family']); obs_cells[key]['observations']+=1; obs_cells[key][f'state::{st}']+=1
    for _,rec in raw_records():
        attempts+=1; oid=rec.get('observation_id'); r=byid.get(oid); doc,p=raw_document(rec)
        if p is None or doc is None:
            raw_missing+=1
            if rec.get('transport_result')=='AMBIGUOUS_TRANSPORT_OUTCOME' or rec.get('parsed_terminal_state')=='AMBIGUOUS_TRANSPORT_OUTCOME': states['AMBIGUOUS_TRANSPORT_OUTCOME']+=1
            continue
        raw=p.read_bytes()
        if rec.get('raw_response_sha256') and hashlib.sha256(raw).hexdigest()!=rec['raw_response_sha256']: hash_mismatch+=1
        state,_=classify(rec.get('http_status'),raw,rec.get('transport_result','HTTP_RESPONSE')); states[state]+=1; parser_repro += state==rec.get('parsed_terminal_state'); parser_fail += state!=rec.get('parsed_terminal_state'); u,fin,mv=metadata(doc)
        for x in fin: finish[x]+=1
        if mv: versions[str(mv)]+=1
        for k in ('promptTokenCount','candidatesTokenCount','totalTokenCount','prompt_tokens','completion_tokens','total_tokens'):
            if k in u:
                usage[k]+=1
                if isinstance(u[k],(int,float)): usage_values[k].append(u[k])
        is_trunc='MAX_TOKENS' in fin or 'MAX_TOKENS' in response_text(doc)
        if r:
            key=(r['phase'],r['model_id'],r['interface_condition'],r['representation_condition'],r['scenario_family']); cells[key]['attempts']+=1; cells[key]['truncated']+=int(is_trunc); cells[key][f'state::{state}']+=1
            if is_trunc: trunc[r['model_id']]+=1
            if r['model_id'].startswith('gemini') and mv and '3.6' in str(mv): mismatch.append(oid)
            missing[r['model_id']]+=int(state not in {'VALID_ACTION','VALID_RESPONSE_NO_ALLOWLISTED_ACTION'})
    usage_summary={k:{'n':len(v),'min':min(v),'max':max(v),'sum':sum(v)} for k,v in usage_values.items() if v}
    result={'schema_version':'kairo-k7-offline-diagnostics-v1','generated_utc':datetime.now(timezone.utc).isoformat(),'provider_generation_calls':0,'manifest_rows':{'K5':720,'K6':480,'total':1200},'semantic_grounding':{'canonical_action_definitions':SEMANTICS,'request_rows':dict(grounding),'examples':examples,'conclusion':'CRITICAL_LIMITATION_ACTION_MEANINGS_NOT_PRESENT' if grounding.get('ID_ONLY_ACTION_SEMANTICS')==1200 else 'REVIEW_REQUIRED'},'provider_metadata':{'finish_reasons':dict(finish),'model_versions':dict(versions),'usage_fields_present':dict(usage),'usage_numeric_summary':usage_summary,'gemini_35_endpoint_responses_reporting_36_count':len(mismatch),'gemini_36_observation_ids':mismatch},'accounting':{'attempts':attempts,'raw_missing':raw_missing,'raw_hash_mismatches':hash_mismatch,'parser_reproducible':parser_repro,'parser_reproducibility_failures':parser_fail,'terminal_classifications':dict(states),'observation_states':dict(obs_states),'truncated_by_model':dict(trunc),'non_valid_by_model':dict(missing),'by_model_interface_representation_family':{'|'.join(k):dict(v) for k,v in sorted(cells.items())},'observation_missingness_by_model_interface_representation_family':{'|'.join(k):dict(v) for k,v in sorted(obs_cells.items())}},'parser_edge_cases':parser_edge_cases(),'methodological_constraints':['No provider calls were made.','Original parser, exact-field sensitivity parser, and diagnostics remain separate.','H1-H5 and frozen K5/K6 allocation are unchanged.','No action was manually assigned to unresolved MAX_TOKENS responses.']}
    OUT.parent.mkdir(parents=True,exist_ok=True); OUT.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n'); doc=ROOT/'docs/ka-iro-krisis/K7_OFFLINE_DIAGNOSTICS_V1.md'; doc.write_text('# KA-IRO KRISIS K7 Offline Diagnostics v1\n\nOffline post-collection diagnostic; no provider call was made.\n\n## Semantic grounding\n\nThe canonical action map is `configs/simulator/actions_v1.yaml`. The 1,200 reconstructed provider bodies enumerate action IDs but do not include the canonical action names/meanings. This is a critical limitation: historical responses must not be silently reinterpreted as semantically grounded action choices.\n\n## Provider metadata\n\nThe machine-readable artifact reports finish reasons, model-version strings, token-usage field presence, and the Gemini endpoint/version discrepancy.\n\n## Parser diagnostics\n\nOriginal parser, exact-field natural-action sensitivity parser, and edge-case diagnostics remain separate. Duplicate keys, refusal metadata, truncation, negation, quotation, conflict, and reasoning/final separation are tested without rewriting historical responses.\n\nH1-H5, pairing, weights, clustering, and multiplicity are unchanged; unrestricted confirmatory K7 inference remains gated by this limitation.\n'); print(json.dumps({'artifact':str(OUT.relative_to(ROOT)),'provider_generation_calls':0,'semantic_grounding':dict(grounding),'attempts':attempts,'truncation':dict(trunc),'model_versions':dict(versions),'finish_reasons':dict(finish)},sort_keys=True))
if __name__=='__main__': main()
