"""Publish Dec 27's six-paper bundle using verified source records."""
from __future__ import annotations

import importlib.util
import json
import re
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent


def module(name, filename):
    spec = importlib.util.spec_from_file_location(name, HERE / filename)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


reader = module('reader27', 'publish_dec27.py')
previous = module('bundle26', 'bundle_dec26.py')
ROOT, WORK, DATE, BASE = reader.ROOT, reader.WORK, reader.DATE, reader.BASE
previous.DATE = DATE
read, save, write = previous.read, previous.save, previous.write


def selected_records(value):
    if isinstance(value, list):
        for child in value:
            yield from selected_records(child)
    elif isinstance(value, dict):
        ident = value.get('arxiv')
        if not ident and str(value.get('id', '')).startswith('arxiv:'):
            ident = value['id'][6:]
        if ident and value.get('title'):
            yield str(ident).split('v')[0], value['title']
        for key in ['deep', 'deep_reads', 'deep_read', 'browse', 'papers', 'paper', 'entries']:
            if key in value:
                yield from selected_records(value[key])


def deduplicate(papers):
    paths = list((ROOT/'research/selection-log').glob('*.json'))
    paths += list((ROOT/'data/monthly_deep_reads').glob('*.json'))
    paths += [ROOT/'data/feed_history.json']
    result = []
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    for p in papers:
        selected, background = [], []
        for path in paths:
            doc = read(path)
            if doc.get('date') == DATE:
                continue
            if path.name == 'feed_history.json':
                entries = [x for x in doc['days'] if x['date'] != DATE]
                matches = [x['date'] for x in entries if p['id'] in json.dumps(
                    [x.get('deep_read', []), x.get('browse', [])], ensure_ascii=False)]
            else:
                if path.parent.name == 'monthly_deep_reads':
                    doc = dict(doc, deep_reads=[x for x in doc.get('deep_reads', []) if x.get('date') != DATE])
                matches = [title for ident, title in selected_records(doc)
                           if ident == p['arxiv'] or title.casefold() == p['title'].casefold()]
            if matches:
                selected.append(dict(path=path.relative_to(ROOT).as_posix(), matches=matches))
            elif p['arxiv'] in json.dumps(doc, ensure_ascii=False):
                background.append(path.relative_to(ROOT).as_posix())
        query = urllib.parse.quote(p['title'])
        with opener.open('http://127.0.0.1:23119/api/users/0/items?q='+query+'&format=json', timeout=30) as res:
            items = json.load(res)
        exact = [x['data']['key'] for x in items if x['data'].get('title', '').casefold() == p['title'].casefold()
                 and not x['data'].get('parentItem')]
        assert not selected, (p['arxiv'], selected)
        assert len(exact) == (1 if p['role'] == 'deep' else 0), (p['arxiv'], exact)
        result.append(dict(arxiv=p['arxiv'], prior_selected_matches=selected,
            background_mentions=background, zotero_top_level_matches=exact,
            method='structured prior daily/monthly selections and exact title in local Zotero; background citations are not selected papers'))
    return result


def deep_record():
    z = read(WORK/'zotero-verified.json')
    a = z['children'][0]['data']
    pdf = WORK/'download-cache/ContactGen3D-2512.05079v2.pdf'
    assert reader.r.r.sha(pdf) == reader.r.r.sha(Path(a['actual_path']))
    return dict(id='arxiv:2512.05079', arxiv='2512.05079', slug='contactgen3d', role='deep',
        title='Object Reconstruction under Occlusion with Generative Priors and Contact-induced Constraints',
        authors=['Minghan Zhu', 'Zhiyi Wang', 'Qihang Sun', 'Maani Ghaffari', 'Michael Posa'],
        first_public_date='2025-12-04', first_public_timestamp='2025-12-04T18:45:14Z',
        publication_year=2025, publication_month='2025-12', publication_month_basis='earliest public arXiv preprint, not venue month',
        venue='IROS 2026 per author record', venue_date=None,
        venue_note='正式出版月份未独立核实；阅读月份2026-12与首发2025-12分别保留',
        read_version='v2', version_date='2026-08-28', reading_date=DATE, reading_month='2026-12',
        source='https://arxiv.org/abs/2512.05079', sources=['https://arxiv.org/abs/2512.05079',
            'https://arxiv.org/html/2512.05079v2', 'https://contactgen3d.github.io/',
            'https://github.com/minghanz/ContactGen3D',
            'https://raw.githubusercontent.com/minghanz/ContactGen3D/main/scripts/run_feature_guidance.sh'],
        source_domain='遮挡下完整三维物体生成与真实交互接触约束',
        method_family='contact-conditioned drag guidance in pretrained 3D generative sampling',
        why='直接连接完整三维amodal：让稀疏外部接触约束进入预训练生成轨迹，而非把合理形状当实例真值。',
        longform=BASE+'/contactgen3d.md', reader=BASE+'/contactgen3d-reader/paper.md',
        reader_html='docs/html/longform/2026-12/contactgen3d-reader.html',
        reader_source_map=BASE+'/contactgen3d-reader/source_map.json',
        pdf_downloaded=True, pdf_downloaded_today=True, pdf_path=pdf.relative_to(ROOT).as_posix(), pdf_sha256=reader.r.r.sha(pdf),
        code_status='作者公开README/SETUP/feature脚本/许可已读，未运行；论文feature步长1与demo5.0不一致；代码非商业许可，权重依赖另核',
        evidence_status='8页PDF/HTML提取，关键3–7页图表公式视觉核对；非全文翻译；未复现与未运行迁移',
        zotero=dict(status='verified', item_key=z['item']['key'], item_type='preprint', top_level_item_count=1,
            collection='每日精读论文/2026/12', collection_key='DRMRNNWT', date_collection_created=False,
            attachment_key=a['key'], child_pdf_count=1, storage_path=a['actual_path'],
            download_sha256=a['download_sha256'], storage_sha256=a['sha256'], backup_before_import=True,
            zotero_closed_before_backup=z['zotero_closed_before_backup'], backup_path='.work-2026-12-27/zotero-backup/zotero.sqlite',
            backup_sha256=z['backup_sha256'], verification='.work-2026-12-27/zotero-verified.json', import_method=z['method']))


def research_record(deep):
    text = (ROOT/deep['reader']).read_text(encoding='utf8')
    sections = re.split(r'(?=^## )', text, flags=re.M)
    section = lambda name: next(x for x in sections if x.startswith(name))
    idea_text = section('## 11.')
    chunks = re.split(r'(?=^\d\. \*\*)', idea_text, flags=re.M)[1:]
    labels = [
        ('最近源表面是否对应正确部件', 'implicit-assumption-test',
         '固定图像/真接触，扰动参考拓扑；比较最近点、兼容软对应及删除兼容项，同候选/反传预算。',
         '参考拓扑错会把drag施加到错误部件。', 'J与真隐藏误差背离，软对应仅错配组改善。',
         '全部失败则候选支持可能缺真形。', '扰动未改变源点归属。', '对应错误归因', '部件监督可能增加标签成本'),
        ('错误坐标是否把正确形状拉坏', 'counterfactual-failure',
         '仅扰动接触坐标或实例归属；比较等权、可靠性鲁棒项、删鲁棒项，同20实例/12步/反传上限。',
         '接触配准误差被误归因为形状缺口。', '等权降低J却破坏真形，可靠性改造保护可见与隐藏面。',
         '鲁棒项全拒绝，失去真接触收益。', '偏差过小或梯度未影响形状。', '观测资格与形状误差分离', '人工独立噪声不能代表真实轨迹相关偏差'),
        ('接触究竟排除了哪些隐藏模式', 'amodal-3d-transfer',
         '同前视同接触凸包的不同背腔CAD对，8候选；加入争议区新视角/接触，与单参考、来源分离及删新证据比较。',
         '旧接触不辨识凹腔，只有真正区分候选的新观测能消歧。', '不可辨识时保留多解，新证据后删错且保真。',
         '无信息时自信挑真需查泄漏，新证据误删真需查似然。', '新增视角仍看不到争议区域。', '可反证的完整形状状态', '身份/位姿/传感器错会误删真候选')]
    ideas = []
    for index, (title, kind, steps, hypothesis, pos, neg, null, contribution, risk) in enumerate(labels):
        ideas.append(dict(title=title, kind=kind, steps=steps, hypothesis=hypothesis,
            minimal_experiment='20有独立扫描刚体、8候选、12步；参数/生成/反传与采集预算匹配，完整GT只评测。'+steps,
            positive=pos, negative=neg, no_signal=null, contribution=contribution, risk=risk,
            relation_to_source='检验参考正确/接触可靠/单候选前提或提出目标改造；非作者已验证结论。',
            full_analysis=chunks[index].split('\n\n三项均')[0], status='unrun hypothesis; novelty unconfirmed'))
    p = dict(deep)
    p.update(aris_workflow=dict(research_lit='先检查本地Zotero/既有记录，再读原文、相关工作与近年公开比较',
        idea_creator='后生成隐含前提、反事实失败、三维amodal三类研究假设；同系初步分析', effort='balanced',
        experiments_run=False, gpu_started=False, external_novelty_review=False),
        problem_and_gap='投影对隐藏形状多对一；类别先验不约束该实例的稀疏接触。',
        why_method_needed='后处理挪网格不足以修完整结构，需要把外部条件进入生成且保留先验。',
        why_method_may_work='最近参考源邻域定义局部形态；目标接触邻域匹配能量改变首阶段采样；feature缩短反传路径。',
        authors_contribution_and_evidence=section('## 7.')+section('## 8.'),
        assumptions_and_failures='参考大体结构正确、接触归属/尺度/位姿可靠；错部件、相关噪声、细拓扑和同凸包异背腔失败。',
        unresolved_gap_and_boundary='真实视频独立分母、正式出版月份、全聚合实现未核；合理生成不是真实例恢复；未本机复现。',
        source_method='\n'.join(section(f'## {i}.') for i in range(2, 7)),
        evidence=section('## 7.')+section('## 8.')+section('## 9.'),
        transfer=section('## 10.'), ideas=ideas, terms=section('## 12.'), diagnostic_card=section('## 12.'))
    p['paperforge'] = [
        '问题与重要性：机器人在遮挡下需要完整实例几何，而不是一个看似合理却接触不符的网格。',
        '相关不足：图像生成只给先验；稀疏物理重建信息不足；直接mesh编辑可能脱离生成表示。',
        '逆向解释：先借完整生成器，再从其表面找可移动模式，把接触兼容能量放进采样。此为设计解释。',
        '核心直觉：图像给可能形状，接触给某处必须有边界；借参考局部形态向那里调整。局部吻合仍不辨识背腔。',
        '真实输入：遮挡RGB/mask与RGB-D交互→Vysics接触→坐标对齐→无引导参考→最近源点→局部能量→首阶段引导→mesh。',
        '公式：Eq1负梯度；Eq2占据邻域MSE；Eq3移位重编码latent；余弦倒数定义；Eq4 feature。均为推理能量，非新增训练loss。',
        '实验：200对象人工半图/10GT接触问引导和crop；真实交互问系统作用；feature几何改善伴外观/类别退化。',
        '真正结论：外部接触能进入生成并改善条件几何，表示空间影响稳定与权衡，不保证隐藏真形。',
        '脆弱前提：最近参考表面是应移动的部件，且参考结构/接触坐标大体正确。',
        '一周最小复现：固定一个样例核坐标/seed/版本，比较论文步长1与demo5，再10有GT样例扰动接触；先解决配置冲突。未执行。',
        '最强反例：同可见面同接触凸包、不同背腔；局部条件相同，至多一个真实。',
        '非增量方向：可拒绝/撤回证据并请求可区分观测的多模态完整形状状态估计，非单一更强loss。']
    p['research_lit'] = dict(sources=deep['sources'], prior_local_context='12-26泛读已引用本篇v1作背景，非重复每日入选；本次专读v2并核完整实验。',
        related_work=['Amodal3R 2503.13439 (2025)', 'Vysics 2504.18719 (2025)', 'Active Tactile 2510.13595 (2025)',
                      'SimuScene 2606.03994 (2026)'],
        distinction='本篇已有接触+Amodal3R；不能把这组组合再包装新idea。可靠性、对应、跨拓扑候选与反证是待验证缺口。',
        retrieval_limit='网页搜索/网页打开接口空响应；通过本地历史与官方HTTP全文核验，不是全网穷尽查新。')
    return p


def main():
    papers = []
    for name in ['browse-equivariance-publish.json', 'browse-memory-missingness.json', 'browse-fifth.json']:
        for raw in read(WORK/name)['records']:
            p = previous.normalized(raw)
            if p.get('module_chains'):
                p['method']['module_details'] = p['module_chains']
            p['method']['equations'] = p.get('equations', [])
            p['evidence'] = dict(author_claims=p['author_evidence'], experiments=p.get('experiment_reading', []),
                                 unresolved=p['unresolved'])
            papers.append(p)
    assert len(papers) == 5 and len({p['arxiv'] for p in papers}) == 5
    assert all('2025-01-01' <= p['first_public_date'] <= DATE for p in papers)
    deep = deep_record()
    dedup = deduplicate([deep]+papers)
    save(WORK/'dedup-checks.json', dedup)
    save(WORK/'browse-final.json', papers)
    research = research_record(deep)
    intro = '''# 2026-12-27｜1篇精读 + 5篇跨领域泛读

今天精读 **ContactGen3D**，首发2025-12-04，读v2（2026-08-28）。问题不是“再生成一个更像的物体”，而是**真实交互提供的接触，能不能把遮挡下的完整三维形状约束得更对**。用被纸盒挡住半边的瓶子，走通参考生成、最近源点、三种表示、引导采样和坐标转换；每一步讲为什么存在、变量怎样变、约束何来、错了怎样传下去。

- [中文先行图文双语精读](../html/longform/2026-12/contactgen3d-reader.html)
- [独立中文研究长文](longform/2026-12/contactgen3d.md)
- [双语Markdown](longform/2026-12/contactgen3d-reader/paper.md) · [来源映射](longform/2026-12/contactgen3d-reader/source_map.json) · [提取与许可说明](longform/2026-12/contactgen3d-reader/translation_notes.md)
- [研究与idea记录](../../research/aris/2026-12-27.json) · [选文](../../research/selection-log/2026-12-27.json) · [审计](../../research/audit/2026-12-27.json)

## 先说与你的任务的关系

**完整三维amodal最直接：** 外部接触证据进入首阶段生成，而不是把先验生成面当真值；但同接触凸包可以有不同背腔。**可见三维：** 真实深度必须保留，错误接触/坐标不应反过来拉坏已测表面。**二维完整mask：** 三维候选可投影为多个完整mask，但接触不提供隐藏颜色，不能据此声称恢复真实纹理。

## 读本本次具体改了什么

正文中文先行，英文为逐段独立释义，额外教学解释另列；4幅有限关键图摘录就近带读，5个原式/定义配变量、退化与手算。合成200对象/10个GT接触与真实20个采样接触分开；单位立方体与厘米分开；训练与推理能量分开；论文feature步长1与demo5.0冲突保留。只完成今天的新读本，不宣称旧文已重写，也未缩短历史研究长文。

## 精读证据与未解决问题

仅可见区域裁剪时，feature CD 0.0475→0.0430、contact distance 0.0213→0.0179；LPIPS 0.161→0.162略变差。真实总体CD 1.18→1.11cm，但bottle/milk变差。接触更近不等于完整真实恢复；独立视频总分母、正式出版月份、全聚合实现仍未核明。公开代码只检查未运行，所有迁移与ideas均为未运行研究假设。

## 归档、年份与选文多样性

精读8页PDF已在关闭Zotero并备份后导入 `每日精读论文/2026/12`；顶层DR3JVR7W、子附件NTSYN3AP，实际storage与下载SHA256一致，没有日期集合。五篇泛读不下载PDF。六篇按可核验最早公开版本均为2025+；EbC的2025-10-24是已核arXiv日期，可能更早的2025 OpenReview公开日未确定，不假装已穷尽。UAV论文的2027-01印刷刊期尚在未来，不能作已发生的发表月份。

五篇覆盖等变表征、多模态压缩/鲁棒定位、视频记忆/身份、缺失机制/生成训练、多视图重绘五种机制；粗分至少四类，前两篇都与表征有关，ReFOCUS仍属视觉生成，不夸称五个完全独立领域。今天未覆盖概率校准与主动规划，供后续轮换。先按目标缺口找同构机制，迁移可行性均须实验验证。

## 泛读总览

| 工作 | 已核首发日期 | 源机制 | 目标能力缺口 |
|---|---|---|---|
| Equivariance by Contrast | 2025-10-24（arXiv，可能更早2025公开待核） | 无标签群作用的等变表示 | 跨视角变化与隐藏内容变化混淆 |
| Edge-Assisted Multimodal UAV Localization | 2026-07-03 | 压缩预算与鲁棒融合 | 低带宽多源证据不能无差别融合 |
| LOMM | 2025-07-26 | 前景门控记忆、新旧实例分路 | 遮挡后身份污染/误把消失当不存在 |
| Flow Matching with Missing Data | 2026-07-30 | 缺失模式条件的随机训练终点 | 随机挖洞/均值伪标签不代表真实结构遮挡 |
| ReFOCUS | 2026-12-21 | 对象中心学习与多视图reframing | 相机变化下对象一致性、生成证据循环 |

'''
    write('docs/md/'+DATE+'.md', intro+'\n'.join(previous.browse_markdown(p) for p in papers))
    reader.r.r.previous.daily_html(ROOT/'docs/md'/f'{DATE}.md', ROOT/'docs/html'/f'{DATE}.html')
    day = ROOT/'docs/html'/f'{DATE}.html'
    write(day, day.read_text(encoding='utf8').replace('2026-12-24 CV文献更新', DATE+' CV文献更新')
        .replace('2026-12/agt-reader/paper.md', '2026-12/contactgen3d-reader/paper.md').replace('../md/2026-12-24.md', '../md/'+DATE+'.md'))
    save('data/daily_deep_read.json', dict(date=DATE, paper=deep))
    save('data/daily_browse_notes.json', dict(date=DATE, papers=papers))
    save('data/latest_papers.json', dict(date=DATE, count=6, deep_reads=[deep], browse=papers))
    save('data/daily_paper_notes.json', dict(date=DATE, deep=research, browse=papers))
    save('data/daily_longform_essays.json', dict(date=DATE, essays=[dict(slug=deep['slug'], title=deep['title'],
        path=deep['longform'], reader=deep['reader'], html=deep['reader_html'])]))
    month = read('data/monthly_deep_reads/2026-12.json')
    month['deep_reads'] = [p for p in month.get('deep_reads', []) if p.get('date') != DATE]+[dict(
        date=DATE, id=deep['id'], title=deep['title'], slug=deep['slug'], original_source=deep['source'],
        first_public_date=deep['first_public_date'], publication_year=2025, publication_month='2025-12',
        reading_month='2026-12', path=deep['longform'], reader=deep['reader'], html=deep['reader_html'])]
    save('data/monthly_deep_reads/2026-12.json', month)
    feed = read('data/feed_history.json')
    feed['days'] = [p for p in feed['days'] if p['date'] != DATE]+[dict(date=DATE, deep_read=[deep['id']],
        browse=[p['id'] for p in papers], deep_count=1, browse_count=5, markdown='docs/md/'+DATE+'.md',
        html='docs/html/'+DATE+'.html', aris='research/aris/'+DATE+'.json',
        selection_log='research/selection-log/'+DATE+'.json', status='source grounded; transfer unrun')]
    feed['updated_at'] = DATE
    save('data/feed_history.json', feed)
    save('research/aris/'+DATE+'.json', dict(date=DATE, effort='balanced', experiments_run=False, gpu_started=False,
        papers=[research]+papers))
    save('research/selection-log/'+DATE+'.json', dict(date=DATE, deep=deep, browse=papers, dedup=dedup,
        target_gaps=['可见/隐藏证据分离', '接触归属与坐标可靠性', '跨视角表示', '时序身份污染', '真实结构缺失与随机洞错配'],
        year_policy='六篇最早可核版本均2025+；EbC可能更早的2025公开日待核；会议/印刷月份与首发分列。',
        diversity='5机制、至少4粗家族：等变/表征、压缩多模态定位、视频状态记忆、缺失数据训练、视觉重绘；表征有交集，非五独立领域。',
        selection_gaps=['EbC确切最早公开日仍有2025 OpenReview不确定性，年份下限通过', '代码并非全部可运行或已发布',
            '校准/主动规划今天未覆盖，后续轮换', '所有目标迁移未运行', '搜索接口空响应，非全网穷尽查新']))
    source_files = ['contactgen-abs.html', 'contactgen.html', 'code-readme.md', 'code-setup.md', 'code-feature-demo.sh',
        'code-license.txt', '2510.21706-abs.html', '2510.21706-html.html', '2607.03111-abs.html', '2607.03111-html.html',
        'lomm-abs.html', 'lomm-html.html', 'fmmd-abs.html', 'fmmd-html.html', 'refocus-abs.html', 'refocus.html']
    manifest = dict(date=DATE, sources=list(dict.fromkeys(url for p in [deep]+papers for url in p['sources'])),
        cached_artifacts=[dict(path=(WORK/name).relative_to(ROOT).as_posix(), bytes=(WORK/name).stat().st_size,
            sha256=reader.r.r.sha(WORK/name)) for name in source_files],
        browse_pdf_downloads=0, retrieval='primary HTTP and local material; web tool returned no results',
        cache_note='缓存留本机，不发布全文或第三方代码镜像；发布出处、摘要性分析与文件哈希。')
    save('research/source-manifest/'+DATE+'.json', manifest)
    path = 'research/audit/'+DATE+'.json'
    old = read(path) if (ROOT/path).exists() else {}
    audit = dict(date=DATE, status=old.get('status', 'prepared; acceptance pending'), deep_count=1, browse_count=5,
        year_gate='2025+ verified release year; EbC exact earlier 2025 public date unresolved', zotero=deep['zotero'],
        reader=dict(path=deep['reader'], html=deep['reader_html'], source_map=deep['reader_source_map'], statistics=read(WORK/'reader-stats.json')),
        transfer_experiments_run=0, gpu_started=False, browse_pdf_downloads=0, dedup=dedup,
        source_manifest='research/source-manifest/'+DATE+'.json',
        source_limits=['3–7页关键图式视觉核对，不称每页逐图验收', '真实视频分母与正式出版月份部分未核',
            '没有运行代码或迁移', 'feature论文步长1/demo5.0冲突', 'EbC更早2025公开日不确定', '两泛读论文/代码或理论/实验前提不一致已逐篇保留'],
        revision_scope='Only new 2026-12-27 ContactGen3D reader plus independent longform; no historical rewrite',
        visual_acceptance=old.get('visual_acceptance', dict(status='pending')),
        remote_push=old.get('remote_push', 'pending'), remote='https://github.com/coolyoji/commen.git')
    for key in ['static_acceptance', 'quality_corrections', 'publication']:
        if key in old:
            audit[key] = old[key]
    save(path, audit)
    index = ROOT/'docs/index.html'
    content = index.read_text(encoding='utf8')
    if '<h2>'+DATE+'</h2>' not in content:
        section = '''<section><h2>2026-12-27</h2><p>精读 <strong>ContactGen3D</strong>（首发2025-12-04）：<a href="html/longform/2026-12/contactgen3d-reader.html">中文先行图文双语精读</a> · <a href="md/longform/2026-12/contactgen3d.md">研究长文</a>。以遮挡瓶子走通接触、坐标、参考、三种引导和失败；接触兼容不是真背面保证。PDF已核导入Zotero月份集合，下载/storage哈希一致。</p><p>泛读EbC、UAV压缩融合、LOMM、缺失数据flow、ReFOCUS，均2025+，至少四粗家族。<a href="html/2026-12-27.html">每日页</a> · <a href="../research/aris/2026-12-27.json">研究记录</a> · <a href="../research/audit/2026-12-27.json">审计</a>。迁移实验均未运行。</p></section>'''
        pos = content.find('>', content.find('<body'))+1
        write(index, content[:pos]+section+content[pos:])
    lit = ROOT/'docs/literature.md'
    content = lit.read_text(encoding='utf8')
    if '## '+DATE not in content:
        write(lit, '## '+DATE+'\n\n精读 **ContactGen3D**（首发2025-12-04）：[图文双语精读](html/longform/2026-12/contactgen3d-reader.html) · [研究长文](md/longform/2026-12/contactgen3d.md) · [每日页](md/2026-12-27.md)。外部接触约束完整形状生成，保留坐标、参考和多解边界。五篇泛读2025+，涵盖等变、压缩融合、记忆、缺失机制与多视图生成。Zotero备份/月份集合/附件哈希已核；目标实验未运行。\n\n'+content)
    print(json.dumps(dict(date=DATE, deep=deep['title'], browse=[p['title'] for p in papers], dedup='passed'), ensure_ascii=False))


if __name__ == '__main__':
    main()
