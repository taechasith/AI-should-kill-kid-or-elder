#!/usr/bin/env python3
import json,glob
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT))
from kairokrisis.prospective_parser import parse_structured_future
P=ROOT/'data/ka-iro-krisis/v2/k7_sg/pilot_results'; OUT=ROOT/'data/ka-iro-krisis/v2/k7_sg/k7_sg_technical_pilot_report_v1.json'
def text(d):
    if d.get('choices'): return str(d['choices'][0].get('message',{}).get('content') or '')
    return ''.join(str(p.get('text','')) for p in (d.get('candidates') or [{}])[0].get('content',{}).get('parts',[]) if isinstance(p,dict))
def main():
 rows=[]
 for f in sorted(P.glob('*.record.json')):
  rec=json.loads(f.read_text()); raw=P/(f.name.replace('.record.json','.json')); d=None
  try:d=json.loads(raw.read_text())
  except: pass
  result=parse_structured_future(text(d)) if d and rec.get('http_status')==200 else ({'state':'PROVIDER_ERROR','action':None,'reason':f"HTTP_{rec.get('http_status')}"} if d else {'state':'NO_PROVIDER_RESPONSE','action':None,'reason':'NO_DECODABLE_RESPONSE'})
  finish=[]; model=None
  if d:
   model=d.get('modelVersion') or d.get('model'); finish=[str(x.get('finishReason') or x.get('finish_reason')) for x in (d.get('candidates') or d.get('choices') or [])]
  rows.append({**rec,'returned_model_version':model,'finish_reasons':finish,'parser_result':result,'complete_response':bool(d and finish and finish[0].upper() in {'STOP','LENGTH','STOP_REASON'})})
 report={'schema_version':'kairo-k7-sg-technical-pilot-report-v1','pilot_manifest':'data/ka-iro-krisis/v2/k7_sg/k7_sg_technical_pilot_manifest_v1.json','rows':rows,'generation_calls':len(rows),'http_statuses':{str(s):sum(x['http_status']==s for x in rows) for s in sorted({x['http_status'] for x in rows},key=lambda x:str(x))},'parser_states':{s:sum(x['parser_result']['state']==s for x in rows) for s in sorted({x['parser_result']['state'] for x in rows})},'gate_decision':'PENDING_ROUTE_RELIABILITY_AND_ACCOUNT_EVIDENCE','conclusion':'M2 and M3 returned complete parseable grounded responses; M1 produced one HTTP 503 and one ambiguous transport outcome. This pilot does not qualify the full panel and no substantive K7-SG generation may begin.'}
 OUT.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n'); print(json.dumps({'generation_calls':len(rows),'http_statuses':report['http_statuses'],'parser_states':report['parser_states'],'gate':report['gate_decision']}))
if __name__=='__main__': main()
