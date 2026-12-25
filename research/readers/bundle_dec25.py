"""Build the day's evidence and transfer analysis without downloading browse PDFs."""
from __future__ import annotations

import importlib.util
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('reader25', HERE / 'publish_dec25.py')
r = importlib.util.module_from_spec(spec)
spec.loader.exec_module(r)
ROOT, WORK, DATE = r.ROOT, r.WORK, r.DATE


def idea(title, kind, steps, hypothesis, test, positive, negative, null, contribution, risk, relation):
    return dict(title=title, kind=kind, steps=steps, hypothesis=hypothesis, minimal_experiment=test,
                positive=positive, negative=negative, no_signal=null, contribution=contribution,
                risk=risk, relation_to_source=relation, evidence_status='未运行研究假设；新颖性尚未建立')


def common(ident, title, authors, first, version, domain, family):
    return dict(id=ident, arxiv=ident, title=title, authors=authors, first_public_date=first,
                publication_year=int(first[:4]), publication_month=first[:7], publication_month_basis='first public preprint',
                venue=None, venue_date=None, venue_note='未独立核实正式会议/期刊日期，不以会年代替首发日期',
                read_version=version, reading_date=DATE, source_domain=domain, family=family,
                sources=[f'https://arxiv.org/abs/{ident}', f'https://arxiv.org/html/{ident}{version}'],
                pdf_downloaded=False, evidence_status='官方HTML方法/实验/局限已读；目标迁移未运行',
                provenance=dict(dedup='ID与标题搜索仓库data、selection-log及本地Zotero索引，无既有阅读匹配',
                                pdf_downloaded=False, gpu_started=False, experiments_run=False))


def pinn():
    p = r.read(WORK / 'pinnverse-browse.json')
    p.update(source_domain='微分方程参数反演', read_version='official HTML retrieved 2026-12-25',
             selection_reason='目标缺口不是缺少另一个生成器，而是可见数据拟合与有效约束被固定loss权重互相牺牲。借用约束优化路径，先检验约束可行是否真的接近隐藏真值。',
             priority='有条件试验', priority_basis='有独立有效物理/空域约束时优先；一般2D外观/未知拓扑不直接适用。',
             pdf_downloaded=False, venue_note='首发2025-04；正式发表月份未核，不用会年包装',
             evidence_status='官方HTML方法/结果已读；未运行源代码；三任务迁移为研究假设')
    p['transfer']['variable_mapping'] = '源坐标与观测u→相机射线/可见深度；未知物理参数eta→关节/尺寸或隐式形状参数；PDE/边初条件→经独立验证的空域、接触、投影约束。只能迁移优化结构，不能把任意形状先验冒充已知物理定律。'
    p['transfer']['pipeline_example'] = '椅子被桌子挡住：RGB-D+位姿→基础SDF与多背撑候选→只在真实深度/空域上定义数据与约束→联合更新形状参数和乘子→输出保留来源的可行候选集。没有背面扫描就不对隐藏区伪造逐点真值；推理若做拟合，明示额外迭代预算。'
    p['transfer']['most_dangerous_mismatch'] = '源论文已知微分方程，而一般物体的接触/对称/拓扑可能本就未知；把错误先验当硬可行性条件，会排除真解。'
    p['ideas'] = [
        idea('可行不等于真实：同前视不同背撑', 'implicit-assumption-test', '建立相同可见椅面而不同隐藏背撑的CAD对，计算数据残差、约束违反和隐藏扫描误差。', 'MDMM改善可行性但不能单靠同一可见证据识别背撑。', '同骨干/数据/步数/候选数，固定权重、MDMM、删除空域约束三组；报可见深度、隐藏Chamfer、违反率和时长。', '只在有辨别力约束的样例中隐藏误差随违反率一起下降。', '违反率更低但隐藏误差无改善，拒绝把可行性叫恢复。', '真形状不在候选集或无扫描，不能判断恢复。', '拆开优化失败与信息不足。', 'CAD对可能有渲染泄漏。', '检验源优化机制外推为amodal恢复时的隐含前提。'),
        idea('错误接触先验的反事实压力测试', 'counterfactual-failure', '保留图像与深度，注入错地面高度或错重力方向；比较输出对真实可见证据的违背。', '强制错约束会比软损失更系统性排除真形状。', '匹配每组梯度步、乘子更新和参数；扫先验误差，记录空域冲突、真解排除率与收敛。', '可定位先验误差触发可见证据崩坏的阈值，支持先验可撤回设计。', '只有损失变小、真实几何更差，说明优化目标错误。', '注入误差未影响活跃约束时，压力测试无判别力。', '给约束来源和有效域做审计。', '错误可能强到所有模型皆失败。', '不是源论文实验证明，而是其硬约束迁移的反证。'),
        idea('来源分离的三维约束融合', 'amodal-3d-transfer', '为表面标真实测量/多视图验证/先验/未知，只对前两类加数据监督；乘子只管理经核实的约束。', '避免生成先验自我监督可减少错误背面自强化。', '同一RGB-D序列与独立扫描，直接MDMM、来源分离、去来源标签三组；报已见/未见误差、校准与内存。', '隐藏误差/校准改善而可见误差不增。', '外观指标涨但扫描几何未变。', '所有帧都不区分隐藏候选或来源标签太噪。', '把优化权重问题提升为证据资格问题。', '标签错会造成有效证据被排除。', '将源方法接入3D状态估计，非作者贡献。')]
    p['paperforge'] = [
        '问题/重要性：从稀疏有噪时间/空间观测估计动力学参数；误差直接影响科学解释。',
        '不足：固定PINN损失权重依赖尺度，数据拟合与物理残差的非凸权衡难以手调。',
        '作者路径重建（解释）：既然物理应成立，就不该允许模型仅为降数据误差任意违背物理；将物理改为约束。',
        '核心直觉：数据项负责解释测量，约束负责保持可行；乘子更新随违反程度改变作用力，而不是固定拍一个权重。可行仍不等于参数可识别。',
        '真实类型输入：带噪动力学采样→神经解u和参数eta→自动微分方程残差/初边条件→乘子和网络联合更新→参数估计。',
        '公式：min Ldata s.t. Lde=Lic=Lbc=0是源重构；MDMM用增广乘子处理。约束残差、参数界与数据项单位须明示。',
        '问题→实验→答案：源文用反应ODE、FitzHugh–Nagumo、Fisher–KPP、Burgers对照PINN/Nelder–Mead，检验噪声/初始化下参数估计；不是物体补全实验。',
        '真正结论：在这些已知方程的反演任务中约束处理有价值；不证明任意视觉先验都是正确硬约束。',
        '脆弱前提：控制方程/初边条件/参数界正确且有识别力，非任意场景都满足。',
        '一周最小复现：CPU上小ODE固定噪声和初始化，复核固定权重与乘子法的残差-参数误差；目标3D仅做小CAD诊断，不重训大模型。',
        '最强反例：不同参数或背撑满足相同观测与约束；再完美优化也不唯一。',
        '非增量方向：让约束本身带来源、有效域与可撤销性，在新观测抵触时修订约束而非只继续优化形状。']
    p['terms'] = [dict(term='MDMM', intuition='动态调节约束作用的乘子方法，不是一个新视觉骨干', root='固定权重尺度/非凸权衡', role='优化网络、未知参数和乘子', deletion='退回固定罚项', failure='错误约束或不可行噪声目标'), dict(term='identifiability', intuition='同一观测能否唯一决定参数/形状', root='多解', role='限制可宣称的结论，不是可加loss修复一切', deletion='把可行当真实', failure='同观测多背撑')]
    p['diagnostic_card'] = dict(surface='拟合噪声但物理残差大，或约束小却参数错', root_1=p['source_problem']['root_1'], root_2=p['source_problem']['root_2'], intervention='约束重构与动态乘子优化', assumption='方程/先验正确且约束可满足', trigger='错物理、尺度失配、不可识别', transfer_conditions='可验证约束+来源分离+独立几何真值', falsification='同观测不同真值及错先验干预', evidence_boundary='ODE/PDE证据，不是3D成功证据')
    return p


def vin():
    p = common('2505.06219', 'VIN-NBV: A View Introspection Network for Next-Best-View Selection',
               ['Noah Frahm','Dongxu Zhao','Andrea Dunn Beltran','Ron Alterovitz','Jan-Michael Frahm','Junier Oliva','Roni Sengupta'],
               '2025-05-09', 'v3', '机器人主动三维采集', 'active sensing / learned acquisition utility')
    p.update(version_date='2025-08-25', selection_reason='目标缺口是合理补全无法确认真背面；找能主动取得区别候选的新观测，而不是再加生成先验。源方法把覆盖代理改为预测重建误差下降。',
             priority='高优先试验', priority_basis='有可移动相机和独立扫描时可直接检验采集效益；固定单图不能移植成新增信息。')
    p['source_problem'] = dict(real_problem='有限拍摄数/移动时间下重建复杂物体。', surface='覆盖看起来增加，栅栏后墙面或细结构仍有洞。',
        root_1='覆盖统计看重看过多少区域，忽略已有区域的视角条件、复杂度与深度不确定性。', root_2='采集目标用覆盖代理替代几何误差下降，代理奖励与最终Chamfer不一致；真值几何在线不可用。',
        why_method_needed='要离线学习可从当前重建估计的误差下降，而非在线偷看真值。', why_may_work='法线方差/可见次数/投影空洞描述潜在采集价值，以离线相对Chamfer改进训练，在线排序并真正移动相机。')
    p['method'] = dict(pipeline=[
        '已采RGB-D+位姿→反投影当前点云→计算法线/可见次数/深度；它只含当前证据，不知道所有隐藏面。',
        '候选位姿→把当前点云特征投影成512×512×5格→池化到256×256并加局部方差及投影包围域内empty比例→VIN编码/排序头。empty是无当前点投影，不等于真实空域。',
        '离线：对候选实际加入一帧、对独立完整GT算RRI→CORAL ordinal训练；在线：VIN只用当前重建/位姿预测候选RRI。',
        '贪心选最高分可达候选→真实采RGB-D→更新重建→按采集/路径预算重复；打分本身没有新增观测。'],
        equation=dict(source='§3.2 Eq.(2)', formula='RRI(q)=(CD(R_base,R_GT)-CD(R_base+q,R_GT))/CD(R_base,R_GT)',
                      behavior='离线监督的相对改进，原式未写epsilon。分母趋零需实现约定，不能悄悄补成作者原式；只保证相同度量/尺度下相对性。'),
        teaching_example='教学例：当前CD=10，加入视角A为7、B为9，监督RRI分别0.3、0.1。在线不知7和9，只预测排序，拍到A后才有新证据；若透明材质让A深度错，预测0.3也不会变真。',
        training='CORAL序数学习；4层encoder/3层MLP，hidden256；源配置60epochs、4张A6000约24h，不是本地运行。',
        deletion='去几何复杂度只保留coverage可能忽略二次取证；去真实采集只留下预测，不能称消除遮挡；删除空洞特征不是删除整个重建器。')
    p['evidence'] = dict(author_contribution='VIN预测候选相对重建改进，接入简单greedy NBV；不要求当前场景完整先验。',
        question_design_answer=[
            '问题：效用目标是否比覆盖更对题？同greedy策略比较VIN-NBV与Cov-NBV，源图展示前期重建改进；这里不把摘要约30%当通用提升。',
            '问题：是否所有类别均最佳？Table2，20次总采集后dinosaurs的GenNBV CD0.03优于VIN0.04，animals VIN0.08优于GenNBV0.16；类别、采集数与CD尺度必须保留。',
            '问题：真实传感器是否已验证？§5明确使用noise-free GT depth且未真实世界评估。源文允许用单目深度替代的接口不等于已证明替代后相同性能。'],
        controls='对采集数与移动时间分别比较；源附录说明GenNBV缩放houses需尺度换算，house27因无点云/比例缺失剔除。碰撞只相对当前重建做直线路径约束，不保证未见障碍安全。',
        boundary='读取v3，修订2025-08-25；不含此前误传的OCID实验，不主张其存在。未下载PDF、未本地复现。')
    p['transfer'] = dict(why='隐藏区多解靠先验无法判真；主动观测能提供真信息，且源变量与目标采集预算/候选位姿同构。',
        variable_mapping='源当前点云Rbase→可见表面与多候选amodal状态；候选相机q→能否见到争议背撑的位姿；源RRI→可见扫描误差下降与隐藏候选区分效用。',
        concrete_pipeline='柜前椅子两帧RGB-D→重建可见面并保留有/无背撑候选→在VIN候选特征中加入“候选之间的预期投影差异”与证据标签→以离线完整扫描构造效用监督→选视角后真实拍摄→用新深度删去不符候选。输出更新几何+候选集合，不把预测的新图当测量。',
        losses_and_supervision='保留源CORAL排序/分级监督，但目标标签兼顾新可见深度质量与争议隐藏区区分；完整扫描仅离线造标签/评测。感知成本=每步候选投影与真实移动/采集。',
        necessary_conditions='可移动相机、标定/身份可靠、训练效用与部署传感器/重建器接近，至少一个可达视角能区分候选。',
        dangerous_mismatch='源noise-free depth与目标噪深度/反光透明；全局CD下降可能只优化大平面，忽略小背撑和真实隐藏拓扑。',
        three_tasks=dict(amodal_2d='新视角揭示区域后可回投原图更新完整mask；必须可建立对应。固定单图无直接新增证据。', visible_3d='最直接：重采低质量表面，使用传感器而非生成RGB。', complete_3d='只能减少可被新视角看见的歧义；永远不可见内腔仍不识别。'),
        counterexample='所有可达位姿都看不到椅背内部横撑，候选输出差异再大也选不到有用观测；或镜面让高预测效用视角深度全错。',
        minimal_experiment=dict(groups=['直接VIN-RRI','目标争议区效用改造','移除候选分歧但等参数'], matched='同真实相机数、位姿候选、路径长度、重建器、训练对象与参数/时长；另报效用评分成本',
            metrics=['已见表面CD','未见表面独立扫描误差','真候选覆盖/校准','路径/拍摄失败与延迟'], positive='同预算隐藏误差下降且不牺牲可见面。', negative='全局CD改善但背撑判断不变，目标代理错配。', no_signal='候选位姿都不能见争议区或对应失效。'))
    p['ideas'] = [
        idea('RRI预测能跨传感器噪声吗？','implicit-assumption-test','固定物体/轨迹，给深度加入量化、空洞及姿态误差，测候选排序与真实收益。','noise-free监督可能学到传感器不成立的效用。','同候选预算比较原VIN、噪声适配、去几何特征；扫描真值只评测。','真实排序和重建提升一起保持。','预测高分但实际深度失效。','所有视角收益相近使排名无判别。','确定效用训练可迁移域。','噪声模拟过简。','压力测试源v3明确局限。'),
        idea('大平面捷径反事实','counterfactual-failure','交换场景中大墙面积，保持争议细杆/背撑与可见证据不变，比较选视角。','全局CD效用会被大面支配。','匹配移动/拍摄预算，比较全局RRI、争议区域效用、去争议标记。','小隐藏结构更准且可见质量不退。','只改善大平面。','无遮挡争议区或细结构GT不可靠。','暴露评价指标盲区。','区域权重可能人为偏向测试集。','改进源目标而非宣称其不工作。'),
        idea('能推翻候选的下一视角','amodal-3d-transfer','由多形状候选渲染位姿分歧并只用作效用提示；拍后以真深度反证。','选择区分候选的观测比选择好看补全更能解决amodal多解。','直接VIN、分歧VIN、去真实新观测三组，匹配候选和总预算。','真候选保留与扫描误差同时改善。','候选均错但系统更自信。','全部可达视角观测相同。','连接候选生成与可证伪主动感知。','渲染差异不等于真实传感器可见差异。','扩展源主动采集，不是作者amodal结果。')]
    p['paperforge'] = [
        '问题：少拍/少移动也获得高质量3D，尤其自遮挡复杂结构。','不足：覆盖奖励不等于几何质量，GT质量在线不可计算。',
        '作者思路（解释）：离线可以知道加某帧后的真收益，在线学习预测这个收益，再用简单贪心。','直觉：不要只问哪里没看过，问哪里再看一次会减少重建误差。打分不是观测，移动后才有证据。',
        'pipeline：RGB-D/位姿→点云/法线/计数→候选投影特征→VIN排序→实际采集→融合循环。','公式：RRI=误差下降/原误差，监督只离线可算；CD≈0时源式的退化需实现说明。',
        '实验：同greedy比coverage回答效用；20captures跨类别回答泛化但dinosaurs非最佳；真实噪深度尚未回答。','结论：学习重建效用可优于覆盖代理，不是所有类别/传感器普适最优。',
        '脆弱前提：当前几何和训练收益能预测真实可达视角的收益。','一周：用已有小RGB-D序列与全扫描离线重放，固定候选/拍摄数测试排序，不重训4GPU源规模。',
        '最强反例：任何可达位姿都看不到不同背撑，或深度器对所有候选失效。','后续：把下一视角从最小化平均重建误差改为能否反证某个隐藏拓扑假设。']
    p['terms'] = [dict(term='RRI', intuition='新增一帧后误差能降几成', root='coverage目标代理错配', role='离线标签/在线预测评分', deletion='退回coverage', failure='分母近零或换重建器'), dict(term='CORAL', intuition='把有序效用档位作为有序分类学习', root='效用排序需要序关系', role='训练排序头，不是置信覆盖保证', deletion='换回归须重新匹配训练', failure='标签噪声/区间设置失配'), dict(term='F_empty', intuition='当前点云投影包围域里的空像素比例', root='局部覆盖缺口', role='特征而非自由空间真值', deletion='网络需隐式学coverage', failure='空投影被误读为真实无物体')]
    p['diagnostic_card'] = dict(surface='覆盖涨但有洞', root_1=p['source_problem']['root_1'], root_2=p['source_problem']['root_2'], intervention='用预测RRI替代覆盖评分并真实采集', assumption='当前几何/传感器收益可预测', trigger='噪深度、不可达、隐藏障碍、无可区分视角', transfer_conditions=p['transfer']['necessary_conditions'], falsification='噪声切换+大平面捷径+同观测背撑对', evidence_boundary=p['evidence']['boundary'])
    return p


def mmg():
    p = common('2509.03410','Markov Missing Graph: A Graphical Approach for Missing Data Imputation',['Yanjiao Yang','Yen-Chi Chen'],
               '2025-09-03','v1','统计缺失数据插补','graphical missing-data identification / donor conditional transport')
    p.update(selection_reason='目标缺口是遮挡并非随机缺失：物体结构影响哪里会被挡。寻找能明确写出缺失条件分布如何从观测者借来的统计假设，而非把随机mask训练当真实遮挡。', priority='有条件试验', priority_basis='部件级变量/图结构及可用donor明确时可试；真实MNAR遮挡下PAI很可能失败。')
    p['source_problem'] = dict(real_problem='高维多缺失模式下，利用图的局部条件结构高效插补，而非每种模式独立拟合庞大模型。',
        surface='缺失模式多，完整样本少，整体插补模型难估。', root_1='每种缺失模式都可能要求不同条件分布，直接按模式估计数据稀疏。',
        root_2='缺失值本来不可观测，缺失机制与数值可能相关；必须依赖图分解与识别假设，不能只靠插补误差验证不可观测条件。',
        why_method_needed='将缺失变量分成图连接分量，只条件于其观测邻边界，复用可观测donor。', why_may_work='若图Markov与PAI成立，每个小组件的条件模型更易估计，IRM风险可由donor数据估。')
    p['method'] = dict(pipeline=[
        '观测数据+缺失模式+给定/估计无向图→找缺失节点诱导子图的连通分量→每个组件只保留相邻观测节点作条件边界。',
        'PAI识别假设→把缺失组件给定边界的条件分布映射为组件与边界均观测的donor条件分布→这一步是可识别性前提，不是任意MNAR的推论。',
        'IRM经验风险→在合资格donor拟合Gaussian/Ising/mixture条件模型→各组件采样插补→多重插补后做下游统计。',
        '图若从complete cases估计，源图学习正当性依赖MCAR与图条件；不满足时真实缺失模型不能由观测数据一般性判定。'],
        equation='结构示意（非逐字原式）：missing-component conditional ≈ donor conditional given observed neighbor boundary；等号需要PAI，不是由数据自动保证。',
        deletion='去图分解则高维条件模型/模式数膨胀；去PAI只能失去识别依据，不能宣称还在估同一真实分布；去多样本只剩点插补，不能表达多解。')
    p['evidence'] = dict(author_contribution='用Markov missing graph、PAI与IRM把模式插补分成组件级条件估计；给出模型形式、仿真与医疗数据下游推断。',
        question_design_answer=[
            '仿真：100次试验、每次n=2000、20次插补，比较MCAR及MAR设置；MAR表现是所测情形的经验稳健性，不是所有MNAR识别定理。',
            'NACC：27070人、351缺失模式、5739 complete cases，归成84建模模式，500次bootstrap；结果侧重中位数/回归效率，不是不可观测像素真值。',
            '图与donor选择降低复杂度，但在真实缺失机制未知时无法独立验证所有PAI条件。'],
        code='作者给出 https://github.com/yjyang00/mmg ，本地未运行。', boundary='没有图像/三维amodal实验；实际缺失值无全真值，不能把下游稳定当隐藏形状恢复。')
    p['transfer'] = dict(why='源缺失组件与目标遮挡部件都有“只见部分变量，须从相邻证据恢复分布”的结构；价值在明确donor可交换/可运输前提，而非直接搬统计表格到像素。',
        variable_mapping='源节点=临床变量→目标部件存在/关节/局部形状特征；缺失组件→遮挡部件簇；观测邻边界→可见相邻关节/轮廓；donor→同类且相应部件被真实看见的训练实例。',
        concrete_pipeline='柜子挡椅背：可见椅座/腿RGB-D→部件图，缺失背撑为组件→条件于可见座宽/关节与相机/遮挡物变量检索donor→条件生成多个背撑特征→3D解码器→按可见深度/空域筛选，再投影完整2Dmask。新增遮挡物变量是目标改造，不声称源PAI自动成立。',
        losses_and_supervision='donor条件似然/IRM风险，加已观测部件重建与投影/空域一致；完整扫描仅训练/校准与独立评测。检索索引、部件图与多候选解码增加内存/时间。',
        necessary_conditions='部件对应稳定、图分隔有效、donor覆盖目标条件且没有选择偏差或已建模偏差。',
        dangerous_mismatch='现实遮挡由几何、摆放、类别和隐藏结构共同决定；可见donor的条件分布未必等于隐藏对象，即结构相关MNAR。',
        three_tasks=dict(amodal_2d='可用部件存在/轮廓潜变量再渲染mask；隐藏纹理不能从部件存在推得。', visible_3d='可帮组织缺失部件，不应替换已有深度测量。', complete_3d='需扫描训练与部件到几何解码；图条件分布只给候选，不证明该实例背撑。'),
        counterexample='有横撑的椅子更常靠柜放置而被遮挡，无横撑更常完整可见；同座宽donor大多无横撑，模型系统性补错。',
        minimal_experiment=dict(groups=['直接源部件donor条件模型','加入遮挡生成/相机变量的目标改造','删去图邻边界/替换同容量全条件模型'],
            matched='同部件标签、训练对象、参数、检索候选数、可见视角与计算预算；同时测随机缺失与真实相关遮挡。', metrics=['组件条件似然/校准','隐藏mask/扫描误差','真实与随机遮挡性能差','donor覆盖'],
            positive='只在donor可运输条件成立时提高，且真实遮挡适配有效。', negative='MCAR涨但真实遮挡隐藏错误更大，反证直接运输。', no_signal='部件识别错或donor无支持，不能归因图插补。'))
    p['ideas'] = [
        idea('PAI在遮挡选择下能否成立？','implicit-assumption-test','构造同可见座宽、不同背撑且摆放相关的椅子集，记录哪些部件会被看到。','忽略遮挡机制的donor条件运输有选择偏差。','同标签预算，随机缺失/相关缺失、直接donor/加遮挡变量/删图三组。','条件校准在正确分层后恢复。','随机mask有效而真实遮挡失效。','条件支持不重叠无可识别样本。','把缺失机制当研究对象。','分层后样本稀疏。','检验PAI目标适用性。'),
        idea('只换遮挡物、不换物体','counterfactual-failure','固定椅子与相机，以不同遮挡物只改变可见模式，保留同一完整扫描。','若输出跟遮挡物类别走而非物体证据，说明选择偏差。','匹配遮挡面积、部件图与计算，测候选漂移/隐藏误差。','能量化不该随遮挡物变化的结构稳定性。','背撑随遮挡类别系统性切换。','遮挡物实际改变了有辨别力可见部件，不能作纯干预。','分离证据变化与选择捷径。','图像编辑有伪影。','反证源donor假设直接搬运。'),
        idea('图组件的3D多解与新视角验证','amodal-3d-transfer','对每个隐藏部件组件保留多个条件候选；只用新RGB-D验证，不能把生成结果回填为donor真值。','组件级候选比点插补更能保持隐藏拓扑不确定性。','同候选总数/参数/拍摄数，直接MMG解码、来源分离、去多样性。','真扫描覆盖改善且新证据可撤回错候选。','候选多却都来自错误donor模态。','新帧没见组件。','将统计插补转成可证伪amodal候选。','跨组件相关被分解忽略。','扩展源图插补而非声称原文已做3D。')]
    p['paperforge'] = ['问题：多缺失模式下的可识别与高效插补。','不足：逐模式全维建模数据稀疏，常规插补不自动解决MNAR。','作者思路（解释）：先用图的条件独立拆小，再明确哪些观测donor能代表缺失者。','直觉：缺一组变量时不一定需要条件于全部变量，但借来的局部分布必须有运输理由。','输入例：NACC多缺失变量→图缺失组件/观测邻居→donor条件拟合→20份插补→下游估计。','公式：条件分解来自Markov性质；donor等价来自PAI；IRM估计风险，三者不能互相代替。','实验：仿真看估计/插补表现；医疗数据看下游效率，均不等于真实隐藏形状。','结论：给定假设下图组件模型有统计/计算优势。','脆弱前提：donor选择不改变相应条件分布，图对真实机制合适。','一周：有真完整部件的CAD表格造MCAR与摆放相关遮挡，固定图检验PAI偏差。','反例：有横撑者更常被柜子挡，无横撑donor占优。','后续：联合识别遮挡选择机制与部件图，并在无支持时拒绝唯一插补。']
    p['terms'] = [dict(term='PAI', intuition='缺失者的局部条件分布可借特定观测donor', root='不可观测分布识别', role='识别前提，不是loss', deletion='条件分布不可由观测直接识别', failure='结构相关遮挡选择'), dict(term='Markov boundary', intuition='图里隔开组件和其余节点的观测邻居', root='高维条件模型稀疏', role='表示/条件集', deletion='需更大条件集', failure='图错或隐藏共同原因'), dict(term='IRM', intuition='按识别关系拟合组件风险', root='如何从donor估计模型', role='训练而非因果保证', deletion='需其他估计法', failure='donor支持不足或PAI错')]
    p['diagnostic_card'] = dict(surface='插补稳定但隐藏部件错', root_1='donor条件不代表缺失对象', root_2='结构相关MNAR+图/识别假设错配', intervention='组件分解、PAI、IRM', assumption=p['transfer']['necessary_conditions'], trigger='摆放相关遮挡与无donor支持', transfer_conditions='明确部件对应及选择机制、真实遮挡评测', falsification=p['transfer']['counterexample'], evidence_boundary=p['evidence']['boundary'])
    return p


def spectral():
    p=common('2509.14887','Learning Graph from Smooth Signals under Partial Observation: A Robustness Analysis',['Hoang-Son Nguyen','Hoi-To Wai'],
             '2025-09-18','v1','图信号处理与优化分析','spectral smoothness / robustness of partially observed graph learning')
    p.update(selection_reason='目标缺口是无法判断何时简单可见关系图已经足够、何时必须显式建隐藏节点。源文给部分观测下可见子图目标的稳健条件，是基线和失败诊断，不是新的完整形状生成器。',
             priority='仅供启发', priority_basis='先做部件图诊断；真实遮挡违反随机节点采样且高频细结构不平滑，不能直接搬定理。')
    p['source_problem']=dict(real_problem='只观测部分节点信号时，已有平滑图学习GL-SigRep的可见子图解与全数据对应是否接近。',
        surface='节点缺失后学出的可见关系可能偏离完整数据基线。', root_1='未见节点删掉了信号相关与边耦合，改变优化的二次型。',
        root_2='能否稳定取决于信号低通性、观测/隐藏耦合与可见内部度，而非“缺失率”一个数；目标本来只涉及可见子图，不含隐藏拓扑识别。',
        why_method_needed='需要说明何时简单可见图基线足够，并暴露定理适用边界。', why_may_work='低通平滑、弱跨隐藏耦合且可见内部连接充分时，部分观测目标扰动可控。')
    p['method']=dict(pipeline=[
        '部分节点多次信号→只在观测节点上定义平滑图学习→优化信号二次型与Laplacian正则。',
        'L对称、非正非对角、行和0及trace规范固定尺度→非负边权与不退化的图。',
        '理论将部分解与全数据的可见子图对应，依赖均匀无放回采节点、足够低通信号、A2弱观测-隐藏耦合、A3可见内部度。',
        '比较的是可见子图目标/稳健性，而非补回未见节点坐标、边或形状。'],
        equation='源目标结构：sum_m y_m^T L y_m + (lambda/2)||L||_F^2，受Laplacian与trace约束。常规无向图有y^TLy=(1/2)sum_ij w_ij(yi-yj)^2；源Eq.(3)双重求和印式未写通常的1/2，阅读时标出，不把不一致当已核推导。',
        deletion='去trace可使零图成为平滑捷径；去正则或改变lambda改变稠密度/解；去低通或弱耦合前提则不能引用原稳健边界。')
    p['evidence']=dict(author_contribution='对既有GL-SigRep部分观测作稳健性分析并配数值验证，不是发明新3D补全器。',
        question_design_answer=[
            '合成：ER N=50,p=0.2,M=200,100 trials，扫观测节点数与heat smoothing；只支持该随机图/信号制度下的趋势。',
            'Twitter N=30真实图但信号由扩散合成；Swiss N=40的12个月温度，邻接真值代理由海拔差<300m定义，不是地理物理连接真值。',
            '对照GSm修改了正则：移除log barrier并加trace约束，因此不能写成未修改原算法的完全公平对照。'],
        source_cautions='除Eq.(3)因子外，观测矩阵文字与残差式亦有表述不一致；本次不以其有疑点的印式展开伪精确推导，理论结论限于正文明确前提。',
        boundary='没有隐藏节点/3D补全真值恢复证明；真实遮挡不等于均匀节点采样。')
    p['transfer']=dict(why='源和目标都存在部分实体关系观测；可借它制定“可见图何时该稳定”的对照与失效条件，而非从稳健可见关系跳到完整物体。',
        variable_mapping='源节点信号→物体部件的局部几何/运动特征；观测节点→真实可见部件；隐藏节点→遮挡部件；图L→关系平滑结构。像素/表面高频细节不一定是源低通信号。',
        concrete_pipeline='被箱子挡的折叠椅RGB-D→检测可见关节/部件节点及多帧位姿特征→在可见节点学L→将边权作为amodal部件候选解码器的关系提示→输出多个完整部件图/渲染mask；隐藏节点只能由另一个训练过的候选生成器提出。',
        losses_and_supervision='可见信号平滑+L正则/trace；目标解码器用完整扫描部件图与投影/深度监督；图优化增加O(n²)关系变量及求解/特征成本，不能用源小图时间承诺大场景速度。',
        necessary_conditions='稳定部件对应、多帧/多实例信号合理平滑、可见内部连接够强；引用理论还需其随机观测和耦合条件。',
        dangerous_mismatch='遮挡集中在关节/背撑，恰好删除高连接节点；细杆和接触变化是高频信号，平滑会抹去真正拓扑。',
        three_tasks=dict(amodal_2d='可见部件关系作为mask候选先验，不能由可见图唯一推出隐藏轮廓/纹理。', visible_3d='更直接用作可见部件关联稳定性诊断；不替代深度。', complete_3d='不能直接恢复隐藏节点；需生成器、扫描监督和多解，不继承可见图稳健为完整形状保证。'),
        counterexample='遮挡物专门遮住唯一铰链/连接杆；可见两片看起来平滑而关系稳定，但隐藏连接位置/拓扑决定完整结构。',
        minimal_experiment=dict(groups=['可见图GL-SigRep+同一候选生成器','加入来源/遮挡机制的目标关系提示','删除学习图、等参数常数邻接'],
            matched='同节点检测、完整扫描划分、参数、候选数/求解预算；分别均匀节点缺失和真实结构相关遮挡，扫低通强度及连接杆缺失。', metrics=['可见子图偏差','隐藏拓扑正确率','隐藏几何误差','时间/显存'],
            positive='源条件下可见图稳定，且目标改造在真实遮挡下更少拓扑错。', negative='可见图稳定但隐藏拓扑错，证明两任务不可混称。', no_signal='可见节点对应不稳定或特征非低通，不能归因源界限本身。'))
    p['ideas']=[
        idea('随机缺失的稳健性能外推到真实遮挡吗？','implicit-assumption-test','固定完整部件图和特征，比较等缺失率均匀节点删除与遮挡集中删关节。','相同缺失率掩盖截然不同的耦合破坏。','同GL-SigRep预算，扫低通强度/A2耦合及缺失模式。','在明确条件内稳定，超界按预期失败。','随机稳定被误写为真实遮挡也稳定。','节点检测噪声盖过机制效应。','给出可见图基线适用域。','小合成图外推有限。','检验源定理前提，不是新完成模型。'),
        idea('平滑删掉的恰好是真结构','counterfactual-failure','对相同表面信号加入细杆/接触突变，高频位置与隐藏连接对应。','更强平滑可能降目标但抹掉拓扑判别信号。','扫lambda/平滑核，匹配生成器和候选数；记平滑目标与拓扑误差。','定位目标下降却真结构变坏的反例。','只看平滑损失会误判为进步。','高频变化不影响任务标签。','暴露损失目标盲区。','设计信号需避免人为偏置。','质疑迁移的低通假设。'),
        idea('可见关系稳健与隐藏候选分离','amodal-3d-transfer','学可见L并标来源，再由多模态部件解码器提隐藏连接，新增视角只更新被实际看见的关系。','分离可见稳健性和隐藏多解可减少错误拓扑自证。','直接可见图补全、来源分离、删L三组，同扫描/参数/预算。','可见L稳定与隐藏候选覆盖同时改善。','稳定可见L仍只生成常见错拓扑。','所有候选缺真隐藏节点。','从关系估计转为可修订完整结构。','组件对齐/扫描标签昂贵。','目标改造，非源定理结论。')]
    p['paperforge']=['问题：部分节点信号还能学到多稳定的可见关系图。','不足：全观测理论不能直接说明删节点后的优化扰动。','作者路径（解释）：比较两个目标并用谱/耦合条件控制扰动，配随机图验证。','直觉：若信号低频且丢失节点对可见内部结构影响小，简单可见图可能已经稳定。稳定不等于猜出没看见的节点。','输入例：温度节点子集→受约束Laplacian目标→可见关系估计→与全数据可见部分比较。','公式：平滑二次型、Frobenius正则、trace定尺度；源排式疑点单列，不做未经核的等价推导。','实验：随机图和heat信号回答前提内趋势；真实图配合成信号/海拔代理不证明物理真图。','结论：明确条件下可见子图学习稳健，不是隐藏形状恢复。','脆弱前提：随机观测、足够低通、弱跨隐耦合、内部连接。','一周：CPU小部件图，固定参数扫删节点模式与平滑强度，先复核可见目标差。','反例：只删唯一连接杆，同样缺失率却完全丢失拓扑辨别。','后续：研究何时可见图稳健但隐藏拓扑不可识别，并用主动感知反证候选。']
    p['terms']=[dict(term='graph Laplacian', intuition='用边权表达节点信号差异的矩阵', root='关系表示/平滑量', role='优化变量与约束', deletion='失去图结构', failure='节点对应不稳定'), dict(term='low-pass signal', intuition='沿图相邻节点变化慢', root='部分观测仍可稳健的条件', role='理论前提，不是隐藏真值', deletion='不能引用低通稳健界', failure='细杆/接触突变高频'), dict(term='trace constraint', intuition='固定图总体权重尺度', root='零图可让平滑损失取巧', role='优化约束', deletion='可能退化为零权重', failure='强迫错尺度或错误图')]
    p['diagnostic_card']=dict(surface='可见图看着稳定，隐藏连接仍错', root_1='目标只评可见子图', root_2='结构相关删除/高频拓扑违反源前提且隐藏不可识别', intervention='谱稳健分析与受约束可见图基线', assumption=p['transfer']['necessary_conditions'], trigger=p['transfer']['dangerous_mismatch'], transfer_conditions='只转移诊断/关系提示，不偷换隐藏恢复', falsification=p['transfer']['counterexample'], evidence_boundary=p['evidence']['boundary'])
    return p


def flatten(value, level=0):
    if isinstance(value, dict):
        labels = {'real_problem':'真实问题','surface':'表面症状','surface_symptom':'表面症状','root_1':'第一层根因','root_2':'第二层根因',
                  'why_method_needed':'为什么需要该方法','why_may_work':'为什么可能有效','pipeline':'逐步流程','equation':'公式与行为',
                  'equations':'公式与变量','training':'训练/成本','deletion':'删去关键机制','teaching_example':'教学计算（非实验）',
                  'author_contribution':'作者贡献','question_design_answer':'问题→对照→答案','controls':'预算与对照','boundary':'证据边界',
                  'why':'为什么能联系目标任务','variable_mapping':'源变量→目标变量','concrete_pipeline':'具体目标输入走流程',
                  'losses_and_supervision':'损失、监督与成本','necessary_conditions':'必要条件','dangerous_mismatch':'最危险错配',
                  'three_tasks':'三方向分别适用性','amodal_2d':'二维完整mask/隐藏外观','visible_3d':'可见三维重建','complete_3d':'完整三维amodal',
                  'counterexample':'最强反例','minimal_experiment':'最小实验','groups':'对照组','matched':'匹配条件',
                  'metrics':'评价指标','positive':'阳性解释','negative':'阴性解释','no_signal':'无信号解释','null':'无信号解释',
                  'title':'题目','kind':'类型','steps':'执行步骤','hypothesis':'待检验假设','contribution':'可能贡献','risk':'风险',
                  'relation_to_source':'与原论文关系','evidence_status':'证据状态','term':'术语','intuition':'直觉','root':'根因',
                  'role':'表示/训练/推理作用','deletion':'删掉后怎样','failure':'最易失效处','intervention':'方法作用点',
                  'assumption':'隐含前提','trigger':'失败触发器','transfer_conditions':'迁移必要条件','falsification':'反证实验','evidence_boundary':'证据边界',
                  'answer':'实验回答','behavior':'优化行为','benchmarks':'评测设置','causal_chain':'因果链','change_k':'改变粒子数',
                  'code':'代码状态','concrete_source_input':'具体源输入','cost':'成本','data':'数据','deletion_behavior':'删除后的行为',
                  'design':'实验设计','explanation':'解释','failure_trigger':'失败触发器','falsification_experiment':'反证实验',
                  'figures':'关键图表','formula':'公式','id':'记录编号','implicit_assumption':'隐含前提','insertion_point':'插入位置',
                  'landscape':'相关研究格局','limitations':'局限','limits':'证据限制','local_contribution':'本项贡献',
                  'loss_and_supervision':'损失与监督','losses':'损失项','matched_budget':'匹配预算','method_action_point':'方法作用点',
                  'minimum_experiment':'最小实验','mismatch':'结构错配','modified_io':'改造后的输入输出','module_causal_chains':'逐模块因果链',
                  'most_dangerous_mismatch':'最危险错配','optimizer':'优化方式','part':'阅读环节','pipeline_example':'流程实例',
                  'problem':'真实问题','question':'实验问题','read':'已读取证据','recent_gap':'近年工作仍留缺口',
                  'recent_source_related_work':'源领域近年相关工作','reformulation':'重新形式化','related_work':'相关工作',
                  'remove_behavior':'删去后的行为','remove_independent_split':'删除独立数据划分','remove_particles':'删除粒子表示',
                  'remove_stratum_label':'删除分层标签','remove_union':'删除集合并集','remove':'删除关键机制','reported':'作者报告',
                  'results':'实验结果','retrieval_limit':'检索边界','search_gap':'检索缺口','shared_controls':'共用对照条件',
                  'source_cautions':'源文注意事项','source_mechanism':'源机制','source_target_correspondence':'源问题与目标结构对应',
                  'source':'来源','sources':'出处','specific_input':'具体输入','standard':'标准设置','status':'证据状态',
                  'strongest_counterexample':'最强反例','target_input':'目标输入','target':'目标变量',
                  'transfer_necessary_condition':'迁移必要条件','unresolved_gap':'未解决缺口','workflow':'研究流程'}
        return '\n'.join(f"**{labels.get(key,key)}：** {flatten(val, level+1)}\n" for key,val in value.items())
    if isinstance(value, list):
        return '\n' + '\n'.join(f'{i}. {flatten(val, level+1)}' for i,val in enumerate(value,1)) + '\n'
    return str(value)


def browse_markdown(p):
    labels = [('selection_reason','为什么选它'),('source_problem','真实问题与两层根因'),('method','机制、变量与因果链'),
              ('evidence','作者贡献与实验证据'),('research_lit','问题/方法/相关工作调研'),('transfer','为什么认为能用于amodal：具体改造与反证'),
              ('paperforge','十二段式逆向阅读'),('terms','术语作用与删去后行为'),('ideas','至少三个可执行idea'),('diagnostic_card','深层诊断卡')]
    # The calibration record has richer original keys; preserve them rather than shorten it.
    known = {k for k,_ in labels}
    sections = [(title,p[k]) for k,title in labels if k in p]
    for key in ['paperforge_12','paperforge_reading','terminology','deep_diagnostic_card']:
        if key in p and key not in known:
            sections.append(({'paperforge_12':'十二段式逆向阅读','paperforge_reading':'十二段式逆向阅读',
                              'terminology':'术语与机制','deep_diagnostic_card':'深层诊断卡'}[key],p[key]))
    return f"## {p.get('short_name', p['title'])}\n\n**首发：** {p['first_public_date']}；**源领域：** {p.get('source_domain','接触规划')}；**方法家族：** {p['family']}。\n\n**来源：** [官方记录](https://arxiv.org/abs/{p['id']}) · [所读HTML](https://arxiv.org/html/{p['id']}{p.get('read_version','') if p.get('read_version','').startswith('v') else ''})。泛读不下载PDF。\n\n" + '\n'.join('### '+title+'\n\n'+flatten(value) for title,value in sections) + '\n'


def finish():
    capture = r.read(WORK / 'capture-browse.json')
    papers = [pinn(),vin(),capture,mmg(),spectral()]
    for p in papers:
        # This explicitly records the performed workflows, not an invented remote service invocation.
        p['aris_workflow'] = dict(research_lit='执行：仓库/Zotero索引去重→官方首发记录→HTML方法/实验/局限→机制差距分析',
                                  idea_creator='执行：前提检验、反事实诊断、amodal/三维迁移三类未运行idea', effort='balanced',
                                  research_refine='仅作单轮可执行性收敛；未启动实验/GPU', novelty='未做穷尽新颖性证明')
        if 'research_lit' not in p:
            p['research_lit'] = dict(problem=p.get('source_problem'), sources=p['sources'],
                related_work='已读本论文相关工作及本日其他机制源文。PINNverse与CaPTURe分别处理有效约束与校准；VIN-NBV处理新增证据；MMG/谱图处理局部关系与部分观测。它们是跨机制比较，不宣称彼此为直接竞品。',
                recent_gap='源文不覆盖真实遮挡、隐藏实例真值、多视角身份和证据/先验分离的全部组合；未声称无其他近年工作。',
                retrieval_limit='网页检索接口未返回可用结果，采用官方arXiv HTML/记录直接检索；未声称穷尽Semantic Scholar/全网。')
        p.setdefault('source_domain','接触丰富机器人规划')
        p.setdefault('publication_month_basis','first public arXiv preprint month')
        p.setdefault('pdf_downloaded',False)
    assert len(papers)==5 and len({p['id'] for p in papers})==5
    assert all(p['first_public_date']>='2025-01-01' and not p['pdf_downloaded'] for p in papers)
    save_path = WORK / 'browse-final.json'
    r.save(save_path,papers)
    z = r.read(WORK/'zotero-verified.json')
    storage = Path(r'C:\Users\华硕\Zotero\storage\L4RD4REL\Chen 等 - 2026 - Where and How Far Geometry-Aware Completion for Amodal Segmentation.pdf')
    pdf=WORK/'download-cache/GEODE-2612.01731v1.pdf'
    assert r.sha(pdf)==r.sha(storage)
    deep=dict(id='arxiv:2612.01731',arxiv='2612.01731',slug='geode',title='Where and How Far: Geometry-Aware Completion for Amodal Segmentation',
              authors=['Xinyue Chen','Jiayuan Huang','Chao Wang','Chengan Che','Sophia Tsoka','Luis C. Garcia-Peraza-Herrera'],
              role='deep', first_public_date='2026-12-01', first_public_timestamp='2026-12-01T13:00:38Z', publication_year=2026,
              publication_month='2026-12', publication_month_basis='first public arXiv preprint', venue=None, venue_date=None,
              reading_date=DATE, read_version='v1', reading_month='2026-12', source='https://arxiv.org/abs/2612.01731',
              sources=['https://arxiv.org/abs/2612.01731','https://arxiv.org/html/2612.01731v1'],
              source_domain='二维amodal segmentation', method_family='joint RGB/2D-SDF diffusion + positive-boundary mask decoding',
              why='直接改进二维完整mask，借全局提案+局部锚点联系三维；无直接三维恢复证据。',
              longform=r.BASE+'/geode.md', reader=r.BASE+'/geode-reader/paper.md', reader_html='docs/html/longform/2026-12/geode-reader.html',
              reader_source_map=r.BASE+'/geode-reader/source_map.json', pdf_downloaded=True, pdf_downloaded_today=True,
              pdf_path='.work-2026-12-25/download-cache/GEODE-2612.01731v1.pdf', pdf_sha256=r.sha(pdf),
              code_status='未核到可运行公开代码；选文优先公开代码但本篇按全文机制可核性录用，明确此不足',
              evidence_status='9页PDF/HTML已读，关键图表公式原页核对；supplement未取得、未运行模型；三维迁移未验证',
              zotero=dict(status='verified', item_key='G9XNYL5N', item_type='preprint', top_level_item_count=1,
                          collection='每日精读论文/2026/12', collection_key='DRMRNNWT', date_collection_created=False,
                          attachment_key='L4RD4REL', child_pdf_count=1, storage_path=str(storage),
                          download_sha256=r.sha(pdf), storage_sha256=r.sha(storage),
                          backup_before_import=True, zotero_closed_before_backup=True,
                          backup_path='.work-2026-12-25/zotero-backup/zotero.sqlite',
                          backup_sha256=r.sha(WORK/'zotero-backup/zotero.sqlite'),
                          verification='.work-2026-12-25/zotero-verified.json', import_method='supported localhost Connector; no direct database writes'))
    manuscript=(r.RD/'paper.md').read_text(encoding='utf-8')
    longform='''# GEODE 研究长文：局部遮挡证据怎样约束全局形状提案

阅读日期2026-12-25；原始出处arXiv:2612.01731v1，首发2026-12-01。正式会议/期刊日期与可运行代码未核实。本文独立于[图文双语读本](geode-reader/paper.md)，不替代或缩短任何既有长文。证据为9页主文PDF及官方HTML；补充材料未取得；所有迁移实验未运行。

## 研究问题不是“遮挡很难”

在当前相机下恢复目标完整投影，有两个可分离的错误源。第一种：物体外观足够合理却无法从RGB稳定取mask，白物体/背景导致形状与颜色代理错配。更深层是表示把结构隐含在外观潜变量，监督目标与最终二值分割不一致。第二种：全局提案接到错误可见边。直接原因是把遮挡边和真正外轮廓混用；更深层是单幅投影丢失前后顺序，局部颜色边本身不唯一决定遮挡机制。

作者将全局“补多远”和局部“从哪段边继续”分开。显式2D SDF让形状在潜在瓶颈中保留连续距离结构；positive-boundary将可见轮廓中的续接段作为可学习锚点；最后解码器而不是RGB阈值决定mask。该划分针对可纠正的表示与推理路径问题，仍无法消除同观测对应多个真实隐藏形状的信息限制。

## 完整机制与错误传播

具体输入是一张猫挡住浅盘的照片及只含盘可见碎片的mask。训练可取完整盘外观及完整mask，推理没有这些目标。先把可见输入编码为条件；完整外观VAE潜变量4通道和完整mask的池化SDF1通道形成联合扩散训练目标。SDF是图像平面距离，非三维表面距离。共享U-Net给形状头预测形状噪声，再由FiLM把形状特征转成外观特征的缩放/偏移。两者联合去噪，并以停止梯度的形状自条件维持步骤间结构一致。

因果链一：RGB/可见mask证据→外观条件与联合形状潜变量→外观/形状噪声MSE及带噪声权重的辅助mask损失→结构调制外观去噪→全局完整提案→输入mask错、形状先验不含真孔洞或32×32瓶颈抹细节时失败。自条件能稳定错形状，不能制造观测。

另一支用冻结DA3特征与RGB、可见mask预测positive-boundary。它的标签由完整/可见mask构造，只能用于训练。DA3是学习几何，不是新增传感器。因果链二：单图线索→可见边续接概率→窄带class-balanced BCE和Dice→局部续接指导→解码器更少接错边→反光、透明、边界标注与mask错时把错误局部关系传给输出。

最后输入11通道：生成外观4、生成形状1、原图潜变量4、可见mask1、预测边界1。解码器输出logit，经sigmoid与0.5阈值得完整mask；并不是把SDF零水平集直接当最终结果。因果链三：全局提案+局部证据→对齐拼接表示→完整mask的加权BCE/Dice→逐像素归属→绕开颜色取mask代理→提案与边界都错时可能自信失败。拼接不保证可见区域必被包含，也不保证证据一定压过先验。

## 训练目标与可归因性

completion的RGB/shape MSE分别教去噪；辅助Dice+0.5BCE约束形状到mask的含义，权重0.5×累计信号比例使高噪声时的辅助约束较弱。解码器阶段completion和boundary冻结，仅用mask监督解码器。837K合成对与COCO-A真实完整mask监督不是同一预算；GEODE-Comp不做COCO-A适配且仍从RGB非白阈值取mask，full GEODE另加COCO-A边界/解码器监督。因此full提升不能全归因SDF。

原文SDF符号/归一化实现不足，不能假装已核到复现所需全部细节。文中2A100、batch128、completion10epochs、decoder25epochs是作者成本；本地未测训练/推理显存与时间。8DDIM步×3样本的投票不是三次独立新观测，也不是多模态后验校准。

## 实验到底回答了什么

问题一：在completion-first输出上显式形状是否有帮助？COCO-A中Comp相对pix2gestalt的amodal/invisible IoU由81.75/52.22到83.93/54.98，方向支持该机制，但要连同相关训练路径看。问题二：局部边界是否补足全局提案？SDF+decoder为86.29/59.19，加boundary为91.99/73.40，隐藏项差14.21个百分点。无completion变体85.92/67.03仍强，说明局部信息很关键，而不是所有改进都靠生成。

问题三：是否普适跨域？BSDS-A/KINS是跨数据集测试，但KINS上SDAmodal的amodal91.61与SAMBA的invisible50.71均超过GEODE对应88.77/49.70。边界替代raw DA3特征只有amodal+0.40、invisible+2.91个百分点的相关比较，不是证明模型恢复真实深度。需要控制特征维度、参数/标注预算与随机重复才能给更强归因。

指标按数据集累计交并集，而非自动逐实例平均；整体mask容易被可见区域主导，所以隐藏项更接近任务。图3白盘样例揭示颜色阈值可能把实心盘取成环；图4显示续接范围差异，但都是作者选样，不是错误分布。没有真实实例背面的独立扫描，不可将2Dmask指标当三维真恢复。

## 与三方向的连接及必要改造

'''
    tail=manuscript[manuscript.index('### A. 二维完整mask'):manuscript.index('**出处：**')]
    longform += tail
    r.write(r.BASE+'/geode.md',longform.rstrip()+'\n')
    intro='''# 2026-12-25｜1篇精读 + 5篇跨领域泛读

精读 **GEODE**（首发2026-12-01）：直接针对二维完整mask。它将全局RGB/2D-SDF提案与局部续接边界结合，不输出深度或完整三维网格。“Geometry-Aware”不能直接读作真实三维恢复。图文读本以猫挡浅盘为贯穿例子，逐步解释表示、监督、误差传播与反事实。

- [图文双语精读网页](../html/longform/2026-12/geode-reader.html)
- [中文研究长文](longform/2026-12/geode.md)
- [双语Markdown](longform/2026-12/geode-reader/paper.md)
- [来源映射](longform/2026-12/geode-reader/source_map.json)
- [ARIS结构化记录](../../research/aris/2026-12-25.json) · [选文](../../research/selection-log/2026-12-25.json) · [审计](../../research/audit/2026-12-25.json)

**精读归档：** Zotero `每日精读论文/2026/12`，顶层条目G9XNYL5N，PDF子附件L4RD4REL；导入前关闭并备份，下载/storage SHA256一致。未创建日期集合。泛读仅读HTML，不下载PDF。

**选文与证据：** 六篇最早公开均为2025年以后；会议/期刊日期单独记录，未知不补造。五篇泛读覆盖约束反演、主动感知、概率校准、图缺失统计与谱图稳健性五种子机制；粗粒度算四个家族（两篇图方法），不足是图方法占2/5、没有本日独立医学成像源方法，未为凑领域降证据门槛。目标实验全部未运行，未启动GPU。精读可运行公开代码未核实，明确降低复现便利性的评价，不冒充已开源。

## 精读的研究判断

GEODE值得读的是“全局提案不能替代局部证据”。二维mask可直接借鉴；可见三维须加入真实深度、相机/身份和投影验证；完整三维只能用其提案+锚点思想，保留多候选、measured/prior/unknown来源，并用独立扫描或新视角反证。生成一个像真的盘/椅背，不是恢复这个实例被挡住的盘面/背撑。

## 泛读总览

| 工作 | 首发 | 源领域/可迁移机制 | 适用判断 |
|---|---|---|---|
| PINNverse | 2025-04-07 | 约束优化替代固定loss权重 | 有条件试验：约束必须真 |
| VIN-NBV | 2025-05-09 | 真实采集前预测重建收益 | 高优先：可动相机才增加证据 |
| CaPTURe | 2026-08-10 | 按结构模式校准粒子集合 | 有条件：已知参数化几何/分层 |
| Markov Missing Graph | 2025-09-03 | 缺失组件与donor条件运输 | 有条件：先验证选择偏差 |
| Partial-observation graph robustness | 2025-09-18 | 可见子图稳健前提与基线 | 仅供启发：不是隐藏节点恢复 |

'''
    daily=intro+'\n'.join(browse_markdown(p) for p in papers)
    daily='\n'.join(line.rstrip() for line in daily.splitlines()).rstrip()+'\n'
    r.write('docs/md/'+DATE+'.md',daily)
    r.previous.daily_html(ROOT/'docs/md'/f'{DATE}.md',ROOT/'docs/html'/f'{DATE}.html')
    daily_path=ROOT/'docs/html'/f'{DATE}.html'
    daily_html=daily_path.read_text(encoding='utf-8').replace('2026-12-24 CV文献更新','2026-12-25 CV文献更新').replace('2026-12/agt-reader/','2026-12/geode-reader/').replace('../md/2026-12-24.md','../md/2026-12-25.md')
    r.write(daily_path,'\n'.join(line.rstrip() for line in daily_html.splitlines()).rstrip()+'\n')
    deep_research=dict(**deep, aris_workflow=dict(research_lit='执行：本地去重、官方记录/PDF/HTML、原文相关工作与消融', idea_creator='执行：三类idea，见长文与下列记录', effort='balanced'),
        problem_and_gap='RGB取mask任务错配、全局形状与局部续接脱节；更深为表示混叠、可观测多解和结构相关遮挡。',
        why_method_needed='整体合理与正确贴合边界是两个约束，单一生成外观不能同时保证。',
        why_method_may_work='显式2D SDF保留距离结构，shape-FiLM引导外观，positive-boundary引入局部续接监督，学习decoder不靠RGB背景阈值。',
        authors_contribution_and_evidence='联合RGB/SDF completion与positive-boundary decoder；COCO-A/BSDS-A/KINS及消融。full有COCO-A监督，Comp无该适配；KINS非全部最佳。',
        assumptions_and_failures='完整mask可信、DA3/边界跨域有效、先验包含真形状；细杆/孔洞/透明/错误mask/同观测多拓扑失效。',
        unresolved_gap_and_boundary='代码/补充/独立复现未核；没有真实三维恢复；单视图不可识别性不消失。',
        ideas=[dict(title='几何空间打乱与外观交换',kind='前提检验',steps='固定mask，打乱DA3空间特征或换纹理',hypothesis='空间几何而非类别代理驱动边界',minimal_experiment='同参数/训练步比较原始、打乱、换纹理',positive='几何破坏更伤边界与隐藏IoU',negative='只靠类别代理',no_signal='支路未被使用',contribution='机制归因',risk='编辑改变遮挡',relation_to_source='挑战线索解释'),
               dict(title='同可见输入不同隐藏拓扑',kind='反事实诊断',steps='同前视有/无背撑CAD对',hypothesis='应显露多解而非投票自信',minimal_experiment='同预算单输出、投票、多候选',positive='真扫描候选覆盖上升',negative='稳定错拓扑',no_signal='渲染泄露或候选无真解',contribution='分离先验与识别',risk='合成域',relation_to_source='源单输出证据边界'),
               dict(title='新视角能撤回旧补全吗',kind='amodal/3D',steps='前两帧生成，第三帧揭示争议面，比较写入策略',hypothesis='来源可撤回减少自强化',minimal_experiment='硬写入、软先验、来源标签，同相机/候选/优化预算',positive='冲突与扫描误差同降',negative='仅外观变好',no_signal='新帧未见争议区',contribution='可证伪3D状态',risk='身份/位姿错',relation_to_source='非增量可修订补全')],
        evidence_status_detail='所有idea未运行、无成功率；读本中逐节含12段阅读内容/术语/诊断卡，原页映射可追溯')
    deep_research['paperforge_12'] = [
        '问题：二维完整mask需要全局合理与局部正确续接，关系目标是隐藏区而非只可见区域。',
        '相关工作不足：RGB生成取mask混叠外观/形状；直接监督又依赖完整标注；全局生成不保证贴对边。',
        '作者思考路径（解释）：量化续接边界/延伸距离→选择潜在SDF→联合生成→用局部边界锚定解码。',
        '核心直觉：先有整体候选，再由可见边界决定哪里能延续。形状提案与局部证据不同源，不能互相冒充真值。',
        '完整pipeline：猫挡浅盘→图/mask条件→4+1通道补全→DA3边界预测→11通道decoder→mask阈值与投票。',
        '公式：边界标签来自训练完整mask；联合噪声、FiLM、decoder与两阶段loss已按原页映射，示意计算不当作者结果。',
        '实验：Comp比baseline问显式形状；boundary消融问局部锚点；跨数据集问泛化；监督/预算差异限制归因。',
        '真正结论：2D全局形状与局部续接互补，非全数据集全指标最佳，不是三维恢复证明。',
        '脆弱前提：完整标注、DA3/边界域适配、生成先验包含真拓扑；单图多解仍不可识别。',
        '一周：先用固定提案和小扫描集做边界oracle/预测/打乱诊断，不承诺重新训练837K规模。',
        '最强反例：同可见边/前视但不同隐藏孔洞、长度或背撑，正确边界也不决定唯一真解。',
        '非增量方向：将一次性mask补全改为带来源、可被新视角推翻和撤回的三维状态估计。']
    deep_research['diagnostic_card'] = dict(surface='外观合理但mask空洞/续接错',root_1='颜色代理错配和局部续接缺失',root_2='表示混叠/观测多解/结构相关遮挡',
        intervention='SDF提案+positive boundary+学习解码',assumption='标注与局部几何可信',failure_trigger='细杆/孔洞/透明/错mask/新域',
        transfer_conditions='相机对应、独立扫描、多解与来源分离',falsification='空间打乱/同观测异拓扑/新视角反证',evidence_boundary='2D主文证据，3D未运行')
    r.save('data/daily_deep_read.json',dict(date=DATE,paper=deep))
    r.save('data/daily_browse_notes.json',dict(date=DATE,papers=papers))
    r.save('data/latest_papers.json',dict(date=DATE,count=6,deep_reads=[deep],browse=papers))
    r.save('data/daily_paper_notes.json',dict(date=DATE,deep=deep_research,browse=papers))
    r.save('data/daily_longform_essays.json',dict(date=DATE,essays=[dict(slug='geode',title=deep['title'],path=deep['longform'],reader=deep['reader'],html=deep['reader_html'])]))
    month=r.read('data/monthly_deep_reads/2026-12.json')
    month.setdefault('deep_reads',[])
    month['deep_reads']=[x for x in month['deep_reads'] if x.get('id')!=deep['id']]+[dict(date=DATE,id=deep['id'],title=deep['title'],slug='geode',original_source=deep['source'],first_public_date=deep['first_public_date'],publication_year=2026,publication_month='2026-12',reading_month='2026-12',path=deep['longform'],reader=deep['reader'],html=deep['reader_html'])]
    r.save('data/monthly_deep_reads/2026-12.json',month)
    feed=r.read('data/feed_history.json')
    feed['days']=[x for x in feed.get('days',[]) if x.get('date')!=DATE]+[dict(date=DATE,deep_read=[deep['id']],browse=[p['id'] for p in papers],deep_count=1,browse_count=5,markdown='docs/md/'+DATE+'.md',html='docs/html/'+DATE+'.html',aris='research/aris/'+DATE+'.json',selection_log='research/selection-log/'+DATE+'.json',status='source grounded; transfer unrun')]
    feed['updated_at']=DATE
    r.save('data/feed_history.json',feed)
    r.save('research/aris/'+DATE+'.json',dict(date=DATE,effort='balanced',experiments_run=False,gpu_started=False,papers=[deep_research]+papers))
    r.save('research/selection-log/'+DATE+'.json',dict(date=DATE,deep=deep,browse=papers,
        year_policy='all earliest releases >=2025-01-01; venue dates separately unverified unless recorded',
        diversity='5子机制/4粗家族；2篇图方法（缺失统计与谱稳健），没有凑数加入证据不足领域。优先机制可检验性。',
        selection_gaps=['精读可运行公开代码未核','真实三维amodal直接实验不足，已标研究假设','网页搜索接口空响应，主要靠本地与官方HTML；非全网穷尽'],
        dedup='Exact IDs/titles searched data, selection-log and .work Zotero library index before publication; no prior matches.'))
    audit_path='research/audit/'+DATE+'.json'
    old=r.read(audit_path) if (ROOT/audit_path).exists() else {}
    audit=dict(date=DATE,status=old.get('status','content prepared; validation pending'),deep_count=1,browse_count=5,year_gate='passed earliest public dates',
        zotero=deep['zotero'],reader=dict(path=deep['reader'],html=deep['reader_html'],source_map=deep['reader_source_map'],statistics=r.read(WORK/'reader-stats.json')),
        transfer_experiments_run=0,gpu_started=False,browse_pdf_downloads=0,
        source_limits=['supplement unavailable','runnable deep code unverified','SDF implementation details incomplete','3D transfer unrun'],
        revision_scope='Only new Dec25 GEODE reader/longform; no historical article rewrite',
        visual_acceptance=old.get('visual_acceptance',dict(status='pending actual browser test')),
        remote_push=old.get('remote_push','pending'),remote='https://github.com/coolyoji/commen.git')
    audit.update({key:old[key] for key in ['static_acceptance','quality_corrections'] if key in old})
    r.save(audit_path,audit)
    section='''<section><h2>2026-12-25</h2><p>精读 <strong>GEODE: Where and How Far</strong>（首发2026-12-01）：<a href="html/longform/2026-12/geode-reader.html">图文双语精读</a> · <a href="md/longform/2026-12/geode.md">研究长文</a>。从猫遮挡浅盘走通RGB/二维SDF、局部续接边界与mask解码；二维mask直接相关，三维迁移须另验。PDF已核验导入Zotero月份集合，下载/storage哈希一致。</p><p>泛读PINNverse、VIN-NBV、CaPTURe、Markov Missing Graph、部分观测谱图稳健性，均首发2025+，跨四个粗方法家族。<a href="html/2026-12-25.html">每日页</a> · <a href="../research/aris/2026-12-25.json">研究记录</a> · <a href="../research/audit/2026-12-25.json">审计</a>。所有迁移实验未运行。</p></section>'''
    index=ROOT/'docs/index.html'
    text=index.read_text(encoding='utf-8')
    if '<h2>2026-12-25</h2>' not in text:
        pos=text.find('>',text.find('<body'))+1
        r.write(index,text[:pos]+section+text[pos:])
    lit=ROOT/'docs/literature.md'
    text=lit.read_text(encoding='utf-8')
    if '## 2026-12-25' not in text:
        r.write(lit,'## 2026-12-25\n\n精读 **GEODE**（首发2026-12-01）：[图文双语网页](html/longform/2026-12/geode-reader.html) · [研究长文](md/longform/2026-12/geode.md) · [每日分析](md/2026-12-25.md)。Zotero月份集合与PDF哈希已核。泛读PINNverse、VIN-NBV、CaPTURe、MMG、部分观测图稳健性；全部首发2025+；三维改造/idea均未运行。\n\n'+text)
    print(json.dumps(dict(date=DATE,deep=deep['title'],browse=[p['title'] for p in papers],reader='prepared; acceptance pending'),ensure_ascii=False))


if __name__=='__main__':
    finish()
