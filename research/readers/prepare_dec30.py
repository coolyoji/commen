"""Retrieve and extract December 30 primary evidence, without model execution."""
import hashlib
import json
import sys
import urllib.request
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
WORK=ROOT/'.work-2026-12-30'
sys.path.insert(0,str(ROOT/'.work-2026-12-06/pydeps'))
from bs4 import BeautifulSoup
import fitz

def fetch(url,name):
    p=WORK/name
    p.parent.mkdir(parents=True,exist_ok=True)
    if not p.exists():
        with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'CV-Literature/1.0'}),timeout=60) as r:
            p.write_bytes(r.read())
    return p

def main():
    records=[]
    for url,name in [
        ('https://arxiv.org/search/?query=amodal&searchtype=all&abstracts=show&order=-announced_date_first&size=50','search-amodal.html'),
        ('https://arxiv.org/abs/2612.04970','samvas-abs.html'),
        ('https://arxiv.org/html/2612.04970v1','samvas.html'),
        ('https://arxiv.org/pdf/2612.04970v1','download-cache/SAMVAS-2612.04970v1.pdf')]:
        try:
            p=fetch(url,name)
            records.append(dict(url=url,path=p.relative_to(ROOT).as_posix(),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),bytes=p.stat().st_size,status='retrieved'))
            if p.suffix=='.html':
                soup=BeautifulSoup(p.read_text(encoding='utf8'),'html.parser')
                article=soup.find('article') or soup
                for m in article.select('math'):m.replace_with(' $'+m.get('alttext',m.get_text())+'$ ')
                p.with_suffix('.txt').write_text(article.get_text(' ',strip=True),encoding='utf8')
                objects=[dict(id=n.get('id'),type=n.name,text=n.get_text(' ',strip=True)) for n in article.select('section,figure,table.ltx_equation,table.ltx_equationgroup')]
                p.with_name(p.stem+'-objects.json').write_text(json.dumps(objects,ensure_ascii=False,indent=2),encoding='utf8')
        except Exception as e:records.append(dict(url=url,status='failed',error=str(e)))
    pdf=WORK/'download-cache/SAMVAS-2612.04970v1.pdf'
    if pdf.exists():
        doc=fitz.open(pdf)
        pages=[]
        for i,page in enumerate(doc):
            pages.append(dict(page=i+1,text=page.get_text(sort=True)))
            page.get_pixmap(matrix=fitz.Matrix(1.5,1.5)).save(WORK/f'samvas-page-{i+1:02d}.png')
        (WORK/'samvas-pages.json').write_text(json.dumps(pages,ensure_ascii=False,indent=2),encoding='utf8')
    (WORK/'retrieval.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf8')
    print(json.dumps(records,ensure_ascii=False))

if __name__=='__main__':main()
