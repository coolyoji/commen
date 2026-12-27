"""Import verified ContactGen3D through Zotero's supported Connector."""
from pathlib import Path
import importlib.util
import json
import urllib.parse

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('z26', HERE / 'zotero_dec26.py')
z = importlib.util.module_from_spec(spec)
spec.loader.exec_module(z)
WORK = z.ROOT / '.work-2026-12-27'
TITLE = 'Object Reconstruction under Occlusion with Generative Priors and Contact-induced Constraints'


def main():
    backup = WORK / 'zotero-backup/zotero.sqlite'
    assert backup.exists()
    collections = z.req('/api/users/0/collections?limit=100')
    lookup = {x['key']: x['data'] for x in collections}
    key, chain = 'DRMRNNWT', []
    while key:
        c = lookup[key]
        chain.append(c['name'])
        key = c.get('parentCollection')
    assert chain == ['12', '2026', '每日精读论文']
    query = '/api/users/0/items?q='+urllib.parse.quote(TITLE)+'&format=json'
    items = z.req(query)
    exact = {x['key']: x for x in items if x['data'].get('title') == TITLE and not x['data'].get('parentItem')}
    if not exact:
        session = 'cv-2026-12-27-ContactGen3D'
        item = dict(id='contactgen3d-2512.05079', itemType='preprint', title=TITLE,
            creators=[dict(firstName=a, lastName=b, creatorType='author') for a,b in
                [('Minghan','Zhu'),('Zhiyi','Wang'),('Qihang','Sun'),('Maani','Ghaffari'),('Michael','Posa')]],
            date='2025-12-04', url='https://arxiv.org/abs/2512.05079', repository='arXiv', archiveID='2512.05079',
            extra='ContactGen3D\nFirst public: 2025-12-04\nRead version: v2 (2026-08-28)\nReading date: 2026-12-27\nIROS 2026 per author record; formal publication month unverified',
            tags=['每日精读','2026-12','amodal','contact'], attachments=[])
        z.req('/connector/saveItems', dict(sessionID=session,items=[item],uri=item['url']))
        z.req('/connector/updateSession', dict(sessionID=session,target='C27',tags=item['tags']))
        z.req('/connector/saveAttachment', (WORK/'download-cache/ContactGen3D-2512.05079v2.pdf').read_bytes(),
            {'Content-Type':'application/pdf','X-Metadata':json.dumps(dict(sessionID=session,parentItemID=item['id'],title='ContactGen3D arXiv v2 PDF',url='https://arxiv.org/pdf/2512.05079v2'))})
    items = z.req(query)
    parents = [x for x in items if x['data'].get('title') == TITLE and not x['data'].get('parentItem')]
    assert len(parents) == 1, items
    parent = parents[0]
    d = parent['data']
    assert d['collections'] == ['DRMRNNWT'] and d['date'] == '2025-12-04' and len(d['creators']) == 5
    children = z.req('/api/users/0/items/'+d['key']+'/children')
    attachments = [x for x in children if x['data'].get('contentType') == 'application/pdf']
    assert len(attachments) == 1
    a = attachments[0]['data']
    storage = Path(r'C:\Users\华硕\Zotero\storage')/a['key']/a['filename']
    a.update(actual_path=str(storage),sha256=z.sha(storage),download_sha256=z.sha(WORK/'download-cache/ContactGen3D-2512.05079v2.pdf'))
    assert a['sha256'] == a['download_sha256'] and a['parentItem'] == d['key']
    assert not any(x['data']['name']=='2026-12-27' for x in collections)
    result = dict(status='verified',item=parent,children=children,collection_chain=list(reversed(chain)),
        backup=str(backup),backup_sha256=z.sha(backup),zotero_closed_before_backup=True,date_collection_created=False,
        method='supported localhost Connector; read-only API verification; no database writes')
    (WORK/'zotero-verified.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False))


if __name__ == '__main__':
    main()
