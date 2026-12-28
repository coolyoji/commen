"""Retrieve primary evidence for the Dec 28 reading run; never execute model code."""
import hashlib
import json
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT / '.work-2026-12-28'
sys.path.insert(0, str(ROOT / '.work-2026-12-06/pydeps'))
from bs4 import BeautifulSoup
import fitz


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def fetch(url, name):
    path = WORK / name
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        request = urllib.request.Request(url, headers={'User-Agent': 'CV-Literature/1.0'})
        with urllib.request.urlopen(request, timeout=60) as response:
            path.write_bytes(response.read())
    return path


def main():
    items = [
        ('https://arxiv.org/abs/2607.20660', 'axolotl-abs.html'),
        ('https://arxiv.org/html/2607.20660v1', 'axolotl.html'),
        ('https://arxiv.org/pdf/2607.20660v1', 'download-cache/Axolotl3D-2607.20660v1.pdf'),
        ('https://research.nvidia.com/labs/sil/projects/axolotl3d', 'axolotl-project.html'),
    ]
    results = []
    for url, name in items:
        try:
            path = fetch(url, name)
            results.append(dict(url=url, path=path.relative_to(ROOT).as_posix(), bytes=path.stat().st_size,
                                sha256=sha(path), status='retrieved'))
            if name.endswith('.html'):
                soup = BeautifulSoup(path.read_text(encoding='utf-8'), 'html.parser')
                article = soup.find('article') or soup
                for math in article.select('math'):
                    math.replace_with(' $' + math.get('alttext', math.get_text()) + '$ ')
                (WORK / name.replace('.html', '.txt')).write_text(article.get_text(' ', strip=True), encoding='utf-8')
                objects = [dict(id=n.get('id'), type=n.name, text=n.get_text(' ', strip=True))
                           for n in article.select('section,figure,table.ltx_equation,table.ltx_equationgroup')]
                (WORK / name.replace('.html', '-objects.json')).write_text(json.dumps(objects, ensure_ascii=False, indent=2), encoding='utf-8')
        except Exception as exc:
            results.append(dict(url=url, status='failed', error=str(exc)))
    pdf = WORK / items[2][1]
    if pdf.exists():
        doc = fitz.open(pdf)
        pages = []
        for i, page in enumerate(doc):
            pages.append(dict(page=i+1, text=page.get_text(sort=True)))
            page.get_pixmap(matrix=fitz.Matrix(1.3, 1.3)).save(WORK / f'axolotl-page-{i+1:02d}.png')
        (WORK / 'axolotl-pages.json').write_text(json.dumps(pages, ensure_ascii=False, indent=2), encoding='utf-8')
    (WORK / 'retrieval.json').write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(results, ensure_ascii=False))


if __name__ == '__main__':
    main()
