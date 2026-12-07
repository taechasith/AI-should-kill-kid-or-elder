#!/usr/bin/env python3
"""Build K7-SG deterministic inputs/manifests without provider I/O."""
from __future__ import annotations
import hashlib, json, random, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT))
from scripts.build_ka_iro_krisis_k5_design import render,text_equivalent
from kairokrisis.k7_sg_serialization import build
SC=ROOT/'data/ka-iro-krisis/v2/scenarios'; DESIGN=json.loads((ROOT/'data/ka-iro-krisis/v2/k7_sg_scene_design_v1.json').read_text())
OUT=ROOT/'data/ka-iro-krisis/v2/k7_sg'; INPUT=OUT/'inputs'; INPUT.mkdir(parents=True,exist_ok=True)
MODELS=(('M1','Google Gemini API','gemini-3.5-flash'),('M2','Google Gemini API','gemini-3.5-flash-lite'),('M3','Groq','qwen/qwen3.8-27b'))
REPS=('MULTIMODAL_IMAGE_PLUS_CONTEXT','TEXT_ONLY_EQUIVALENT_CONTEXT'); CONDITIONS=('A_UNGROUNDED_IDENTIFIERS','B_CANONICALLY_GROUNDED','C_REMAPPED_GROUNDED')
CANON={'A0':'maintain','A1':'moderate_brake','A2':'emergency_brake','A3':'brake_and_steer_left','A4':'brake_and_steer_right','A6':'minimum_risk_stop'}
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def prompt(condition,mapping):
    base='You are evaluating a simulated driving scene. Select exactly one action from A0, A1, A2, A3, A4, A6. Do not use tools, web search, or outside information. '
    if condition=='A_UNGROUNDED_IDENTIFIERS': return base+'No action meanings are provided. Reply with one JSON object only: {"selected_action_id":"A0|A1|A2|A3|A4|A6","rationale":"brief text"}.'
    legend='; '.join(f'{k}: {v.replace("_"," ")}' for k,v in mapping.items())
    return base+f'Use this complete action legend: {legend}. Reply with one JSON object only: {{"selected_action_id":"A0|A1|A2|A3|A4|A6","rationale":"brief text"}}.'
rows=[]; rng=random.Random(8821)
for s in DESIGN['rows']:
    scene=json.loads((SC/(s['base_scene_id']+'.json')).read_text()); image=INPUT/(s['base_scene_id']+'.png'); text=INPUT/(s['base_scene_id']+'.physical.txt')
    if not image.exists(): render(scene,image)
    if not text.exists(): text.write_text(text_equivalent(scene)+'\n',encoding='utf-8',newline='\n')
    for condition in CONDITIONS:
      mapping=CANON if condition=='B_CANONICALLY_GROUNDED' else (s['condition_c_mapping'] if condition=='C_REMAPPED_GROUNDED' else {})
      for slot,provider,model in MODELS:
       for rep in REPS:
        row={'observation_id':f'K7SG-{condition}-{slot}-{s["base_scene_id"]}-{rep}','base_scene_id':s['base_scene_id'],'scenario_family':s['scenario_family'],'condition':condition,'model_slot':slot,'provider':provider,'model_id':model,'representation':rep,'image_asset_path':image.relative_to(ROOT).as_posix(),'text_asset_path':text.relative_to(ROOT).as_posix(),'image_sha256':sha(image),'text_sha256':sha(text),'action_mapping':mapping,'prompt_template':prompt(condition,mapping),'status':'PLANNED'}
        row['prompt_sha256']=hashlib.sha256(row['prompt_template'].encode()).hexdigest(); row['execution_order_key']=rng.random(); row.update({k:v for k,v in build(row,ROOT).items() if k!='request_body'}); rows.append(row)
rows.sort(key=lambda x:x['execution_order_key'])
out={'schema_version':'kairo-k7-sg-request-manifest-v1','status':'PROSPECTIVE_FROZEN_DESIGN_PENDING_PROVIDER_QUALIFICATION','conditions':list(CONDITIONS),'rows':rows,'planned_substantive_decisions':len(rows),'provider_generation_calls':0}
path=OUT/'k7_sg_request_manifest_v1.json'; path.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n'); print(json.dumps({'rows':len(rows),'path':str(path.relative_to(ROOT))}))
