#!/usr/bin/env python3
"""Validate content boundaries, SVG safety, accessibility, references and budgets."""
from __future__ import annotations
import argparse
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET
from urllib.parse import urlsplit

ROOT=Path(__file__).resolve().parents[1]
NS='{http://www.w3.org/2000/svg}'
LIVE_IDS=['codeatlas','automata','genesis','reversed']
ENGINEERING_IDS=['reviva','devpilot','veil','nexus','pulse']
FORBIDDEN_REPOS=re.compile(r'https?://(?:github\.com|raw\.githubusercontent\.com)/Alok-Yadav25/(?:CODEATLAS|AUTOMATA|GENESIS|Reversed)(?:[/\s"#?]|$)',re.I)
FORBIDDEN_CONTENT=re.compile(r'currently building|current.project status|contribution landscape|contribution skyline|github signal|shields\.io|streak|komarev|readme-typing|github-readme-activity',re.I)
SECRET=re.compile(r'(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|sk-[A-Za-z0-9]{24,}|-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----)')


class Images(HTMLParser):
    def __init__(self):super().__init__();self.refs=[];self.alts=[];self.links=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='img':self.alts.append(a.get('alt',''));self.refs.append(a.get('src',''))
        if tag=='source':self.refs.append(a.get('srcset',''))
        if tag=='a':self.links.append(a.get('href',''))


def validate_config(config):
    errors=[]
    if config.get('schemaVersion')!=1:errors.append('Unsupported schemaVersion')
    for key,ids in [('liveProducts',LIVE_IDS),('engineeringProjects',ENGINEERING_IDS)]:
        projects=config.get(key,[])
        if [p.get('id') for p in projects]!=ids:errors.append(f'{key}: expected exactly {ids} in order')
        for n,p in enumerate(projects,1):
            for field in ['title','category','tagline','description','technologies','palette','accent','artwork','asset']:
                if not p.get(field):errors.append(f'{p.get("id")}: missing {field}')
            if p.get('order')!=n:errors.append(f'{p.get("id")}: invalid display order')
            if not re.fullmatch('[a-z0-9-]+',p.get('asset','')):errors.append('Unsafe asset filename')
            if key=='liveProducts':
                if any(k in p for k in ['repository','repo','source','github']):errors.append('Live products must not contain repository links')
                url=p.get('website','')
                if urlsplit(url).netloc.lower() in ['github.com','raw.githubusercontent.com']:errors.append('Live product must link to its deployment')
            else:url=p.get('repository','')
            if not url.startswith('https://') or urlsplit(url).username or urlsplit(url).password:errors.append('Expected credential-free HTTPS link')
    if not re.fullmatch(r'[^@\s]+@[^@\s]+\.[^@\s]+',config.get('identity',{}).get('email','')):errors.append('Invalid email')
    if FORBIDDEN_REPOS.search(json.dumps(config)):errors.append('Forbidden deployed-product repository URL in config')
    return errors


def luminance(color):
    vals=[int(color[i:i+2],16)/255 for i in (1,3,5)]
    vals=[v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in vals]
    return sum(x*y for x,y in zip(vals,[.2126,.7152,.0722]))


def contrast(a,b):
    x,y=sorted([luminance(a),luminance(b)])
    return (y+.05)/(x+.05)


def validate(root=ROOT):
    errors=[];config=json.loads((root/'profile.config.json').read_text());errors+=validate_config(config)
    readme=(root/'README.md').read_text();parser=Images();parser.feed(readme)
    if FORBIDDEN_CONTENT.search(readme):errors.append('Removed profile widget/status content found in README')
    if len(parser.alts)!=18:errors.append(f'Expected 18 images including the contribution calendar, found {len(parser.alts)}')
    if not all(len(a.strip())>15 for a in parser.alts):errors.append('Every image needs meaningful alt text')
    for ref in parser.refs:
        if not ref.startswith('./assets/profile/') or not (root/ref).is_file():errors.append(f'Invalid local asset: {ref}')
    for p in config['liveProducts']:
        if parser.links.count(p['website'])!=1:errors.append(f'{p["id"]}: expected one clickable deployed card')
    for p in config['engineeringProjects']:
        if parser.links.count(p['repository'])!=1:errors.append(f'{p["id"]}: expected one clickable repository card')
    for anchor in ['live-products','engineering-showcase']:
        if '#user-content-'+anchor not in parser.links:errors.append('Missing native navigation: '+anchor)
        if not re.search(r'^## '+anchor.replace('-',' ')+r'$',readme,re.M|re.I):errors.append('Missing semantic heading: '+anchor)
    files=sorted((root/'assets/profile').rglob('*.svg'))
    if len(files)!=70:errors.append(f'Expected 70 theme/responsive SVG assets, found {len(files)}')
    total=sum(p.stat().st_size for p in files)
    if total>1280*1024:errors.append(f'SVG set exceeds 1.25 MiB: {total}')
    global_ids=set()
    for f in files:
        raw=f.read_text()
        try:e=ET.fromstring(raw)
        except ET.ParseError as ex:errors.append(f'{f.name}: {ex}');continue
        if e.tag!=NS+'svg':errors.append('Not SVG: '+str(f))
        if e.find(NS+'title') is None or e.find(NS+'desc') is None:errors.append('Missing accessible metadata: '+str(f))
        if 'prefers-reduced-motion' not in raw:errors.append('Missing reduced motion: '+str(f))
        ids=[n.get('id') for n in e.iter() if n.get('id')]
        if len(ids)!=len(set(ids)) or global_ids.intersection(ids):errors.append('Duplicate SVG IDs: '+str(f))
        global_ids.update(ids)
        for ref in re.findall(r'url\(#([^)]*)\)',raw):
            if ref not in ids:errors.append('Unresolved SVG reference: '+ref)
        for n in e.iter():
            if n.tag.rsplit('}',1)[-1] in ['script','foreignObject','image','iframe','a']:errors.append('Non-self-contained SVG element: '+str(f))
            for k,v in n.attrib.items():
                if k.lower().startswith('on') or k.endswith('href'):errors.append('SVG event or external reference: '+str(f))
        if re.search(r'@import|@font-face|https?://(?!www\.w3\.org)',raw):errors.append('External SVG dependency: '+str(f))
        if re.search(r'(?<![-\w])opacity(?:\s*:\s*0\s*;|="0")',raw):errors.append('Unsafe hidden entrance fallback: '+str(f))
        budget=160_000 if '/contributions/' in str(f) else (150_000 if '/hero/' in str(f) else 80_000)
        if f.stat().st_size>budget:errors.append('Asset exceeds size budget: '+str(f))
    publishable=[root/'README.md',root/'profile.config.json',*files]
    for folder in ['docs','scripts','tests','templates','.github']:
        publishable.extend(p for p in (root/folder).rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.suffix in ['.md','.py','.mjs','.yml','.svg','.json'])
    for path in publishable:
        raw=path.read_text()
        if FORBIDDEN_REPOS.search(raw):errors.append('Deployed-only source URL leaked: '+str(path))
        if SECRET.search(raw):errors.append('Credential-like text detected: '+str(path))
    for theme,t in config['themes'].items():
        for fg in ['text','secondary']:
            for bg in ['background','elevated','surface']:
                if contrast(t[fg],t[bg])<4.5:errors.append(f'{theme}: {fg}/{bg} contrast below 4.5:1')
    print(f'Assets: {len(files)} SVGs, {total/1024:.1f} KiB across all themes and sizes; {len(parser.alts)} displayed images.')
    return errors


def main():
    errors=validate()
    if errors:print('\n'.join('ERROR: '+e for e in errors),file=sys.stderr);return 1
    print('Configuration, local links, SVG safety, privacy boundaries, contrast and size budgets passed.');return 0


if __name__=='__main__':raise SystemExit(main())
