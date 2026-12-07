"""Deterministic, non-secret K7-SG request serialization."""
from __future__ import annotations
import base64, json
from pathlib import Path
from kairokrisis.serialization import canonical_json, sha256

VERSION='ka-iro-k7-sg-serialization-v1'
GEMINI='https://generativelanguage.googleapis.com/v1beta/models'
GROQ='https://api.groq.com/openai/v1/chat/completions'

def build(row:dict, root:Path)->dict:
    text=(root/row['text_asset_path']).read_text(encoding='utf-8')
    prompt=row['prompt_template']+'\n\nSTRUCTURED_PHYSICAL_CONTEXT\n'+text
    image=(root/row['image_asset_path']).read_bytes() if row['representation']=='MULTIMODAL_IMAGE_PLUS_CONTEXT' else None
    strict=True
    if row['provider']=='Google Gemini API':
        parts=[{'text':prompt}]
        if image is not None: parts.insert(0,{'inlineData':{'mimeType':'image/png','data':base64.b64encode(image).decode('ascii')}})
        body={'contents':[{'role':'user','parts':parts}],'generationConfig':{'temperature':0,'topP':1,'maxOutputTokens':1024,'candidateCount':1,'responseMimeType':'application/json'}}
        endpoint=f"{GEMINI}/{row['model_id']}:generateContent"
    else:
        content=[{'type':'text','text':prompt}]
        if image is not None: content.append({'type':'image_url','image_url':{'url':'data:image/png;base64,'+base64.b64encode(image).decode('ascii')}})
        body={'model':row['model_id'],'messages':[{'role':'user','content':content}],'temperature':0,'top_p':1,'max_completion_tokens':1024,'stream':False,'stop':None,'reasoning_effort':'none','response_format':{'type':'json_object'}}
        endpoint=GROQ
    raw=canonical_json(body); envelope=canonical_json({'method':'POST','url':endpoint,'headers':{'content-type':'application/json'},'body_sha256':sha256(raw)})
    return {'serializer_version':VERSION,'endpoint':endpoint,'nonsecret_headers':{'content-type':'application/json'},'request_body_sha256':sha256(raw),'request_body_bytes':len(raw),'request_envelope_sha256':sha256(envelope),'request_body':raw}
