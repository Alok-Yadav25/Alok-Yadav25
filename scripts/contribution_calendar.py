"""Render actual, dated GitHub contributions as a compact isometric calendar."""
from datetime import date
import html
import math


def validate_calendar(calendar):
    days=[d for w in calendar['weeks'] for d in w['contributionDays']]
    if not days:raise ValueError('Empty contribution calendar')
    seen=set()
    for d in days:
        date.fromisoformat(d['date'])
        if d['date'] in seen:raise ValueError('Duplicate date')
        seen.add(d['date'])
        if not isinstance(d['contributionCount'],int) or d['contributionCount']<0:raise ValueError('Invalid contribution count')
    if sum(d['contributionCount'] for d in days)!=calendar['totalContributions']:raise ValueError('Contribution total does not match days')
    return days


def render_calendar(calendar,theme):
    days=validate_calendar(calendar);dark=theme=='dark'
    bg,fg,muted,border=('#08090D','#F4F3EF','#A7A9B8','#272A38') if dark else ('#F5F5F0','#191A22','#5E6170','#DFE0E7')
    floor='#242837' if dark else '#E1E5DF'
    palette=['#367548','#5BA875','#8AD6A2','#B7F0C9']
    peak=max(d['contributionCount'] for d in days)
    active=sum(d['contributionCount']>0 for d in days)
    first,last=min(d['date'] for d in days),max(d['date'] for d in days)
    prefix='contributions-'+theme
    def text(x,y,s,size=18,color=fg,extra=''):
        return f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" {extra}>{html.escape(str(s))}</text>'
    def poly(points,color):
        ps=' '.join(f'{x:.1f},{y:.1f}' for x,y in points)
        return f'<polygon points="{ps}" fill="{color}"/>'
    b=text(34,42,'06 / CONTRIBUTIONS',13,muted,'letter-spacing="2"')
    b+=text(34,98,'Small steps. Real progress.',36,fg,'font-weight="500"')
    b+=text(1164,96,f'{calendar["totalContributions"]:,} contributions',22,fg,'text-anchor="end"')
    # Sort back to front; every date has a tile. Heights encode real daily counts.
    blocks=[]
    for week_index,week in enumerate(calendar['weeks']):
        for d in week['contributionDays']:
            row=(date.fromisoformat(d['date']).weekday()+1)%7
            blocks.append((week_index+row,week_index,row,d))
    for _,col,row,d in sorted(blocks,key=lambda item:(item[0],item[1])):
        x,y=163+col*17-row*14,190+col*3.1+row*8.2
        s=7.8;n=d['contributionCount'];h=0 if not n else 7+65*math.sqrt(n/max(peak,1))
        top=[(x,y-h),(x+s,y+s*.5-h),(x,y+s-h),(x-s,y+s*.5-h)]
        shape=''
        if n:
            color=palette[min(3,max(0,int(math.ceil(n/max(peak,1)*4))-1))]
            shape+=poly([top[3],top[2],(x,y+s),(x-s,y+s*.5)],'#275339')
            shape+=poly([top[2],top[1],(x+s,y+s*.5),(x,y+s)],'#3C7B50')
            shape+=poly(top,color)
        else:shape+=poly(top,floor)
        b+=f'<g class="tile"><title>{d["date"]}: {n} contributions</title>{shape}</g>'
    b+=text(34,458,f'{active} active days · Each block is one day; height reflects contribution count.',16,muted)
    b+=text(34,496,f'{first} — {last} / Refreshed daily with GitHub Actions',14,muted)
    for j,c in enumerate([floor,*palette]):b+=f'<rect x="{1005+j*28}" y="480" width="18" height="18" rx="3" fill="{c}"/>'
    desc=f'{calendar["totalContributions"]} real contributions across {active} active days. Calendar {first} through {last}. Every date is a tile; higher blocks indicate more contributions.'
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="525" viewBox="0 0 1200 525" role="img" aria-labelledby="{prefix}-title {prefix}-desc">
<title id="{prefix}-title">3D contribution calendar</title><desc id="{prefix}-desc">{desc}</desc>
<style>text{{font-family:-apple-system,BlinkMacSystemFont,Segoe UI,Arial,sans-serif}}.tile{{animation:settle 1.2s ease-out both}}@keyframes settle{{from{{transform:translateY(5px);opacity:.8}}to{{transform:translateY(0);opacity:1}}}}@media(prefers-reduced-motion:reduce){{.tile{{animation:none!important}}}}</style>
<rect x=".5" y=".5" width="1199" height="524" rx="18" fill="{bg}" stroke="{border}"/>{b}</svg>\n'''
