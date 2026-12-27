"""Check Dec 27's source alignment, count, links, archive and PDF hashes."""
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('v26', HERE/'validate_dec26.py')
v = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v)
ROOT, DATE = v.ROOT, '2026-12-27'


def main():
    latest = v.read('data/latest_papers.json')
    assert latest['date'] == DATE and latest['count'] == 6
    assert len(latest['deep_reads']) == 1 and len(latest['browse']) == 5
    papers = latest['deep_reads']+latest['browse']
    assert len({p['arxiv'] for p in papers}) == 6
    assert all('2025-01-01' <= p['first_public_date'] <= DATE for p in papers)
    assert all(not p['pdf_downloaded'] for p in latest['browse'])
    assert len(list((ROOT/('.work-'+DATE)/'download-cache').glob('*.pdf'))) == 1
    aris = v.read('research/aris/'+DATE+'.json')
    assert len(aris['papers']) == 6 and not aris['experiments_run'] and not aris['gpu_started']
    for p in aris['papers']:
        assert len(p['ideas']) >= 3 and len(p['paperforge']) == 12
        assert p['diagnostic_card'] and p['research_lit'] and p['aris_workflow']
    deep = latest['deep_reads'][0]
    mapping = v.read(deep['reader_source_map'])
    manuscript = (ROOT/deep['reader']).read_text(encoding='utf8')
    soup = v.BeautifulSoup((ROOT/deep['reader_html']).read_text(encoding='utf8'), 'html.parser')
    blocks = {b['id']: b for b in mapping['blocks']}
    assert len(blocks) == len(mapping['bilingual_pairs']) == 13
    for pair in mapping['bilingual_pairs']:
        block = blocks[pair['source_anchor']]
        node = soup.select_one(f'[data-source-block="{pair["id"]}"]')
        assert node and pair['page'] == block['page']
        for field, cls in [('chinese_text', 'chinese'), ('english_text', 'english')]:
            assert v.plain(block[field]) == pair[field]
            cell = node.select_one('.'+cls)
            cell.select_one('.language-label').decompose()
            assert cell.get_text(' ', strip=True) == pair[field]
            assert block[field] in manuscript
    for obj in mapping['equations']+mapping['figures']+mapping['tables']:
        assert soup.find(id=obj['id']) is not None, obj['id']
    for fig in mapping['figures']:
        assert fig['caption_block'] in blocks
        assert fig['page'] == blocks[fig['caption_block']]['page']
        assert (ROOT/deep['reader']).parent.joinpath(fig['file']).is_file()
    assert len(mapping['equations']) == 5 and len(mapping['figures']) == 4
    paths = [deep['reader'], deep['reader_html'], deep['longform'], 'docs/md/'+DATE+'.md', 'docs/html/'+DATE+'.html']
    links = sum(v.check_links(ROOT/path) for path in paths)
    for path in ['docs/index.html', 'docs/literature.md']:
        assert DATE in (ROOT/path).read_text(encoding='utf8')
    month = v.read('data/monthly_deep_reads/2026-12.json')
    selected = [p for p in month['deep_reads'] if p['id'] == deep['id']]
    assert len(selected) == 1 and selected[0]['publication_month'] == '2025-12' and selected[0]['reading_month'] == '2026-12'
    assert len([p for p in v.read('data/feed_history.json')['days'] if p['date'] == DATE]) == 1
    for path in ['data/daily_deep_read.json', 'data/daily_browse_notes.json', 'data/daily_paper_notes.json',
                 'data/daily_longform_essays.json', 'research/selection-log/'+DATE+'.json']:
        assert v.read(path)['date'] == DATE
    z = deep['zotero']
    assert v.sha(ROOT/deep['pdf_path']) == v.sha(z['storage_path']) == mapping['source_pdf_sha256']
    assert v.sha(ROOT/z['backup_path']) == z['backup_sha256']
    assert z['item_key'] == 'DR3JVR7W' and z['attachment_key'] == 'NTSYN3AP'
    assert z['collection'] == '每日精读论文/2026/12' and not z['date_collection_created']
    json_paths = list((ROOT/'research').glob('*/'+DATE+'.json'))
    json_paths += list((ROOT/'data').glob('daily*.json'))+[ROOT/'data/latest_papers.json', ROOT/deep['reader_source_map']]
    for path in json_paths:
        v.check_strings(json.loads(path.read_text(encoding='utf8')), str(path))
    result = dict(status='passed', papers=6, deep=1, browse=5, earliest_release_year_gate='2025+',
        exact_first_date_caveat='EbC verified arXiv 2025-10-24; possible earlier 2025 public date unverified',
        bilingual_pairs=13, exact_pair_text=True, equations=5, figures=4, checked_local_links=links,
        pdf_hash_match=True, backup_hash_match=True, note='Static checks do not replace source interpretation or browser inspection.')
    (ROOT/('.work-'+DATE)/'static-checks.json').write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n', encoding='utf8')
    print(json.dumps(result, ensure_ascii=False))


if __name__ == '__main__':
    main()
