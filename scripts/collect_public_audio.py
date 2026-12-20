"""Collect public learning audio only: built-in curriculum and approved public library.
Run in an isolated, signed-out browser, never use a learner account or cookies.
"""
import argparse
import json
import re
import subprocess
from pathlib import Path
from urllib.request import urlopen, Request
from playwright.sync_api import sync_playwright

SITES = ("https://lumora-masster-beta.onrender.com/api/library", "https://lumora-masster.onrender.com/api/library")
LIMIT = 16_000_000
def valid(level, text):
    return type(level) is int and 0 <= level <= 6 and isinstance(text, str) and 1 <= len(text.strip()) <= 300 and re.search('[가-힣]', text)
def add(out, level, text):
    if valid(level, text):
        # Generic conversational phrases use level 1 for the existing bundled
        # manifest format; the text/voice cache key is independent of level.
        out.add((max(1, level), text.strip()))
def approved_library(url, out):
    try:
        with urlopen(Request(url, headers={"Accept":"application/json", "User-Agent":"Lumi-public-audio/1.0"}), timeout=45) as response:
            raw=response.read(LIMIT+1)
        if len(raw)>LIMIT: raise ValueError("Public library too large")
        items=json.loads(raw)["items"]
        if not isinstance(items,list): raise ValueError("Invalid library")
        for item in items:
            if not isinstance(item,dict): continue
            row=item.get("row"); lv=item.get("level"); kind=item.get("kind")
            if not isinstance(row,list): continue
            if kind=="words" and len(row)==4:
                add(out,lv,row[0]); add(out,lv,row[2])
            elif kind=="grammar" and len(row)==3: add(out,lv,row[2])
            elif kind=="phrases" and len(row)==3: add(out,lv,row[0])
    except Exception as exc:
        print(f"Public curriculum unavailable at {url}: {type(exc).__name__}; will retry next run.")
def collect_source(browser, source, out):
    marker="async function catalog(){"
    if source.count(marker)!=1:
        raise RuntimeError("Public audio catalog marker changed")
    # Inject a temporary, local-only hook in the application copy; retain the
    # site's own publicRows filter and include built-in example sentences.
    hook="window.__lumiOfflineRows=()=>{const x=publicRows();for(let i=0;i<6;i++){const fixed=new Set(lmFixedWords[i]);for(const w of data[i])if(fixed.has(w[0]))x.add(i+1,w[2]);}return x.rows;};\n"
    content=source.replace(marker,hook+marker)
    context=browser.new_context(service_workers="block")
    page=context.new_page()
    def route(r):
        if r.request.url=="http://lumi-catalog.test/":
            r.fulfill(status=200,content_type="text/html; charset=utf-8",body=content)
        elif "/api/" in r.request.url:
            r.fulfill(status=200,json={"items":[],"user":None,"version":"test"})
        else:
            r.fulfill(status=404,body="")
    page.route("**/*",route)
    try:
        page.goto("http://lumi-catalog.test/",wait_until="domcontentloaded",timeout=45000)
        page.wait_for_function("typeof window.__lumiOfflineRows === 'function'",timeout=15000)
        values=page.evaluate("window.__lumiOfflineRows()")
        if not isinstance(values,list) or len(values)<1000: raise RuntimeError("Unexpectedly small public catalog")
        for value in values:
            if isinstance(value,list) and len(value)==2: add(out,*value)
    finally:
        context.close()
def main():
    parser=argparse.ArgumentParser();parser.add_argument("--output",required=True,type=Path);parser.add_argument("--html",action="append",type=Path)
    args=parser.parse_args()
    sources=[p.read_text(encoding="utf-8") for p in (args.html or [Path("index.html")])]
    if not args.html:
        sources.append(subprocess.check_output(["git","show","origin/main:index.html"]).decode("utf-8"))
    out=set()
    with sync_playwright() as p:
        browser=p.chromium.launch()
        try:
            for source in sources: collect_source(browser,source,out)
        finally: browser.close()
    for url in SITES: approved_library(url,out)
    if len(out)<1000: raise RuntimeError("Public catalog unexpectedly empty")
    args.output.write_text(json.dumps(sorted(out),ensure_ascii=False)+"\n",encoding="utf-8")
    print(f"Collected {len(out)} public level/text entries, {len(set(t for _,t in out))*2} voice targets.")
if __name__=="__main__": main()
