"""Publish six verified papers without fetching browse PDFs."""
from __future__ import annotations
import importlib.util
import json
import re
import urllib.request
from datetime import datetime
from email.utils import parsedate_to_datetime
from pathlib import Path

HERE=Path(__file__).resolve().parent
def module(name,file):
    spec=importlib.util.spec_from_file_location(name,HERE/file)
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
reader=module('reader28','publish_dec28.py')
old=module('bundle27','bundle_dec27.py')
ROOT,WORK,DATE,BASE=reader.ROOT,reader.WORK,reader.DATE,reader.BASE
old.DATE=DATE
save,write,read=old.save,old.write,old.read

def cache(url,name):
    path=WORK/name
    if not path.exists():
        req=urllib.request.Request(url,headers={'User-Agent':'CV-Literature/1.0'})
        with urllib.request.urlopen(req,timeout=60) as res:path.write_bytes(res.read())
    return path

def urls(value):
    if isinstance(value,str):return [value]
    return [x if isinstance(x,str) else x['url'] for x in value]

def metadata(p):
    ident=p['arxiv']
    soup=reader.core.BeautifulSoup(cache('https://arxiv.org/abs/'+ident,ident+'-abs.html').read_text(encoding='utf8'),'html.parser')
    title=soup.select_one('meta[name=citation_title]')['content']
    authors=[x['content'] for x in soup.select('meta[name=citation_author]')]
    history=soup.select_one('.submission-history').get_text(' ',strip=True)
    match=re.search(r'\[v1\]\s*(.*?UTC)',history)
    assert match,(ident,history)
    stamp=parsedate_to_datetime(match.group(1).replace('UTC','+0000'))
    date=stamp.date().isoformat()
    assert date==p['first_public_date'],(ident,date,p['first_public_date'])
    assert '2025-01-01'<=date<=DATE
    p['metadata_verification']=dict(source='https://arxiv.org/abs/'+ident,
        note='title, ordered authors and earliest submission date read from official metadata; draft author lists superseded')
    p.update(title=title,authors=authors,first_public_timestamp=stamp.isoformat(),
        first_public_evidence=history,publication_year=int(date[:4]),publication_month=date[:7],
        publication_month_basis='earliest arXiv public preprint; formal venue date separate',reading_date=DATE,reading_month='2026-12')
    version=p.get('read_version','v1')
    if not version.startswith('v'):version='v'+version.rsplit('v',1)[-1]
    p['read_version']=version
    cache('https://arxiv.org/html/'+ident+version,ident+'-html.html')
    p['sources']=list(dict.fromkeys(urls(p['sources'])))
    return p

def browse_records():
    papers=[]
    for name in ['browse-inverse-missing.json','browse-active-calibration.json','browse-structure-memory.json']:
        data=read(WORK/name)
        for raw in data.get('entries',data.get('papers',[])):
            p=dict(raw.get('payload',raw))
            ident=p.get('arxiv') or p.get('arxiv_id') or p.get('id',p.get('canonical_id','')).replace('arxiv:','')
            if ident=='2507.18921':continue
            p.update(id='arxiv:'+ident,arxiv=ident,role='browse',pdf_downloaded=False,pdf_downloaded_today=False)
            selection=p.get('selection',{})
            p.setdefault('source_domain',selection.get('source_domain',''))
            p.setdefault('method_family',selection.get('method_family',''))
            p.setdefault('selection_reason',selection.get('selection_reason',''))
            p.setdefault('why',p.get('selection_reason',''))
            p['code_status']=p.get('code_status','代码入口如来源所列；未运行且不代表完整实现已审计')
            p['evidence_status']=p.get('evidence_status',selection.get('evidence_status','官方HTML核验；目标迁移未运行'))
            p['aris_workflow']=dict(research_lit='先核源问题/方法/相关工作及原文证据，再分析目标同构缺口',
                idea_creator='后产出隐含前提、反事实和amodal/3D三类idea',effort='balanced',
                experiments_run=False,gpu_started=False,review_status='same-family provisional; novelty unconfirmed')
            if ident=='2601.01075':
                p['paperforge_12']=[
                    '问题重要性：局部观察的动态世界中，长遮挡后仍需保持状态与身份。',
                    '相关不足：固定视频上下文和无结构记忆不能显式搬运离视野内容；静态等变不处理时间运动。',
                    '设计解释：给记忆空间位置及运动通道，把内在运动与自运动分离。',
                    '核心直觉：记住什么和它应移动到哪里是两件事；显式结构让更新可追踪，但从未见的面仍未知。',
                    '输入例：移动相机看被书挡杯子，局部观测编码→空间记忆融合→内部flow→自运动补偿→预测局部视频。',
                    '公式：Eq8融合/变换是状态递推，源MSE监督视频；不能把ν−a泛化成任意SE(3)减法。',
                    '实验：Block World视频MSE和去运动通道比较问时间结构；70上下文与附录50观察口径冲突保留。',
                    '真正结论：源合成视频预测支持结构化记忆，不证明完整三维真背面恢复。',
                    '脆弱前提：变换群、身份、自运动信息和模型支持可靠。',
                    '一周计划：冻结20扫描物体的40帧重放，先真位姿后噪声，同8通道/格数预算。未运行。',
                    '最强反例：历史从未见的背面裂口不同却全部输入一致，记忆不能创造证据。',
                    '后续方向：可撤回错误历史、分开曾见/从未见且保持多解的amodal状态记忆。']
            papers.append(metadata(p))
    assert len(papers)==5 and len({p['arxiv'] for p in papers})==5
    return papers

def deep_record():
    z=read(WORK/'zotero-verified.json');a=z['children'][0]['data']
    pdf=WORK/'download-cache/Axolotl3D-2607.20660v1.pdf'
    assert reader.core.sha(pdf)==reader.core.sha(Path(a['actual_path']))
    return metadata(dict(id='arxiv:2607.20660',arxiv='2607.20660',slug='axolotl3d',role='deep',
        title='Axolotl3D: a Unified Framework for Faithful 3D Shape Completion',authors=['Anita Hu','Maria Shugrina'],
        first_public_date='2026-07-22',read_version='v1',venue='Accepted to ECCV 2026 per author record',venue_date=None,
        venue_note='正式出版月份未独立核实，首发2026-07与阅读2026-12分列',
        source='https://arxiv.org/abs/2607.20660',sources=['https://arxiv.org/abs/2607.20660','https://arxiv.org/html/2607.20660v1','https://research.nvidia.com/labs/sil/projects/axolotl3d'],
        source_domain='不完整多模态观测下的完整三维形状补全',method_family='camera-aware masked multimodal flow conditioning; geometry/image joint tokens',
        why='直接研究完整shape；优先分析输入资格、错误几何条件、跨视角对齐与未观测形状多解。',
        longform=BASE+'/axolotl3d.md',reader=BASE+'/axolotl3d-reader/paper.md',
        reader_html='docs/html/longform/2026-12/axolotl3d-reader.html',reader_source_map=BASE+'/axolotl3d-reader/source_map.json',
        pdf_downloaded=True,pdf_downloaded_today=True,pdf_path=pdf.relative_to(ROOT).as_posix(),pdf_sha256=reader.core.sha(pdf),
        code_status='NVIDIA官方项目已读，仅Paper/Suppl等，无完整公开可运行代码入口；上游VecSetX不是本文开源；未运行',
        evidence_status='32页PDF/官方HTML提取；关键5/6/7/10/13/14/21/22/25页视觉核验；非全文翻译；迁移未运行',
        zotero=dict(status='verified',item_key=z['item']['key'],item_type='preprint',top_level_item_count=1,
            collection='每日精读论文/2026/12',collection_key='DRMRNNWT',date_collection_created=False,
            attachment_key=a['key'],child_pdf_count=1,storage_path=a['actual_path'],download_sha256=a['download_sha256'],storage_sha256=a['sha256'],
            backup_before_import=True,zotero_closed_before_backup=True,backup_path='.work-2026-12-28/zotero-backup/zotero.sqlite',
            backup_sha256=z['backup_sha256'],verification='.work-2026-12-28/zotero-verified.json',import_method=z['method'])))

def deep_research(deep):
    text=(ROOT/deep['reader']).read_text(encoding='utf8')
    sections=re.split(r'(?=^## )',text,flags=re.M)
    sec=lambda n:next(x for x in sections if x.startswith('## '+str(n)+'.'))
    ideas=[]
    for i,chunk in enumerate(re.split(r'(?=^\d\. \*\*)',sec(13),flags=re.M)[1:]):
        ideas.append(dict(title=['相关错点的输入资格','相机偏差与形状误差分离','断腿异常与完整形状多解'][i],
            kind=['implicit-assumption-test','counterfactual-failure','amodal-3d-transfer'][i],
            full_analysis=chunk,status='unrun; novelty unconfirmed',steps=chunk,
            minimal_experiment='20完整扫描实例，两视角/8192点/8候选/50步，同参数/训练/渲染与采集预算。详见full_analysis。',
            positive=['源追错点、门控保护真面','ICP掩盖定位恶化，可靠性仅错相机组改善','未知时保多解，新帧后保真删错'][i],
            negative=['门控误删真细腿','无相机也错，需查点图证据','新帧后仍选四腿，查支持/对应'][i],
            no_signal=['干预点被编码忽略','对称物体变换不可辨','新增帧仍不可见或候选无真形'][i],
            contribution='将输入忠实、坐标一致、隐藏实例可辨识分开检验',
            risk='合成干预不代表真实误差；原代码未公开时仅机制代理',relation_to_source='检验原前提/提出目标改造，非作者已验证结论'))
    paper=dict(deep)
    paper.update(aris_workflow=dict(research_lit='本地/Zotero去重→官方元数据→全文方法/实验/相关工作',idea_creator='后提三个可反证ideas',effort='balanced',experiments_run=False,gpu_started=False,review_status='same-family provisional'),
        research_lit=dict(sources=deep['sources'],related_work=['Hunyuan3D2.1','VecSetX','Amodal3R','ShapeR','ContactGen3D (12-27 background)'],
            distinction='已有联合条件不能再次当新idea；缺口在错误证据、坐标/身份与未知多解。',
            limitation='网页工具无内容响应；原始HTTP与本地资料为主；非穷尽查新。'),
        real_problem_and_gap=sec(1),why_method_needed=sec(1),why_method_may_work=sec(2)+sec(6),
        method='\n'.join(sec(i) for i in range(2,7)),author_contributions_and_evidence=sec(7)+sec(8)+sec(9),
        assumptions_failures_and_boundaries=sec(10)+sec(11),transfer=sec(12),ideas=ideas,
        glossary=sec(14),diagnostic_card=sec(15),
        paperforge_12=[sec(1),sec(1),'设计思路见§1第二段教学解释',sec(2),sec(2)+sec(3)+sec(4),sec(3)+sec(4)+sec(5),sec(7)+sec(8)+sec(9),sec(15),sec(11),sec(11),sec(12),sec(13)])
    return paper

LABELS={'real_problem':'真实问题','specific_gap':'具体缺口','why_method_needed':'为什么需要该方法','why_it_may_work':'为什么可能有效','why_method_may_work':'为什么可能有效',
    'source':'源变量','target':'目标变量','steps':'具体步骤','method':'做法','hypothesis':'假设','minimal_experiment':'最小实验','positive':'阳性解释','negative':'阴性解释',
    'no_signal':'无信号解释','contribution':'贡献','risk':'风险','relation':'与原文关系','status':'证据状态','title':'题目','question':'问题','design':'实验设计',
    'answer':'答案','boundary':'证据边界','location':'原文位置','intuition':'直觉','role':'作用位置','without':'删除后的行为','failure':'失效场景','root':'根因',
    'necessary_conditions':'必要条件','strongest_counterexample':'最强反例','metrics':'评价指标','cost':'成本','input':'具体输入','output':'输出','outputs':'输出',
    'insertion':'插入位置','insert':'插入位置','supervision':'监督来源','loss_supervision':'损失与监督','evidence_boundary':'证据边界','evidence_status':'证据状态',
    'first_why':'第一层为什么','second_why':'第二层为什么','first_root':'第一层根因','second_root':'第二层根因','first':'第一层根因','second':'第二层根因',
    'surface':'表面症状','surface_symptom':'表面症状','root_1':'第一层根因','root_2':'第二层根因','intervention':'方法作用点','action_point':'方法作用点',
    'assumptions':'隐含前提','assumption':'隐含前提','implicit_assumption':'隐含前提','triggers':'失败触发器','trigger':'失败触发器','failure_trigger':'失败触发器',
    'transfer_conditions':'迁移必要条件','transfer_condition':'迁移必要条件','transfer_requirement':'迁移必要条件','falsification':'反证实验','falsifier':'反证实验',
    'source_problem':'源问题','target_gap':'目标缺口','method_action':'作用位置','term':'术语','kind':'类型','matched':'匹配的预算','arms':'对照组','data':'数据',
    'source_domain':'源领域','method_family':'方法家族','selection_reason':'选文原因','recommendation':'推荐依据','concrete_input':'具体输入','causal_chain':'因果链'}

def prose(value):
    if value is None:return '未核明。\n\n'
    if isinstance(value,(str,int,float,bool)):return str(value)+'\n\n'
    if isinstance(value,list):return ''.join(prose(x) for x in value)
    out=''
    for k,v in value.items():
        if k in ['dedup_key','id','arxiv','url'] and isinstance(v,str):continue
        out+='**'+LABELS.get(k,k.replace('_',' '))+'：** '+prose(v)
    return out

def browse_md(p):
    ident=p['arxiv'];title=p['title']
    t=f"\n## 泛读：{p.get('short_name',p.get('title_zh',title))}\n\n**原题：** {title}。首发 **{p['first_public_date']}**；阅读{p['read_version']}。首发月份{p['publication_month']}，正式会议/期刊日期未独立核实。\n\n**源领域：** {p['source_domain']}。**方法家族：** {p['method_family']}。\n\n**为什么选：** {p['why']}\n\n**证据状态：**\n\n"+prose(p['evidence_status'])+'下文目标改造与idea全部未运行，不代表原文已验证amodal效果。\n\n'
    groups=[
        ('真实问题、两层根因与相关工作',['research_lit','real_problem_and_two_roots','two_layer_root_cause']),
        ('原方法、变量与公式',['source_grounded_method','source_pipeline','equations','verified_source_facts']),
        ('实验在回答什么',['source_experiments','experiments_question_design_answer','author_contribution_and_evidence']),
        ('为什么认为能套用到非模态补全',['why_this_mechanism_might_transfer','variable_mapping','source_target_variable_map','transfer','concrete_amodal_adaptation','target_pipeline','causal_chain']),
        ('三任务边界、必要条件和最强反例',['three_task_applicability','necessary_conditions','dangerous_mismatch','most_dangerous_mismatch','strongest_counterexample']),
        ('匹配预算的最小实验',['minimal_experiment']),
        ('三个可执行idea，均未运行',['ideas']),
        ('十二段阅读与术语',['paperforge_12','twelve_part_reading','glossary','terms']),
        ('深层诊断卡',['deep_diagnostic_card','diagnostic_card'])]
    for heading,keys in groups:
        content=''.join(prose(p[k]) for k in keys if k in p)
        if content:t+='### '+heading+'\n\n'+content
    t+='**出处：** '+' · '.join(f'[来源{i+1}]({u})' for i,u in enumerate(p['sources']))+'\n'
    return t

def main():
    papers=browse_records();deep=deep_record();research=deep_research(deep)
    dedup=old.deduplicate([deep]+papers)
    save(WORK/'dedup-checks.json',dedup);save(WORK/'browse-final.json',papers)
    intro='''# 2026-12-28｜1篇精读 + 5篇跨领域泛读

今天精读 **Axolotl3D**（首发2026-07-22，v1），直接研究局部图像/点云条件下的完整三维形状。用被纸盒挡住后腿的玩具马走通射线编码、图像mask、点token、flow生成及VAE解码；分别解释为什么需要这一步、约束来自哪里、错了会怎样传到输出。

- [中文先行图文双语精读](../html/longform/2026-12/axolotl3d-reader.html)
- [独立研究长文](longform/2026-12/axolotl3d.md)
- [双语Markdown](longform/2026-12/axolotl3d-reader/paper.md) · [来源映射](longform/2026-12/axolotl3d-reader/source_map.json) · [提取说明](longform/2026-12/axolotl3d-reader/translation_notes.md)
- [研究与ideas](../../research/aris/2026-12-28.json) · [选文](../../research/selection-log/2026-12-28.json) · [审计](../../research/audit/2026-12-28.json)

## 与你的任务最直接的关系

**完整三维amodal：** 模型直接输出完整shape，图像/相机/点云联合条件值得借鉴；仍需把正确输入忠实与真实背面恢复分开。**可见三维：** 点条件有空间锚，但不是硬保证保住实测；相关错点可带偏全形。**二维完整mask/隐藏外观：** 完整shape可投影成mask候选；本文不生成纹理，不能直接恢复真实隐藏颜色。

## 本次读本的具体改进

先用中文讲透，再逐段配独立英文释义，额外教学解释另列。4处小范围源图就近带读，7组公式/定义含变量、手算与退化；原表用清晰文字表重排。特别核实：Omni六视图遮挡并非各项第一；去点还去融合层；预测深度测试用了GT scale/shift和相机；真实capture含人工选视图/定向、关闭camera条件。PDF自动提取损坏已用实际页面纠正，不把提取故障误报成原论文错误。

**证据限制：** 32页提取，关键页视觉核对，未逐页重刊；实际评估分母、正式出版月份及完整可运行代码入口仍未核明。NVIDIA项目页仅核到论文/补充，代码优先条件此次未满足，因直接关联与可核全文选入并明确记录。没有运行模型/GPU/迁移。

## 归档、年份与多样性

精读已关闭Zotero、备份后导入`每日精读论文/2026/12`；顶层U7M5WRK7，PDF子附件WLDYH7ZH；storage与下载SHA256一致，无日期集合。五篇泛读不下载PDF。六篇都按最早公开v1核验为2026年，会议/期刊时间分列，不拿会议年替代首发年。

五篇围绕五个能力缺口选择：求解目标是否正确、真实遮挡缺失能否辨识、该采什么新证据、风险怎样分配、历史表面如何随运动保存。覆盖逆问题、缺失统计、主动同化、风险校准、等变状态记忆至少四个粗家族；前三个统计方向有交集，FloWM与昨日LOMM均涉记忆但运动结构不同。今天未覆盖接触物理与组合图，继续周内轮换，不声称领域穷尽。

## 泛读总览

| 工作 | 首发 | 源机制 | 具体目标缺口 |
|---|---|---|---|
| Neural Posterior Inference by Bayesian-Informed Losses | 2026-12-15 | 显式贝叶斯目标训练摊销求解器 | 网络可快速求错目标；局部协方差非多峰后验 |
| Selecting among Missingness Models… | 2026-08-10 | 可区分性→观测似然→敏感性 | 可见拟合无法选真隐藏外推 |
| AQD-IDA | 2026-09-04 | 集合信息量选目标/阈值 | 有限新观测预算避免重复或无效查询 |
| ReCIRC | 2026-09-29 | 条件风险曲线反演+独立CRC | 平均合格仍可能细部件组漏检 |
| FloWM | 2026-01-03 | 空间/运动结构记忆 | 将曾见表面与从未见先验分开 |

'''
    write('docs/md/'+DATE+'.md',intro+'\n'.join(browse_md(p) for p in papers))
    reader.shell.daily_html(ROOT/'docs/md'/f'{DATE}.md',ROOT/'docs/html'/f'{DATE}.html')
    day=ROOT/'docs/html'/f'{DATE}.html'
    write(day,day.read_text(encoding='utf8').replace('2026-12-24 CV文献更新',DATE+' CV文献更新').replace('2026-12/agt-reader/paper.md','2026-12/axolotl3d-reader/paper.md').replace('../md/2026-12-24.md','../md/'+DATE+'.md'))
    save('data/daily_deep_read.json',dict(date=DATE,paper=deep))
    save('data/daily_browse_notes.json',dict(date=DATE,papers=papers))
    save('data/latest_papers.json',dict(date=DATE,count=6,deep_reads=[deep],browse=papers))
    save('data/daily_paper_notes.json',dict(date=DATE,deep=research,browse=papers))
    save('data/daily_longform_essays.json',dict(date=DATE,essays=[dict(slug=deep['slug'],title=deep['title'],path=deep['longform'],reader=deep['reader'],html=deep['reader_html'])]))
    month=read('data/monthly_deep_reads/2026-12.json')
    month['deep_reads']=[x for x in month['deep_reads'] if x.get('date')!=DATE]+[dict(date=DATE,id=deep['id'],title=deep['title'],slug=deep['slug'],original_source=deep['source'],first_public_date=deep['first_public_date'],publication_year=2026,publication_month='2026-07',reading_month='2026-12',path=deep['longform'],reader=deep['reader'],html=deep['reader_html'])]
    save('data/monthly_deep_reads/2026-12.json',month)
    feed=read('data/feed_history.json')
    feed['days']=[x for x in feed['days'] if x['date']!=DATE]+[dict(date=DATE,deep_read=[deep['id']],browse=[p['id'] for p in papers],deep_count=1,browse_count=5,markdown='docs/md/'+DATE+'.md',html='docs/html/'+DATE+'.html',aris='research/aris/'+DATE+'.json',selection_log='research/selection-log/'+DATE+'.json',status='source-grounded; transfers unrun')]
    feed['updated_at']=DATE;save('data/feed_history.json',feed)
    save('research/aris/'+DATE+'.json',dict(date=DATE,effort='balanced',experiments_run=False,gpu_started=False,papers=[research]+papers))
    save('research/selection-log/'+DATE+'.json',dict(date=DATE,deep=deep,browse=papers,dedup=dedup,
        target_gaps=['输入资格和真实隐藏恢复分离','结构遮挡机制识别','主动新增证据','难组风险','运动记忆与来源'],
        year_policy='六篇最早公开v1均2026；逐篇官方submission history已核；venue月份另列。',
        diversity='5机制，至少4粗方法家族；统计方向重叠及与昨日记忆主题交集已说明。',
        rejected=[dict(arxiv='2507.18921',reason='HQ-SMem同日候选，仅背景；选择运动结构更不同的FloWM'),dict(name='GENA3D/NOVA3R/RelaxFlow',reason='既往选文重复，不占本日名额')],
        selection_gaps=['精读未核到公开可运行代码入口，优先条件未满足但直接相关与全文证据充分','官方精读/泛读正式出版月份部分未核','目标迁移均未运行','非穷尽新颖性确认','接触物理/组合图今天未覆盖']))
    artifacts=[x for x in WORK.glob('*.html')]+[WORK/'download-cache/Axolotl3D-2607.20660v1.pdf']
    save('research/source-manifest/'+DATE+'.json',dict(date=DATE,sources=list(dict.fromkeys(u for p in [deep]+papers for u in p['sources'])),
        cached_artifacts=[dict(path=x.relative_to(ROOT).as_posix(),bytes=x.stat().st_size,sha256=reader.core.sha(x)) for x in artifacts],
        browse_pdf_downloads=0,retrieval='official primary HTTP and local/Zotero; web tool returned no content',
        discarded_guess=dict(url='https://axolotl-3d.github.io/',result='404; guessed URL discarded; official NVIDIA project used'),
        cache_note='全文缓存只在本机；发布来源/哈希/独立教学分析，非第三方全文镜像'))
    audit_path='research/audit/'+DATE+'.json';prior=read(audit_path) if (ROOT/audit_path).exists() else {}
    audit=dict(date=DATE,status='prepared; acceptance pending',deep_count=1,browse_count=5,year_gate='all earliest v1 dates 2026 verified',
        zotero=deep['zotero'],reader=dict(path=deep['reader'],html=deep['reader_html'],source_map=deep['reader_source_map'],statistics=read(WORK/'reader-stats.json')),
        transfer_experiments_run=0,gpu_started=False,browse_pdf_downloads=0,dedup=dedup,
        source_manifest='research/source-manifest/'+DATE+'.json',source_limits=read('research/selection-log/'+DATE+'.json')['selection_gaps'],
        revision_scope='only new 2026-12-28 Axolotl3D reader and independent research longform; no historical rewrite',
        visual_acceptance=prior.get('visual_acceptance',dict(status='pending')),remote_push=prior.get('remote_push','pending'),remote='https://github.com/coolyoji/commen.git')
    for k in ['static_acceptance','quality_corrections','publication']:
        if k in prior:audit[k]=prior[k]
    save(audit_path,audit)
    index=ROOT/'docs/index.html';s=index.read_text(encoding='utf8')
    if '<h2>'+DATE+'</h2>' not in s:
        section='<section><h2>2026-12-28</h2><p>精读 <strong>Axolotl3D</strong>（首发2026-07-22）：<a href="html/longform/2026-12/axolotl3d-reader.html">中文先行图文双语精读</a> · <a href="md/longform/2026-12/axolotl3d.md">研究长文</a>。以遮挡玩具马走通多模态条件，分开输入忠实与真实背面恢复。Zotero月份集合/PDF哈希已核；完整公开代码未核到。</p><p>五篇2026跨领域泛读：贝叶斯求解、缺失机制、主动查询、风险校准、运动记忆。<a href="html/2026-12-28.html">每日页</a> · <a href="../research/aris/2026-12-28.json">研究记录</a> · <a href="../research/audit/2026-12-28.json">审计</a>。迁移均未运行。</p></section>'
        pos=s.find('>',s.find('<body'))+1;write(index,s[:pos]+section+s[pos:])
    lit=ROOT/'docs/literature.md';s=lit.read_text(encoding='utf8')
    if '## '+DATE not in s:write(lit,'## '+DATE+'\n\n精读 **Axolotl3D**（首发2026-07-22）：[双语精读](html/longform/2026-12/axolotl3d-reader.html) · [研究长文](md/longform/2026-12/axolotl3d.md) · [每日页](md/2026-12-28.md)。图像/相机/可见性/点云条件共同约束完整shape，输入忠实不等于隐藏真形。五篇2026泛读覆盖求解、缺失、采证、校准与运动记忆；Zotero已核，目标实验未运行。\n\n'+s)
    month_index=ROOT/'docs/md/longform/2026-12/index.md';s=month_index.read_text(encoding='utf8')
    if '(axolotl3d.md)' not in s:
        write(month_index,s.rstrip()+'\n- [Axolotl3D: a Unified Framework for Faithful 3D Shape Completion](axolotl3d.md)｜阅读2026-12-28，首发2026-07-22 · [中文先行图文双语精读](../../../html/longform/2026-12/axolotl3d-reader.html)；完整形状条件补全，明确错误几何、跨视角与隐藏真值边界。\n')
    print(json.dumps(dict(date=DATE,deep=deep['title'],browse=[p['title'] for p in papers],dedup='passed'),ensure_ascii=False))

if __name__=='__main__':main()
