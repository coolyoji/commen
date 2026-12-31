"""Publish the December 31 verified selection, provenance and reading indexes."""
from __future__ import annotations

import importlib.util
import json
import re
from email.utils import parsedate_to_datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent


def module(name, file):
    spec = importlib.util.spec_from_file_location(name, HERE / file)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


reader = module('reader31', 'publish_dec31.py')
prior = module('bundle30', 'bundle_dec30.py').prior
ROOT, WORK, DATE, BASE = reader.ROOT, reader.WORK, reader.DATE, reader.BASE
read, save, write = prior.read, prior.save, prior.write
prior.old.DATE = DATE
CACHES = {
    '2612.42257': ('slalom-abs.html', 'slalom.html'),
    '2603.21410': ('browse-a/2603.21410-abs.html', 'browse-a/2603.21410-html-v1.html'),
    '2605.05095': ('browse-a/2605.05095-abs.html', 'browse-a/2605.05095-html-v1.html'),
    '2612.24683': ('browse-b/2612.24683-abs.html', 'browse-b/2612.24683-full.html'),
    '2612.14494': ('browse-b/2612.14494-abs.html', 'browse-b/2612.14494-full.html'),
    '2609.32661': ('browse-b/2609.32661-abs.html', 'browse-b/2609.32661-full.html')}


def metadata(p):
    ident = p['arxiv']
    soup = reader.core.BeautifulSoup((WORK / CACHES[ident][0]).read_text(encoding='utf8'), 'html.parser')
    history = soup.select_one('.submission-history').get_text(' ', strip=True)
    stamp = parsedate_to_datetime(re.search(r'\[v1\]\s*(.*?UTC)', history).group(1).replace('UTC', '+0000'))
    assert stamp.date().isoformat() == p['first_public_date']
    assert '2025-01-01' <= p['first_public_date'] <= DATE
    evidence = p.get('metadata_verification', {})
    evidence.update(source='https://arxiv.org/abs/' + ident,
        scope='official title, ordered citation authors and earliest v1 history; retained primary response')
    p.update(id='arxiv:' + ident, title=soup.select_one('meta[name=citation_title]')['content'],
        authors=[x['content'] for x in soup.select('meta[name=citation_author]')],
        first_public_timestamp=stamp.isoformat(), first_public_evidence=history,
        publication_year=stamp.year, publication_month=p['first_public_date'][:7],
        publication_month_basis='earliest arXiv preprint; formal venue date separate',
        read_version='v1', reading_date=DATE, reading_month='2026-12', metadata_verification=evidence)
    p['sources'] = list(dict.fromkeys(x if isinstance(x, str) else x['url'] for x in p['sources']))
    return p


def deep_record():
    z = read(WORK / 'zotero-verified.json')
    a = next(x['data'] for x in z['children'] if x['data'].get('contentType') == 'application/pdf')
    pdf = WORK / 'download-cache/SLALOM-2612.42257v1.pdf'
    assert reader.core.sha(pdf) == reader.core.sha(Path(a['actual_path']))
    return metadata(dict(arxiv='2612.42257', slug='slalom', role='deep', first_public_date='2026-12-25',
        venue='arXiv preprint; formal venue not verified', venue_date=None,
        venue_note='首发月份2026-12与阅读月份分别记录；正式会刊/出版月份未核实',
        source='https://arxiv.org/abs/2612.42257',
        sources=['https://arxiv.org/abs/2612.42257', 'https://arxiv.org/html/2612.42257v1',
            'https://fischer-tom.github.io/projects/slalom'],
        source_domain='静态室内RGB视频的相机定位、长期实例身份与三维amodal包围盒地图',
        method_family='shared multiview prediction; persistent object association; incremental camera-object factor graph',
        why='直接连接长时遮挡推理和metric对象状态；amodal输出仅完整盒，不是mesh。全文与实验可核，但官方实现入口未核到，代码优先条件不足已披露。',
        longform=BASE + '/slalom.md', reader=BASE + '/slalom-reader/paper.md',
        reader_html='docs/html/longform/2026-12/slalom-reader.html', reader_source_map=BASE + '/slalom-reader/source_map.json',
        pdf_downloaded=True, pdf_downloaded_today=True, pdf_path=pdf.relative_to(ROOT).as_posix(), pdf_sha256=reader.core.sha(pdf),
        code_status='官方abs与作者项目仅核到论文/媒体，未核到SLALOM实现或权重；不将VGGT/GTSAM开源当本法已开源。未安装或运行。',
        evidence_status='16页PDF/官方HTML；关键p3-5/7-8/12-16视觉互核；6源式、5图摘录含同图局部放大、8文字表；全部目标实验未运行。',
        zotero=dict(status='verified', item_key=z['item']['key'], item_type='preprint', top_level_item_count=1,
            collection='每日精读论文/2026/12', collection_key='DRMRNNWT', date_collection_created=False,
            attachment_key=a['key'], child_pdf_count=1, storage_path=a['actual_path'],
            download_sha256=a['download_sha256'], storage_sha256=a['sha256'], backup_before_import=True,
            zotero_closed_before_backup=z['zotero_closed_before_backup'], backup_path='.work-' + DATE + '/zotero-backup/zotero.sqlite',
            backup_sha256=z['backup_sha256'], verification='.work-' + DATE + '/zotero-verified.json', import_method=z['method'])))


def deep_research(p):
    text = (ROOT / p['reader']).read_text(encoding='utf8')
    sections = re.split(r'(?=^## )', text, flags=re.M)
    sec = lambda n: next(x for x in sections if x.startswith('## ' + str(n) + '.'))
    chunks = re.split(r'(?=^\d\. \*\*)', sec(15), flags=re.M)[1:]
    assert len(chunks) == 3
    ideas = []
    for i, chunk in enumerate(chunks):
        ideas.append(dict(title=['长程身份边是否可撤回', '相同支持次数是否代表相同证据', '盒级状态到可反证完整形状集合'][i],
            kind=['implicit-assumption-test', 'counterfactual-failure', 'amodal-3d-transfer'][i],
            full_analysis=chunk, steps=chunk,
            hypothesis=['类别与中心门控不足以保证实例身份，错误硬边会改坏相机', '近重复和共同偏差能让几何支持稳定积累错误', '真实新视角应能淘汰错误背面，而盒一致不能证明完整形状正确'][i],
            minimal_experiment='见full_analysis与§14；20独立序列/完整扫描对象，同检测、相机初值、参数、优化/渲染调用和总预算；全部未运行。',
            positive=['真错边组少ID切换/ATE，正确闭环不伤', '重复误差组少错盒，新基线组保收益', '无信息保多解，新侧视排错且不伤可见面'][i],
            negative=['撤回真边使漂移更大', '过度丢弃弱物体证据导致召回更差', '真形被错误自由空间排掉或只是更保守'][i],
            no_signal=['没有能区分身份的新证据', '干预未改变有效基线或源代表观测已处理', '真形不在候选或新视角仍不区分'][i],
            contribution='区分实例身份、重复几何一致与真实隐藏信息',
            risk='GT泄漏、相关新信号、代理实现差异、候选共同偏差和域外动态',
            relation_to_source='挑战硬关联/静态/支持假设或新增shape接口；非作者已验证结果',
            status='unrun; same-family provisional; novelty unconfirmed'))
    review = read(WORK / 'deep-review.json')
    return dict(p, aris_workflow=dict(research_lit='先Zotero/本地去重，再官方全文和近年相关记录，逐项核公式/消融/边界',
        idea_creator='之后按隐含前提、反事实失败诊断、amodal/3D三个分析视角生成idea，并复核公式、消融与证据边界',
        effort='balanced', experiments_run=False, gpu_started=False, review_status='same-family provisional; no empirical validation'),
        research_lit=dict(review['research_lit'], sources=p['sources'],
            retrieval_limit='web.run空返回；实际使用官方HTTP缓存。近邻仅摘要核验，不声称完整外部比较或穷尽查新。'),
        real_problem_and_gap=sec(1), why_method_needed=sec(1), why_method_may_work=sec(2) + sec(5) + sec(7),
        method='\n'.join(sec(i) for i in range(2, 9)),
        author_contributions_and_evidence='\n'.join(sec(i) for i in range(9, 14)),
        assumptions_failures_and_boundaries=sec(11) + sec(12) + sec(13) + sec(17), transfer=sec(14), ideas=ideas,
        glossary=sec(16), diagnostic_card=sec(18),
        paperforge_12=[sec(1), sec(1), '逆向设计路径见§1，属于我们的解释而非作者心理历史', sec(1) + sec(2),
            '\n'.join(sec(i) for i in range(2, 9)), '\n'.join(sec(i) for i in range(3, 9)),
            '\n'.join(sec(i) for i in range(9, 14)), sec(17), sec(17), sec(14), sec(13) + sec(14), sec(15)])


def publication_text(value):
    if isinstance(value, dict):
        return {key: publication_text(item) for key, item in value.items()}
    if isinstance(value, list):
        return [publication_text(item) for item in value]
    if isinstance(value, str):
        return value.replace('；同模型家族分片分析待主代理综合。',
            '；跨方法对照见当日总览，尚不能据此证明目标任务的创新性。').replace('本分片', '本次')
    return value


def browse_records():
    papers = publication_text(read(WORK / 'browse-a/browse-a.json') + read(WORK / 'browse-b/candidates.json'))
    assert len(papers) == 5
    for p in papers:
        p.update(role='browse', pdf_downloaded=False, pdf_downloaded_today=False)
        p['aris_workflow'].update(effort='balanced', experiments_run=False, gpu_started=False,
            review_status='same-family provisional; novelty unconfirmed')
        metadata(p)
    return papers


def source_manifest(papers):
    cached = []
    for ident, names in CACHES.items():
        for name, url in zip(names, ['https://arxiv.org/abs/' + ident, 'https://arxiv.org/html/' + ident + 'v1']):
            path = WORK / name
            cached.append(dict(source=url, path=path.relative_to(ROOT).as_posix(), bytes=path.stat().st_size,
                sha256=reader.core.sha(path)))
    for name, url in [('slalom-project.html', 'https://fischer-tom.github.io/projects/slalom'),
        ('download-cache/SLALOM-2612.42257v1.pdf', 'https://arxiv.org/pdf/2612.42257v1'),
        ('browse-a/2605.05095-api.xml', 'https://export.arxiv.org/api/query?id_list=2605.05095')]:
        path = WORK / name
        cached.append(dict(source=url, path=path.relative_to(ROOT).as_posix(), bytes=path.stat().st_size, sha256=reader.core.sha(path)))
    sources = list(dict.fromkeys(u for p in papers for u in p['sources']))
    save('research/source-manifest/' + DATE + '.json', dict(date=DATE, sources=sources, cached_artifacts=cached,
        browse_pdf_downloads=0, retrieval='official primary HTTP and local/Zotero; web.run returned no content',
        retrieval_receipts=['.work-' + DATE + '/retrieval.json', '.work-' + DATE + '/browse-a/retrieval.json', '.work-' + DATE + '/browse-b/retrieval.json'],
        retrieval_gaps=['First contact-paper export API returned HTTP429; official abs and HTML retained', 'Related deep-review papers are metadata/abstract-level, not full externally reviewed baselines'],
        cache_note='完整来源、PDF和截图保留本机；发布独立分析/必要摘录和哈希，不镜像全文。'))


def main():
    deep, papers = deep_record(), browse_records()
    research = deep_research(deep)
    dedup = prior.old.deduplicate([deep] + papers)
    save(WORK / 'dedup-checks.json', dedup)
    save(WORK / 'browse-final.json', papers)
    intro = '''# 2026-12-31｜1篇精读 + 5篇跨领域泛读

今天精读 **SLALOM**（首发2026-12-25，v1）：绕回房间重见同一把椅子，怎样同时修相机轨迹和持久对象地图？输入只是RGB流，输出是相机、长期身份和**完整定向三维盒**，不是mesh、隐藏纹理或精细完整mask。

- [中文先行图文双语精读](../html/longform/2026-12/slalom-reader.html) · [独立研究长文](longform/2026-12/slalom.md)
- [双语Markdown](longform/2026-12/slalom-reader/paper.md) · [来源映射](longform/2026-12/slalom-reader/source_map.json) · [提取说明](longform/2026-12/slalom-reader/translation_notes.md)
- [六篇调研与ideas](../../research/aris/2026-12-31.json) · [选文](../../research/selection-log/2026-12-31.json) · [审计](../../research/audit/2026-12-31.json)

## 与你的三条任务主线的关系

**二维amodal：** 持久盒投影可给粗ROI和跨遮挡身份，不能把盒投影全填实；细腿间空隙与隐藏RGB另需表示/监督。**可见三维：** 借相机—对象联合校正、去重和测量归属，盒本身不是实测表面。**完整三维amodal：** 盒可提供实例坐标/尺度前端，仍需可反证的完整shape候选和真实新视角；同盒允许不同背面。具体目标输入、插入点、loss/监督、预算和反例见精读§14。

## 这次读本讲透什么

贯穿“椅子部分可见→离开视野→重见且旁有同款”的输入，逐步解释局部表示、训练loss、世界坐标、身份门控、因子图和支持筛选。25组逐段中英释义（含5图注）、6个源编号式、8文字表、5源图摘录含同一失败图局部放大；额外中文教学另列。16页PDF提取，无缺页；关键页视觉互核。

固定rho1.7m不是GT逐窗尺度；类别embedding不是实例身份；24盒参数化不是物体24重对称；支持数不是概率。CA AP25为14.2，对MapDet已知GT相机的10.6更高，但AR25为24.0对50.8更低；ScanNet高IoU并不占优。NoRefine沿用full tracks，不是端到端重跑；all-tracks反而略增AP/AR，需承认紧凑性取舍。逐窗GT相机/scale oracle不是可部署系统。官方实现/权重和正式会刊月份未核到，代码优先条件不足已记，未运行GPU/模型/迁移。

## 年份、Zotero与多样性

六篇官方最早v1均为2026年，不用会刊年份包装更早预印本。精读关闭Zotero并新备份后，导入`每日精读论文/2026/12`；顶层NY8I3TSC、PDF子附件LSNR3H2X，下载与storage SHA256相同，没有日期集合。五篇泛读只读官方HTML，不下载PDF。

五篇覆盖主动多模态触觉/贝叶斯过滤、任务特定NBV决策、联合conformal校准、等变几何与图组合指派，至少四个粗方法家族。前两篇同属主动感知但输入/目标不同；本周已有接触/校准主题，今天新增真实自由空间证据、任务损失决策和图价格竞争，未做到领域穷尽。真实遮挡非随机缺失、未知区多解、跨视角对应与证据/先验分离均逐篇核对；全部迁移与ideas是未运行研究假设。

## 泛读总览

| 工作 | 最早首发 | 源机制 | 具体目标缺口 |
|---|---|---|---|
| Bayesian Active Contact | 2026-03-22 | 接触点、法线和真实自由空间的联合信念 | 合理完整候选与真实扫掠空域冲突 |
| Task-specific Bayesian NBV | 2026-05-06 | 按下游损失评估新视角 | 新视角看得多但不区分隐藏候选 |
| FMCP | 2026-12-15 | 输出分组与联合conformal校准 | 每个量可靠不等整形可靠 |
| Same Pose, Different Pieces | 2026-12-09 | 语义引导SO(3)等变池化 | 不同可见部件造成规范朝向不一致 |
| ENPDA | 2026-09-26 | primal-dual价格竞争与组合匹配 | 部件/实例争用同一证据，最优匹配仍可错身份 |

以下源事实、证据解释与目标迁移分开；没有虚构目标成绩或成功概率。

'''
    render = [{k: v for k, v in p.items() if k not in ['twelve_part_reading', 'deep_diagnostic_card']} for p in papers]
    write('docs/md/' + DATE + '.md', intro + '\n'.join(prior.browse_md(p) for p in render))
    day = ROOT / 'docs/html' / (DATE + '.html')
    reader.shell.daily_html(ROOT / 'docs/md' / (DATE + '.md'), day)
    write(day, day.read_text(encoding='utf8').replace('2026-12-24 CV文献更新', DATE + ' CV文献更新').replace('2026-12/agt-reader/paper.md', '2026-12/slalom-reader/paper.md').replace('../md/2026-12-24.md', '../md/' + DATE + '.md'))
    save('data/daily_deep_read.json', dict(date=DATE, paper=deep))
    save('data/daily_browse_notes.json', dict(date=DATE, papers=papers))
    save('data/latest_papers.json', dict(date=DATE, count=6, deep_reads=[deep], browse=papers))
    save('data/daily_paper_notes.json', dict(date=DATE, deep=research, browse=papers))
    save('data/daily_longform_essays.json', dict(date=DATE, essays=[dict(slug='slalom', title=deep['title'], path=deep['longform'], reader=deep['reader'], html=deep['reader_html'])]))
    month = read('data/monthly_deep_reads/2026-12.json')
    month['deep_reads'] = [p for p in month['deep_reads'] if p.get('date') != DATE] + [dict(date=DATE,
        id=deep['id'], title=deep['title'], slug='slalom', original_source=deep['source'], first_public_date=deep['first_public_date'],
        publication_year=2026, publication_month='2026-12', reading_month='2026-12', path=deep['longform'], reader=deep['reader'], html=deep['reader_html'])]
    save('data/monthly_deep_reads/2026-12.json', month)
    feed = read('data/feed_history.json')
    feed['days'] = [p for p in feed['days'] if p['date'] != DATE] + [dict(date=DATE, deep_read=[deep['id']],
        browse=[p['id'] for p in papers], deep_count=1, browse_count=5, markdown='docs/md/' + DATE + '.md', html='docs/html/' + DATE + '.html',
        aris='research/aris/' + DATE + '.json', selection_log='research/selection-log/' + DATE + '.json', status='source-grounded; transfers unrun')]
    feed['updated_at'] = DATE
    save('data/feed_history.json', feed)
    save('research/aris/' + DATE + '.json', dict(date=DATE, effort='balanced', experiments_run=False, gpu_started=False,
        papers=[research] + papers, review=dict(status='same-family provisional', model_override=False,
            review_trace='.work-' + DATE + '/deep-review.json', scope='source/three analytic lenses; not independent-family or empirical validation')))
    gaps = ['SLALOM实现/权重与正式出版月份未核到，代码优先条件不足已披露', 'web.run空返回，以官方HTTP缓存为实际证据',
        '只读指定v1，后续版本/正式会刊分开', '完整amodal盒不等完整表面；ScanNet实例点AABB非完整隐藏真值',
        '接触策略是MAP启发式，NBV分割是80shape的视图发现成本；不冒称amodal结果',
        'conformal粗输出覆盖不等全形覆盖；SO3朝向不等完整SE3配准；组合最优不等身份真实', '全部迁移未运行，新颖性未穷尽']
    save('research/selection-log/' + DATE + '.json', dict(date=DATE, deep=deep, browse=papers, dedup=dedup,
        target_gaps=['持久身份与相机坐标', '真实负证据和自由空间', '新视角任务相关性', '联合形状风险', '跨部分规范朝向', '对象与部件的竞争指派'],
        year_policy='six official earliest v1 dates all in 2026; formal venues separate',
        diversity='至少四粗方法家族；两个主动感知输入/目标不同；延续周内接触/校准但加任务NBV/等变/图轮换。非穷尽领域覆盖。',
        selection_gaps=gaps, rejected=[], background_dedup_notes=['2603.21410在Dec26只作背景，不占当时已选名额；结构化去重保留。']))
    source_manifest([deep] + papers)
    auditpath = 'research/audit/' + DATE + '.json'
    old = read(auditpath) if (ROOT / auditpath).exists() else {}
    audit = dict(date=DATE, status='prepared; acceptance pending', deep_count=1, browse_count=5,
        year_gate='all earliest v1 2026; minimum 2025', zotero=deep['zotero'],
        reader=dict(path=deep['reader'], html=deep['reader_html'], source_map=deep['reader_source_map'], statistics=read(WORK / 'reader-stats.json')),
        transfer_experiments_run=0, gpu_started=False, browse_pdf_downloads=0, dedup=dedup,
        source_manifest='research/source-manifest/' + DATE + '.json', source_limits=gaps,
        revision_scope='only new Dec31 SLALOM reader and independent full research essay; no historical rewrite claimed',
        remote='https://github.com/coolyoji/commen.git', remote_push=old.get('remote_push', 'pending'))
    for key in ['static_acceptance', 'visual_acceptance', 'quality_corrections', 'publication']:
        if key in old:
            audit[key] = old[key]
    save(auditpath, audit)
    path = ROOT / 'docs/index.html'
    content = path.read_text(encoding='utf8')
    if '<h2>' + DATE + '</h2>' not in content:
        section = '<section><h2>2026-12-31</h2><p>精读 <strong>SLALOM</strong>（首发2026-12-25）：<a href="html/longform/2026-12/slalom-reader.html">中文先行图文双语精读</a> · <a href="md/longform/2026-12/slalom.md">研究长文</a>。同一椅子的持久身份、相机—对象因子图与完整盒；盒非完整mesh，支持数非概率。代码未核到，Zotero/PDF已核。</p><p>五篇2026泛读：Bayesian Active Contact、Bayesian NBV、FMCP、Same Pose Different Pieces、ENPDA，覆盖物理证据、主动决策、联合校准、等变与图指派。<a href="html/2026-12-31.html">每日页</a> · <a href="../research/aris/2026-12-31.json">调研与ideas</a> · <a href="../research/audit/2026-12-31.json">审计</a>。目标实验未运行。</p></section>'
        pos = content.find('>', content.find('<body')) + 1
        write(path, content[:pos] + section + content[pos:])
    path = ROOT / 'docs/literature.md'
    content = path.read_text(encoding='utf8')
    if '## ' + DATE not in content:
        write(path, '## ' + DATE + '\n\n精读 **SLALOM**（首发2026-12-25）：[双语精读](html/longform/2026-12/slalom-reader.html) · [研究长文](md/longform/2026-12/slalom.md) · [每日页](md/2026-12-31.md)。RGB流的持久amodal盒与相机联合优化，不是完整mesh。五篇2026泛读覆盖接触/自由空间、任务NBV、联合校准、等变、图竞争；Zotero/PDF已核，代码未核到，目标实验未运行。\n\n' + content)
    path = ROOT / 'docs/md/longform/2026-12/index.md'
    content = path.read_text(encoding='utf8')
    if '(slalom.md)' not in content:
        write(path, content.rstrip() + '\n- [SLALOM](slalom.md)｜阅读2026-12-31，首发2026-12-25 · [中文先行图文双语精读](../../../html/longform/2026-12/slalom-reader.html)；持久身份与amodal盒非完整表面，错边/重复证据可反证。\n')
    print(json.dumps(dict(date=DATE, deep=deep['title'], browse=[p['title'] for p in papers], dedup='passed'), ensure_ascii=False))


if __name__ == '__main__':
    main()
