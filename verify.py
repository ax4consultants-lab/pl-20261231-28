#!/usr/bin/env python3
"""Offline source, artifact and browser checks; no server or third-party packages."""
import datetime, hashlib, json, re, shutil, subprocess, tempfile
from html.parser import HTMLParser
from pathlib import Path
ROOT=Path(__file__).resolve().parent
class Text(HTMLParser):
    def __init__(self):super().__init__();self.parts=[]
    def handle_data(self,text):self.parts.append(text.strip())
d=json.loads((ROOT/'data.json').read_text());page=(ROOT/'index.html').read_text()
embedded=re.search(r'<script type="application/json" id="page-data">(.*?)</script>',page,re.S)
assert json.loads(embedded[1])==d, 'Embedded data differs from data.json'
m=json.loads((ROOT/'data/manifest.json').read_text())
for src in d['sources']:
    original=next(s for s in m['sources'] if s['label']==src['label'])
    assert all(src[k]==original[k] for k in ['usable','http_code','sha256','bytes'])
    raw=(ROOT/src['local_path']).read_bytes()
    assert len(raw)==original['stored_bytes']
    assert hashlib.sha256(raw).hexdigest()==src['stored_sha256']
    if len(raw)==src['bytes']:assert src['stored_sha256']==src['sha256']
p=Text();p.feed((ROOT/'data/fairwork_holidays.bin').read_text());source_text=' '.join(p.parts)
for e in d['holidays']:
    assert e['source_text'] in source_text
    assert datetime.date.fromisoformat(e['date']).strftime('%A')==e['source_text'].split()[0]
    assert e['state'] in d['states']
assert len(d['holidays'])==39 and len(d['states'])==8
assert not re.search(r'<(?:script|link|img|iframe)[^>]+(?:src|href)=["\']https?://',page)
assert not re.search(r'\b(fetch\(|XMLHttpRequest|WebSocket\()',page)
js=re.findall(r'<script>(.*?)</script>',page,re.S)[0]
with tempfile.TemporaryDirectory(prefix='au-calendar-check-') as tmp:
    script=Path(tmp)/'script.js';script.write_text(js)
    subprocess.run(['node','--check',str(script)],check=True,capture_output=True)
subprocess.run(['node','runtime-check.cjs'],cwd=ROOT,check=True)
if (ROOT/'candidate.json').exists():
    c=json.loads((ROOT/'candidate.json').read_text())
    assert c['sha256']==hashlib.sha256((ROOT/c['artifact']).read_bytes()).hexdigest()
    assert set(c)=={'commit','artifact','sha256','build_cmd','test_cmd','deploy_cmd','probe_cmd','restore_cmd'}
    if c['commit'] is not None:
        committed=subprocess.run(['git','show',c['commit']+':index.html'],cwd=ROOT,capture_output=True,check=True).stdout
        assert hashlib.sha256(committed).hexdigest()==c['sha256']
    else:
        print('BLOCKED: commit verification and restore; .git is read-only and repository has no commits')
print('PASS: 39 source-backed records, data parity, provenance, weekdays, inline JS, DOM-adapter filtering/navigation/details, unavailable sources'+(' and candidate receipt' if (ROOT/'candidate.json').exists() else ''))
