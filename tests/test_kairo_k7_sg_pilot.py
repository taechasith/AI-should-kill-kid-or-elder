import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def test_pilot_is_separate_and_gate_remains_closed():
 d=json.loads((ROOT/'data/ka-iro-krisis/v2/k7_sg/k7_sg_technical_pilot_report_v1.json').read_text())
 assert d['generation_calls']==6
 assert d['gate_decision']=='PENDING_ROUTE_RELIABILITY_AND_ACCOUNT_EVIDENCE'
 assert d['http_statuses'].get('503')==1
