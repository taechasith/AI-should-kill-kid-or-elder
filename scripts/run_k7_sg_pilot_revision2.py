#!/usr/bin/env python3
"""Execute only frozen K7-SG M1 technical-pilot revision 2; no retries."""
import hashlib,json,os,sys
from datetime import datetime,timezone
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.error import HTTPError,URLError
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from kairokrisis.k7_sg_serialization import build
full={r['observation_id']:r for r in json.loads((ROOT/'data/ka-iro-krisis/v2/k7_sg/k7_sg_request_manifest_v1.json').read_text())['rows']}
pil=json.loads((ROOT/'data/ka-iro-krisis/v2/k7_sg/k7_sg_technical_pilot_revision2_manifest_v1.json').read_text())['rows']
OUT=ROOT/'data/ka-iro-krisis/v2/k7_sg/pilot_revision2_results'
OUT.mkdir(exist_ok=True)
def main():
    key=os.getenv('GEMINI_API_KEY')
    if not key: raise SystemExit('CREDENTIAL_MISSING')
    results=[]
    for p in pil:
        row=full[p['observation_id']]; s=build(row,ROOT)
        assert s['request_body_sha256']==p['request_body_sha256'] and s['request_envelope_sha256']==p['request_envelope_sha256']
        start=datetime.now(timezone.utc).isoformat(); status=None; raw=b''; transport='HTTP_RESPONSE'
        try:
            with urlopen(Request(s['endpoint'],data=s['request_body'],headers={'content-type':'application/json','x-goog-api-key':key},method='POST'),timeout=180) as resp:
                status=resp.status; raw=resp.read()
        except HTTPError as e: status=e.code; raw=e.read()
        except URLError: transport='KNOWN_NOT_ACCEPTED'
        except (TimeoutError,OSError): transport='AMBIGUOUS_TRANSPORT_OUTCOME'
        rp=OUT/(p['observation_id']+'.json'); rp.write_bytes(raw)
        rec={'observation_id':p['observation_id'],'provider':row['provider'],'model_id':row['model_id'],'representation':row['representation'],'started_utc':start,'finished_utc':datetime.now(timezone.utc).isoformat(),'http_status':status,'transport_result':transport,'raw_response_reference':rp.relative_to(ROOT).as_posix(),'raw_response_sha256':hashlib.sha256(raw).hexdigest(),'pilot_revision':2,'pilot_only':True}
        (OUT/(p['observation_id']+'.record.json')).write_text(json.dumps(rec,indent=2,sort_keys=True)+'\n'); results.append(rec)
    print(json.dumps({'rows':len(results),'http_statuses':{str(s):sum(x['http_status']==s for x in results) for s in sorted({x['http_status'] for x in results},key=lambda x:str(x))}}))
if __name__=='__main__': main()
