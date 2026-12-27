"""Capture ContactGen3D primary artifacts without executing research code."""
from pathlib import Path
import hashlib
import json
import sys
import urllib.request

ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT / '.work-2026-12-27'
sys.path.insert(0, str(ROOT / '.work-2026-12-06/pydeps'))
from bs4 import BeautifulSoup
import fitz


def fetch(url, name):
    dest = WORK / name
    dest.parent.mkdir(parents=True, exist_ok=True)
    if not dest.exists():
        req = urllib.request.Request(url, headers={'User-Agent': 'CV-Literature/1.0'})
        dest.write_bytes(urllib.request.urlopen(req, timeout=90).read())
    return dest


def main():
    fetch('https://arxiv.org/abs/2512.05079', 'contactgen-abs.html')
    for remote, local in [('README.md','code-readme.md'),('SETUP.md','code-setup.md'),
                           ('scripts/run_feature_guidance.sh','code-feature-demo.sh'),('LICENSE','code-license.txt')]:
        try:
            fetch('https://raw.githubusercontent.com/minghanz/ContactGen3D/main/'+remote,local)
        except Exception as exc:
            print('Source unavailable',remote,str(exc))
    hp = fetch('https://arxiv.org/html/2512.05079v2', 'contactgen.html')
    pdf = fetch('https://arxiv.org/pdf/2512.05079v2', 'download-cache/ContactGen3D-2512.05079v2.pdf')
    project = fetch('https://contactgen3d.github.io/', 'project.html')
    ps = BeautifulSoup(project.read_text(encoding='utf-8'), 'html.parser')
    print('PROJECT LINKS', [a.get('href') for a in ps.select('a[href]') if 'github' in a.get('href','')])
    doc = fitz.open(pdf)
    pages = []
    for i, page in enumerate(doc):
        pages.append({'page': i+1, 'text': page.get_text(sort=True)})
        page.get_pixmap(matrix=fitz.Matrix(1.4,1.4)).save(WORK / f'contactgen-page-{i+1:02d}.png')
    (WORK / 'contactgen-pages.json').write_text(json.dumps(pages, ensure_ascii=False, indent=2), encoding='utf-8')
    soup = BeautifulSoup(hp.read_text(encoding='utf-8'), 'html.parser')
    article = soup.find('article')
    for math in article.select('math'):
        math.replace_with(' $'+math.get('alttext', math.get_text())+'$ ')
    objects=[]
    for node in article.select('section,figure,table.ltx_equation,table.ltx_equationgroup'):
        if node.name=='section':
            content='\n'.join(c.get_text(' ',strip=True) for c in node.children if getattr(c,'name',None) and c.name!='section')
        else:
            content=node.get_text(' ',strip=True)
        objects.append(dict(id=node.get('id'),type=node.name,text=content))
    (WORK/'contactgen-objects.json').write_text(json.dumps(objects,ensure_ascii=False,indent=2),encoding='utf-8')
    (WORK/'contactgen-fulltext.txt').write_text(article.get_text(' ',strip=True),encoding='utf-8')
    print(json.dumps(dict(pages=len(doc),sha256=hashlib.sha256(pdf.read_bytes()).hexdigest(),objects=len(objects))))


if __name__=='__main__':
    main()
