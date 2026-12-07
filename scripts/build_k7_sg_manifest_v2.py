#!/usr/bin/env python3
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
old=json.loads((ROOT/'data/ka-iro-krisis/v2/k7_sg/k7_sg_request_manifest_v1.json').read_text())
rows=[]
for r in old['rows']:
    x=dict(r); x['observation_id']='K7SG-SUB-'+r['observation_id']; x['serialization_amendment']='endpoint_identity_v1'; rows.append(x)
out={'schema_version':'kairo-k7-sg-request-manifest-v2','status':'PROSPECTIVE_FROZEN_BEFORE_SUBSTANTIVE_GENERATION','identity_policy':'endpoint-level frozen; returned model version descriptive','parent_manifest':'data/ka-iro-krisis/v2/k7_sg/k7_sg_request_manifest_v1.json','rows':rows,'planned_substantive_decisions':len(rows),'provider_generation_calls':0}
(ROOT/'data/ka-iro-krisis/v2/k7_sg/k7_sg_request_manifest_v2.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
print(json.dumps({'rows':len(rows),'sha256':hashlib.sha256(json.dumps(out,sort_keys=True,separators=(',',':')).encode()).hexdigest()}))
