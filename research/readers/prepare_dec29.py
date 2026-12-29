"""Fetch primary evidence for December 29; no model execution."""
import hashlib
import json
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT / '.work-2026-12-29'
sys.path.insert(0, str(ROOT / '.work-2026-12-06/pydeps'))
from bs4 import BeautifulSoup
import fitz


def fetch(url, name):
    path = WORK / name
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        request = urllib.request.Request(url, headers={'User-Agent': 'CV-Literature/1.0'})
        with urllib.request.urlopen(request, timeout=60) as response:
            path.write_bytes(response.read())
    return path


def main():
    results = []
    for url, name in [
        ('https://arxiv.org/abs/2609.08848', 'fire3d-abs.html'),
        ('https://arxiv.org/html/2609.08848v3', 'fire3d.html'),
        ('https://arxiv.org/pdf/2609.08848v3', 'download-cache/FIRE3D-2609.08848v3.pdf'),
        ('https://xiahongchi.github.io/Fire3D/', 'fire3d-project.html')]:
        try:
            path = fetch(url, name)
            results.append(dict(url=url, path=path.relative_to(ROOT).as_posix(),
                                sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                                bytes=path.stat().st_size, status='retrieved'))
            if path.suffix == '.html':
                soup = BeautifulSoup(path.read_text(encoding='utf8'), 'html.parser')
                article = soup.find('article') or soup
                for math in article.select('math'):
                    math.replace_with(' $' + math.get('alttext', math.get_text()) + '$ ')
                path.with_suffix('.txt').write_text(article.get_text(' ', strip=True), encoding='utf8')
                objects = [dict(id=n.get('id'), type=n.name, text=n.get_text(' ', strip=True))
                           for n in article.select('section,figure,table.ltx_equation,table.ltx_equationgroup')]
                path.with_name(path.stem+'-objects.json').write_text(json.dumps(objects,ensure_ascii=False,indent=2),encoding='utf8')
        except Exception as exc:
            results.append(dict(url=url,status='failed',error=str(exc)))
    pdf = WORK/'download-cache/FIRE3D-2609.08848v3.pdf'
    if pdf.exists():
        doc = fitz.open(pdf)
        pages = []
        for i,page in enumerate(doc):
            pages.append(dict(page=i+1,text=page.get_text(sort=True)))
            page.get_pixmap(matrix=fitz.Matrix(1.4,1.4)).save(WORK/f'fire3d-page-{i+1:02d}.png')
        (WORK/'fire3d-pages.json').write_text(json.dumps(pages,ensure_ascii=False,indent=2),encoding='utf8')
    (WORK/'retrieval.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf8')
    print(json.dumps(results,ensure_ascii=False))


if __name__ == '__main__':
    main()
