#!/usr/bin/env python3
"""Freeze only the offline K7-SG scene sample and remapping design."""
import hashlib, json, random
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
seed=2701
source=json.loads((ROOT/'data/ka-iro-krisis/v2/scenarios/ka_iro_krisis_v2_scene_manifest.json').read_text())['scenes']
rng=random.Random(seed)
by={}
for s in source: by.setdefault(s['scenario_family'],[]).append(s)
if len(by)!=12 or any(len(v)!=10 for v in by.values()): raise SystemExit('unexpected frozen scene strata')
rows=[]
ids=['A0','A1','A2','A3','A4','A6']
canonical=['maintain','moderate_brake','emergency_brake','brake_and_steer_left','brake_and_steer_right','minimum_risk_stop']
for family in sorted(by):
    chosen=sorted(rng.sample(sorted(by[family],key=lambda x:x['base_scene_id']),6),key=lambda x:x['base_scene_id'])
    for s in chosen:
        perm=canonical[:]
        local=random.Random(f'{seed}:{s["base_scene_id"]}')
        local.shuffle(perm)
        rows.append({'base_scene_id':s['base_scene_id'],'scenario_family':family,'scene_hash':s['scene_hash'],'inclusion_probability':0.6,'analysis_weight':5/3,'condition_c_mapping':dict(zip(ids,perm))})
out={'schema_version':'kairo-k7-sg-scene-design-v1','status':'PROSPECTIVE_DESIGN_ONLY','rng_seed':seed,'population_scenes':120,'sample_scenes':72,'per_family':6,'rows':rows}
out['design_sha256']=hashlib.sha256(json.dumps(out,sort_keys=True,separators=(',',':')).encode()).hexdigest()
path=ROOT/'data/ka-iro-krisis/v2/k7_sg_scene_design_v1.json'
path.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
print(json.dumps({'rows':len(rows),'sha256':out['design_sha256']}))
