#!/usr/bin/env python3
"""Check actual PPTX navigation shapes against a page manifest; not a rendering audit.
Usage: python scripts/check_navigation.py final.pptx navigation_manifest.json
Requires python-pptx. See references/deck-navigation-and-visual-depth.md.
"""
import json
import re
import sys
from pathlib import Path
from collections import defaultdict
from pptx import Presentation
from pptx.oxml.ns import qn

ROLES = {'cover','toc','body','transition','thanks','appendix'}

def norm(s):
    return ''.join(s.split())

def shape_text(s):
    return norm(s.text) if s.has_text_frame else ''

def sig_xml(el):
    if el is None:
        return None
    return (el.tag, tuple(sorted(el.attrib.items())), tuple(sig_xml(c) for c in el))

def style(s):
    """Explicit properties only; ignore text and nonvisual shape name."""
    e=s._element
    sp=e.find(qn('p:spPr'))
    fill=tuple(sig_xml(c) for c in sp if c.tag.split('}')[-1] in ('solidFill','noFill','gradFill','pattFill','ln','prstGeom')) if sp is not None else ()
    tx=e.find(qn('p:txBody'))
    textstyle=[]
    if tx is not None:
        for par in tx.findall(qn('a:p')):
            pp=par.find(qn('a:pPr'))
            if pp is not None:
                textstyle.append(sig_xml(pp.find(qn('a:defRPr'))))
            for run in par.findall(qn('a:r')):
                textstyle.append(sig_xml(run.find(qn('a:rPr'))))
    return (fill, tuple(textstyle))

def validate(pptx, spec):
    prs=Presentation(str(pptx)); errors=[]; notes=[]
    pages=spec.get('pages',[]); sections=spec.get('sections',[])
    ids=[x['id'] for x in sections]; titles={x['id']:norm(x['title']) for x in sections}
    required=spec.get('required'); placement=spec.get('placement')
    def err(msg): errors.append(msg)
    if type(required) is not bool: err('required must be a boolean')
    if len(prs.slides)!=len(pages): err(f'actual pages {len(prs.slides)} != manifest {len(pages)}')
    if not required:
        if not str(spec.get('exception_reason','')).strip(): err('missing exception_reason')
        return {'status':'FAIL' if errors else 'NOT_APPLICABLE_DECLARED','errors':errors,'notes':['Exception is declared, not independently verified.'],'body_checked':0,'body_total':sum(p.get('role')=='body' for p in pages)}
    if placement not in ('top','bottom'): err('placement must be top or bottom')
    if len(ids)<2 or len(ids)!=len(set(ids)) or any(not re.fullmatch(r'[A-Za-z0-9_-]+',x) for x in ids): err('need at least two distinct valid section IDs')
    if len(set(titles.values()))!=len(ids) or any(not t for t in titles.values()): err('section titles must be distinct and nonempty')
    toc=[i for i,p in enumerate(pages) if p.get('role')=='toc']; body=[i for i,p in enumerate(pages) if p.get('role')=='body']
    if len(toc)!=1 or not body or (toc and body and toc[0]>body[0]): err('exactly one independent TOC before body required')
    planned=[p.get('section') for p in pages if p.get('role')=='body']
    if any(x not in ids for x in planned): err('unknown body section')
    elif planned and (list(dict.fromkeys(planned))!=ids or any(ids.index(b)<ids.index(a) for a,b in zip(planned,planned[1:]))): err('body section order/coverage does not match TOC')
    w,h=prs.slide_width,prs.slide_height; tolx,toly=.008*w,.012*h
    positions={}; styles=defaultdict(lambda:defaultdict(set)); checked=0
    for i,(sl,p) in enumerate(zip(prs.slides,pages),1):
        role=p.get('role'); before=len(errors); named=defaultdict(list)
        if role not in ROLES: err(f'{i}: unknown role {role}')
        for sh in sl.shapes:
            if sh.name.startswith(('TOC:','NAV:')): named[sh.name].append(sh)
        for n,ss in named.items():
            if len(ss)!=1: err(f'{i}: duplicated shape {n}')
        def get(n):
            return named[n][0] if len(named.get(n,[]))==1 else None
        if role=='toc':
            t=get('TOC:title')
            if t is None or not any(v in shape_text(t) for v in ('目录','提纲','Contents','CONTENTS','Agenda','AGENDA')): err(f'{i}: missing explicit TOC title')
            for sid in ids:
                sh=get('TOC:'+sid)
                if sh is None or shape_text(sh)!=titles[sid]:err(f'{i}: missing/mismatched TOC item {sid}')
            if set(n for n in named if n.startswith('TOC:'))!={'TOC:title',*('TOC:'+sid for sid in ids)}:err(f'{i}: unexpected TOC names')
        elif role=='body':
            expected={f'NAV:{sid}:{"active" if sid==p.get("section") else "inactive"}' for sid in ids}
            if {n for n in named if n.startswith('NAV:')}!=expected:err(f'{i}: wrong navigation names or active section')
            current=[]
            for sid in ids:
                state='active' if sid==p.get('section') else 'inactive'; sh=get(f'NAV:{sid}:{state}')
                if sh is None:continue
                if shape_text(sh)!=titles[sid]:err(f'{i}: wrong label for {sid}')
                geom=(sh.left,sh.top,sh.width,sh.height)
                x,y,sw,shh=geom
                if min(x,y)<0 or min(sw,shh)<=0 or x+sw>w or y+shh>h:err(f'{i}: {sid} outside page')
                if placement=='top' and y+shh>.22*h:err(f'{i}: {sid} not in top zone')
                if placement=='bottom' and y<.78*h:err(f'{i}: {sid} not in bottom zone')
                if sid in positions and any(abs(a-b)>t for a,b,t in zip(geom,positions[sid],(tolx,toly,tolx,toly))):err(f'{i}: {sid} slot drift')
                positions.setdefault(sid,geom); st=style(sh); styles[sid][state].add(st); current.append((sid,state,geom,st))
            for (_,_,a,_),(_,_,b,_) in zip(current,current[1:]):
                if a[0]+a[2]>b[0]+tolx:err(f'{i}: navigation order or overlap')
                if abs(a[1]-b[1])>toly:err(f'{i}: navigation baseline mismatch')
            active=[st for _,state,_,st in current if state=='active']; inactive=[st for _,state,_,st in current if state=='inactive']
            if len(active)!=1 or active[0] in inactive:err(f'{i}: active style absent or indistinguishable in explicit properties')
            if len(errors)==before:checked+=1
        else:
            if any(n.startswith('NAV:') for n in named):notes.append(f'{i}: optional-page navigation requires manual verification')
    for sid, states in styles.items():
        if states['active'] & states['inactive']:err(f'{sid}: active/inactive style identical across pages')
        if any(len(v)>1 for v in states.values()):err(f'{sid}: inconsistent explicit style for same state')
    return {'status':'FAIL' if errors else 'PASS_STRUCTURAL_ONLY','errors':errors,'notes':notes+['Manual render review still required: contrast, visible highlight, readability, TOC visual order and overlap with other objects.'],'body_checked':checked,'body_total':len(body)}

def main():
    if len(sys.argv)!=3:print(__doc__);return 2
    try:
        result=validate(Path(sys.argv[1]),json.loads(Path(sys.argv[2]).read_text(encoding='utf-8')))
    except Exception as e:
        print(json.dumps({'status':'FAIL','errors':[str(e)]},ensure_ascii=False));return 1
    print(json.dumps(result,ensure_ascii=False,indent=2));return 1 if result['status']=='FAIL' else 0

if __name__=='__main__':sys.exit(main())
