"""Import through the installed Zotero Connector; verify with read-only local API."""
from pathlib import Path
import hashlib
import json
import time
import urllib.request
import urllib.parse

ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT / '.work-2026-12-26'
BASE = 'http://127.0.0.1:23119'
OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))
TITLE = 'SimuScene: Simulation-Ready Compositional 3D Scene Reconstruction from a Single Image'


def req(path, payload=None, headers=None):
    h = {'Zotero-Connector-API-Version': '3'}
    if headers:
        h.update(headers)
    if isinstance(payload, dict):
        payload = json.dumps(payload).encode('utf-8')
        h['Content-Type'] = 'application/json'
    response = OPENER.open(urllib.request.Request(BASE + path, data=payload, headers=h), timeout=120)
    raw = response.read()
    return json.loads(raw) if raw else None


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    backup = WORK / 'zotero-backup/zotero.sqlite'
    assert backup.exists(), 'Backup required before import'
    matches = req('/api/users/0/items?q=SimuScene&format=json')
    if not matches:
        session = 'cv-2026-12-26-SimuScene'
        item = dict(id='simuscene-2606.03994', itemType='preprint', title=TITLE,
                    creators=[dict(firstName=a, lastName=b, creatorType='author') for a,b in
                              [('Inhee','Lee'),('Sangwon','Baik'),('Sungjoo','Kim'),('Hyeonwoo','Kim'),('Hyunsoo','Cha'),('Hanbyul','Joo')]],
                    date='2026-06-02', url='https://arxiv.org/abs/2606.03994',
                    repository='arXiv', archiveID='2606.03994',
                    extra='Read version: 2606.03994v2 (2026-11-03)\nReading date: 2026-12-26\nFirst public: 2026-06-02\nVenue month unverified',
                    tags=['每日精读', '2026-12', 'amodal', 'physics'], attachments=[])
        req('/connector/saveItems', dict(sessionID=session, items=[item], uri=item['url']))
        req('/connector/updateSession', dict(sessionID=session, target='C27', tags=['每日精读','2026-12','amodal','physics']))
        req('/connector/saveAttachment', (WORK/'download-cache/SimuScene-2606.03994v2.pdf').read_bytes(),
            {'Content-Type':'application/pdf', 'X-Metadata':json.dumps(dict(sessionID=session, parentItemID=item['id'], title='SimuScene — arXiv v2 PDF', url='https://arxiv.org/pdf/2606.03994v2'))})
        time.sleep(2)
    matches = req('/api/users/0/items?q=SimuScene&format=json')
    parents = [x for x in matches if x['data'].get('title') == TITLE and not x['data'].get('parentItem')]
    assert len(parents)==1, parents
    item=parents[0]
    d=item['data']
    assert len(d['creators'])==6 and d['date']=='2026-06-02'
    assert d['collections']==['DRMRNNWT'], d['collections']
    children=req('/api/users/0/items/'+d['key']+'/children')
    attachments=[x for x in children if x['data']['itemType']=='attachment' and x['data']['contentType']=='application/pdf']
    assert len(attachments)==1, children
    a=attachments[0]['data']
    storage=Path(r'C:\Users\华硕\Zotero\storage')/a['key']/a['filename']
    a.update(actual_path=str(storage), sha256=sha(storage),download_sha256=sha(WORK/'download-cache/SimuScene-2606.03994v2.pdf'))
    assert a['sha256']==a['download_sha256'] and a['parentItem']==d['key']
    collections=req('/api/users/0/collections?limit=100')
    lookup={x['key']:x['data'] for x in collections}
    key=d['collections'][0]
    chain=[]
    while key:
        c=lookup[key]
        chain.append(c['name'])
        key=c.get('parentCollection')
    assert chain==['12','2026','每日精读论文'],chain
    assert not any(x['data']['name']=='2026-12-26' for x in collections)
    result=dict(status='verified',item=item,children=children,collection_chain=list(reversed(chain)),
                backup=str(backup),backup_sha256=sha(backup),zotero_closed_before_backup=True,
                date_collection_created=False,method='supported localhost Connector; read-only API verification; no database writes')
    (WORK/'zotero-verified.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False))


if __name__=='__main__':
    main()
