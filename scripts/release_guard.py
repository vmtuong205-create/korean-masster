"""Read-only preparation of a narrowly scoped rollback of the tip release.
Never deploys, changes refs, reads secrets, restores DBs or modifies the repo.
"""
import argparse
import re
import subprocess

def git(*args):
    return subprocess.check_output(["git",*args],text=True).strip()

def plan(bad, stable):
    if not all(re.fullmatch(r"[a-f0-9]{40}", s) for s in (bad,stable)):
        raise ValueError("Use the exact 40-character commit SHAs")
    head = git("rev-parse","HEAD")
    if head != bad:
        raise ValueError("The release is no longer the current checkout tip")
    parents = git("rev-list","--parents","-n","1",bad).split()
    if parents != [bad,stable]:
        raise ValueError("Stable must be the single direct parent of the release")
    files = git("diff","--name-only","--no-renames",stable,bad).splitlines()
    allowed = {"index.html","operations.py","server.py","MAINTENANCE.md","README.md"}
    blocked = [p for p in files if p not in allowed and not p.startswith(("tests/",".github/workflows/","scripts/release_guard.py"))]
    if blocked:
        raise ValueError("Manual review required: rollback would affect "+", ".join(blocked))
    return files

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--release",required=True)
    p.add_argument("--stable",required=True)
    a=p.parse_args()
    try:
        files=plan(a.release,a.stable)
    except (ValueError,subprocess.CalledProcessError) as e:
        raise SystemExit(str(e))
    print("ROLLBACK PLAN ONLY; database and production unchanged.")
    print("Files:",", ".join(files))
    print("After confirming server schema compatibility and current main SHA, create a reviewed revert: git revert "+a.release)
    print("Run Beta validation before pushing and verify Render after deploy.")
if __name__=="__main__":
    main()
