"""Static provenance, exact bilingual pairs, selection, links and PDF acceptance."""
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('v', HERE / 'validate_dec26.py')
v = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v)
ROOT, DATE = v.ROOT, '2026-12-31'
WORK = ROOT / ('.work-' + DATE)


def main():
    latest = v.read('data/latest_papers.json')
    assert latest['date'] == DATE and latest['count'] == 6
    assert len(latest['deep_reads']) == 1 and len(latest['browse']) == 5
    papers = latest['deep_reads'] + latest['browse']
    assert len({p['arxiv'] for p in papers}) == 6
    assert all('2025-01-01' <= p['first_public_date'] <= DATE for p in papers)
    assert all(p['metadata_verification'] and '[v1]' in p['first_public_evidence'] for p in papers)
    assert all(not p['pdf_downloaded'] for p in latest['browse'])
    assert len(list(WORK.rglob('*.pdf'))) == 1
    aris = v.read('research/aris/' + DATE + '.json')
    assert len(aris['papers']) == 6 and not aris['experiments_run'] and not aris['gpu_started']
    for paper in aris['papers']:
        assert not any(term in json.dumps(paper, ensure_ascii=False) for term in ['分片', '主代理'])
        assert len(paper['ideas']) >= 3 and len(paper['paperforge_12']) == 12
        assert paper['diagnostic_card'] and paper['research_lit'] and paper['aris_workflow']
        assert not paper['aris_workflow']['experiments_run'] and not paper['aris_workflow']['gpu_started']
        for idea in paper['ideas']:
            assert all(idea.get(k) for k in ['steps', 'hypothesis', 'minimal_experiment', 'positive', 'negative', 'no_signal', 'contribution', 'risk', 'status'])
        if paper['role'] != 'deep':
            assert paper['concrete_amodal_adaptation'] and paper['minimal_experiment']
            assert paper['necessary_conditions'] and paper['strongest_counterexample']
            assert paper['three_task_applicability'] and paper['source_domain'] and paper['method_family']
    deep = latest['deep_reads'][0]
    mapping = v.read(deep['reader_source_map'])
    md = (ROOT / deep['reader']).read_text(encoding='utf8')
    soup = v.BeautifulSoup((ROOT / deep['reader_html']).read_text(encoding='utf8'), 'html.parser')
    blocks = {b['id']: b for b in mapping['blocks']}
    assert len(blocks) == 31 and len(mapping['bilingual_pairs']) == 25
    assert sum(b['type'] == 'prose' for b in blocks.values()) == 20
    assert sum(b['type'] == 'caption' for b in blocks.values()) == 5
    for pair in mapping['bilingual_pairs']:
        block = blocks[pair['source_anchor']]
        node = soup.select_one(f'[data-source-block="{pair["id"]}"]')
        assert node and pair['page'] == block['page']
        for field, cls in [('chinese_text', 'chinese'), ('english_text', 'english')]:
            assert v.plain(block[field]) == pair[field], (pair['id'], field)
            cell = node.select_one('.' + cls)
            cell.select_one('.language-label').decompose()
            assert cell.get_text(' ', strip=True) == pair[field], (pair['id'], cls)
            assert block[field] in md
    assert len(mapping['equations']) == 6 and len(mapping['figures']) == 5
    assert len(soup.select('table')) == len(mapping['tables']) == 8 and len(mapping['pages']) == 16
    assert {e['original_number'] for e in mapping['equations']} == {f'Eq.({i})' for i in range(1, 7)}
    for obj in mapping['equations'] + mapping['figures'] + mapping['tables']:
        assert soup.find(id=obj['id']), obj['id']
    for figure in mapping['figures']:
        assert (ROOT / deep['reader']).parent.joinpath(figure['file']).is_file()
    assert not mapping['rights']['full_text_translation'] and mapping['rights']['license'] == 'CC BY 4.0'
    paths = [deep['reader'], deep['reader_html'], deep['longform'], 'docs/md/' + DATE + '.md', 'docs/html/' + DATE + '.html']
    links = sum(v.check_links(ROOT / path) for path in paths)
    for path in ['docs/index.html', 'docs/literature.md', 'docs/md/longform/2026-12/index.md']:
        assert DATE in (ROOT / path).read_text(encoding='utf8')
    month = v.read('data/monthly_deep_reads/2026-12.json')
    selected = [p for p in month['deep_reads'] if p['id'] == deep['id']]
    assert len(selected) == 1 and selected[0]['publication_month'] == selected[0]['reading_month'] == '2026-12'
    assert len([p for p in v.read('data/feed_history.json')['days'] if p['date'] == DATE]) == 1
    for path in ['data/daily_deep_read.json', 'data/daily_browse_notes.json', 'data/daily_paper_notes.json', 'data/daily_longform_essays.json', 'research/selection-log/' + DATE + '.json']:
        assert v.read(path)['date'] == DATE
    zotero = deep['zotero']
    assert v.sha(ROOT / deep['pdf_path']) == v.sha(zotero['storage_path']) == mapping['source_pdf_sha256']
    assert v.sha(ROOT / zotero['backup_path']) == zotero['backup_sha256']
    assert zotero['item_key'] == 'NY8I3TSC' and zotero['attachment_key'] == 'LSNR3H2X'
    assert zotero['collection'] == '每日精读论文/2026/12' and not zotero['date_collection_created']
    verification = v.read('.work-' + DATE + '/zotero-verified.json')
    assert verification['item']['data']['collections'] == ['DRMRNNWT']
    assert verification['children'][0]['data']['parentItem'] == zotero['item_key']
    assert verification['zotero_closed_before_backup']
    scan = list((ROOT / 'research').glob('*/' + DATE + '.json')) + list((ROOT / 'data').glob('daily*.json'))
    scan += [ROOT / 'data/latest_papers.json', ROOT / deep['reader_source_map']]
    for path in scan:
        v.check_strings(json.loads(path.read_text(encoding='utf8')), str(path))
    for artifact in v.read('research/source-manifest/' + DATE + '.json')['cached_artifacts']:
        path = ROOT / artifact['path']
        assert v.sha(path) == artifact['sha256'] and path.stat().st_size == artifact['bytes']
    result = dict(status='passed', papers=6, deep=1, browse=5, earliest_release_year_gate='2025+',
        bilingual_pairs=25, mapped_blocks=31, exact_pair_text=True, equations=6, figures=5, tables=8,
        extracted_pages=16, checked_local_links=links, pdf_hash_match=True, backup_hash_match=True,
        note='Static checks supplement source interpretation and real screenshot inspection.')
    (WORK / 'static-checks.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf8')
    print(json.dumps(result, ensure_ascii=False))


if __name__ == '__main__':
    main()
