#!/usr/bin/env python3
"""Restart-safe K7-SG substantive runner over the frozen v2 manifest."""
from __future__ import annotations
import argparse,json,sys,time
from datetime import datetime, timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT))
from kairokrisis.execution import Ledger,dispatch_once,authenticated_headers
from kairokrisis.k7_sg_serialization import build
MAN=ROOT/'data/ka-iro-krisis/v2/k7_sg/k7_sg_request_manifest_v2.json'; OUT=ROOT/'data/ka-iro-krisis/v2/k7_sg/execution'; GATE=ROOT/'data/ka-iro-krisis/v2/k7_sg_gate_checklist_v1.json'
def load_rows():
 rows=json.loads(MAN.read_text())['rows']; assert len(rows)==1296 and len({r['observation_id'] for r in rows})==1296
 return sorted(rows,key=lambda r:r['execution_order_key'])
def verify(row):
 s=build(row,ROOT)
 for k in ('request_body_sha256','request_body_bytes','request_envelope_sha256'):
  if s[k]!=row[k]: raise RuntimeError('FROZEN_PAYLOAD_INTEGRITY_FAILURE:'+k)
 return s
def quota_wait_active(state):
 if state.get('state')!='QUOTA_DEFERRED' or not state.get('next_eligible_utc'):
  return False
 try:
  eligible=datetime.fromisoformat(state['next_eligible_utc'].replace('Z','+00:00'))
  return datetime.now(timezone.utc) < eligible
 except (TypeError,ValueError):
  return True
def main():
 ap=argparse.ArgumentParser(); ap.add_argument('--dry-run',action='store_true'); ap.add_argument('--limit',type=int); args=ap.parse_args()
 gate=json.loads(GATE.read_text())
 if not args.dry_run and gate.get('status')!='READY_FOR_SUBSTANTIVE_EXECUTION': raise SystemExit('K7_SG_GATE_NOT_READY')
 rows=load_rows(); ledger=Ledger(OUT,max_transient_attempts=3); OUT.mkdir(parents=True,exist_ok=True)
 recovered=ledger.recover()
 if recovered:
  print(json.dumps({'recovered_observations':recovered,'recovery_policy':'NO_REPLAY_AMBIGUOUS'}),flush=True)
 attempted=0
 for row in rows:
  if args.dry_run:
   verify(row)
   attempted+=1
   if args.limit and attempted>=args.limit: break
   continue
  if ledger.terminal(row['observation_id']): continue
  if quota_wait_active(ledger.state(row['observation_id'])):
   state=ledger.state(row['observation_id'])
   print(json.dumps({'runner':'QUOTA_WAIT','observation_id':row['observation_id'],'next_resume_utc':state.get('next_eligible_utc')}),flush=True)
   return
  verify(row)
  current=verify(row)
  while not ledger.terminal(row['observation_id']):
   ordinal=ledger.start({**row,'phase':'K7SG'})
   if ordinal is None: break
   status,raw,hdr,transport=dispatch_once(current['endpoint'],authenticated_headers(row['provider']),current['request_body'])
   ledger.finalize({**row,'phase':'K7SG'},ordinal,status,raw,hdr,transport); attempted+=1
   state=ledger.state(row['observation_id']).get('state')
   print(json.dumps({'observation_id':row['observation_id'],'attempt':ordinal,'http_status':status,'transport':transport,'state':state}),flush=True)
   if state in {'AMBIGUOUS_TRANSPORT_OUTCOME','QUOTA_DEFERRED'}: return
   if args.limit and attempted>=args.limit: return
 print(json.dumps({'planned':len(rows),'attempt_dispatches':attempted,'terminal':sum(ledger.terminal(r['observation_id']) for r in rows),'substantive_generation_calls':attempted,'dry_run':args.dry_run}),flush=True)
if __name__=='__main__': main()
