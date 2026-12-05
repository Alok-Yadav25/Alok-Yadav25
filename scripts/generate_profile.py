#!/usr/bin/env python3
"""Deterministic, local-only GitHub profile generator. No API or token required."""
from __future__ import annotations
import argparse
import html
import json
import math
import re
import sys
import textwrap
from functools import lru_cache
from pathlib import Path
from string import Template

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

from contribution_calendar import render_calendar

ROOT = Path(__file__).resolve().parents[1]
ART_ROOT = Path('assets/profile')
NS = 'http://www.w3.org/2000/svg'


def esc(value):
    return html.escape(str(value), quote=True)


def blend(a, b, amount):
    av, bv = [int(a[i:i+2],16) for i in (1,3,5)], [int(b[i:i+2],16) for i in (1,3,5)]
    return '#'+''.join(f'{round(x+(y-x)*amount):02X}' for x,y in zip(av,bv))


def tx(x,y,value,size=20,color='currentColor',weight=400,kind='body',extra=''):
    family={'body':'-apple-system,BlinkMacSystemFont,Segoe UI,Arial,sans-serif',
            'mono':'SFMono-Regular,Menlo,Consolas,Liberation Mono,monospace',
            'serif':'Georgia,Times New Roman,serif'}[kind]
    return f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" font-weight="{weight}" style="font-family:{family}" {extra}>{esc(value)}</text>'


def lines(x,y,value,width=45,size=21,color='currentColor',leading=28,weight=400):
    wrapped=textwrap.wrap(value,width=width,break_long_words=False,break_on_hyphens=False)
    return ''.join(tx(x,y+i*leading,line,size,color,weight) for i,line in enumerate(wrapped))


@lru_cache(maxsize=8)
def font(kind,weight):
    path=ROOT/'assets/fonts'/('cormorant-garamond-italic.woff2' if kind=='serif' else 'inter.woff2')
    f=TTFont(path)
    if 'fvar' in f:
        axes={a.axisTag:weight if a.axisTag=='wght' else a.defaultValue for a in f['fvar'].axes}
        f=instantiateVariableFont(f,axes,inplace=True)
    return f


def outline(value,x,y,size,color,kind='serif',weight=500,extra=''):
    """Outline only decorative headlines using bundled OFL fonts, with native alt text."""
    f=font(kind,weight); gs=f.getGlyphSet(); cmap=f.getBestCmap(); pen=SVGPathPen(gs)
    offset=0
    for char in value:
        name=cmap.get(ord(char))
        if name is None: raise ValueError(f'Font missing glyph: {char!r}')
        gs[name].draw(TransformPen(pen,(1,0,0,1,offset,0)))
        offset+=f['hmtx'][name][0]
    d=re.sub(r'-?\d+\.\d+',lambda m:format(round(float(m[0]),1),'g'),pen.getCommands())
    scale=size/f['head'].unitsPerEm
    return f'<path d="{d}" fill="{color}" transform="translate({x} {y}) scale({scale:.6f} {-scale:.6f})" {extra}/>'


def line(x1,y1,x2,y2,color,opacity=1,width=1,extra=''):
    return f'<path d="M{x1} {y1}L{x2} {y2}" fill="none" stroke="{color}" stroke-width="{width}" opacity="{opacity}" {extra}/>'


def circle(x,y,r,color,opacity=1,extra=''):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}" opacity="{opacity}" {extra}/>'


def rect(x,y,w,h,color,r=8,stroke='none',extra=''):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{color}" stroke="{stroke}" {extra}/>'


def path(d,color,width=1,opacity=1,extra=''):
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" opacity="{opacity}" {extra}/>'


def cube(x,y,s,h,accent,t):
    pts=lambda ps:' '.join(f'{u:g},{v:g}' for u,v in ps)
    top=[(x,y-h),(x+s,y+s*.5-h),(x,y+s-h),(x-s,y+s*.5-h)]
    l=[top[3],top[2],(x,y+s),(x-s,y+s*.5)]
    r=[top[2],top[1],(x+s,y+s*.5),(x,y+s)]
    return (f'<polygon points="{pts(l)}" fill="{blend(t["surface"],accent,.24)}"/>'
            f'<polygon points="{pts(r)}" fill="{blend(t["surface"],accent,.40)}"/>'
            f'<polygon points="{pts(top)}" fill="{blend(t["surface"],accent,.66)}" stroke="{accent}" stroke-opacity=".35" stroke-width=".6"/>')


def node(x,y,label,accent,t,w=96):
    return rect(x,y,w,42,t['elevated'],9,blend(t['border'],accent,.35))+circle(x+13,y+21,3,accent)+tx(x+25,y+26,label,11,t['secondary'],kind='mono')


def signal(d,accent):
    return path(d,accent,2.2,1,'class="signal"')


def icon(kind,color):
    if kind=='neural':
        pts=[(5,9),(20,4),(33,13),(9,29),(28,31),(21,19)]
        b=''.join(line(*pts[a],*pts[c],color,.65) for a,c in [(0,1),(0,3),(1,2),(1,5),(2,4),(3,5),(4,5),(3,4)])
        return b+''.join(circle(x,y,2.4,color) for x,y in pts)
    if kind=='layers':
        return ''.join(path(f'M3 {y}L20 {y-8}L37 {y}L20 {y+8}Z',color,1.4) for y in [12,20,28])
    if kind=='interface':
        return rect(2,4,36,29,'none',5,color)+line(3,12,37,12,color)+line(9,20,18,20,color)+line(9,26,29,26,color)+circle(9,8,1,color)
    return f'<ellipse cx="20" cy="20" rx="18" ry="8" fill="none" stroke="{color}" transform="rotate(-30 20 20)"/>'+f'<ellipse cx="20" cy="20" rx="18" ry="8" fill="none" stroke="{color}" transform="rotate(50 20 20)"/>'+circle(20,20,3,color)


def sculpture(t,prefix):
    a=t['accent']; b=''
    for y in range(-160,161,32): b+=line(-184,y,184,y,t['border'],.36)
    for x in range(-160,161,32): b+=line(x,-166,x,166,t['border'],.28)
    b+=f'<circle r="132" fill="url(#{prefix}-halo)"/>'
    b+='<g class="orbit">'
    for angle in [-58,-27,0,32,64]:
        b+=f'<ellipse rx="128" ry="{28 if angle==0 else 65}" fill="none" stroke="{a}" stroke-opacity=".38" stroke-width=".8" transform="rotate({angle})"/>'
    b+='</g>'
    for ry in [56,94,128]:
        b+=f'<ellipse rx="128" ry="{ry}" fill="none" stroke="{t["soft"]}" stroke-opacity=".25" stroke-width=".8"/>'
    b+=f'<ellipse rx="181" ry="48" fill="none" stroke="{t["champagne"]}" stroke-opacity=".5" transform="rotate(-25)"/>'
    b+=f'<ellipse rx="155" ry="74" fill="none" stroke="{a}" stroke-opacity=".35" transform="rotate(37)"/>'
    pts=[(-103,-55),(-52,-100),(23,-123),(100,-51),(122,29),(67,101),(-25,119),(-100,66),(-38,-17),(50,30),(13,-61)]
    for u,v in [(0,1),(1,2),(2,3),(3,4),(4,5),(5,6),(6,7),(7,0),(0,8),(8,10),(10,2),(8,9),(9,4),(9,5),(10,9)]:
        b+=line(*pts[u],*pts[v],a,.27)
    for i,(x,y) in enumerate(pts):
        b+=circle(x,y,3 if i<8 else 4,t['soft'],.9,'class="breathe" style="animation-delay:'+str(i%3*4)+'s"' if i in [1,4,8] else '')
        if i in [1,4,8]: b+=circle(x,y,9,a,.1)
    for x,y in [(-164,-106),(163,-112),(150,109),(-151,128)]:
        b+=line(x-3,y,x+3,y,t['champagne'],.6)+line(x,y-3,x,y+3,t['champagne'],.6)
    b+=circle(0,0,5,t['champagne'])
    b+=f'<ellipse rx="128" ry="65" fill="none" stroke="{t["soft"]}" stroke-width="1.5" class="signal" transform="rotate(-27)"/>'
    return b


def artwork(kind,accent,t):
    """Original conceptual diagrams, never screenshots or measured data."""
    b=''
    if kind=='code-city':
        for i in range(6):
            b+=line(120+i*55,40+i*8,35+i*55,142+i*8,accent,.12)
        for x,y,h in [(166,70,29),(246,85,67),(324,101,42),(401,119,59),(122,120,34),(203,137,81),(282,153,43),(361,169,60)]:
            b+=cube(x,y,26,h,accent,t)
            b+=line(x-17,y-h+20,x-5,y-h+26,accent,.6)
            b+=line(x-17,y-h+28,x-5,y-h+34,accent,.3)
        d='M45 147L129 190L210 148L287 187L363 148L450 192L504 166'
        b+=path(d,accent,1.5,.4)+signal(d,accent)
        b+=circle(129,190,3,accent)+circle(363,148,3,accent)
    elif kind=='workflow':
        ds=['M120 111H190V60H229','M120 111H190V163H229','M325 60H375V111H420','M325 163H375V111']
        for d in ds: b+=path(d,accent,1.4,.35)
        b+=signal(ds[0],accent)+signal(ds[3],accent)
        for x,y,s in [(24,90,'TRIGGER'),(229,39,'VALIDATE'),(229,142,'TRANSFORM'),(420,90,'EXECUTE')]: b+=node(x,y,s,accent,t,96)
        b+=circle(190,111,5,accent)+circle(375,111,5,accent)
        b+=path('M190 43V25H375V43',accent,1,.2)
    elif kind=='civilization':
        for c in range(6):
            for r in range(4):
                x,y=237+(c-r)*33,39+(c+r)*15
                b+=cube(x,y,32,5+((c*3+r*2)%4)*3,accent,t)
        for x,y,h in [(237,72,28),(301,101,41),(202,115,23),(267,145,32)]:
            b+=cube(x,y,12,h,accent,t)
            b+=path(f'M{x-12} {y-h+6}L{x} {y-h-9}L{x+12} {y-h+6}',accent,1,.8)
        for i,(x,y) in enumerate([(159,117),(236,159),(328,135),(268,73),(366,152)]):
            b+=circle(x,y-5,2.5,accent,1,'class="breathe" style="animation-delay:'+str((i%3)*5)+'s"')
            b+=line(x,y-1,x,y+5,accent,.8,2)
        b+=path('M90 176Q180 208 227 182T354 190T458 158',accent,1.2,.32)+signal('M90 176Q180 208 227 182T354 190T458 158',accent)
    elif kind=='timeline':
        b+=path('M40 105H493',accent,1.8,.5)
        b+=path('M210 105C250 105 255 53 307 53H483',accent,1.7,.65)
        b+=path('M210 105C255 105 259 164 314 164H483',accent,1.3,.25)
        b+=signal('M40 105H210C250 105 255 53 307 53H483',accent)
        for x,y in [(65,105),(141,105),(210,105),(307,53),(396,53),(483,53),(314,164),(401,164)]:
            b+=circle(x,y,6,t['elevated'])+f'<circle cx="{x}" cy="{y}" r="6" fill="none" stroke="{accent}"/>'
        b+=path('M212 68A37 37 0 1 0 245 116',accent,1.4,.55)+path('M207 63L213 69L222 65',accent,1.4)
        b+=tx(44,207,'RECORD  /  REWIND  /  BRANCH',11,t['secondary'],kind='mono')
    elif kind=='reliability':
        b+=rect(38,25,464,118,t['elevated'],12,t['border'])
        for y in [53,83,113]: b+=line(57,y,480,y,t['border'],.5)
        b+=path('M57 105C113 105 122 42 185 64S285 129 330 90S421 60 480 67',accent,2.2,.9)
        b+=path('M57 77C123 66 159 82 202 76S257 54 303 72S410 118 480 122',t['secondary'],1.5,.48)
        b+=signal('M57 105C113 105 122 42 185 64S285 129 330 90S421 60 480 67',accent)
        b+=line(185,35,185,131,accent,.25)+line(330,35,330,131,accent,.25)
        d='M68 182H470';b+=path(d,accent,1,.4)
        for x,s in [(68,'DRIFT'),(168,'RETRAIN'),(268,'VALIDATE'),(368,'PROMOTE'),(470,'RESTORE')]:
            b+=circle(x,182,4,accent)+tx(x,209,s,9,t['secondary'],kind='mono',extra='text-anchor="middle"')
        b+=path('M470 176V157H370V176',accent,1,.45)
    elif kind=='debugger':
        b+=rect(41,25,310,172,t['elevated'],12,t['border'])
        for i,w in enumerate([190,145,226,169]): b+=rect(66,48+i*19,w,4,t['secondary'],2,extra='opacity=".25"')
        b+=rect(57,129,275,23,blend(t['elevated'],accent,.13),4)
        b+=tx(68,145,'− failing path',12,t['secondary'],kind='mono')
        b+=rect(57,159,275,23,blend(t['elevated'],accent,.21),4)
        b+=tx(68,175,'+ bounded patch',12,accent,kind='mono')
        b+=path('M352 84H410V152H474',accent,1.4,.4)
        for x,y in [(410,84),(410,118),(474,152)]: b+=circle(x,y,5,accent)
        b+=path('M462 176L469 183L483 167',accent,2,.85,'class="breathe"')
        b+=tx(382,206,'VERIFY / REVIEW',10,t['secondary'],kind='mono')
    elif kind=='concealment':
        for index,(x,y) in enumerate([(82,18),(144,55),(206,92)]):
            b+=f'<g class="float-layer" style="animation-delay:{index*3}s">'
            b+=path(f'M{x} {y}L{x+200} {y+32}L{x+154} {y+117}L{x-46} {y+85}Z',accent,1,.7-index*.12)
            for i in range(9):
                for j in range(3):
                    xx=x-10+i*18-j*5; yy=y+25+i*2.8+j*20
                    b+=f'<path d="M{xx} {yy}l9 1.5 -4 7 -9 -1.5Z" fill="{accent}" opacity="{.13+((i+j+index)%4)*.12}"/>'
            b+='</g>'
        b+=line(458,48,458,180,accent,.25)+circle(458,102,5,accent)
    elif kind=='knowledge':
        pts=[(70,113),(154,44),(157,162),(259,106),(315,27),(355,177),(439,77),(488,151),(251,209)]
        edges=[(0,1),(0,2),(1,3),(2,3),(3,4),(3,5),(4,6),(5,6),(6,7),(3,8),(5,8)]
        for a,c in edges:b+=line(*pts[a],*pts[c],accent,.36)
        b+=signal('M70 113L154 44L259 106L355 177L439 77',accent)
        for i,(x,y) in enumerate(pts):
            b+=circle(x,y,12 if i==3 else 7,blend(t['elevated'],accent,.35))
            b+=circle(x,y,3.5,accent)
            if i==3:
                b+=f'<ellipse cx="{x}" cy="{y}" rx="34" ry="18" fill="none" stroke="{accent}" opacity=".4" transform="rotate(-30 {x} {y})"/>'
        b+=tx(25,213,'SOURCE → EVIDENCE → CONNECTION',10,t['secondary'],kind='mono')
    elif kind=='orbital-science':
        b+=circle(270,104,58,blend(t['elevated'],accent,.15))
        b+=f'<circle cx="270" cy="104" r="58" fill="none" stroke="{accent}" opacity=".7"/>'
        for ry in [18,39]:
            b+=f'<ellipse cx="270" cy="104" rx="58" ry="{ry}" fill="none" stroke="{accent}" opacity=".25"/>'
        for rx in [21,43]:
            b+=f'<ellipse cx="270" cy="104" rx="{rx}" ry="58" fill="none" stroke="{accent}" opacity=".25"/>'
        for angle,rx,ry in [(-24,198,55),(35,151,72),(-66,128,48)]:
            b+=f'<ellipse cx="270" cy="104" rx="{rx}" ry="{ry}" fill="none" stroke="{accent}" opacity=".48" transform="rotate({angle} 270 104)"/>'
        b+=f'<ellipse cx="270" cy="104" rx="198" ry="55" fill="none" stroke="{accent}" stroke-width="2" class="signal" transform="rotate(-24 270 104)"/>'
        for x,y in [(109,152),(402,48),(331,166)]:
            b+=rect(x-4,y-4,8,8,accent,1)+line(x-14,y,x-6,y,accent,.8,3)+line(x+6,y,x+14,y,accent,.8,3)
        for x,y in [(59,55),(478,143),(155,24),(426,190)]:
            b+=circle(x,y,1.4,t['secondary'],.65)
        b+=tx(45,218,'ORBITAL MODELS / EDUCATIONAL STUDY',10,t['secondary'],kind='mono')
    else: raise ValueError(f'Unknown artwork: {kind}')
    return b


STYLES='''
.orbit{animation:orbit 30s linear infinite;transform-box:view-box;transform-origin:0 0}
.breathe{animation:breathe 18s ease-in-out infinite}
.signal{stroke-dasharray:35 650;animation:flow 22s linear infinite}
.float-layer{animation:float 24s ease-in-out infinite}
.enter{animation:enter 1.2s cubic-bezier(.2,.7,.3,1) both}
@keyframes orbit{to{transform:rotate(360deg)}}
@keyframes breathe{0%,100%{opacity:.52}50%{opacity:.95}}
@keyframes flow{to{stroke-dashoffset:-685}}
@keyframes float{0%,100%{transform:translateY(0)}50%{transform:translateY(-4px)}}
@keyframes enter{from{opacity:.85;transform:translateY(7px)}to{opacity:1;transform:translateY(0)}}
@media(prefers-reduced-motion:reduce){.orbit,.breathe,.signal,.float-layer,.enter{animation:none!important}}
'''


class Builder:
    def __init__(self,config):
        self.config=config;self.files={}

    def write_svg(self,rel,body,w,h,t,theme,template='section.svg',project=None,description='',title=''):
        key=re.sub('[^a-z0-9-]','-',str(rel).lower())
        a=t['accent'];p=project
        if p:
            a=p['accent'] if theme=='dark' else blend(p['accent'],'#191A22',.57)
            colors=p['palette'] if theme=='dark' else [t['elevated'],blend(t['elevated'],p['accent'],.07),blend(t['elevated'],p['accent'],.15)]
        else:colors=[t['background'],t['elevated'],t['surface']]
        defs=(f'<linearGradient id="{key}-bg" x1="0" y1="0" x2="1" y2="1"><stop stop-color="{colors[0]}"/><stop offset=".56" stop-color="{colors[1]}"/><stop offset="1" stop-color="{colors[2]}"/></linearGradient>'
              f'<radialGradient id="{key}-halo"><stop stop-color="{a}" stop-opacity=".18"/><stop offset="1" stop-color="{a}" stop-opacity="0"/></radialGradient>'
              f'<pattern id="{key}-grain" width="9" height="9" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r=".45" fill="{t["secondary"]}" opacity=".08"/></pattern>'
              f'<clipPath id="{key}-clip"><rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="18"/></clipPath>')
        bg=rect(.5,.5,w-1,h-1,f'url(#{key}-bg)',18,t['border'])
        bg+=f'<g clip-path="url(#{key}-clip)"><ellipse cx="{w*.82:g}" cy="{h*.28:g}" rx="{w*.5:g}" ry="{h*.56:g}" fill="url(#{key}-halo)"/>'
        bg+=rect(1,1,w-2,h-2,f'url(#{key}-grain)',18)+'</g>'
        body=body.replace('PREFIX',key)
        content=Template((ROOT/'templates'/template).read_text()).substitute(width=w,height=h,id=key,title=esc(title),description=esc(description),defs=defs,styles=STYLES,background=bg,body=body)
        self.files[ART_ROOT/rel]=content+'\n'

    def hero(self,theme,mobile):
        t=self.config['themes'][theme];i=self.config['identity'];w,h=(600,520) if mobile else (1200,420)
        b=tx(30 if mobile else 42,42,i['eyebrow'],11 if mobile else 12,t['secondary'],kind='mono',extra='letter-spacing="1"')
        b+=tx(30 if mobile else 42,98 if mobile else 87,i['name'],29 if mobile else 25,t['text'],550,extra='letter-spacing="-.6"')
        if mobile:
            b+='<g class="enter">'+outline(i['headline'][0],26,204,81,t['text'],'sans',300)+outline(i['headline'][1],27,293,112,t['soft'])+'</g>'
            b+=lines(32,348,i['support'],36,21,t['secondary'],29)
            b+=tx(32,451,'AI / ML ENGINEER',13,t['champagne'],kind='mono')
            b+=tx(32,478,'SOFTWARE DEVELOPER',13,t['secondary'],kind='mono')
            b+='<g transform="translate(470 426) scale(.46)">'+sculpture(t,'PREFIX')+'</g>'
        else:
            b+='<g class="enter">'+outline(i['headline'][0],36,171,81,t['text'],'sans',300)+outline(i['headline'][1],38,265,112,t['soft'])+'</g>'
            b+=lines(44,322,i['support'],56,20,t['secondary'],28)
            b+=line(44,365,669,365,t['border'])
            b+=tx(44,392,'AI / ML — SYSTEMS — PRODUCT',12,t['champagne'],kind='mono',extra='letter-spacing="2"')
            b+='<g transform="translate(931 214)">'+sculpture(t,'PREFIX')+'</g>'
            b+=tx(870,392,'CONNECTED BY DESIGN',10,t['secondary'],kind='mono')
        name=f'hero/hero-{"mobile-" if mobile else ""}{theme}.svg'
        self.write_svg(name,b,w,h,t,theme,'hero.svg',title=i['name']+' — Intelligence, engineered.',description=i['role']+'. '+i['support'])

    def card(self,p,collection,theme,mobile):
        t=self.config['themes'][theme];featured=p.get('featured',False) and not mobile
        w,h=(1200,484) if featured else ((400,720) if mobile else (600,720))
        a=p['accent'] if theme=='dark' else blend(p['accent'],'#191A22',.57)
        pad=26 if mobile else 32
        label=p['category'].upper()
        if len(label)>39 and mobile:label=label.replace(' · ',' / ')
        b=tx(pad,40 if mobile else 43,f'{p["order"]:02d} / {label}',10.5 if mobile else 12,a,kind='mono')
        b+=tx(pad,99 if mobile else 111,p['title'],43 if mobile else (64 if featured else 49),t['text'],550,extra='letter-spacing="-1.7"')
        if featured:
            b+=lines(pad,157,p['tagline'],39,24,t['soft'],31)
            b+=lines(pad,230,p['description'],43,21,t['secondary'],30)
            b+=tx(pad,373,'MODEL LIFECYCLE / EVIDENCE / CONTROL',12,a,kind='mono')
            b+=lines(pad,409,' · '.join(p['technologies']),59,16,t['secondary'],23)
            b+=tx(pad,455,'Explore repository ↗',18,a,550)
            b+='<g transform="translate(634 137) scale(.98)">'+artwork(p['artwork'],a,t)+'</g>'
            b+=tx(666,405,'ILLUSTRATIVE MODEL LIFECYCLE',10,t['secondary'],kind='mono')
            b+=line(615,102,615,433,t['border'])
        else:
            b+=lines(pad,134 if mobile else 156,p['tagline'],32 if mobile else 44,19 if mobile else 22,t['soft'],25 if mobile else 28)
            art_y=215 if mobile else 224
            scale=.65 if mobile else 1
            b+='<g transform="translate('+str(26 if mobile else 30)+' '+str(art_y)+') scale('+str(scale)+')">'+artwork(p['artwork'],a,t)+'</g>'
            desc_y=416 if mobile else 490
            b+='<g data-flow="description">'+lines(pad,desc_y,p['description'],32 if mobile else 49,22 if mobile else 21,t['secondary'],27 if mobile else 28)+'</g>'
            if collection=='engineering':
                b+='<g data-flow="technologies">'+lines(pad,584 if mobile else 614,' · '.join(p['technologies']),42 if mobile else 58,13 if mobile else 14,t['secondary'],20)+'</g>'
            b+=line(pad,h-66,w-pad,h-66,t['border'])
            b+=tx(pad,h-31,'Explore product ↗' if collection=='live-products' else 'Explore repository ↗',17 if mobile else 19,a,550)
            b+=tx(w-pad,h-31,'↗',22,a,extra='text-anchor="end"')
        rel=f'{collection}/{p["asset"]}{"-mobile" if mobile else ""}-{theme}.svg'
        self.write_svg(rel,b,w,h,t,theme,'product-card.svg' if collection=='live-products' else 'engineering-card.svg',p,title=p['title']+' — '+p['tagline'],description=p['category']+'. '+p['description']+' Technologies: '+', '.join(p['technologies'])+'. Artwork is a conceptual illustration.')

    def section_heading(self,slug,index,label,headline,theme,mobile):
        t=self.config['themes'][theme];w,h=(400,152) if mobile else (1200,148)
        # Editorial dividers are unboxed; the underlying card shapes carry depth.
        b=tx(8,29,f'{index:02d} / {label}',11 if mobile else 13,t['secondary'],kind='mono',extra='letter-spacing="1.5"')
        if mobile:
            for j,s in enumerate(textwrap.wrap(headline,width=25)):
                b+=outline(s,5,87+j*45,49 if len(headline)<28 else 39,t['text'])
        else:
            size=71 if len(headline)<30 else 59
            b+=outline(headline,3,111,size,t['text'])
            if len(headline)<30:b+=line(740,111,1191,111,t['border'])+circle(1188,111,3,t['champagne'])
        # No background rectangle: an intentionally theme-specific editorial plate.
        rel=f'sections/{slug}-heading{"-mobile" if mobile else ""}-{theme}.svg'
        key=re.sub('[^a-z0-9-]','-',rel)
        content=Template((ROOT/'templates/section.svg').read_text()).substitute(width=w,height=h,id=key,title=esc(headline),description=esc(label),defs='',styles=STYLES,background=rect(0,0,w,h,t['background'],0),body=b)
        self.files[ART_ROOT/rel]=content+'\n'

    def philosophy(self,theme,mobile):
        t=self.config['themes'][theme];w,h=(400,702) if mobile else (1200,352)
        b=''
        if not mobile:b+=path('M124 90H1071',t['accent'],1,.28)
        for j,p in enumerate(self.config['philosophy']):
            x,y=(26,33+j*226) if mobile else (30+j*400,33)
            if mobile and j:b+=line(26,y-17,374,y-17,t['border'])
            if not mobile and j:b+=line(x-16,130,x-16,318,t['border'])
            b+='<g transform="translate('+str(x+3)+' '+str(y+9)+')">'+icon(p['symbol'],t['soft'])+'</g>'
            b+=tx(x,y+81,f'0{j+1}',12,t['champagne'],kind='mono')
            b+=tx(x,y+119,p['title'],21 if mobile else 24,t['text'],500,extra='letter-spacing="-.5"')
            b+=lines(x,y+157,p['description'],34 if mobile else 32,18 if mobile else 21,t['secondary'],26 if mobile else 29)
        self.write_svg(f'sections/philosophy{"-mobile" if mobile else ""}-{theme}.svg',b,w,h,t,theme,title='Intelligent by design. Reliable by architecture. Human by experience.',description=' '.join(p['title']+'. '+p['description'] for p in self.config['philosophy']))

    def toolkit(self,theme,mobile):
        t=self.config['themes'][theme];w,h=(400,723) if mobile else (1200,452);b=''
        for j,p in enumerate(self.config['toolkit']):
            x,y=(26,31+j*174) if mobile else (34+(j%2)*600,34+(j//2)*215)
            if mobile and j:b+=line(26,y-17,374,y-17,t['border'])
            if not mobile:
                if j in [0,2]:b+=line(599,y-8,599,y+160,t['border'])
                if j<2:b+=line(x,220,x+530,220,t['border'])
            b+='<g transform="translate('+str(x)+' '+str(y)+')">'+icon(p['icon'],t['soft'])+'</g>'
            b+=tx(x+53,y+25,p['label'],18 if mobile else 22,t['text'],500)
            b+=lines(x,y+72,' · '.join(p['technologies']),35 if mobile else 47,18 if mobile else 21,t['secondary'],27 if mobile else 31)
        self.write_svg(f'sections/toolkit{"-mobile" if mobile else ""}-{theme}.svg',b,w,h,t,theme,'toolkit.svg',title='Built with intent. Engineering toolkit.',description=' '.join(p['label']+': '+', '.join(p['technologies'])+'.' for p in self.config['toolkit']))

    def closing(self,theme,mobile):
        t=self.config['themes'][theme];w,h=(400,322) if mobile else (1200,292);p=self.config['closing'];b=''
        b+=tx(26 if mobile else 36,39,'05 / CONNECT',11 if mobile else 13,t['champagne'],kind='mono',extra='letter-spacing="1.4"')
        if mobile:
            b+=outline("Let's build what",23,104,49,t['text'])+outline('comes next.',23,154,54,t['soft'])
            b+=lines(27,201,p['description'],35,18,t['secondary'],27)
        else:
            b+=outline(p['headline'],31,134,84,t['text'])
            b+=lines(38,195,p['description'],81,21,t['secondary'],30)
            b+='<g transform="translate(1092 132) scale(.38)">'+sculpture(t,'PREFIX')+'</g>'
        b+=line(28,h-28,w-28,h-28,t['border'])+circle(w-35,h-28,3,t['champagne'])
        self.write_svg(f'sections/connect{"-mobile" if mobile else ""}-{theme}.svg',b,w,h,t,theme,title=p['headline'],description=p['description'])

    def picture(self,base,alt,width='100%',hero=False):
        # In GitHub, browser media preferences can differ from a manually selected site theme.
        # Every asset is self-contained with sufficient contrast on either surrounding theme.
        rel='./'+str(ART_ROOT/base)
        if hero:
            dark,light=rel+'dark.svg',rel+'light.svg'
            mdark,mlight=rel+'mobile-dark.svg',rel+'mobile-light.svg'
        else:
            dark,light=rel+'-dark.svg',rel+'-light.svg'
            mdark,mlight=rel+'-mobile-dark.svg',rel+'-mobile-light.svg'
        compact=hero or str(base) in ['sections/philosophy','sections/toolkit','sections/connect','engineering/reviva']
        breakpoint=1100 if compact else 600
        return ('<picture>\n'
                f'    <source media="(max-width: {breakpoint}px) and (prefers-color-scheme: light)" srcset="{mlight}" />\n'
                f'    <source media="(max-width: {breakpoint}px)" srcset="{mdark}" />\n'
                f'    <source media="(prefers-color-scheme: light)" srcset="{light}" />\n'
                f'    <img src="{dark}" width="{width}" alt="{esc(alt)}" />\n'
                '  </picture>')

    def readme(self):
        i=self.config['identity']
        def card(p,collection):
            alt=p['title']+' — '+p['tagline']+' '+p['description']+' '+('Explore product.' if collection=='live-products' else 'Explore repository. Stack: '+', '.join(p['technologies'])+'.')
            pic=self.picture(Path(collection)/p['asset'],alt,'100%' if p.get('featured') else '420')
            url=p['website'] if collection=='live-products' else p['repository']
            return f'<a href="{esc(url)}" aria-label="{esc(p["title"])} — {"Explore product" if collection=="live-products" else "Explore repository"}">{pic}</a>'
        live='<p align="center">\n'+'\n  '.join(card(p,'live-products') for p in self.config['liveProducts'])+'\n</p>'
        eng='<p align="center">\n'+'\n  '.join(card(p,'engineering') for p in self.config['engineeringProjects'])+'\n</p>'
        params=dict(i,hero=self.picture(Path('hero/hero-'),i['name']+' — '+i['role']+'. Intelligence, engineered. '+i['support'],hero=True),
            liveHeading=self.picture(Path('sections/live-heading'),'01 / LIVE PRODUCTS — Ideas, shipped.'),
            engineeringHeading=self.picture(Path('sections/engineering-heading'),'02 / ENGINEERING SHOWCASE — Systems, in depth.'),
            philosophyHeading=self.picture(Path('sections/philosophy-heading'),'03 / ENGINEERING PHILOSOPHY — Intelligence is only useful when it works.'),
            toolkitHeading=self.picture(Path('sections/toolkit-heading'),'04 / TOOLKIT — Built with intent.'),
            liveGallery=live,engineeringGallery=eng,
            philosophy=self.picture(Path('sections/philosophy'),' '.join(p['title']+'. '+p['description'] for p in self.config['philosophy'])),
            toolkit=self.picture(Path('sections/toolkit'),' '.join(p['label']+': '+', '.join(p['technologies'])+'.' for p in self.config['toolkit'])),
            connect=self.picture(Path('sections/connect'),self.config['closing']['headline']+' '+self.config['closing']['description']))
        self.files[Path('README.md')]=Template((ROOT/'templates/readme.md').read_text()).substitute(**params)

    def build(self):
        for theme in ['dark','light']:
            for mobile in [False,True]:
                self.hero(theme,mobile)
                for collection,key in [('live-products','liveProducts'),('engineering','engineeringProjects')]:
                    for p in sorted(self.config[key],key=lambda p:p['order']):self.card(p,collection,theme,mobile)
                for args in [('live',1,'LIVE PRODUCTS','Ideas, shipped.'),('engineering',2,'ENGINEERING SHOWCASE','Systems, in depth.'),('philosophy',3,'ENGINEERING PHILOSOPHY','Intelligence is only useful when it works.'),('toolkit',4,'TOOLKIT','Built with intent.')]:
                    self.section_heading(*args,theme,mobile)
                self.philosophy(theme,mobile);self.toolkit(theme,mobile);self.closing(theme,mobile)
        calendar=json.loads((ROOT/"data/contributions.json").read_text())
        for theme in ["dark","light"]:
            self.files[ART_ROOT/f"contributions/calendar-{theme}.svg"]=render_calendar(calendar,theme)
        self.readme()
        return self.files


def generate(config_path=None):
    return Builder(json.loads((config_path or ROOT/'profile.config.json').read_text())).build()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--check',action='store_true',help='Fail if generated files differ; never write')
    p.add_argument('--output',type=Path,default=ROOT,help='Optional preview output directory')
    args=p.parse_args();files=generate();different=[]
    for rel,content in files.items():
        dest=args.output/rel
        if args.check:
            if not dest.exists() or dest.read_bytes()!=content.encode():different.append(str(rel))
        else:
            dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(content,encoding='utf-8',newline='\n')
    expected={str(p) for p in files if p.suffix=='.svg'}
    if args.check:
        actual={str(p.relative_to(args.output)) for p in (args.output/ART_ROOT).rglob('*.svg')}
        different+=sorted(actual-expected)
        if different:
            print('Generated files need updating:\n'+'\n'.join(different),file=sys.stderr);return 1
        print(f'Generated files match: {len(files)} files.')
    else:print(f'Generated {len(files)-1} SVGs and README.md in {args.output}')
    return 0


if __name__=='__main__':raise SystemExit(main())
