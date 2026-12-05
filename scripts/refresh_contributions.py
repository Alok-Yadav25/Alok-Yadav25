#!/usr/bin/env python3
"""Refresh the public contribution snapshot using the built-in Actions token."""
import json
import os
from pathlib import Path
import urllib.request
from datetime import datetime, time, timedelta, timezone
from zoneinfo import ZoneInfo
from contribution_calendar import validate_calendar
ROOT=Path(__file__).resolve().parents[1]
QUERY='''query($login:String!,$from:DateTime!,$to:DateTime!){user(login:$login){contributionsCollection(from:$from,to:$to){contributionCalendar{totalContributions weeks{contributionDays{date contributionCount contributionLevel}}}}}}'''


def calendar_window(now=None):
    """Include the owner's current calendar date even before UTC midnight."""
    now=now or datetime.now(timezone.utc)
    local_day=now.astimezone(ZoneInfo('Asia/Kolkata')).date()
    end=datetime.combine(local_day,time(23,59,59),tzinfo=timezone.utc)
    start=end-timedelta(days=365)
    return {'from':start.isoformat().replace('+00:00','Z'),'to':end.isoformat().replace('+00:00','Z')}


def main():
    token=os.environ.get('GH_TOKEN') or os.environ.get('GITHUB_TOKEN')
    if not token:raise SystemExit('GH_TOKEN or GITHUB_TOKEN is required')
    owner=os.environ.get('GITHUB_REPOSITORY_OWNER','Alok-Yadav25')
    request=urllib.request.Request('https://api.github.com/graphql',data=json.dumps({'query':QUERY,'variables':{'login':owner,**calendar_window()}}).encode(),headers={'Authorization':'Bearer '+token,'Content-Type':'application/json','User-Agent':'profile-contribution-calendar'})
    with urllib.request.urlopen(request,timeout=30) as response:result=json.load(response)
    if result.get('errors'):raise RuntimeError('Contribution request failed: '+json.dumps(result['errors']))
    calendar=result['data']['user']['contributionsCollection']['contributionCalendar']
    validate_calendar(calendar)
    (ROOT/'data/contributions.json').write_text(json.dumps(calendar,separators=(',',':'))+'\n')
    print('Updated contribution snapshot from GitHub.')


if __name__=='__main__':main()
