"""Validate Dec 26 sources, aligned reader, links, count and local Zotero files."""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT=Path(__file__).resolve().parents[2]
WORK=ROOT/'.work-2026-12-26'
sys.path.insert(0,str(ROOT/'.work-2026-12-06/pydeps'))
import markdown
from bs4 import BeautifulSoup


def read(path):
    return json.loads((ROOT/path).read_text(encoding='utf-8'))


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def plain(text):
    return ' '.join(BeautifulSoup(markdown.markdown(text),'html.parser').get_text(' ',strip=True).split())


def check_strings(value, path):
    if isinstance(value, str):
        assert not re.search(r'[\x00-\x08\x0b\x0c\x0e-\x1f]', value), path
    elif isinstance(value, dict):
        for key, child in value.items():
            check_strings(key, path)
            check_strings(child, path)
    elif isinstance(value, list):
        for child in value:
            check_strings(child, path)


def check_links(path):
    raw=path.read_text(encoding='utf-8')
    soup=BeautifulSoup(markdown.markdown(raw) if path.suffix=='.md' else raw,'html.parser')
    count=0
    for node in soup.select('a[href],img[src]'):
        value=node.get('href',node.get('src'))
        parts=urlsplit(value)
        if parts.scheme or parts.netloc or not parts.path: continue
        target=(path.parent/unquote(parts.path)).resolve()
        assert target.is_file(),(path,value,target)
        count+=1
    return count


def main():
    latest=read('data/latest_papers.json')
    assert latest['date']=='2026-12-26' and latest['count']==6
    assert len(latest['deep_reads'])==1 and len(latest['browse'])==5
    deep=latest['deep_reads'][0]
    papers=latest['deep_reads']+latest['browse']
    assert len({p['arxiv'] for p in papers})==6
    assert all('2025-01-01'<=p['first_public_date']<='2026-12-26' for p in papers)
    assert all(not p['pdf_downloaded'] for p in latest['browse'])
    aris=read('research/aris/2026-12-26.json')
    assert len(aris['papers'])==6 and not aris['experiments_run'] and not aris['gpu_started']
    for p in aris['papers']:
        assert len(p['ideas'])>=3 and len(p['paperforge'])==12
        assert p['diagnostic_card'] and p['research_lit'] and p['aris_workflow']
    mapping=read(deep['reader_source_map'])
    manuscript=(ROOT/deep['reader']).read_text(encoding='utf-8')
    soup=BeautifulSoup((ROOT/deep['reader_html']).read_text(encoding='utf-8'),'html.parser')
    blocks={b['id']:b for b in mapping['blocks']}
    assert len(blocks)==len(mapping['bilingual_pairs'])==21
    for pair in mapping['bilingual_pairs']:
        block=blocks[pair['source_anchor']]
        node=soup.select_one(f'[data-source-block="{pair["id"]}"]')
        assert node and pair['page']==block['page']
        for field,cls in [('chinese_text','chinese'),('english_text','english')]:
            assert plain(block[field])==pair[field],(pair['id'],field)
            cell=node.select_one('.'+cls)
            cell.select_one('.language-label').decompose()
            assert cell.get_text(' ',strip=True)==pair[field],(pair['id'],cls)
            assert block[field] in manuscript
    for obj in mapping['equations']+mapping['figures']+mapping['tables']:
        assert soup.find(id=obj['id']) is not None,obj['id']
    for fig in mapping['figures']:
        assert fig['caption_block'] in blocks
        assert (ROOT/deep['reader']).parent.joinpath(fig['file']).is_file()
    assert len(mapping['equations'])==4 and len(mapping['figures'])==4
    paths=[deep['reader'],deep['reader_html'],deep['longform'],'docs/md/2026-12-26.md','docs/html/2026-12-26.html']
    links=sum(check_links(ROOT/path) for path in paths)
    for path in ['docs/index.html','docs/literature.md']:
        assert '2026-12-26' in (ROOT/path).read_text(encoding='utf-8')
    month=read('data/monthly_deep_reads/2026-12.json')
    selected=[p for p in month['deep_reads'] if p['id']==deep['id']]
    assert len(selected)==1 and selected[0]['publication_month']=='2026-06' and selected[0]['reading_month']=='2026-12'
    feed=read('data/feed_history.json')
    assert len([p for p in feed['days'] if p['date']=='2026-12-26'])==1
    for path in ['data/daily_deep_read.json','data/daily_browse_notes.json','data/daily_paper_notes.json',
        'data/daily_longform_essays.json','research/selection-log/2026-12-26.json']:
        assert read(path)['date']=='2026-12-26'
    z=deep['zotero']
    assert sha(ROOT/deep['pdf_path'])==sha(z['storage_path'])==mapping['source_pdf_sha256']
    assert sha(ROOT/z['backup_path'])==z['backup_sha256']
    assert z['item_key']=='WV6MQ8WA' and z['attachment_key']=='274RTN8N'
    assert z['collection']=='每日精读论文/2026/12' and not z['date_collection_created']
    scan_paths=[ROOT/p for p in paths]+list((ROOT/'docs/md/longform/2026-12/simuscene-reader').glob('*.json'))
    scan_paths+=list((ROOT/'research').glob('*/2026-12-26.json'))
    scan_paths+=list((ROOT/'data').glob('daily*.json'))+[ROOT/'data/latest_papers.json']
    for path in scan_paths:
        raw=path.read_text(encoding='utf-8')
        assert not re.search(r'[\x00-\x08\x0b\x0c\x0e-\x1f]',raw),path
        if path.suffix=='.json':
            check_strings(json.loads(raw), path)
    result=dict(status='passed',papers=6,deep=1,browse=5,earliest_release_gate='2025+',bilingual_pairs=21,
        exact_pair_text=True,equations=4,figures=4,checked_local_links=links,pdf_hash_match=True,backup_hash_match=True,
        note='Static checks do not replace source interpretation or browser inspection.')
    (WORK/'static-checks.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False))


if __name__=='__main__':
    main()
