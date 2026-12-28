"""Import the verified daily PDF using the supported Connector."""
import importlib.util
from pathlib import Path
import json
import urllib.parse

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('z', HERE/'zotero_dec26.py')
z = importlib.util.module_from_spec(spec)
spec.loader.exec_module(z)
WORK = z.ROOT/'.work-2026-12-28'
TITLE = 'Axolotl3D: a Unified Framework for Faithful 3D Shape Completion'

def main():
    backup = WORK/'zotero-backup/zotero.sqlite'
    assert backup.exists()
    collections = z.req('/api/users/0/collections?limit=100')
    lookup = {x['key']:x['data'] for x in collections}
    chain, key = [], 'DRMRNNWT'
    while key:
        c = lookup[key]
        chain.append(c['name'])
        key = c.get('parentCollection')
    assert chain == ['12','2026','每日精读论文']
    query = '/api/users/0/items?q='+urllib.parse.quote('Axolotl3D')+'&format=json'
    parents = [x for x in z.req(query) if not x['data'].get('parentItem')]
    if not parents:
        session = 'cv-2026-12-28-Axolotl3D'
        item = dict(id='axolotl3d-2607.20660',itemType='preprint',title=TITLE,
            creators=[dict(firstName=a,lastName=b,creatorType='author') for a,b in [('Anita','Hu'),('Maria','Shugrina')]],
            date='2026-07-22',url='https://arxiv.org/abs/2607.20660',repository='arXiv',archiveID='2607.20660',
            extra='First public: 2026-07-22\nRead version: v1\nReading date: 2026-12-28\nAccepted ECCV 2026 per author record; formal publication month unverified',
            tags=['每日精读','2026-12','amodal','shape-completion'],attachments=[])
        z.req('/connector/saveItems',dict(sessionID=session,items=[item],uri=item['url']))
        z.req('/connector/updateSession',dict(sessionID=session,target='C27',tags=item['tags']))
        z.req('/connector/saveAttachment',(WORK/'download-cache/Axolotl3D-2607.20660v1.pdf').read_bytes(),
            {'Content-Type':'application/pdf','X-Metadata':json.dumps(dict(sessionID=session,parentItemID=item['id'],title='Axolotl3D arXiv v1 PDF',url='https://arxiv.org/pdf/2607.20660v1'))})
    parents = [x for x in z.req(query) if not x['data'].get('parentItem')]
    assert len(parents)==1
    parent=parents[0]; d=parent['data']
    assert d['title']==TITLE and d['date']=='2026-07-22' and len(d['creators'])==2
    assert d['collections']==['DRMRNNWT']
    children=z.req('/api/users/0/items/'+d['key']+'/children')
    attachments=[x for x in children if x['data'].get('contentType')=='application/pdf']
    assert len(attachments)==1
    a=attachments[0]['data']
    storage=Path(r'C:\Users\华硕\Zotero\storage')/a['key']/a['filename']
    a.update(actual_path=str(storage),sha256=z.sha(storage),download_sha256=z.sha(WORK/'download-cache/Axolotl3D-2607.20660v1.pdf'))
    assert a['sha256']==a['download_sha256'] and a['parentItem']==d['key']
    assert not any(x['data']['name']=='2026-12-28' for x in collections)
    result=dict(status='verified',item=parent,children=children,collection_chain=list(reversed(chain)),
        backup=str(backup),backup_sha256=z.sha(backup),zotero_closed_before_backup=True,date_collection_created=False,
        method='supported local Connector; read-only API and storage verification')
    (WORK/'zotero-verified.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
    print(json.dumps(dict(status='verified',item=d['key'],attachment=a['key'],sha256=a['sha256']),ensure_ascii=False))

if __name__=='__main__': main()
