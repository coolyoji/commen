"""Import FIRE3D after a fresh closed-library backup; verify stored PDF."""
import importlib.util
import json
import re
import sqlite3
import urllib.parse
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('z26', HERE/'zotero_dec26.py')
z = importlib.util.module_from_spec(spec)
spec.loader.exec_module(z)
WORK = z.ROOT/'.work-2026-12-29'
TITLE = 'FIRE3D: Feed-forward Interactive 3D Scene Reconstruction Within A Minute'


def main():
    backup = WORK/'zotero-backup/zotero.sqlite'
    assert backup.is_file()
    con = sqlite3.connect(backup.as_uri()+'?mode=ro', uri=True)
    rows = con.execute('SELECT i.itemID,f.fieldName,v.value FROM items i JOIN itemData d ON i.itemID=d.itemID JOIN fields f ON d.fieldID=f.fieldID JOIN itemDataValues v ON d.valueID=v.valueID').fetchall()
    norm = lambda s: re.sub(r'[^a-z0-9]', '', s.lower())
    matches = [(i,f,v) for i,f,v in rows if (f=='title' and norm(v)==norm(TITLE)) or '2609.08848' in v]
    con.close()
    assert not matches, matches
    collections = z.req('/api/users/0/collections?limit=100')
    lookup = {x['key']:x['data'] for x in collections}
    chain, key = [], 'DRMRNNWT'
    while key:
        c = lookup[key]; chain.append(c['name']); key = c.get('parentCollection')
    assert chain == ['12','2026','每日精读论文']
    selected = z.req('/connector/getSelectedCollection', {})
    assert any(x.get('id')=='C27' and x.get('name')=='12' for x in selected.get('targets',[])), selected
    query = '/api/users/0/items?q='+urllib.parse.quote('FIRE3D')+'&format=json'
    parents = [x for x in z.req(query) if not x['data'].get('parentItem') and norm(x['data'].get('title',''))==norm(TITLE)]
    if not parents:
        session = 'cv-2026-12-29-FIRE3D'
        item = dict(id='fire3d-2609.08848', itemType='preprint', title=TITLE,
            creators=[dict(firstName=a,lastName=b,creatorType='author') for a,b in [('Hongchi','Xia'),('Tianhang','Cheng'),('Wei-Chiu','Ma'),('Shenlong','Wang')]],
            date='2026-09-08', url='https://arxiv.org/abs/2609.08848', repository='arXiv', archiveID='2609.08848',
            extra='First public: 2026-09-08\nRead version: v3 (2026-11-20)\nReading date: 2026-12-29\nAuthor repository labels ICLR 2027; formal venue/date not independently verified',
            tags=['每日精读','2026-12','amodal','scene-reconstruction'],attachments=[])
        z.req('/connector/saveItems',dict(sessionID=session,items=[item],uri=item['url']))
        z.req('/connector/updateSession',dict(sessionID=session,target='C27',tags=item['tags']))
        z.req('/connector/saveAttachment',(WORK/'download-cache/FIRE3D-2609.08848v3.pdf').read_bytes(),
            {'Content-Type':'application/pdf','X-Metadata':json.dumps(dict(sessionID=session,parentItemID=item['id'],title='FIRE3D arXiv v3 PDF',url='https://arxiv.org/pdf/2609.08848v3'))})
    parents = [x for x in z.req(query) if not x['data'].get('parentItem') and norm(x['data'].get('title',''))==norm(TITLE)]
    assert len(parents)==1
    parent=parents[0];d=parent['data']
    assert len(d['creators'])==4 and d['date']=='2026-09-08'
    assert 'DRMRNNWT' in d['collections']
    children=z.req('/api/users/0/items/'+d['key']+'/children')
    pdfs=[x for x in children if x['data'].get('contentType')=='application/pdf']
    assert len(pdfs)==1
    a=pdfs[0]['data'];storage=Path(r'C:\Users\华硕\Zotero\storage')/a['key']/a['filename']
    a.update(actual_path=str(storage),sha256=z.sha(storage),download_sha256=z.sha(WORK/'download-cache/FIRE3D-2609.08848v3.pdf'))
    assert a['sha256']==a['download_sha256'] and a['parentItem']==d['key']
    assert not any(x['data']['name']=='2026-12-29' for x in collections)
    result=dict(status='verified',item=parent,children=children,collection_chain=list(reversed(chain)),
        backup=str(backup),backup_sha256=z.sha(backup),zotero_closed_before_backup=True,date_collection_created=False,
        dedup=dict(scope='all fields in fresh read-only whole-library backup; normalized title and arXiv ID',preimport_matches=matches),
        method='supported local Connector; read-only API and storage verification; no DB writes')
    (WORK/'zotero-verified.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
    print(json.dumps(dict(status='verified',item=d['key'],attachment=a['key'],sha256=a['sha256']),ensure_ascii=False))


if __name__=='__main__':main()
