import json,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def test_k7_sg_runner_dry_run_covers_manifest_without_network():
 r=subprocess.run([sys.executable,'scripts/run_k7_sg_substantive.py','--dry-run'],cwd=ROOT,capture_output=True,text=True,check=True)
 assert '"planned": 1296' in r.stdout and '"substantive_generation_calls": 1296' in r.stdout
