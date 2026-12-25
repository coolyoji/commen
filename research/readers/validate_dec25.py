"""Check the Dec 25 publication, cross-file links, source pairs and local PDF."""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT / '.work-2026-12-25'
sys.path.insert(0, str(ROOT / '.work-2026-12-06/pydeps'))
import markdown
from bs4 import BeautifulSoup


def read(path):
    return json.loads((ROOT / path).read_text(encoding='utf-8'))


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def plain(text):
    return ' '.join(BeautifulSoup(markdown.markdown(text), 'html.parser').get_text(' ', strip=True).split())


def check_links(path):
    text = path.read_text(encoding='utf-8')
    body = markdown.markdown(text) if path.suffix == '.md' else text
    soup = BeautifulSoup(body, 'html.parser')
    checked = 0
    for node in soup.select('a[href], img[src]'):
        value = node.get('href', node.get('src'))
        parts = urlsplit(value)
        if parts.scheme or parts.netloc or not parts.path:
            continue
        target = (path.parent / unquote(parts.path)).resolve()
        assert target.is_file(), (path, value, target)
        checked += 1
    return checked


def main():
    latest = read('data/latest_papers.json')
    assert latest['date'] == '2026-12-25' and latest['count'] == 6
    assert len(latest['deep_reads']) == 1 and len(latest['browse']) == 5
    deep = latest['deep_reads'][0]
    papers = latest['deep_reads'] + latest['browse']
    assert len({p.get('arxiv', p['id']) for p in papers}) == 6
    assert all('2025-01-01' <= p['first_public_date'] <= '2026-12-25' for p in papers)
    assert all(not p['pdf_downloaded'] for p in latest['browse'])
    aris = read('research/aris/2026-12-25.json')
    assert len(aris['papers']) == 6 and not aris['experiments_run'] and not aris['gpu_started']
    assert all(len(p['ideas']) >= 3 for p in aris['papers'])

    mapping = read(deep['reader_source_map'])
    manuscript = (ROOT / deep['reader']).read_text(encoding='utf-8')
    soup = BeautifulSoup((ROOT / deep['reader_html']).read_text(encoding='utf-8'), 'html.parser')
    blocks = {b['id']: b for b in mapping['blocks']}
    pairs = mapping['bilingual_pairs']
    assert len(blocks) == len(pairs) == 17
    for pair in pairs:
        block = blocks[pair['source_anchor']]
        node = soup.select_one(f'[data-source-block="{pair["id"]}"]')
        assert node and pair['page'] == block['page']
        for field, cls in [('chinese_text', 'chinese'), ('english_text', 'english')]:
            assert plain(block[field]) == pair[field], (pair['id'], field)
            cell = node.select_one('.' + cls)
            cell.select_one('.language-label').decompose()
            assert cell.get_text(' ', strip=True) == pair[field], (pair['id'], cls)
            assert block[field] in manuscript
    for obj in mapping['equations'] + mapping['figures'] + mapping['tables']:
        assert soup.find(id=obj['id']) is not None, obj['id']
    for fig in mapping['figures']:
        assert fig['caption_block'] in blocks
        assert (ROOT / deep['reader']).parent.joinpath(fig['file']).is_file()
    assert len(mapping['equations']) == 7 and len(mapping['figures']) == 3

    paths = [deep['reader'], deep['reader_html'], deep['longform'], 'docs/md/2026-12-25.md', 'docs/html/2026-12-25.html']
    link_count = sum(check_links(ROOT / path) for path in paths)
    for path in ['docs/index.html', 'docs/literature.md']:
        assert '2026-12-25' in (ROOT / path).read_text(encoding='utf-8')
    month = read('data/monthly_deep_reads/2026-12.json')
    assert len([p for p in month['deep_reads'] if p['id'] == deep['id']]) == 1
    feed = read('data/feed_history.json')
    assert len([p for p in feed['days'] if p['date'] == '2026-12-25']) == 1
    for path in ['data/daily_deep_read.json', 'data/daily_browse_notes.json', 'data/daily_paper_notes.json',
                 'data/daily_longform_essays.json', 'research/selection-log/2026-12-25.json']:
        assert read(path)['date'] == '2026-12-25'

    zotero = deep['zotero']
    downloaded = ROOT / deep['pdf_path']
    assert digest(downloaded) == digest(zotero['storage_path']) == mapping['source_pdf_sha256']
    assert digest(ROOT / zotero['backup_path']) == zotero['backup_sha256']
    assert zotero['item_key'] == 'G9XNYL5N' and zotero['attachment_key'] == 'L4RD4REL'
    assert zotero['collection'] == '每日精读论文/2026/12' and not zotero['date_collection_created']
    result = dict(status='passed', papers=6, deep=1, browse=5, earliest_release_gate='2025+',
                  bilingual_pairs=17, exact_pair_text=True, equations=7, figures=3,
                  checked_local_links=link_count, pdf_hash_match=True, backup_hash_match=True,
                  note='Static checks do not replace source interpretation or browser inspection.')
    (WORK / 'static-checks.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(result, ensure_ascii=False))


if __name__ == '__main__':
    main()
