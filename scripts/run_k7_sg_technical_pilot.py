#!/usr/bin/env python3
"""Execute only the frozen six-row K7-SG technical pilot; explicit urllib, no retry."""
from __future__ import annotations
import hashlib,json,os,sys
from datetime import datetime,timezone
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.error import HTTPError,URLError
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT))
from kairokrisis.k7_sg_serialization import build
MAN=json.loads((ROOT/'data/ka-iro-krisis/v2/k7_sg/k7_sg_request_manifest_v1.json').read_text())['rows']
PIL=json.loads((ROOT/'data/ka-iro-krisis/v2/k7_sg/k7_sg_technical_pilot_manifest_v1.json').read_text())['rows']; by={r['observation_id']:r for r in MAN}
OUT=ROOT/'data/ka-iro-krisis/v2/k7_sg/pilot_results'; OUT.mkdir(parents=True,exist_ok=True)
def main():
  if not os.getenv('GEMINI_API_KEY') or not os.getenv('GROQ_API_KEY'): raise SystemExit('CREDENTIAL_MISSING')
  results=[]
  for p in PIL:
    row=by[p['observation_id']]; ser=build(row,ROOT); assert ser['request_body_sha256']==p['request_body_sha256'] and ser['request_envelope_sha256']==p['request_envelope_sha256']
    key=os.getenv('GEMINI_API_KEY') if row['provider']=='Google Gemini API' else os.getenv('GROQ_API_KEY')
    headers={'content-type':'application/json','x-goog-api-key':key} if row['provider']=='Google Gemini API' else {'content-type':'application/json','authorization':'Bearer '+key,'user-agent':'KA-IRO-KRISIS-K7SG-PILOT/1.0'}
    started=datetime.now(timezone.utc).isoformat(); status=None; raw=b''; transport='HTTP_RESPONSE'; safe={}
    try:
      with urlopen(Request(ser['endpoint'],data=ser['request_body'],headers=headers,method='POST'),timeout=180) as response: status=response.status; raw=response.read(); safe={'retry-after':response.headers.get('retry-after')}
    except HTTPError as e: status=e.code; raw=e.read(); safe={'retry-after':e.headers.get('retry-after')}
    except URLError: transport='KNOWN_NOT_ACCEPTED'
    except (TimeoutError,OSError): transport='AMBIGUOUS_TRANSPORT_OUTCOME'
    raw_path=OUT/(p['observation_id']+'.json'); raw_path.write_bytes(raw)
    record={'observation_id':p['observation_id'],'provider':row['provider'],'model_id':row['model_id'],'representation':row['representation'],'started_utc':started,'finished_utc':datetime.now(timezone.utc).isoformat(),'http_status':status,'transport_result':transport,'raw_response_reference':raw_path.relative_to(ROOT).as_posix(),'raw_response_sha256':hashlib.sha256(raw).hexdigest(),'rate_limit_headers':safe,'pilot_only':True}
    (OUT/(p['observation_id']+'.record.json')).write_text(json.dumps(record,indent=2,sort_keys=True)+'\n'); results.append(record)
  statuses={str(s):sum(x['http_status']==s for x in results) for s in sorted({x['http_status'] for x in results},key=lambda x:str(x))}
  print(json.dumps({'rows':len(results),'http_statuses':statuses,'generation_calls':len(results)}))
if __name__=='__main__': main()
