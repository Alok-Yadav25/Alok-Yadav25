#!/usr/bin/env python3
"""Refresh the public contribution snapshot using the built-in Actions token."""
import json
import os
from pathlib import Path
import urllib.request
from contribution_calendar import validate_calendar
ROOT=Path(__file__).resolve().parents[1]
QUERY='''query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount contributionLevel}}}}}}'''


def main():
    token=os.environ.get('GH_TOKEN') or os.environ.get('GITHUB_TOKEN')
    if not token:raise SystemExit('GH_TOKEN or GITHUB_TOKEN is required')
    owner=os.environ.get('GITHUB_REPOSITORY_OWNER','Alok-Yadav25')
    request=urllib.request.Request('https://api.github.com/graphql',data=json.dumps({'query':QUERY,'variables':{'login':owner}}).encode(),headers={'Authorization':'Bearer '+token,'Content-Type':'application/json','User-Agent':'profile-contribution-calendar'})
    with urllib.request.urlopen(request,timeout=30) as response:result=json.load(response)
    if result.get('errors'):raise RuntimeError('Contribution request failed: '+json.dumps(result['errors']))
    calendar=result['data']['user']['contributionsCollection']['contributionCalendar']
    validate_calendar(calendar)
    (ROOT/'data/contributions.json').write_text(json.dumps(calendar,separators=(',',':'))+'\n')
    print('Updated contribution snapshot from GitHub.')


if __name__=='__main__':main()
