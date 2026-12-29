"""Retrieve HTML-only primary evidence for three cross-domain browse papers."""
import hashlib
import json
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT / '.work-2026-12-29'
sys.path.insert(0, str(ROOT / '.work-2026-12-06/pydeps'))
from bs4 import BeautifulSoup


def main():
    WORK.mkdir(exist_ok=True)
    out = []
    for ident, slug in [('2612.37501', 'rda'), ('2607.05279', 'emputation'), ('2612.06659', 'metrology')]:
        for kind, url in [('abs', f'https://arxiv.org/abs/{ident}'), ('html', f'https://arxiv.org/html/{ident}v1')]:
            path = WORK / f'{slug}-{kind}.html'
            result = dict(arxiv=ident, url=url, path=str(path.relative_to(ROOT)))
            for attempt in range(3):
                try:
                    if not path.exists():
                        req = urllib.request.Request(url, headers={'User-Agent': 'CV-Literature/1.0'})
                        with urllib.request.urlopen(req, timeout=90) as response:
                            path.write_bytes(response.read())
                    soup = BeautifulSoup(path.read_text(encoding='utf8'), 'html.parser')
                    article = soup.find('article') or soup
                    for node in article.select('math'):
                        node.replace_with(' $' + node.get('alttext', node.get_text()) + '$ ')
                    path.with_suffix('.txt').write_text(article.get_text(' ', strip=True), encoding='utf8')
                    objects = [dict(id=n.get('id'), type=n.name, text=n.get_text(' ', strip=True)) for n in article.select('section,figure,table.ltx_equation,table.ltx_equationgroup')]
                    path.with_name(path.stem+'-objects.json').write_text(json.dumps(objects, ensure_ascii=False, indent=2), encoding='utf8')
                    result.update(status='retrieved', bytes=path.stat().st_size, sha256=hashlib.sha256(path.read_bytes()).hexdigest())
                    break
                except Exception as exc:
                    result.update(status='failed', error=str(exc))
                    time.sleep(2)
            out.append(result)
            print(json.dumps(result, ensure_ascii=False), flush=True)
    (WORK/'browse-inverse-retrieval.json').write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding='utf8')


if __name__ == '__main__':
    main()
