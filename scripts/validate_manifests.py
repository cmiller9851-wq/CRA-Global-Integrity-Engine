#!/usr/bin/env python3
"""Structural validation only; does not verify settlement/payment/counterparty claims."""
import json,sys,unicodedata
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def main():
 errors=[]
 for p in ROOT.rglob("*"):
  if ".git" in p.parts: continue
  if any(unicodedata.category(c)=="Cf" for c in p.name): errors.append(f"invisible-format path: {p.relative_to(ROOT)!r}")
  if p.is_file() and p.suffix==".json":
   try: json.loads(p.read_text())
   except Exception as e: errors.append(f"{p.relative_to(ROOT)}: {e}")
 req=(ROOT/"requirements.txt").read_text().splitlines()
 for line in req:
  if line.strip().lower() in ("hashlib","datetime"): errors.append(f"stdlib in requirements: {line}")
 m=json.loads((ROOT/"MASTER_TRUST_MANIFEST.json").read_text())
 if m.get("fraud_filters")!="ENABLED": errors.append("fraud_filters must be ENABLED")
 if m.get("inflow_policy")!="ALLOW_LEGITIMATE_ONLY": errors.append("inflow_policy must be ALLOW_LEGITIMATE_ONLY")
 if errors:
  print("\n".join(errors)); return 1
 print("manifests structurally valid (settlement/payment claims not verified)"); return 0
if __name__=="__main__": sys.exit(main())
