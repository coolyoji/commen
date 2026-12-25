"""Extract the selected primary source for a page-grounded teaching companion."""
from pathlib import Path
import hashlib
import json
import sys
import urllib.request

ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT / '.work-2026-12-25'
sys.path.insert(0, str(ROOT / '.work-2026-12-06/pydeps'))
from bs4 import BeautifulSoup
import fitz

def main():
    pdf_path = WORK / 'download-cache/GEODE-2612.01731v1.pdf'
    doc = fitz.open(pdf_path)
    pages = []
    for index, page in enumerate(doc):
        pages.append({'page': index + 1, 'text': page.get_text(sort=True)})
        page.get_pixmap(matrix=fitz.Matrix(1.5, 1.5)).save(WORK / f'geode-page-{index+1:02d}.png')
    (WORK / 'geode-pages.json').write_text(json.dumps(pages, ensure_ascii=False, indent=2), encoding='utf-8')
    soup = BeautifulSoup((WORK / '2612.01731.html').read_text(encoding='utf-8'), 'html.parser')
    article = soup.find('article')
    for math in article.select('math'):
        math.replace_with(' $' + math.get('alttext', math.get_text()) + '$ ')
    text = article.get_text(' ', strip=True)
    (WORK / 'geode-fulltext.txt').write_text(text, encoding='utf-8')
    objects = []
    for node in article.select('section,figure,table.ltx_equation,table.ltx_equationgroup'):
        if node.name == 'section':
            content = '\n'.join(c.get_text(' ', strip=True) for c in node.children if getattr(c, 'name', None) and c.name != 'section')
        else:
            content = node.get_text(' ', strip=True)
        objects.append({'id': node.get('id'), 'type': node.name, 'text': content})
    (WORK / 'geode-objects.json').write_text(json.dumps(objects, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps({'pages': len(doc), 'sha256': hashlib.sha256(pdf_path.read_bytes()).hexdigest(), 'objects': len(objects)}))

if __name__ == '__main__':
    main()
