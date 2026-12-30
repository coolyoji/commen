"""Publish the December 30 verified six-paper selection and its indexes."""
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


reader = module('reader30', 'publish_dec30.py')
prior = module('bundle29', 'bundle_dec29.py').prior
ROOT, WORK, DATE, BASE = reader.ROOT, reader.WORK, reader.DATE, reader.BASE
read, save, write = prior.read, prior.save, prior.write
prior.old.DATE = DATE
CACHES = {
    '2612.04970': ('samvas-abs.html', 'samvas.html'),
    '2612.40150': ('browse-inverse-waltz-abs.html', 'browse-inverse-waltz-html.html'),
    '2612.38420': ('browse-inverse-twospaces-abs.html', 'browse-inverse-twospaces-html.html'),
    '2601.19275': ('browse-structure-tameso-abs.html', 'browse-structure-tameso-full.html'),
    '2609.32900': ('browse-structure-factordlm-abs.html', 'browse-structure-factordlm-full.html'),
    '2510.15040': ('browse-structure-cogs-abs.html', 'browse-structure-cogs-full.html')}


def metadata(p):
    ident = p['arxiv']
    soup = reader.core.BeautifulSoup((WORK / CACHES[ident][0]).read_text(encoding='utf8'), 'html.parser')
    history = soup.select_one('.submission-history').get_text(' ', strip=True)
    stamp = parsedate_to_datetime(re.search(r'\[v1\]\s*(.*?UTC)', history).group(1).replace('UTC', '+0000'))
    date = stamp.date().isoformat()
    assert date == p['first_public_date'], (ident, date, p['first_public_date'])
    assert '2025-01-01' <= date <= DATE
    p.update(id='arxiv:' + ident, title=soup.select_one('meta[name=citation_title]')['content'],
        authors=[x['content'] for x in soup.select('meta[name=citation_author]')],
        first_public_timestamp=stamp.isoformat(), first_public_evidence=history,
        publication_year=int(date[:4]), publication_month=date[:7],
        publication_month_basis='earliest arXiv preprint; formal venue date separate',
        read_version='v1', reading_date=DATE, reading_month='2026-12',
        metadata_verification=dict(source='https://arxiv.org/abs/' + ident,
            scope='official title, ordered authors and earliest v1 submission history'))
    p['sources'] = list(dict.fromkeys(x if isinstance(x, str) else x['url'] for x in p['sources']))
    return p


def deep_record():
    z = read(WORK / 'zotero-verified.json')
    a = next(x['data'] for x in z['children'] if x['data'].get('contentType') == 'application/pdf')
    pdf = WORK / 'download-cache/SAMVAS-2612.04970v1.pdf'
    assert reader.core.sha(pdf) == reader.core.sha(Path(a['actual_path']))
    return metadata(dict(arxiv='2612.04970', slug='samvas', role='deep', first_public_date='2026-12-03',
        venue='arXiv preprint; formal venue not verified', venue_date=None,
        venue_note='首发2026-12与阅读2026-12分列；正式发表月份未知',
        source='https://arxiv.org/abs/2612.04970',
        sources=['https://arxiv.org/abs/2612.04970', 'https://arxiv.org/html/2612.04970v1'],
        source_domain='RGB视频中的二维amodal完整mask和目标身份传播',
        method_family='SAM2 adaptation; visibility-guided temporal memory; mask-to-box self-prompting',
        why='直接研究视频二维amodal，定位记忆资格、首帧先验与自提示反馈；全文实验可核。SAMVAS代码优先条件未满足，明确记缺口，不把SAM2开源当本文开源。',
        longform=BASE + '/samvas.md', reader=BASE + '/samvas-reader/paper.md',
        reader_html='docs/html/longform/2026-12/samvas-reader.html', reader_source_map=BASE + '/samvas-reader/source_map.json',
        pdf_downloaded=True, pdf_downloaded_today=True, pdf_path=pdf.relative_to(ROOT).as_posix(), pdf_sha256=reader.core.sha(pdf),
        code_status='官方abs/HTML未核到SAMVAS代码或权重入口；不表示全网不存在，源SAM2开源不等本法已公开；未运行。',
        evidence_status='8页PDF/官方HTML；关键3–8页视觉互核，8源编号式、4必要图摘录；独立双语释义非全文翻译；模型与迁移未运行。',
        zotero=dict(status='verified', item_key=z['item']['key'], item_type='preprint', top_level_item_count=1,
            collection='每日精读论文/2026/12', collection_key='DRMRNNWT', date_collection_created=False,
            attachment_key=a['key'], child_pdf_count=1, storage_path=a['actual_path'],
            download_sha256=a['download_sha256'], storage_sha256=a['sha256'], backup_before_import=True,
            zotero_closed_before_backup=True, backup_path='.work-2026-12-30/zotero-backup/zotero.sqlite',
            backup_sha256=z['backup_sha256'], verification='.work-2026-12-30/zotero-verified.json', import_method=z['method'])))


def deep_research(p):
    text = (ROOT / p['reader']).read_text(encoding='utf8')
    sections = re.split(r'(?=^## )', text, flags=re.M)
    sec = lambda n: next(x for x in sections if x.startswith('## ' + str(n) + '.'))
    chunks = re.split(r'(?=^\d\. \*\*)', sec(14), flags=re.M)[1:]
    assert len(chunks) == 3
    ideas = []
    for i, chunk in enumerate(chunks):
        ideas.append(dict(title=['首帧锚点可撤回性', '等可见面积与异判别信息', '拒绝生成预测的闭环自证'][i],
            kind=['implicit-assumption-test', 'counterfactual-failure', 'amodal-3d-transfer'][i],
            full_analysis=chunk, steps=chunk, hypothesis=['永久首帧在错初始化时锁错身份', '可见比例不是证据信息量，同源双分数可相关错', '真实新观测应能否定2D与3D共同先验'][i],
            minimal_experiment='见full_analysis及§13；20独立视频/扫描对象，同底座、数据、参数、每帧7历史和总解码预算；K=4扩展需给基线等预算。未运行。',
            positive=['真重现后坏首框可恢复且正确首框不伤', '独立信号只救等面积低判别组', '未知时保多解，新侧视后排除错mesh'][i],
            negative=['撤回伤长遮挡或改跟邻车', '新信号也跟伪纹理或增加错误', '只保守而不留真候选，或新证据仍被先验覆盖'][i],
            no_signal=['原干预未改变编码身份或无新证据', '可见部件不区分实例或干预改了几何', '真mesh不在支持、相机错或新侧视仍遮挡'][i],
            contribution='分离初始化信息、内生置信与真实观测资格', risk='GT泄漏、干预域错配、代理实现差异、候选共同先验错误',
            relation_to_source='挑战源假设/增加目标接口，不是作者已验证结论', status='unrun; same-family provisional; novelty unconfirmed'))
    return dict(p, aris_workflow=dict(research_lit='先本地/Zotero去重，再官方全文、相关工作、公式与消融核查',
        idea_creator='再用隐含前提、反事实诊断与amodal/3D迁移三个分析视角，合并独立分片审阅',
        effort='balanced', experiments_run=False, gpu_started=False, review_status='same-family provisional; no empirical validation'),
        research_lit=dict(sources=p['sources'], related_work=['SAM2 / SAM2.1', 'EoRaS', 'DiffusionVAS', 'AS-SAM2', 'SAM2Long', 'SAMURAI', 'SAMITE'],
            gap='首帧完整框输入、记忆可靠性与自提示闭环的归因/域外可识别性；非穷尽查新。',
            retrieval_limit='web.run空响应；实际用官方HTTP缓存与本地资料，不虚构工具引文。'),
        real_problem_and_gap=sec(1), why_method_needed=sec(1), why_method_may_work=sec(2) + sec(5) + sec(6),
        method='\n'.join(sec(i) for i in range(2, 8)),
        author_contributions_and_evidence='\n'.join(sec(i) for i in range(8, 13)),
        assumptions_failures_and_boundaries=sec(10) + sec(11) + sec(12) + sec(16), transfer=sec(13), ideas=ideas,
        glossary=sec(15), diagnostic_card=sec(16),
        paperforge_12=[sec(1), sec(1), '逆向设计解释见§1第二段教学，非作者心理记录', sec(2), sec(2) + sec(3) + sec(4) + sec(5) + sec(6),
            sec(4) + sec(5) + sec(6) + sec(7), sec(8) + sec(9) + sec(10) + sec(11), sec(16), sec(16), sec(13), sec(11) + sec(13), sec(14)])


def browse_records():
    records = read(WORK / 'browse-inverse.json') + read(WORK / 'browse-structure.json')
    assert len(records) == 5
    for p in records:
        p.update(role='browse', pdf_downloaded=False, pdf_downloaded_today=False)
        p.setdefault('paperforge_12', p.get('twelve_part_reading', []))
        p.setdefault('why', p.get('selection_reason', ''))
        p.setdefault('diagnostic_card', p.get('deep_diagnostic_card'))
        p['aris_workflow'].update(experiments_run=False, gpu_started=False, effort='balanced', review_status='same-family provisional; novelty unconfirmed')
        metadata(p)
    return sorted(records, key=lambda p: list(CACHES).index(p['arxiv']))


def main():
    papers, deep = browse_records(), deep_record()
    research = deep_research(deep)
    dedup = prior.old.deduplicate([deep] + papers)
    save(WORK / 'dedup-checks.json', dedup)
    save(WORK / 'browse-final.json', papers)
    intro = '''# 2026-12-30｜1篇精读 + 5篇跨领域泛读

今天精读 **SAMVAS**（首发2026-12-03，v1），直接研究视频二维amodal完整mask。用“车部分可见→七成遮挡→全遮挡→重现”走完整pipeline：监督适配、记忆读取、可见比例筛选、旧mask取框、当前重新解码，逐步区分新观测、过去真实观测与模型补出。

- [中文先行图文双语精读](../html/longform/2026-12/samvas-reader.html) · [独立研究长文](longform/2026-12/samvas.md)
- [双语Markdown](longform/2026-12/samvas-reader/paper.md) · [来源映射](longform/2026-12/samvas-reader/source_map.json) · [提取说明](longform/2026-12/samvas-reader/translation_notes.md)
- [六篇ARIS与ideas](../../research/aris/2026-12-30.json) · [选文](../../research/selection-log/2026-12-30.json) · [审计](../../research/audit/2026-12-30.json)

## 与你的三条任务主线的关系

**二维amodal直接相关：** 输出逐帧完整mask，不生成隐藏RGB。**可见三维：** 可借跨帧身份、历史证据资格，但完整mask内部不能全当真实表面。**完整三维amodal：** 只能作实例/投影接口，另需相机、深度、3D表示与独立新观测。连贯mask或合理mesh不是隐藏实例真值。具体插入点、损失、成本、反例见精读§13。

## 这次读本讲透什么

20组中英逐段独立释义（含4图注）、4处源图摘录、8个源编号式与7个清晰文字表，额外中文教学另列；8页提取，关键3–8页视觉互核。首帧框来自GT完整mask，不是部署可见框；visibility替换presence，不是并列存在头；首帧不受筛选；SPP只有旧mask框，没有显式运动预测。TableII B的head阶段+4.45pp，筛选单项仅+0.13pp；D full相对最近EoRaS仅+1.11pp；单种子无方差，不能夸大。KITTI的N/A是缺完整GT。

官方abs/HTML未核到SAMVAS代码/权重，不等全网不存在，也不把SAM2公开当本文开源。正式发表月份、空mask处理、分数实现、延迟/显存等未知均保留。源CC BY-NC-ND 4.0；这是独立批评伴读，不冒充全文翻译或广泛改编授权。未运行模型、GPU或迁移。

## 年份、Zotero与多样性

六篇最早公开v1均≥2025，其中COGS首发2025-10-16，其余2026；不拿会议年替代首发。精读导入前关闭Zotero并新备份，归入`每日精读论文/2026/12`，顶层UIPVECB2、PDF子附件B7UPZEY8，storage与下载哈希一致，无日期集合。五篇泛读只读官方HTML，不下载PDF。

五篇覆盖逆问题后验、缺失数据几何、触觉时序检索、组合因子采样、组合过程监督，至少四个粗方法家族。统计两篇仍延续本周证据/先验主题，但转向采样目标和部分识别；触觉与组合监督补轮换，不以五个三维生成器凑数。每篇都给具体amodal改造、三方向边界和同预算反证；不是已实现效果，也未穷尽新颖性。

## 泛读总览

| 工作 | 首发 | 可迁移机制 | 目标能力缺口 |
|---|---|---|---|
| Diffusion Waltz | 2026-12-24 | likelihood/prior/校正分开 | 可见拟合好仍可能采错隐藏后验 |
| Two distribution spaces | 2026-12-23 | full/observed模型集合与识别 | 同可见数据兼容不同隐藏结构 |
| TaMeSo | 2026-01-27 | 触觉历史编码与示例检索 | 相似局部证据、不同交互状态 |
| FactorDLM | 2026-09-26 | 局部因子条件与组合采样 | 完整候选需满足多约束但不能假装有观测 |
| COGS | 2025-10-16 | composition-grounded过程监督 | 最终mask奖励不能保证证据链正确 |

以下目标实验与ideas全部未运行。源论文事实、基于源机制解释和我们的迁移推断分别标注。

'''
    render_papers = [{k: value for k, value in p.items() if k not in ['twelve_part_reading', 'deep_diagnostic_card']} for p in papers]
    write('docs/md/' + DATE + '.md', intro + '\n'.join(prior.browse_md(p) for p in render_papers))
    day = ROOT / 'docs/html' / (DATE + '.html')
    reader.shell.daily_html(ROOT / 'docs/md' / (DATE + '.md'), day)
    write(day, day.read_text(encoding='utf8').replace('2026-12-24 CV文献更新', DATE + ' CV文献更新').replace('2026-12/agt-reader/paper.md', '2026-12/samvas-reader/paper.md').replace('../md/2026-12-24.md', '../md/' + DATE + '.md'))
    save('data/daily_deep_read.json', dict(date=DATE, paper=deep))
    save('data/daily_browse_notes.json', dict(date=DATE, papers=papers))
    save('data/latest_papers.json', dict(date=DATE, count=6, deep_reads=[deep], browse=papers))
    save('data/daily_paper_notes.json', dict(date=DATE, deep=research, browse=papers))
    save('data/daily_longform_essays.json', dict(date=DATE, essays=[dict(slug=deep['slug'], title=deep['title'], path=deep['longform'], reader=deep['reader'], html=deep['reader_html'])]))
    month = read('data/monthly_deep_reads/2026-12.json')
    month['deep_reads'] = [p for p in month['deep_reads'] if p.get('date') != DATE] + [dict(date=DATE, id=deep['id'], title=deep['title'], slug='samvas', original_source=deep['source'], first_public_date=deep['first_public_date'], publication_year=2026, publication_month='2026-12', reading_month='2026-12', path=deep['longform'], reader=deep['reader'], html=deep['reader_html'])]
    save('data/monthly_deep_reads/2026-12.json', month)
    feed = read('data/feed_history.json')
    feed['days'] = [p for p in feed['days'] if p['date'] != DATE] + [dict(date=DATE, deep_read=[deep['id']], browse=[p['id'] for p in papers], deep_count=1, browse_count=5, markdown='docs/md/' + DATE + '.md', html='docs/html/' + DATE + '.html', aris='research/aris/' + DATE + '.json', selection_log='research/selection-log/' + DATE + '.json', status='source-grounded; transfers unrun')]
    feed['updated_at'] = DATE
    save('data/feed_history.json', feed)
    save('research/aris/' + DATE + '.json', dict(date=DATE, effort='balanced', experiments_run=False, gpu_started=False, papers=[research] + papers,
        review=dict(status='same-family provisional', model_override=False, review_trace='.work-2026-12-30/deep-review.json', scope='source and three analytic lenses, not empirical or independent-family validation')))
    gaps = ['SAMVAS代码/权重及正式出版月份未核实，代码优先条件不足已披露', 'web.run空响应，实际以官方HTTP缓存/本地资料为准', '只读指定v1，正式会刊与后续版本分开', '不从二维mask推出真实三维表面/纹理', '迁移未运行、新颖性未穷尽；COGS策略排序证明需失败子奖励均值不随策略变化的条件']
    save('research/selection-log/' + DATE + '.json', dict(date=DATE, deep=deep, browse=papers, dedup=dedup,
        target_gaps=['遮挡后身份与可靠记忆', '后验目标与校正', '结构缺失的部分识别', '历史接触与状态混淆', '组合约束与候选支持', '过程监督的证据忠实性'],
        year_policy='all earliest v1 >=2025; one 2025 and five 2026; formal venues separate',
        diversity='五机制至少四粗方法家族；统计主题延续但机制不同，加入触觉/因子/过程监督轮换；非穷尽检索。', selection_gaps=gaps,
        rejected=[], background_dedup_notes=['TaMeSo只在Dec7背景提及，不是已选重复；按结构化选文核验保留。']))
    cached = []
    for ident, names in CACHES.items():
        for name, url in zip(names, ['https://arxiv.org/abs/' + ident, 'https://arxiv.org/html/' + ident + 'v1']):
            path = WORK / name
            cached.append(dict(source=url, path=path.relative_to(ROOT).as_posix(), bytes=path.stat().st_size, sha256=reader.core.sha(path)))
    path = WORK / 'download-cache/SAMVAS-2612.04970v1.pdf'
    cached.append(dict(source='https://arxiv.org/pdf/2612.04970v1', path=path.relative_to(ROOT).as_posix(), bytes=path.stat().st_size, sha256=reader.core.sha(path)))
    sources = list(dict.fromkeys(u for p in [deep] + papers for u in p['sources']))
    save('research/source-manifest/' + DATE + '.json', dict(date=DATE, sources=sources, cached_artifacts=cached, browse_pdf_downloads=0,
        sources_without_retained_raw_response=[u for u in sources if u not in {a['source'] for a in cached}],
        retrieval='official primary HTTP, local/Zotero; web.run gave empty responses', cache_note='full sources/PDF retained locally, not republished as mirrors'))
    auditpath = 'research/audit/' + DATE + '.json'
    old = read(auditpath) if (ROOT / auditpath).exists() else {}
    audit = dict(date=DATE, status='prepared; acceptance pending', deep_count=1, browse_count=5, year_gate='earliest v1 >=2025', zotero=deep['zotero'],
        reader=dict(path=deep['reader'], html=deep['reader_html'], source_map=deep['reader_source_map'], statistics=read(WORK / 'reader-stats.json')),
        transfer_experiments_run=0, gpu_started=False, browse_pdf_downloads=0, dedup=dedup, source_manifest='research/source-manifest/' + DATE + '.json', source_limits=gaps,
        revision_scope='only new Dec30 SAMVAS reader and independent full longform; no historical rewrites claimed', remote='https://github.com/coolyoji/commen.git', remote_push=old.get('remote_push', 'pending'))
    for key in ['static_acceptance', 'visual_acceptance', 'quality_corrections', 'publication']:
        if key in old:
            audit[key] = old[key]
    save(auditpath, audit)
    index = ROOT / 'docs/index.html'
    content = index.read_text(encoding='utf8')
    if '<h2>' + DATE + '</h2>' not in content:
        section = '<section><h2>2026-12-30</h2><p>精读 <strong>SAMVAS</strong>（首发2026-12-03）：<a href="html/longform/2026-12/samvas-reader.html">中文先行图文双语精读</a> · <a href="md/longform/2026-12/samvas.md">研究长文</a>。一辆车走通完整mask、双分数记忆、自提示；GT首框、微小筛选增量与2D/3D边界分开。代码入口未核实，Zotero/PDF哈希已核。</p><p>五篇2025–2026泛读：Waltz、Two distribution spaces、TaMeSo、FactorDLM、COGS，覆盖后验、缺失、触觉、因子和过程监督。<a href="html/2026-12-30.html">每日页</a> · <a href="../research/aris/2026-12-30.json">ARIS</a> · <a href="../research/audit/2026-12-30.json">审计</a>。目标实验未运行。</p></section>'
        pos = content.find('>', content.find('<body')) + 1
        write(index, content[:pos] + section + content[pos:])
    lit = ROOT / 'docs/literature.md'
    content = lit.read_text(encoding='utf8')
    if '## ' + DATE not in content:
        write(lit, '## ' + DATE + '\n\n精读 **SAMVAS**（首发2026-12-03）：[双语精读](html/longform/2026-12/samvas-reader.html) · [研究长文](md/longform/2026-12/samvas.md) · [每日页](md/2026-12-30.md)。视频二维amodal直接相关；三维仅迁移身份/证据接口，不把完整mask当真表面。五篇2025–2026泛读覆盖后验、缺失、触觉、因子与过程监督；Zotero/PDF已核，代码未核实，实验未运行。\n\n' + content)
    path = ROOT / 'docs/md/longform/2026-12/index.md'
    content = path.read_text(encoding='utf8')
    if '(samvas.md)' not in content:
        write(path, content.rstrip() + '\n- [SAMVAS](samvas.md)｜阅读2026-12-30，首发2026-12-03 · [中文先行图文双语精读](../../../html/longform/2026-12/samvas-reader.html)；首帧/记忆/提示闭环与不可观测三维分开。\n')
    print(json.dumps(dict(date=DATE, deep=deep['title'], browse=[p['title'] for p in papers], dedup='passed'), ensure_ascii=False))


if __name__ == '__main__':
    main()
