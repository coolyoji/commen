"""Import the verified SLALOM PDF through Zotero's supported Connector."""
import importlib.util
import json
import re
import sqlite3
import time
import urllib.parse
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('z26', HERE / 'zotero_dec26.py')
z = importlib.util.module_from_spec(spec)
spec.loader.exec_module(z)
WORK = z.ROOT / '.work-2026-12-31'
TITLE = 'SLALOM: Streaming Localization And Long-term Object Mapping from Video'
IDENT = '2612.42257'
PDF = WORK / 'download-cache/SLALOM-2612.42257v1.pdf'


def main():
    backup = WORK / 'zotero-backup/zotero.sqlite'
    con = sqlite3.connect(backup.as_uri() + '?mode=ro', uri=True)
    assert con.execute('PRAGMA integrity_check').fetchone()[0] == 'ok'
    rows = con.execute('SELECT i.itemID,f.fieldName,v.value FROM items i JOIN itemData d ON i.itemID=d.itemID JOIN fields f ON d.fieldID=f.fieldID JOIN itemDataValues v ON d.valueID=v.valueID').fetchall()
    norm = lambda s: re.sub(r'[^a-z0-9]', '', s.lower())
    matches = [(i, f, v) for i, f, v in rows if (f == 'title' and norm(v) == norm(TITLE)) or IDENT in v]
    con.close()
    assert not matches, matches
    collections = z.req('/api/users/0/collections?limit=100')
    lookup = {x['key']: x['data'] for x in collections}
    chain, key = [], 'DRMRNNWT'
    while key:
        c = lookup[key]
        chain.append(c['name'])
        key = c.get('parentCollection')
    assert chain == ['12', '2026', '每日精读论文']
    selected = z.req('/connector/getSelectedCollection', {})
    assert any(x.get('id') == 'C27' and x.get('name') == '12' for x in selected.get('targets', []))
    query = '/api/users/0/items?q=' + urllib.parse.quote('SLALOM') + '&format=json'
    parents = [x for x in z.req(query) if not x['data'].get('parentItem') and norm(x['data'].get('title', '')) == norm(TITLE)]
    if not parents:
        session = 'cv-2026-12-31-SLALOM'
        item = dict(id='slalom-' + IDENT, itemType='preprint', title=TITLE,
            creators=[dict(firstName=a, lastName=b, creatorType='author') for a, b in [
                ('Tom', 'Fischer'), ('Xiaojie', 'Zhang'), ('Lukas', 'Rosenberger Schmid'), ('Wolfram', 'Burgard'), ('Cordelia', 'Schmid')]],
            date='2026-12-25', url='https://arxiv.org/abs/' + IDENT, repository='arXiv', archiveID=IDENT,
            extra='First public: 2026-12-25 16:21:16 UTC\nRead version: v1\nReading date: 2026-12-31\nPreprint publication month: 2026-12; formal venue/date unverified\nOfficial implementation not verified; cuboids, not full object surfaces',
            tags=['每日精读', '2026-12', 'amodal', 'object-SLAM', '3D-cuboids'], attachments=[])
        z.req('/connector/saveItems', dict(sessionID=session, items=[item], uri=item['url']))
        z.req('/connector/updateSession', dict(sessionID=session, target='C27', tags=item['tags']))
        z.req('/connector/saveAttachment', PDF.read_bytes(), {'Content-Type': 'application/pdf',
            'X-Metadata': json.dumps(dict(sessionID=session, parentItemID=item['id'], title='SLALOM arXiv v1 PDF', url='https://arxiv.org/pdf/' + IDENT + 'v1'))})
        time.sleep(2)
    parents = [x for x in z.req(query) if not x['data'].get('parentItem') and norm(x['data'].get('title', '')) == norm(TITLE)]
    assert len(parents) == 1
    parent = parents[0]
    d = parent['data']
    assert len(d['creators']) == 5 and d['date'] == '2026-12-25' and 'DRMRNNWT' in d['collections']
    children = z.req('/api/users/0/items/' + d['key'] + '/children')
    pdfs = [x for x in children if x['data'].get('contentType') == 'application/pdf']
    assert len(pdfs) == 1
    a = pdfs[0]['data']
    storage = Path(r'C:\Users\华硕\Zotero\storage') / a['key'] / a['filename']
    a.update(actual_path=str(storage), sha256=z.sha(storage), download_sha256=z.sha(PDF))
    assert a['sha256'] == a['download_sha256'] and a['parentItem'] == d['key']
    assert not any(x['data']['name'] == '2026-12-31' for x in collections)
    result = dict(status='verified', item=parent, children=children, collection_chain=list(reversed(chain)),
        backup=str(backup), backup_sha256=z.sha(backup), backup_integrity='ok',
        zotero_closed_before_backup=True, closure_evidence='CloseMainWindow returned True and subsequent Get-Process zotero returned no processes before native Copy-Item',
        date_collection_created=False, dedup=dict(scope='fresh whole-library backup, all fields, normalized title/arXiv ID', preimport_matches=matches),
        method='supported local Connector; read-only API and storage verification; no DB writes')
    (WORK / 'zotero-verified.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf8')
    print(json.dumps(dict(status='verified', item=d['key'], attachment=a['key'], sha256=a['sha256']), ensure_ascii=False))


if __name__ == '__main__':
    main()
