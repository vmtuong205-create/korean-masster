"""Audit public repository assets. Never prints learner data or calls cloud AI."""
import argparse
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from operations import bank_audit

def decode(p):
    result = subprocess.run(["ffmpeg","-nostdin","-v","error","-xerror","-i",str(p),"-f","null","-"],capture_output=True,timeout=30)
    return result.returncode == 0

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--decode",choices=["none","sample","all"],default="sample")
    p.add_argument("--base",help="Also validate every added MP3 and prohibit deletion/overwrite since this Git ref")
    args=p.parse_args()
    result=bank_audit(ROOT)
    files=sorted((ROOT/"audio_bank").glob("*.mp3"))
    selected=files if args.decode=="all" else (files[::max(1,len(files)//24)][:24] if args.decode=="sample" else [])
    if args.base:
        changed=subprocess.check_output(["git","diff","--name-status","--no-renames",args.base,"HEAD","--","audio_bank"],cwd=ROOT,text=True)
        additions=[]
        for line in changed.splitlines():
            status,path=line.split("\t",1)
            if status!="A":raise SystemExit("Existing audio asset modified/deleted; release blocked")
            if path.endswith(".mp3"): additions.append(ROOT/path)
        selected=sorted(set(selected+additions))
    with ThreadPoolExecutor(max_workers=4) as pool:
        success=list(pool.map(decode,selected))
    result["decoded"]=len(selected)
    result["decode_failures"]=success.count(False)
    result["bad_decode_keys"]=[p.stem for p,ok in zip(selected,success) if not ok][:30]
    print(json.dumps(result,ensure_ascii=False,indent=2))
    return int(any(result[k] for k in ("missing_manifest_files","orphan_files","invalid_files","invalid_rows","duplicate_rows","decode_failures")))
if __name__=="__main__":
    raise SystemExit(main())
