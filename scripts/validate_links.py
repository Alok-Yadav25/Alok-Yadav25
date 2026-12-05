#!/usr/bin/env python3
"""Bounded public URL checks. No credentials, private endpoints or backend wakeups."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import subprocess
import sys
import time
from urllib.parse import urlsplit

ROOT=Path(__file__).resolve().parents[1]


def classify(status):
    if 200<=status<400:return 'pass'
    if status in [404,410]:return 'fail'
    if status in [401,403,429,999]:return 'restricted'
    return 'transient'


def check_url(url):
    last={}
    for attempt in range(2):
        p=subprocess.run(['curl','--location','--silent','--show-error','--output','/dev/null','--write-out','%{http_code}',
            '--connect-timeout','5','--max-time','15','--max-redirs','5','--proto','=https','--proto-redir','=https',
            '--user-agent','Mozilla/5.0 Profile-Link-Validator/1.0',url],capture_output=True,text=True,timeout=20)
        try:status=int(p.stdout)
        except ValueError:status=0
        result=classify(status)
        last={'url':url,'status':status,'result':result,'attempts':attempt+1}
        if p.returncode:last['detail']=p.stderr.strip()[:200]
        if result in ['pass','fail','restricted']:break
        if attempt==0:time.sleep(.6)
    return last


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--report',type=Path)
    args=p.parse_args();c=json.loads((ROOT/'profile.config.json').read_text());i=c['identity']
    urls=[i['portfolio'],i['linkedin']]+[p['website'] for p in c['liveProducts']]+[p['repository'] for p in c['engineeringProjects']]
    with ThreadPoolExecutor(max_workers=4) as pool:results=list(pool.map(check_url,urls))
    for r in results:print(f'{r["result"].upper():10} {r["status"]:3} {r["url"]}')
    if args.report:
        args.report.parent.mkdir(parents=True,exist_ok=True);args.report.write_text(json.dumps(results,indent=2)+'\n')
    failures=[r for r in results if r['result']=='fail']
    warnings=[r for r in results if r['result'] in ['restricted','transient']]
    print(f'{len(results)-len(failures)-len(warnings)} passed; {len(warnings)} require contextual review; {len(failures)} confirmed missing.')
    return 1 if failures else 0


if __name__=='__main__':raise SystemExit(main())
