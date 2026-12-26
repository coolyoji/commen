"""Capture the selected primary source and its extraction provenance."""
from pathlib import Path
import hashlib
import json
import sys
import urllib.request

ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT / '.work-2026-12-26'
sys.path.insert(0, str(ROOT / '.work-2026-12-06/pydeps'))
from bs4 import BeautifulSoup
import fitz


def fetch(url, name):
    dest = WORK / name
    dest.parent.mkdir(parents=True, exist_ok=True)
    if not dest.exists():
        req = urllib.request.Request(url, headers={'User-Agent': 'CV-Literature/1.0'})
        dest.write_bytes(urllib.request.urlopen(req, timeout=70).read())
    return dest


def main():
    fetch('https://arxiv.org/abs/2606.03994', 'simuscene-abs.html')
    hp = fetch('https://arxiv.org/html/2606.03994v2', 'simuscene.html')
    pdf = fetch('https://arxiv.org/pdf/2606.03994v2', 'download-cache/SimuScene-2606.03994v2.pdf')
    fetch('https://raw.githubusercontent.com/snuvclab/SimuScene/main/README.md', 'code-readme.md')
    doc = fitz.open(pdf)
    pages = []
    for i, page in enumerate(doc):
        pages.append({'page': i + 1, 'text': page.get_text(sort=True)})
        page.get_pixmap(matrix=fitz.Matrix(1.3, 1.3)).save(WORK / f'simuscene-page-{i+1:02d}.png')
    (WORK / 'simuscene-pages.json').write_text(json.dumps(pages, ensure_ascii=False, indent=2), encoding='utf-8')
    soup = BeautifulSoup(hp.read_text(encoding='utf-8'), 'html.parser')
    article = soup.find('article')
    for math in article.select('math'):
        math.replace_with(' $' + math.get('alttext', math.get_text()) + '$ ')
    objects = []
    for node in article.select('section,figure,table.ltx_equation,table.ltx_equationgroup'):
        if node.name == 'section':
            content = '\n'.join(c.get_text(' ', strip=True) for c in node.children if getattr(c, 'name', None) and c.name != 'section')
        else:
            content = node.get_text(' ', strip=True)
        objects.append({'id': node.get('id'), 'type': node.name, 'text': content})
    (WORK / 'simuscene-objects.json').write_text(json.dumps(objects, ensure_ascii=False, indent=2), encoding='utf-8')
    (WORK / 'simuscene-fulltext.txt').write_text(article.get_text(' ', strip=True), encoding='utf-8')
    print(json.dumps({'pages':len(doc),'sha256':hashlib.sha256(pdf.read_bytes()).hexdigest(),'objects':len(objects)}))


if __name__ == '__main__':
    main()
