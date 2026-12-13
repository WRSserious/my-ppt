#!/usr/bin/env python3
"""Regression checks using actual generated PPTX files, without retaining temporary files."""
from tempfile import TemporaryDirectory
from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from check_navigation import validate

spec={'required':True,'placement':'bottom','sections':[{'id':'a','title':'背景'},{'id':'b','title':'方案'}],'pages':[{'role':'cover'},{'role':'toc'}]+[{'role':'body','section':'a'}]*3+[{'role':'body','section':'b'}]*3+[{'role':'thanks'}]}

def generate(path, defect=None):
    p=Presentation(); p.slide_width=Inches(13.333);p.slide_height=Inches(7.5)
    def add(sl,name,text,x,y,active=False):
        s=sl.shapes.add_shape(MSO_SHAPE.RECTANGLE,Inches(x),Inches(y),Inches(2.6),Inches(.35));s.name=name;s.text=text
        s.fill.solid();s.fill.fore_color.rgb=RGBColor.from_string('164A8B' if active else 'E8EFF9')
        r=s.text_frame.paragraphs[0].runs[0];r.font.size=Pt(15);r.font.bold=active;r.font.color.rgb=RGBColor.from_string('FFFFFF' if active else '164A8B')
        return s
    for i,page in enumerate(spec['pages']):
        sl=p.slides.add_slide(p.slide_layouts[6]);role=page['role']
        if role=='toc':
            if defect!='toc':add(sl,'TOC:title','目录',1,1)
            for j,sec in enumerate(spec['sections']):add(sl,'TOC:'+sec['id'],sec['title'],1,2+j)
        if role=='body':
            for j,sec in enumerate(spec['sections']):
                sid=sec['id']; active=sid==page['section']
                if defect=='missing' and i==2 and j==1:continue
                if defect=='wrong_active' and i==2:active=not active
                x=1+j*3
                if defect=='drift' and i==3 and j==1:x+=.5
                add(sl,f'NAV:{sid}:{"active" if active else "inactive"}', '错' if defect=='label' and i==2 and j==0 else sec['title'],x,6.9,active and defect!='style')
    p.save(path)

with TemporaryDirectory() as d:
    f=Path(d)/'demo.pptx'
    for defect in (None,'missing','wrong_active','drift','style','toc','label'):
        generate(f,defect); result=validate(f,spec)
        assert result['status']==('PASS_STRUCTURAL_ONLY' if defect is None else 'FAIL'),(defect,result)
        print('PASS',defect or 'valid deck')
    bad=dict(spec,required=False,exception_reason='')
    assert validate(f,bad)['status']=='FAIL'
    print('PASS missing exception reason')
