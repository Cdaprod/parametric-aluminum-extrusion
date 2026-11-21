#!/usr/bin/env python3
"""Audit the packaged repo: embedded preview links and export/viewer presence."""
import re
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
PROFILE_IDS=('2020-2O','4040-2F')


def verify():
    referenced=[]
    for doc in ROOT.rglob('*.md'):
        if any(x in doc.parts for x in ('.venv','out')): continue
        for link in re.findall(r'!\[[^\]]*\]\(([^)]+)\)',doc.read_text(encoding='utf-8')):
            if link.startswith(('https:','http:')): continue
            target=(doc.parent/link).resolve()
            assert target.is_file(),f'Missing embedded image {doc.relative_to(ROOT)}: {link}'
            referenced.append(target)
    assert len(referenced)>=5,'README should embed actual CAD previews'
    for p in PROFILE_IDS:
        for base,suffix in (
            ('previews',f'{p}_section.png'),('previews',f'{p}_mount_assembly.png'),
            ('previews',f'{p}_standalone_key.png'),('viewer',f'{p}.html'),
            ('step',f'{p}_rail.step'),('step',f'{p}_bracket.step'),
            ('step',f'{p}_standalone_key.step'),('stl',f'{p}_rail.stl'),
            ('stl',f'{p}_bracket.stl'),('stl',f'{p}_standalone_key.stl'),
            ('docs',f'{p}_manifest.json')):
            f=ROOT/base/suffix
            assert f.stat().st_size>400,f'Missing/empty artifact: {f}'
        html=(ROOT/'viewer'/f'{p}.html').read_text(encoding='utf-8')
        assert 'plotly.js' in html.lower() or 'plotly.min.js' in html.lower(), 'Viewer not self-contained'
    print(f'Release audit passed: {len(referenced)} embedded image references, 2 profiles, STEP/STL, viewers')

if __name__=='__main__': verify()
