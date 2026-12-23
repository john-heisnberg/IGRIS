"""Offline, conservative initial configuration review; no network or execution."""
import argparse
import csv
import html
import json
import re
from pathlib import Path

RULES = [
    ('AD-SMB-001', 'RequireSecuritySignature', {'true','1'}, {'false','0'}, 'Mandatory SMB signing', 'Microsoft SMB signing guidance', 'T1557.001'),
    ('AD-LDAP-001', 'LDAPServerIntegrity', {'2'}, {'0','1'}, 'LDAP server signing required', 'Microsoft LDAP signing guidance', 'T1557'),
    ('AD-PWD-001', 'ReversibleEncryptionEnabled', {'false','0'}, {'true','1'}, 'Reversible password encryption disabled', 'Microsoft password policy guidance', ''),
]

def extract(path):
    ext = path.suffix.lower()
    if path.stat().st_size > 20_000_000:
        raise ValueError('Input exceeds 20 MB limit')
    if ext in {'.html','.htm'}:
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(path.read_bytes(), 'html.parser')
        for tag in soup(['script','style','iframe']): tag.decompose()
        rows = [' : '.join(c.get_text(' ',strip=True) for c in r.find_all(['td','th'])) for r in soup.find_all('tr')]
        return '\n'.join(rows) + '\n' + soup.get_text('\n')
    if ext == '.docx':
        from docx import Document
        d = Document(path)
        return '\n'.join([p.text for p in d.paragraphs]+[' : '.join(c.text for c in r.cells) for t in d.tables for r in t.rows])
    if ext == '.xlsx':
        from openpyxl import load_workbook
        w = load_workbook(path, read_only=True, data_only=True)
        try: return '\n'.join(' : '.join(str(v) for v in r if v is not None) for s in w for r in s.values)
        finally: w.close()
    if ext == '.pdf':
        from pypdf import PdfReader
        return '\n'.join(p.extract_text() or '' for p in PdfReader(path).pages)
    if ext in {'.txt','.log','.csv','.json','.xml'}:
        raw = path.read_bytes()
        return raw.decode('utf-16' if raw.startswith((b'\xff\xfe',b'\xfe\xff')) else 'utf-8-sig', errors='replace')
    raise ValueError('Unsupported format')

def assess(paths):
    evidence, errors = [], []
    for path in paths:
        try: evidence.append((str(path),extract(path)))
        except Exception as exc: errors.append({'file':str(path),'error':str(exc)})
    findings=[]
    for id,key,good,bad,title,reference,attack in RULES:
        hits=[]
        pattern=re.compile(r'^\s*["\']?'+re.escape(key)+r'["\']?\s*[:=,]\s*["\']?(true|false|\d+)["\']?\s*,?\s*$',re.I)
        for source,body in evidence:
            for i,line in enumerate(body.splitlines(),1):
                m=pattern.match(line)
                if m: hits.append({'file':source,'extracted_line':i,'value':m[1].lower(),'evidence':line.strip()})
        values={h['value'] for h in hits}
        status='Not Assessed'
        if values and values <= good: status='Pass'
        elif values and values <= bad: status='Fail'
        findings.append(dict(id=id,title=title,status=status,evidence=hits,reference=reference,mitre=attack,recommendation=title+'; verify applicability and effective policy.',severity='Review required' if status=='Fail' else ''))
    return {'findings':findings,'input_errors':errors,'limitations':'Initial explicit-value checks only; extracted line numbers are not original document page numbers. Conflicting values require manual review. Not a full AD audit.'}

def export(result,out):
    from openpyxl import Workbook
    from docx import Document
    out.mkdir(parents=True,exist_ok=True)
    (out/'findings.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    lines=[result['limitations']]+[f"{f['id']} | {f['status']} | {f['title']} | {json.dumps(f['evidence'])} | {f['reference']} | {f['recommendation']}" for f in result['findings']]+[json.dumps(result['input_errors'])]
    (out/'report.txt').write_text('\n'.join(lines),encoding='utf-8')
    (out/'report.html').write_text('<!doctype html><meta charset="utf-8"><title>IGRIS AD review</title><style>body{font:16px system-ui;max-width:1000px;margin:40px auto}li{margin:16px 0;overflow-wrap:anywhere}</style><h1>IGRIS AD review</h1><ul>'+''.join('<li>'+html.escape(l)+'</li>' for l in lines)+'</ul>',encoding='utf-8')
    w=Workbook(); s=w.active; s.title='Findings'; keys=['id','title','status','severity','evidence','reference','mitre','recommendation']; s.append(keys)
    for f in result['findings']:
        s.append([json.dumps(f[k]) if isinstance(f[k],list) else f[k] for k in keys])
    s.freeze_panes='A2'; s.auto_filter.ref=s.dimensions
    notes=w.create_sheet('Limitations'); notes.append([result['limitations']]); notes.append([json.dumps(result['input_errors'])]); w.save(out/'report.xlsx')
    d=Document(); d.add_heading('IGRIS AD review',0)
    for l in lines: d.add_paragraph(l)
    d.save(out/'report.docx')

def main():
    p=argparse.ArgumentParser(); p.add_argument('inputs',nargs='+',type=Path); p.add_argument('--out',required=True,type=Path); a=p.parse_args()
    paths=[f for x in a.inputs for f in (sorted(x.iterdir()) if x.is_dir() else [x]) if f.is_file()]
    export(assess(paths),a.out)
if __name__=='__main__': main()
