"""Publish December 29 source-grounded daily records and indexes."""
from __future__ import annotations
import importlib.util
import json
import re
from email.utils import parsedate_to_datetime
from pathlib import Path

HERE=Path(__file__).resolve().parent
def module(name,file):
    spec=importlib.util.spec_from_file_location(name,HERE/file)
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
reader=module('reader29','publish_dec29.py')
prior=module('bundle28','bundle_dec28.py')
ROOT,WORK,DATE,BASE=reader.ROOT,reader.WORK,reader.DATE,reader.BASE
read,save,write=prior.read,prior.save,prior.write
prior.old.DATE=DATE
CACHES={
    '2609.08848':('fire3d-abs.html','fire3d.html','v3'),
    '2612.37501':('rda-abs.html','rda-html.html','v1'),
    '2607.05279':('emputation-abs.html','emputation-html.html','v1'),
    '2612.06659':('metrology-abs.html','metrology-html.html','v1'),
    '2612.42007':('clarim-abs.html','clarim-full.html','v1'),
    '2611.38697':('palettesim-abs.html','palettesim-full.html','v1')}


def metadata(p):
    ident=p['arxiv'];absname,htmlname,version=CACHES[ident]
    soup=reader.core.BeautifulSoup((WORK/absname).read_text(encoding='utf8'),'html.parser')
    history=soup.select_one('.submission-history').get_text(' ',strip=True)
    stamp=parsedate_to_datetime(re.search(r'\[v1\]\s*(.*?UTC)',history).group(1).replace('UTC','+0000'))
    date=stamp.date().isoformat();assert date==p['first_public_date'],(ident,date,p['first_public_date'])
    assert '2025-01-01'<=date<=DATE
    p.update(title=soup.select_one('meta[name=citation_title]')['content'],
        authors=[x['content'] for x in soup.select('meta[name=citation_author]')],
        id='arxiv:'+ident,first_public_date=date,first_public_timestamp=stamp.isoformat(),
        first_public_evidence=history,publication_year=int(date[:4]),publication_month=date[:7],
        publication_month_basis='earliest arXiv preprint; formal venue/date separate',
        read_version=version,reading_date=DATE,reading_month='2026-12',
        metadata_verification=dict(source='https://arxiv.org/abs/'+ident,scope='official title, ordered authors, earliest v1 submission history'))
    p['sources']=list(dict.fromkeys(x if isinstance(x,str) else x['url'] for x in p['sources']))
    return p


def deep_record():
    z=read(WORK/'zotero-verified.json');a=next(x['data'] for x in z['children'] if x['data'].get('contentType')=='application/pdf')
    pdf=WORK/'download-cache/FIRE3D-2609.08848v3.pdf'
    assert reader.core.sha(pdf)==reader.core.sha(Path(a['actual_path']))
    return metadata(dict(arxiv='2609.08848',slug='fire3d',role='deep',first_public_date='2026-09-08',
        venue='ICLR 2027 per author repository; official venue not independently verified',venue_date=None,
        venue_note='作者仓库会议信息与首发时间分列，正式出版月份未知',
        source='https://arxiv.org/abs/2609.08848',
        sources=['https://arxiv.org/abs/2609.08848','https://arxiv.org/html/2609.08848v3','https://xiahongchi.github.io/Fire3D/','https://github.com/xiahongchi/Fire3D','https://raw.githubusercontent.com/xiahongchi/Fire3D/main/README.md'],
        source_domain='静态室内场景中的对象级完整三维几何与材质重建',
        method_family='shared 3D instance parsing; canonical point-conditioned flow; hierarchical latent compression and batching',
        why='完整三维amodal直接相关；用GT/预测解析差距定位证据接口，以压缩/细尺度消融分析吞吐与任务几何的权衡。',
        longform=BASE+'/fire3d.md',reader=BASE+'/fire3d-reader/paper.md',
        reader_html='docs/html/longform/2026-12/fire3d-reader.html',reader_source_map=BASE+'/fire3d-reader/source_map.json',
        pdf_downloaded=True,pdf_downloaded_today=True,pdf_path=pdf.relative_to(ROOT).as_posix(),pdf_sha256=reader.core.sha(pdf),
        code_status='官方GitHub/README/MIT、推理训练及模型数据入口核到；未运行。论文80GB A100与发布协议96GB验证环境分开，第三方/权重许可另列。',
        evidence_status='31页PDF/官方HTML提取；关键3/4/5/7/8/9/25/27页视觉核对；两源公式和三教学式；不是全文翻译；模型及迁移未运行。',
        zotero=dict(status='verified',item_key=z['item']['key'],item_type='preprint',top_level_item_count=1,
            collection='每日精读论文/2026/12',collection_key='DRMRNNWT',date_collection_created=False,
            attachment_key=a['key'],child_pdf_count=1,storage_path=a['actual_path'],download_sha256=a['download_sha256'],storage_sha256=a['sha256'],
            backup_before_import=True,zotero_closed_before_backup=True,backup_path='.work-2026-12-29/zotero-backup/zotero.sqlite',
            backup_sha256=z['backup_sha256'],verification='.work-2026-12-29/zotero-verified.json',import_method=z['method'])))


def deep_research(p):
    text=(ROOT/p['reader']).read_text(encoding='utf8')
    sections=re.split(r'(?=^## )',text,flags=re.M)
    sec=lambda n:next(x for x in sections if x.startswith('## '+str(n)+'.'))
    chunks=re.split(r'(?=^\d\. \*\*)',sec(14),flags=re.M)[1:]
    ideas=[]
    for i,c in enumerate(chunks):
        ideas.append(dict(title=['细部件压缩与生成误差分离','实例与规范坐标2×2反事实','断腿候选与真正新增侧视'][i],
            kind=['implicit-assumption-test','counterfactual-failure','amodal-3d-transfer'][i],full_analysis=c,
            steps=c,hypothesis=['厘米指标隐藏表示损伤','错坐标会被解释为形状','无证据时应保跨拓扑未知，有证据时可反证'][i],
            minimal_experiment='见full_analysis和§13；20独立完整扫描场景，同数据/参数/4候选/12步及总墙钟预算；未运行。',
            positive=['编码即丢细件且细尺度下降','替换真接口只救对应干预组','未知时保异拓扑，新侧视后排错'][i],
            negative=['编码无损而生成漏，应查条件','接口替换全无救，应查先验/观测','新帧仍压掉真断腿，查支持/评分'][i],
            no_signal=['未跨表示尺度或GT不可靠','对称/误差太小','候选无真形或新视角仍挡'][i],
            contribution='将观测、实例/坐标、有限表示和未知可辨识分开',risk='合成干预与真实误差错配；oracle接口只作诊断；候选共同先验错',
            relation_to_source='挑战原隐含前提/提出目标接口，非作者已有结论',status='unrun; same-family provisional; novelty unconfirmed'))
    p=dict(p)
    p.update(aris_workflow=dict(research_lit='先本地/Zotero去重，再官方元数据、完整方法/结果和相关工作',
        idea_creator='后做前提、反事实和amodal迁移三个analytic lenses；子审查与根分析合并',
        effort='balanced',experiments_run=False,gpu_started=False,review_status='same-family provisional; no unavailable reviewer model claimed'),
        research_lit=dict(sources=p['sources'],related_work=['TRELLIS.2','Pi3X','ShapeR','HoloScene','Axolotl3D (12-28 background)','ContactGen3D (12-27 background)'],
            gap='实例/位姿条件可靠性、压缩细节、从未见区可识别性；非穷尽新颖性确认。',
            retrieval_limit='web.run返回空响应；官方HTTP原始缓存与本地资料为实际证据。'),
        real_problem_and_gap=sec(1),why_method_needed=sec(1),why_method_may_work=sec(2)+sec(6),
        method='\n'.join(sec(i) for i in range(2,9)),author_contributions_and_evidence='\n'.join(sec(i) for i in range(9,13)),
        assumptions_failures_and_boundaries=sec(10)+sec(11)+sec(12)+sec(16),transfer=sec(13),ideas=ideas,
        glossary=sec(15),diagnostic_card=sec(16),
        paperforge_12=[sec(1),sec(1),'逆向设计解释见§1第二段教学说明',sec(2),sec(2)+sec(3)+sec(4)+sec(5)+sec(7),
            sec(4)+sec(5)+sec(6)+sec(7)+sec(12),sec(9)+sec(10)+sec(11),sec(16),sec(16),sec(13),sec(13),sec(14)])
    return p


def browse_records():
    records=read(WORK/'browse-inverse.json')+read(WORK/'browse-rda.json')+read(WORK/'browse-structure.json')
    assert len(records)==5
    papers=[]
    for p in records:
        p.update(role='browse',pdf_downloaded=False,pdf_downloaded_today=False)
        p.setdefault('paperforge_12',p.get('twelve_part_reading',[]))
        p.setdefault('why',p.get('selection_reason',''))
        p.setdefault('selection_reason',p['why'])
        p.setdefault('diagnostic_card',p.get('deep_diagnostic_card'))
        p['aris_workflow'].update(experiments_run=False,gpu_started=False,effort='balanced',review_status='same-family provisional; novelty not established')
        papers.append(metadata(p))
    return sorted(papers,key=lambda p:['2612.37501','2607.05279','2612.06659','2612.42007','2611.38697'].index(p['arxiv']))


def main():
    papers=browse_records();deep=deep_record();research=deep_research(deep)
    dedup=prior.old.deduplicate([deep]+papers)
    save(WORK/'dedup-checks.json',dedup);save(WORK/'browse-final.json',papers)
    intro='''# 2026-12-29｜1篇精读 + 5篇跨领域泛读

今天精读 **FIRE3D**（首发2026-09-08，v3），直接研究房间中的完整三维对象与材质。用“桌子挡椅子、杯把很细”的输入贯穿共享三维点云、实例解析、规范坐标、压缩、条件flow、解码与导出；逐步交代证据、监督、错误传递和删机制后的行为。

- [中文先行图文双语精读](../html/longform/2026-12/fire3d-reader.html)
- [独立研究长文](longform/2026-12/fire3d.md)
- [双语Markdown](longform/2026-12/fire3d-reader/paper.md) · [来源映射](longform/2026-12/fire3d-reader/source_map.json) · [提取说明](longform/2026-12/fire3d-reader/translation_notes.md)
- [六篇ARIS与ideas](../../research/aris/2026-12-29.json) · [选文记录](../../research/selection-log/2026-12-29.json) · [审计](../../research/audit/2026-12-29.json)

## 与三条任务主线的关系

**完整三维amodal直接相关：** 输出完整对象而非仅可见面，但生成背面不能当真背面。**可见三维：** 借共享点/实例/坐标接口，另加观测保持与来源检查。**二维完整mask/隐藏外观：** 完整mesh可投影为mask候选；隐藏材质是先验生成，仍无真实颜色证据。具体输入、插入点、损失/监督、成本、反例和同预算实验见精读§13。

## 本次精读展开到哪里

20组逐段中文/英文独立释义（含4组图注）、4处就近源图、两源编号式和三教学推导、6个清晰文字表，中文教学分析另列。31页文本提取，关键3/4/5/7/8/9/25/27页视觉核验。重点纠正：AEO检测高不等mask领先；真实ShapeR几何并非本法最好；GT/预测实例分开；matched-object指标会漏罚缺物体；1cm指标掩盖毫米部件损伤；0.601秒只计network，12实例含背景。

官方公开代码/训练推理入口核到；论文80GB A100与发布96GB验证环境分列，未安装运行。作者仓库标ICLR2027，正式会议/出版月份未独立核实，首发仍2026-09。AI disclosure与Flux增强口径张力保留未澄清。没有运行模型、GPU或目标迁移。

## 年份、Zotero与方法多样性

六篇均按最早公开v1核验为2026年，不拿会议年替代首发。FIRE3D导入前关闭Zotero并做新备份，归入`每日精读论文/2026/12`；顶层D2YVAL9Y、PDF子附件T8TLFJKG，storage与下载SHA256一致，无日期集合。五篇泛读只取官方HTML，不下载PDF。

五篇分属序贯同化、缺失统计、在线风险校准、关系主动感知、等变接触仿真至少四个粗方法家族。校准与主动感知仍延续本周采证主题，但机制从一般选视角转为选择性延迟反馈、关系上下文和历史修正；物理一篇补充几何/动力学不可辨识。没有用五个三维生成模型凑数；未覆盖所有领域，也未穷尽创新性查新。

## 泛读总览

| 工作 | 首发 | 源机制 | 对应能力缺口 |
|---|---|---|---|
| RDA | 2026-12（以逐篇元数据为准） | 可修正历史的序贯数据同化 | 错历史/后到证据不能只更新当前形状 |
| Emputation | 2026-07-06 | 识别假设决定donor与mask风险 | 真实结构遮挡与随机挖洞目标错配 |
| Learning to Measure | 2026-12-04 | 延迟选择性反馈的逆概率校准 | 只扫描容易/高风险对象导致覆盖偏差 |
| CLARiM | 2026-12-25 | 关系ROI和真实新视角闭环 | 先找对实例，再采能判别的证据 |
| PaletteSim | 2026-11-28 | 解析自由运动+等变局部接触残差 | 用留出动作筛完整候选，防物理参数补偿错形 |

以下“目标改造/idea”均未运行。合理生成、可用资产和真实实例恢复分开；正/负/无信号解释分别保留。

'''
    rda=next(p for p in papers if p['arxiv']=='2612.37501')
    intro=intro.replace('2026-12（以逐篇元数据为准）',rda['first_public_date'])
    write('docs/md/'+DATE+'.md',intro+'\n'.join(prior.browse_md(p) for p in papers))
    day=ROOT/'docs/html'/f'{DATE}.html'
    reader.shell.daily_html(ROOT/'docs/md'/f'{DATE}.md',day)
    write(day,day.read_text(encoding='utf8').replace('2026-12-24 CV文献更新',DATE+' CV文献更新').replace('2026-12/agt-reader/paper.md','2026-12/fire3d-reader/paper.md').replace('../md/2026-12-24.md','../md/'+DATE+'.md'))
    save('data/daily_deep_read.json',dict(date=DATE,paper=deep))
    save('data/daily_browse_notes.json',dict(date=DATE,papers=papers))
    save('data/latest_papers.json',dict(date=DATE,count=6,deep_reads=[deep],browse=papers))
    save('data/daily_paper_notes.json',dict(date=DATE,deep=research,browse=papers))
    save('data/daily_longform_essays.json',dict(date=DATE,essays=[dict(slug=deep['slug'],title=deep['title'],path=deep['longform'],reader=deep['reader'],html=deep['reader_html'])]))
    month=read('data/monthly_deep_reads/2026-12.json')
    month['deep_reads']=[x for x in month['deep_reads'] if x.get('date')!=DATE]+[dict(date=DATE,id=deep['id'],title=deep['title'],slug=deep['slug'],original_source=deep['source'],first_public_date=deep['first_public_date'],publication_year=2026,publication_month='2026-09',reading_month='2026-12',path=deep['longform'],reader=deep['reader'],html=deep['reader_html'])]
    save('data/monthly_deep_reads/2026-12.json',month)
    feed=read('data/feed_history.json')
    feed['days']=[x for x in feed['days'] if x['date']!=DATE]+[dict(date=DATE,deep_read=[deep['id']],browse=[p['id'] for p in papers],deep_count=1,browse_count=5,markdown='docs/md/'+DATE+'.md',html='docs/html/'+DATE+'.html',aris='research/aris/'+DATE+'.json',selection_log='research/selection-log/'+DATE+'.json',status='source-grounded; transfers unrun')]
    feed['updated_at']=DATE;save('data/feed_history.json',feed)
    save('research/aris/'+DATE+'.json',dict(date=DATE,effort='balanced',experiments_run=False,gpu_started=False,papers=[research]+papers,
        review=dict(status='same-family provisional',model_override=False,review_trace='.work-2026-12-29/deep-review.json',scope='source-claim and analytic lenses; not experimental validation')))
    selection=dict(date=DATE,deep=deep,browse=papers,dedup=dedup,
        target_gaps=['实例/坐标/压缩误差分离','错误历史修正','结构性缺失识别','选择性测量覆盖','关系消歧采证','几何/动力学可辨识'],
        year_policy='all six earliest public v1 dates 2026 verified; venue dates separate',
        diversity='五机制，至少四粗家族；统计/校准重叠与本周采证延续已披露，补物理接触，不以多个生成器充数。',
        rejected=[dict(arxiv='2610.23508',reason='Grassmann conformal 12-15已选，排除重复')],
        selection_gaps=['正式会刊月份部分未独立核实','迁移未运行、新颖性未穷尽确认','web.run空响应，实际以官方HTTP缓存及本地资料为准','源代码可得但未复现；80GB论文与96GB发布环境不同','不能由扫描一致或可见拟合证明真背面恢复'])
    save('research/selection-log/'+DATE+'.json',selection)
    cached=[]
    for ident,(a,h,v) in CACHES.items():
        for name,url in [(a,'https://arxiv.org/abs/'+ident),(h,'https://arxiv.org/html/'+ident+v)]:
            path=WORK/name;cached.append(dict(source=url,path=path.relative_to(ROOT).as_posix(),bytes=path.stat().st_size,sha256=reader.core.sha(path)))
    for name,url in [('fire3d-project.html','https://xiahongchi.github.io/Fire3D/'),('fire3d-code-readme.md','https://raw.githubusercontent.com/xiahongchi/Fire3D/main/README.md'),('download-cache/FIRE3D-2609.08848v3.pdf','https://arxiv.org/pdf/2609.08848v3')]:
        path=WORK/name;cached.append(dict(source=url,path=path.relative_to(ROOT).as_posix(),bytes=path.stat().st_size,sha256=reader.core.sha(path)))
    sources=list(dict.fromkeys(u for p in [deep]+papers for u in p['sources']))
    save('research/source-manifest/'+DATE+'.json',dict(date=DATE,sources=sources,cached_artifacts=cached,browse_pdf_downloads=0,
        sources_without_retained_raw_response=[u for u in sources if u not in {x['source'] for x in cached}],
        retrieval='official primary HTTP and local/Zotero; web.run gave empty responses',cache_note='raw fulltexts retained locally, not republished as source mirrors'))
    audit_path='research/audit/'+DATE+'.json';old=read(audit_path) if (ROOT/audit_path).exists() else {}
    audit=dict(date=DATE,status='prepared; acceptance pending',deep_count=1,browse_count=5,
        year_gate='all earliest v1 dates 2026 verified',zotero=deep['zotero'],
        reader=dict(path=deep['reader'],html=deep['reader_html'],source_map=deep['reader_source_map'],statistics=read(WORK/'reader-stats.json')),
        transfer_experiments_run=0,gpu_started=False,browse_pdf_downloads=0,dedup=dedup,
        source_manifest='research/source-manifest/'+DATE+'.json',source_limits=selection['selection_gaps'],
        revision_scope='only new Dec29 FIRE3D reader and separate full research longform; no historical rewrites claimed',
        remote='https://github.com/coolyoji/commen.git',remote_push=old.get('remote_push','pending'))
    for k in ['static_acceptance','visual_acceptance','quality_corrections','publication']:
        if k in old:audit[k]=old[k]
    save(audit_path,audit)
    index=ROOT/'docs/index.html';s=index.read_text(encoding='utf8')
    if '<h2>'+DATE+'</h2>' not in s:
        section='<section><h2>2026-12-29</h2><p>精读 <strong>FIRE3D</strong>（首发2026-09-08）：<a href="html/longform/2026-12/fire3d-reader.html">中文先行图文双语精读</a> · <a href="md/longform/2026-12/fire3d.md">研究长文</a>。桌子挡椅子的具体流程，分清实例/坐标/压缩与未观测多解；公开代码已核到未运行。Zotero月份集合/PDF哈希已核。</p><p>五篇2026泛读：RDA、Emputation、Learning to Measure、CLARiM、PaletteSim，覆盖同化、缺失、校准、主动关系和物理。<a href="html/2026-12-29.html">每日页</a> · <a href="../research/aris/2026-12-29.json">ARIS</a> · <a href="../research/audit/2026-12-29.json">审计</a>。目标迁移均未运行。</p></section>'
        pos=s.find('>',s.find('<body'))+1;write(index,s[:pos]+section+s[pos:])
    lit=ROOT/'docs/literature.md';s=lit.read_text(encoding='utf8')
    if '## '+DATE not in s:
        write(lit,'## '+DATE+'\n\n精读 **FIRE3D**（首发2026-09-08）：[双语精读](html/longform/2026-12/fire3d-reader.html) · [研究长文](md/longform/2026-12/fire3d.md) · [每日页](md/2026-12-29.md)。实例解析→规范化→压缩flow→完整对象资产，直接关联完整三维amodal；生成背面不等实例真背面。五篇2026泛读覆盖同化、缺失、校准、关系主动感知、接触物理；Zotero/PDF已核，目标实验未运行。\n\n'+s)
    monthindex=ROOT/'docs/md/longform/2026-12/index.md';s=monthindex.read_text(encoding='utf8')
    if '(fire3d.md)' not in s:
        write(monthindex,s.rstrip()+'\n- [FIRE3D](fire3d.md)｜阅读2026-12-29，首发2026-09-08 · [中文先行图文双语精读](../../../html/longform/2026-12/fire3d-reader.html)；实例/坐标/压缩与完整隐藏几何分开诊断。\n')
    print(json.dumps(dict(date=DATE,deep=deep['title'],browse=[p['title'] for p in papers],dedup='passed'),ensure_ascii=False))


if __name__=='__main__':main()
