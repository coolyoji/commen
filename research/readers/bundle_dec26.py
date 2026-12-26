"""Publish the verified Dec 26 reading bundle, preserving rich source records."""
from __future__ import annotations

import importlib.util
import json
import re
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('reader26', HERE / 'publish_dec26.py')
r = importlib.util.module_from_spec(spec)
spec.loader.exec_module(r)
ROOT, WORK, DATE, BASE = r.ROOT, r.WORK, r.DATE, r.BASE
helper_spec = importlib.util.spec_from_file_location('bundle25', HERE / 'bundle_dec25.py')
helper = importlib.util.module_from_spec(helper_spec)
helper_spec.loader.exec_module(helper)


def read(path):
    return json.loads((ROOT / path).read_text(encoding='utf-8'))


def save(path, value):
    r.r.save(path, value)


def write(path, text):
    r.r.write(path, '\n'.join(line.rstrip() for line in text.splitlines()).rstrip()+'\n')


def normalized(record):
    p = dict(record)
    p['id'] = 'arxiv:' + p['arxiv']
    p.setdefault('family', p.get('method_family'))
    p.setdefault('method_family', p['family'])
    p.setdefault('selection_reason', p.get('why'))
    p.setdefault('priority', p.get('recommendation'))
    p.setdefault('read_version', p.get('version'))
    p.setdefault('reading_date', DATE)
    p.setdefault('publication_month_basis', 'earliest public arXiv preprint; not venue month')
    p['pdf_downloaded'] = False
    if 'problem_gap' in p:
        p['source_problem'] = p['problem_gap']
        p['method'] = dict(module_causal_chains=p['causal_chain'])
        p['evidence'] = p['author_evidence']
        p['transfer'] = dict(why=p['why'], variable_mapping=p['variable_correspondence'],
            concrete_pipeline=p['target_pipeline'], necessary_conditions=p['conditions'],
            dangerous_mismatch=p['mismatch'], counterexample=p['counterexample'],
            minimal_experiment=p['minimum_experiment'], three_tasks=p['applicability'])
        p['research_lit'] = dict(related_work=p['related_work_scope'],
            unresolved_gap=p['unresolved'], sources=p['sources'])
    p.setdefault('aris_workflow', dict(research_lit='已执行：原文问题、机制、相关工作与近年比较；先于idea生成',
        idea_creator='已执行：前提检验、反事实诊断、amodal/三维迁移三类idea',
        effort='balanced', novelty='同系初步分析；没有穷尽查新或已确认创新', experiments_run=False))
    p['sources'] = list(dict.fromkeys(p['sources']))
    p.setdefault('provenance', {})
    p['provenance'].update(pdf_downloaded=False, gpu_started=False, experiments_run=False,
        local_dedup='发布前按arXiv ID与标题核查data、selection-log和本地Zotero；详见审计')
    return p


def browse_markdown(p):
    sections = [('selection_reason','为什么选它'), ('source_problem','问题与两层根因'),
        ('method','从真实输入走通机制、公式与错误传播'), ('evidence','实验到底回答什么'),
        ('research_lit','问题、方法与相关工作调研'), ('transfer','为什么可用于非模态补全：具体改造与反证'),
        ('paperforge','十二段式逆向阅读'), ('terms','术语：作用、删除行为与失败条件'),
        ('ideas','三个可执行研究假设'), ('diagnostic_card','深层诊断卡')]
    title = p.get('short_name', p['title'])
    text = f"## {title}\n\n**论文：** {p['title']}\n\n"
    text += f"**作者：** {', '.join(p['authors'])}。**首发：** {p['first_public_date']}；**所读版本：** {p['read_version']}（{p.get('version_date','日期未核')}）。\n\n"
    text += f"**原始出处：** arXiv:{p['arxiv']}。**会议/期刊：** {p.get('venue') or '未核'}；正式出版月份：{p.get('venue_date') or '未核，不以会议年份代替首发'}。\n\n"
    text += f"**源领域：** {p['source_domain']}；**方法家族：** {p['family']}。\n\n**判断：** {p['priority']}\n\n"
    text += f"**证据状态：** {p['evidence_status']}。泛读不下载PDF。\n\n"
    for key, label in sections:
        if key in p:
            text += '### ' + label + '\n\n' + helper.flatten(p[key]) + '\n\n'
    if p.get('source_pointers'):
        text += '### 逐项来源定位\n\n' + helper.flatten(p['source_pointers']) + '\n\n'
    text += '### 去重后来源\n\n' + '\n'.join(f'- [来源{i}]({url})' for i,url in enumerate(p['sources'],1)) + '\n\n'
    return text


def deduplicate(papers):
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    result = []
    paths = list((ROOT/'data').rglob('*.json')) + list((ROOT/'research/selection-log').glob('*.json'))
    paths = [p for p in paths if p.name != DATE+'.json']
    for paper in papers:
        ident, title = paper['arxiv'], paper['title']
        matches=[]
        for path in paths:
            raw=path.read_text(encoding='utf-8')
            if ident in raw or title.casefold() in raw.casefold():
                # On a rerun, today's shared daily files naturally contain the same selection.
                try:
                    doc=json.loads(raw)
                except json.JSONDecodeError:
                    continue
                if isinstance(doc,dict) and doc.get('date')==DATE:
                    continue
                if path.name in ['feed_history.json','2026-12.json'] and DATE in raw:
                    continue
                matches.append(str(path.relative_to(ROOT)).replace('\\','/'))
        query=urllib.parse.quote(title)
        with opener.open('http://127.0.0.1:23119/api/users/0/items?q='+query+'&format=json',timeout=30) as resp:
            items=json.load(resp)
        exact=[x['data']['key'] for x in items if x['data'].get('title','').casefold()==title.casefold()
               and not x['data'].get('parentItem')]
        result.append(dict(arxiv=ident, prior_selection_matches=matches, zotero_top_level_matches=exact,
            note='精读本次已导入，所以Zotero应有1项；泛读不导入。只核精确ID/题名，非语义穷尽去重'))
        assert not matches, (ident,matches)
        assert len(exact)==(1 if ident=='2606.03994' else 0), (ident,exact)
    return result


def deep_record():
    z=read(WORK/'zotero-verified.json')
    a=z['children'][0]['data']
    pdf=WORK/'download-cache/SimuScene-2606.03994v2.pdf'
    assert r.r.sha(pdf)==r.r.sha(Path(a['actual_path']))
    return dict(id='arxiv:2606.03994', arxiv='2606.03994', slug='simuscene', role='deep',
        title='SimuScene: Simulation-Ready Compositional 3D Scene Reconstruction from a Single Image',
        authors=['Inhee Lee','Sangwon Baik','Sungjoo Kim','Hyeonwoo Kim','Hyunsoo Cha','Hanbyul Joo'],
        first_public_date='2026-06-02', first_public_timestamp='2026-06-02T17:59:59Z',
        publication_year=2026, publication_month='2026-06', publication_month_basis='earliest public preprint',
        venue='NeurIPS 2026 (PDF footer and author README)', venue_date=None,
        venue_note='正式出版月份未核；阅读归档月份是2026-12，不是发表月份',
        read_version='v2', version_date='2026-11-03', reading_date=DATE, reading_month='2026-12',
        source='https://arxiv.org/abs/2606.03994', sources=['https://arxiv.org/abs/2606.03994',
            'https://arxiv.org/html/2606.03994v2','https://github.com/snuvclab/SimuScene'],
        source_domain='单图组合式三维场景重建与物理诊断',
        method_family='physics-conditioned shape correction / generative preference adaptation',
        why='直接对完整物体网格与场景支撑建模；反馈闭环可迁移到3D amodal，但内部仿真不是真隐藏证据。',
        longform=BASE+'/simuscene.md', reader=BASE+'/simuscene-reader/paper.md',
        reader_html='docs/html/longform/2026-12/simuscene-reader.html', reader_source_map=BASE+'/simuscene-reader/source_map.json',
        pdf_downloaded=True, pdf_downloaded_today=True, pdf_path=str(pdf.relative_to(ROOT)).replace('\\','/'), pdf_sha256=r.r.sha(pdf),
        code_status='当前作者仓库HTTP200、README题名/作者/arXiv一致；PDF中SimuScene2026地址404。未安装运行。',
        evidence_status='26页PDF/HTML提取；关键图表公式原页交叉核对，非每页逐图视觉验收；目标迁移未运行',
        zotero=dict(status='verified', item_key=z['item']['key'], item_type='preprint', top_level_item_count=1,
            collection='每日精读论文/2026/12', collection_key='DRMRNNWT', date_collection_created=False,
            attachment_key=a['key'], child_pdf_count=1, storage_path=a['actual_path'],
            download_sha256=a['download_sha256'], storage_sha256=a['sha256'],
            backup_before_import=True, zotero_closed_before_backup=z['zotero_closed_before_backup'],
            backup_path='.work-2026-12-26/zotero-backup/zotero.sqlite', backup_sha256=z['backup_sha256'],
            verification='.work-2026-12-26/zotero-verified.json', import_method=z['method']))


def research_record(deep):
    text=(ROOT/deep['reader']).read_text(encoding='utf-8')
    section=lambda name: next(part for part in re.split(r'(?=^## )', text, flags=re.M) if part.startswith(name))
    ideas=[
        dict(title='位移真的是形状错吗',kind='implicit-assumption-test',steps='固定真实网格，只扰动桌高、相机尺度或旋转；与仅截短底座分组。',
            hypothesis='相同rho可由支撑/姿态而非形状错误产生；按来源分流应少改坏真形。',
            minimal_experiment='20独立扫描实例、8候选；直接源分流、先归因再修、删除姿态/支撑归因三组，匹配生成/仿真调用、参数及总时长。',
            positive='归因准确且隐藏误差/可见误差同时改善。',negative='稳定率涨但原本正确网格被拉坏。',
            no_signal='扰动未触发接触或真候选不在池中。',contribution='拆开物理残差与形状错误。',risk='oracle分组可能泄漏真值，仅作评测。',relation_to_source='检验rho分支的隐含前提，非作者结论。'),
        dict(title='冻结顺序的反事实',kind='counterfactual-failure',steps='图像与物体集合不变，交换近同高度物体顺序，并只修改早期支撑误差。',
            hypothesis='固定错误支撑会把错误传给后续形状；可撤回支撑应降低顺序敏感。',
            minimal_experiment='同20场景，原bottom-first、局部可撤回、同调用预算多顺序但无撤回；比较跨顺序形状差异、真扫描误差与时长。',
            positive='对错误支撑更鲁棒且可见面不损。',negative='只换一个更好看场景，隐藏误差不降。',
            no_signal='场景无相互支撑或顺序等价。',contribution='诊断错误传播路径。',risk='多顺序带来额外预算须匹配。',relation_to_source='挑战顺序冻结的适用域。'),
        dict(title='新观测能否推翻物理上稳定的假背面',kind='amodal-3d-transfer',steps='保留同前视同支撑但不同背腔的候选；新视角拍到争议面后按真深度删错候选。',
            hypothesis='来源分离与可撤回候选比将生成面固化为实测更能处理隐藏多解。',
            minimal_experiment='同RGB-D/位姿/8候选/拍摄与优化预算：硬写入、物理软筛选加来源、去来源标签；独立扫描只评测。',
            positive='真候选保留与隐藏表面误差改善且可见面不损。',negative='仅外观/稳定指标改善或错误更自信。',
            no_signal='所有可达视角均不能看到争议区。',contribution='从一次性生成转向可证伪完整状态。',risk='身份或姿态错会误删真候选。',relation_to_source='新增真实观测机制，不是源静态单图方法的已验证能力。')]
    p=dict(deep)
    p.update(aris_workflow=dict(research_lit='先执行本地/官方记录/PDF/HTML、原文相关工作与近年接触/校准比较',
        idea_creator='后执行三类可执行idea；同系初步分析', effort='balanced', experiments_run=False, gpu_started=False),
        problem_and_gap='逐物体深度/姿态/隐藏支撑面不一致；更深为单图不可识别和视觉目标不约束接触。',
        why_method_needed='挪位置不能修短底座；全场景一起下落又混淆误差来源。',
        why_method_may_work='姿态先对齐，顺序受控仿真得到相对位移，小错连续拉伸，大错由辅助crop+适配生成器重新提案。',
        authors_contribution_and_evidence='场景内物理诊断驱动完整形状修正与偏好适配；三数据集/渐进消融/708对象阈值分析。ABO/AABB和VLM不证明隐藏真恢复。',
        assumptions_and_failures='支撑/姿态与刚体碰撞正确；早期错误、薄/软/透明结构、同支撑异背腔可失效。',
        unresolved_gap_and_boundary='残差归因、多解、真实隐藏扫描、可撤回支撑均未充分解决；未独立复现。',
        source_method=section('## 2.')+section('## 3.')+section('## 4.')+section('## 5.')+section('## 6.')+section('## 7.'),
        evidence=section('## 8.')+section('## 9.')+section('## 10.'),
        transfer=section('## 11.'), ideas=ideas, terms=section('## 13.'), diagnostic_card=section('## 14.'))
    p['paperforge']=[
        '问题：完整物体网格组合后需要支撑与非穿透，不只输入视角好看。',
        '相关工作不足：位置后处理不能修错形；孤立稳定不等于场景接触合理。',
        '作者思路（解释）：先减小姿态干扰，再受控诊断，把位移反馈到形状。',
        '直觉：下落提示缺少支撑，但不能唯一定位为底座短；小错拉伸，大错重提案。',
        'pipeline：显示器被书遮挡→mask/深度/规范网格→对齐→顺序诊断→rho分流→拉伸或crop重采→全局稳定。',
        '公式：场景变量、rho/eta、FM-DPO+SFT；推理诊断与离线训练分开；详见读本4个原页公式块。',
        '实验：场景指标问物理可用；阈值分层问成本/质量；VLM问合理性；没有等同真实隐藏恢复。',
        '真正结论：物理反馈进入形状生成可改善条件下自洽性，不是恢复真背面的保证。',
        '脆弱前提：大位移主要由形状而不是支撑/姿态错误造成。',
        '一周：20实例8冻结候选，CPU小仿真/缓存轨迹重放，匹配调用预算，不先训练大模型。',
        '最强反例：同可见面、接触凸包、AABB但不同背腔，全部稳定却至多一个真实。',
        '非增量方向：带证据来源、可被新测量反证和撤回的完整3D状态估计。']
    p['research_lit']=dict(sources=deep['sources'], recent_comparisons=['Vysics: 2504.18719','Active Tactile: 2510.13595',
        'Object Reconstruction under Occlusion with Generative Priors and Contact-induced Constraints: 2512.05079'],
        distinction='前两者与后续接触生成工作有真实交互轨迹或触觉证据；本篇内部仿真不是新增测量，不能声称接触+先验本身是新idea。',
        retrieval_limit='官方HTML/PDF/README可访问；网页搜索接口空响应；未穷尽全网/独立新颖性验证。')
    return p


def main():
    a=read(WORK/'browse-a.json')['records']
    papers=[normalized(p) for p in a+read(WORK/'browse-b.json')+read(WORK/'browse-c.json')]
    assert len(papers)==5 and len({p['arxiv'] for p in papers})==5
    assert all(p['first_public_date']>='2025-01-01' and len(p['ideas'])>=3 for p in papers)
    deep=deep_record()
    dedup=deduplicate([deep]+papers)
    save(WORK/'dedup-checks.json',dedup)
    save(WORK/'browse-final.json',papers)
    research=research_record(deep)
    intro='''# 2026-12-26｜1篇精读 + 5篇跨领域泛读

精读 **SimuScene**（首发2026-06-02，读v2）：从单张遮挡RGB生成可交互的完整物体网格集合。今天按新标准重写这篇新读本，不宣称重写历史篇目；从显示器被书堆遮挡的具体输入，逐步讲变量、约束、错误传递、图、公式与实验。英文是逐段独立释义，额外中文教学另列。

- [图文双语精读网页](../html/longform/2026-12/simuscene-reader.html)
- [独立中文研究长文](longform/2026-12/simuscene.md)
- [双语Markdown](longform/2026-12/simuscene-reader/paper.md) · [来源映射](longform/2026-12/simuscene-reader/source_map.json) · [提取许可说明](longform/2026-12/simuscene-reader/translation_notes.md)
- [研究记录](../../research/aris/2026-12-26.json) · [选文](../../research/selection-log/2026-12-26.json) · [审计](../../research/audit/2026-12-26.json)

**与你的任务的联系：** 三维amodal最直接：它让“补完的形状”接受支撑/碰撞约束，并区分小修与重采。二维完整mask需将候选投影并用完整标注校准；可见三维需保留真实深度以防形状替姿态背锅。内部仿真没有揭露真实背面，稳定、AABB对齐和VLM偏好都不能当实例真实恢复。

**归档与证据：** 26页精读PDF导入Zotero `每日精读论文/2026/12`，顶层WV6MQ8WA、子附件274RTN8N；导入前关闭并备份，下载/storage SHA256一致，无日期集合。泛读只读官方HTML/项目，不下载PDF；无GPU与实际实验。六篇均首发2025+，会议月份未知就保留未知。

**多样性与不足：** 五篇按粗粒度只有三家族：逆问题采样、概率校准（2篇）、机器人主动/接触辨识（2篇）。主动触觉与Vysics同有Michael Posa，来源团队也有集中；不是五种独立领域。今天围绕“隐藏多解怎样保留、怎样校准、怎样取得反证”选机制，未为凑图/视频/等变领域降低全文证据门槛，后续需轮换。

## 精读的证据边界

GenWild有效ABO从0.218到0.507支持生成场景的条件可用性；ADT三维ABO是AABB，不能验证凹腔/隐藏表面。708对象的阈值分析支持重采成本选择，不证明“大位移必是形状错”。完整方法整场景347.7±45秒，不能拿阈值表的重采耗时当总耗时。所有目标改造与ideas都是待检验假设。

## 泛读总览

| 工作 | 最早公开 | 机制 | 目标能力缺口 |
|---|---|---|---|
| Blade | 2025-10-13 | 无导数逆问题集合更新 | 黑箱渲染约束下保留多解 |
| Minimax multi-target conformal | 2025-11-17 | 多目标联合边际校准 | 完整mask、隐藏深度与体积风险失衡 |
| Active Tactile Exploration | 2025-10-15 | 历史信息归一的真实触点选择 | 相同可见面需要新的区分证据 |
| Vysics | 2025-04-25 | 视觉与接触动力学交替估计 | 位姿/形状互相补偿与遮挡轨迹 |
| Conformal prediction sets | 2026-02-10 | 候选集合覆盖与去重再校准 | 单输出过度自信、重复候选虚假多样性 |

'''
    daily=intro+'\n'.join(browse_markdown(p) for p in papers)
    write('docs/md/'+DATE+'.md',daily)
    r.r.previous.daily_html(ROOT/'docs/md'/f'{DATE}.md',ROOT/'docs/html'/f'{DATE}.html')
    output=ROOT/'docs/html'/f'{DATE}.html'
    html=output.read_text(encoding='utf-8').replace('2026-12-24 CV文献更新',DATE+' CV文献更新').replace('2026-12/agt-reader/paper.md','2026-12/simuscene-reader/paper.md').replace('../md/2026-12-24.md','../md/'+DATE+'.md')
    write(output,html)
    save('data/daily_deep_read.json',dict(date=DATE,paper=deep))
    save('data/daily_browse_notes.json',dict(date=DATE,papers=papers))
    save('data/latest_papers.json',dict(date=DATE,count=6,deep_reads=[deep],browse=papers))
    save('data/daily_paper_notes.json',dict(date=DATE,deep=research,browse=papers))
    save('data/daily_longform_essays.json',dict(date=DATE,essays=[dict(slug='simuscene',title=deep['title'],path=deep['longform'],reader=deep['reader'],html=deep['reader_html'])]))
    month=read('data/monthly_deep_reads/2026-12.json')
    month['deep_reads']=[p for p in month.get('deep_reads',[]) if p.get('id')!=deep['id']]+[dict(date=DATE,id=deep['id'],title=deep['title'],slug='simuscene',
        original_source=deep['source'],first_public_date=deep['first_public_date'],publication_year=2026,publication_month='2026-06',reading_month='2026-12',path=deep['longform'],reader=deep['reader'],html=deep['reader_html'])]
    save('data/monthly_deep_reads/2026-12.json',month)
    feed=read('data/feed_history.json')
    feed['days']=[p for p in feed.get('days',[]) if p.get('date')!=DATE]+[dict(date=DATE,deep_read=[deep['id']],browse=[p['id'] for p in papers],deep_count=1,browse_count=5,
        markdown='docs/md/'+DATE+'.md',html='docs/html/'+DATE+'.html',aris='research/aris/'+DATE+'.json',selection_log='research/selection-log/'+DATE+'.json',status='source grounded; transfer unrun')]
    feed['updated_at']=DATE
    save('data/feed_history.json',feed)
    save('research/aris/'+DATE+'.json',dict(date=DATE,effort='balanced',experiments_run=False,gpu_started=False,papers=[research]+papers))
    save('research/selection-log/'+DATE+'.json',dict(date=DATE,deep=deep,browse=papers,
        target_gaps=['单图不可识别多解','证据/先验分离','物理残差归因','多指标/候选集合校准','真实接触获取反证'],
        year_policy='六篇最早公开均>=2025-01-01；首发与正式会议月份分开',
        diversity='3粗家族：inverse sampling 1 / conformal 2 / robotics contact-active 2；Michael Posa参与两篇，来源团队集中。',
        selection_gaps=['未覆盖图/视频/等变等更多家族，下次轮换','目标完整三维真实恢复无直接成功证据','网页搜索接口无可用响应，主要靠本地与官方全文，不是全网穷尽'],dedup=dedup))
    audit_path='research/audit/'+DATE+'.json'
    old=read(audit_path) if (ROOT/audit_path).exists() else {}
    audit=dict(date=DATE,status=old.get('status','prepared; acceptance pending'),deep_count=1,browse_count=5,year_gate='passed earliest public dates',
        zotero=deep['zotero'],reader=dict(path=deep['reader'],html=deep['reader_html'],source_map=deep['reader_source_map'],statistics=read(WORK/'reader-stats.json')),
        transfer_experiments_run=0,gpu_started=False,browse_pdf_downloads=0,dedup=dedup,
        source_limits=['并非26页每图都视觉验收','VLM比较独立样本量未核','正式出版月份部分未核','代码未运行','目标迁移未运行','源公式符号疑点在泛读保留'],
        code_link_check=dict(pdf_url='https://github.com/snuvclab/SimuScene2026',pdf_url_status=404,current_url='https://github.com/snuvclab/SimuScene',current_url_status=200,date=DATE),
        revision_scope='Only new Dec26 SimuScene reader and independent longform; no historical reader rewrite',
        visual_acceptance=old.get('visual_acceptance',dict(status='pending')),remote_push=old.get('remote_push','pending'),remote='https://github.com/coolyoji/commen.git')
    for key in ['static_acceptance','quality_corrections','publication']:
        if key in old: audit[key]=old[key]
    save(audit_path,audit)
    section_html='''<section><h2>2026-12-26</h2><p>精读 <strong>SimuScene</strong>（首发2026-06-02）：<a href="html/longform/2026-12/simuscene-reader.html">图文双语精读</a> · <a href="md/longform/2026-12/simuscene.md">研究长文</a>。从被书挡住的显示器走通对齐、物理诊断、拉伸/重采与偏好适配；物理稳定不是隐藏真恢复。PDF已核验导入Zotero月份集合，下载/storage哈希一致。</p><p>泛读Blade、多目标minimax校准、主动触觉、Vysics、实例分割候选集合校准，均首发2025+，三粗家族，接触/校准各占两篇。<a href="html/2026-12-26.html">每日页</a> · <a href="../research/aris/2026-12-26.json">研究记录</a> · <a href="../research/audit/2026-12-26.json">审计</a>。所有迁移实验未运行。</p></section>'''
    index=ROOT/'docs/index.html'
    content=index.read_text(encoding='utf-8')
    if '<h2>'+DATE+'</h2>' not in content:
        pos=content.find('>',content.find('<body'))+1
        write(index,content[:pos]+section_html+content[pos:])
    lit=ROOT/'docs/literature.md'
    content=lit.read_text(encoding='utf-8')
    if '## '+DATE not in content:
        write(lit,'## '+DATE+'\n\n精读 **SimuScene**（首发2026-06-02）：[图文双语网页](html/longform/2026-12/simuscene-reader.html) · [研究长文](md/longform/2026-12/simuscene.md) · [每日分析](md/2026-12-26.md)。物理反馈约束完整形状，但内部仿真不是真实隐藏测量。五篇泛读均首发2025+，覆盖逆问题/校准/机器人三粗家族；Zotero月份集合与哈希已核，迁移实验未运行。\n\n'+content)
    print(json.dumps(dict(date=DATE,deep=deep['title'],browse=[p['title'] for p in papers],dedup='passed'),ensure_ascii=False))


if __name__=='__main__':
    main()
