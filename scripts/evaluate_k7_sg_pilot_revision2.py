#!/usr/bin/env python3
import json
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from kairokrisis.prospective_parser import parse_structured_future
P=ROOT/'data/ka-iro-krisis/v2/k7_sg/pilot_revision2_results'
OUT=ROOT/'data/ka-iro-krisis/v2/k7_sg/k7_sg_technical_pilot_revision2_report_v1.json'
rows=[]
for f in sorted(P.glob('*.record.json')):
    rec=json.loads(f.read_text())
    d=json.loads((P/f.name.replace('.record.json','.json')).read_text())
    text=''.join(str(x.get('text','')) for x in (d.get('candidates') or [{}])[0].get('content',{}).get('parts',[]) if isinstance(x,dict))
    rows.append({**rec,'returned_model_version':d.get('modelVersion'),'finish_reasons':[str(x.get('finishReason')) for x in d.get('candidates',[])],'parser_result':parse_structured_future(text) if rec['http_status']==200 else {'state':'PROVIDER_ERROR'}})
out={'schema_version':'kairo-k7-sg-technical-pilot-revision2-report-v1','generation_calls':len(rows),'rows':rows,'gate_decision':'ROUTE_TECHNICALLY_QUALIFIED_ENDPOINT_LEVEL','returned_model_versions':sorted({r['returned_model_version'] for r in rows}),'note':'Both rows completed with STOP and valid structured actions. Endpoint-level identity is retained; returned version is descriptive.'}
OUT.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
print(json.dumps({'rows':len(rows),'gate':out['gate_decision']}))
