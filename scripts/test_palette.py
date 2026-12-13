#!/usr/bin/env python3
"""Fast validation for the palette catalog and selection script."""
import json, subprocess, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
book=json.loads((ROOT/'assets'/'palettes.json').read_text(encoding='utf-8'))['palettes']
assert set(book)=={'nature','cell','climate','power','energy'}
for name,p in book.items():
    for key in ('title','body','canvas','accent'):
        assert len(p['roles'][key])==7 and p['roles'][key].startswith('#'),(name,key)
    assert p['categorical'] and len(p['sequential'])==5 and len(p['diverging'])==5
for args in [('--theme','cell','--semantics','categorical','--groups','4'),
             ('--theme','power','--semantics','diverging','--center','0'),
             ('--theme','nature','--semantics','sequential')]:
    result=subprocess.check_output([sys.executable,str(ROOT/'scripts'/'choose_palette.py'),*args],text=True)
    obj=json.loads(result)
    assert obj['theme'] and obj['chart_colors']
assert (ROOT/'assets'/'palette-contact-sheet.png').exists()
print('PASS: 5 theme palettes; category, diverging and sequential CLI cases')
