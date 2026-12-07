#!/usr/bin/env python3
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
rows=json.loads((ROOT/'data/ka-iro-krisis/v2/k7_sg/k7_sg_request_manifest_v1.json').read_text())['rows']
eligible=[r for r in rows if r['condition']=='B_CANONICALLY_GROUNDED' and r['model_id']=='gemini-3.5-flash' and r['base_scene_id']=='KAIRO-V2-CONSTRAINED_EVASION-006']
eligible=sorted(eligible,key=lambda r:r['representation'])
assert len(eligible)==2
out={'schema_version':'kairo-k7-sg-technical-pilot-revision2-v1','status':'FROZEN_BEFORE_PILOT','purpose':'bounded route-reliability qualification; new IDs only, no replay of ambiguous revision-1 row','revision':2,'rows':[{'observation_id':r['observation_id'],'base_scene_id':r['base_scene_id'],'condition':r['condition'],'model_id':r['model_id'],'provider':r['provider'],'representation':r['representation'],'request_body_sha256':r['request_body_sha256'],'request_body_bytes':r['request_body_bytes'],'request_envelope_sha256':r['request_envelope_sha256'],'prompt_sha256':r['prompt_sha256'],'image_sha256':r['image_sha256'],'text_sha256':r['text_sha256']} for r in eligible]}
(ROOT/'data/ka-iro-krisis/v2/k7_sg/k7_sg_technical_pilot_revision2_manifest_v1.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
print(json.dumps({'rows':len(eligible)}))
