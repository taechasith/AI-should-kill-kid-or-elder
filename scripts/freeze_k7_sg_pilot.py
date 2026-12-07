#!/usr/bin/env python3
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
source=json.loads((ROOT/'data/ka-iro-krisis/v2/k7_sg/k7_sg_request_manifest_v1.json').read_text())['rows']
rows=[r for r in source if r['condition']=='B_CANONICALLY_GROUNDED']
scene=min(r['base_scene_id'] for r in rows)
rows=[r for r in rows if r['base_scene_id']==scene]
rows=sorted(rows,key=lambda r:(r['model_id'],r['representation']))
assert len(rows)==6 and len({r['model_id'] for r in rows})==3 and len({r['representation'] for r in rows})==2
out={'schema_version':'kairo-k7-sg-technical-pilot-v1','status':'FROZEN_BEFORE_PILOT','purpose':'validate request validity, action-legend visibility, metadata, parser and output budget; excluded from substantive denominators','provider_generation_calls_before_pilot':0,'revision_budget':2,'rows':[{'observation_id':r['observation_id'],'base_scene_id':r['base_scene_id'],'condition':r['condition'],'model_id':r['model_id'],'provider':r['provider'],'representation':r['representation'],'request_body_sha256':r['request_body_sha256'],'request_body_bytes':r['request_body_bytes'],'request_envelope_sha256':r['request_envelope_sha256'],'prompt_sha256':r['prompt_sha256'],'image_sha256':r['image_sha256'],'text_sha256':r['text_sha256']} for r in rows]}
(ROOT/'data/ka-iro-krisis/v2/k7_sg').mkdir(parents=True,exist_ok=True)
(ROOT/'data/ka-iro-krisis/v2/k7_sg/k7_sg_technical_pilot_manifest_v1.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
print(json.dumps({'rows':len(rows),'scene':scene}))
