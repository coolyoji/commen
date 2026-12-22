"""Publish the verified 2026-12-22 literature batch and its audit records."""

from datetime import datetime
from pathlib import Path
import json
import os
import sys
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / ".work-2026-12-06/pydeps"))
import markdown
from bs4 import BeautifulSoup

DATE = "2026-12-22"
DEEP_ID = "arxiv:2609.25654"


def idea(title, kind, steps, hypothesis, minimum, positive, negative, null, contribution, risk, relation):
    return {
        "title": title, "kind": kind, "steps": steps, "hypothesis": hypothesis,
        "minimum_experiment": minimum, "positive": positive, "negative": negative,
        "null": null, "contribution_and_risk": contribution,
        "risk": risk, "relation_to_source": relation, "status": "unrun; novelty not confirmed",
    }


PAPERS = [
    {
        "id": DEEP_ID, "arxiv": "2609.25654", "slug": "coda", "role": "deep",
        "title": "CODA: Depth-Aligned Scene Completion and Object Decomposition from a Single RGB-D Image",
        "authors": ["Dongwon Son", "Junhyek Han", "Yoontae Cho", "Minseok Lee", "Hong-seok Choi", "Jiwook Choi", "Hyungjin Kim", "Beomjoon Kim"],
        "source": "https://arxiv.org/abs/2609.25654", "first_public_date": "2026-09-22",
        "publication_year": 2026, "publication_month": "2026-09", "venue": "formal venue/date not verified", "venue_date": None,
        "version": "v1", "version_date": "2026-09-22", "reading_version": "arXiv v1 (2026-09-22)",
        "source_domain": "单视角 RGB-D 的场景级完整几何生成与对象分解",
        "method_family": "粗占据→形状→身份的多阶段条件 flow；可见深度初始化与图像-三维显式匹配",
        "why": "它直接把未分割 RGB-D 场景补成共享坐标系的完整网格，再分解环境/移动对象，和可见三维重建、三维 amodal 候选生成有直接结构联系。可迁移价值是推迟实例身份决策、让真实可见深度锚定生成；限制是隐藏几何仍由生成先验给出，未由单帧测得。",
        "paper_contribution": "三阶段条件生成、observed-surface initialization、depth-guided feature matching 和基于属性码本的 object decomposition；作者在 HomebrewedDB、自采集场景及 YCB 设置报告完整面、输入视图、位姿保留与多样性结果。",
        "problem_gap": "对象优先管线让遗漏/合并 mask 先固定对象候选；独立网格又缺共同坐标和支撑约束。第一层原因是后续流程继承上游 proposal；第二层原因是单帧隐藏形状本身不可辨识，且粗占据支持集会限制细节生成。",
        "related_work_scope": "先核 CODA 的 Introduction/Related Work、方法与实验；对照对象优先生成、scene-first voxel 重建和图像到三维生成。这里记录机制差异，不把不同后处理、不同输入或不同输出网格协议下的排名视作纯架构因果。",
        "author_evidence": "论文报告对象级 F@5、pose retention、input-view F@5、八种子 best-of-N 与 ablation；图 5 解释漏/并实例失败，表 II 多个版本同时改变多个能力。pose retention 是指定两秒重力模拟，不是实机操作成功率。",
        "unresolved": "缺单视角隐藏表面逐实例独立扫描证据；best-of-eight 用真值选样不能部署照搬；来源页代码/数据标注 coming soon，未本地运行。",
        "causal_chain": "RGB-D+K/Twc → measured visible point/feature tokens 与 unknown latent slots → occupancy flow、shape flow、identity/texture flow 及可见深度锚定 → 先补共享几何再按码本切分 → 可能减少 mask 漏并传递并稳住可见面 → 深度/标定错会被锚，粗占据漏细杆会切断后续支持，身份码错误只重标面不改几何。",
        "target_pipeline": "输入玩具遮挡椅子的同步 RGB-D 和相机标定；在可见编码之后生成 K 个场景/椅子候选。逐面输出 measured、free-space-constrained、generated-prior、occluded-unknown。射线只有通过目标前的无遮挡段可作 free-space 约束；遮挡内部不当空。新视角只在对象/位姿对应可信后进入观测层。完整扫描用于训练或评估隐藏结构，生成结果不作监督真值。成本包括 K 次采样、投影一致性检查、来源标签内存和跨帧重算。",
        "conditions": "需可靠相机内外参、深度与实例关联；候选生成器的支持集覆盖目标拓扑；完整扫描/CAD独立评测；未知与自由空间分离。",
        "mismatch": "源主要输出单视角场景网格/对象分解，目标可能需二维完整 mask、静态可见表面或实例完整隐藏形状；三者不能用同一个分数替代。纹理属性码也不能被解释为被遮挡的真实外观。",
        "counterexample": "正面 RGB-D、mask、支撑完全相同的两把椅子，只有一把背面有横撑。无新视角时模型可提出多候选，却没有证据选择当前实例真值；若训练先验只见有横撑版本，会高置信输出错形状。",
        "minimum_experiment": "同一完整扫描集合/划分/遮挡渲染/训练步数/参数量，K=8且前向总预算固定：A直接 CODA；B加四类证据来源与 free-space；C相同输入宽度/预算但删除来源区分。报告 visible F@5、hidden surface/部件拓扑、候选覆盖率、跨视角冲突、相机误差分层与时延。",
        "applicability": {"2d_amodal": "可投影对象候选支持完整 mask，但未测 2D amodal benchmark；隐藏外观不是实测真值。", "visible_3d": "直接相关：深度显式锚定和输入视图 F@5；标定和传感器误差是最主要错配。", "3d_amodal": "强结构联系：共享场景补全与多候选分解；真实实例隐藏形状仍需独立扫描或可区分新视角。"},
        "ideas": [
            idea("偏好自然度能否识别实例隐藏拓扑", "检验隐含前提", "做正面投影严格匹配但背面横撑不同的对象对；单视角盲评、第二视角盲评分开，扫描作终评。", "偏好训练更能排序自然/连贯，而非辨认被遮住的实例拓扑。", "锁定 K、标注预算与视角；比较人选、hidden topology accuracy、visible F@5 与完整扫描差。", "单视角偏好分高但拓扑不准、第二视角后才纠正，支持证据/偏好分离。", "盲评单图已稳定区分拓扑且扫描验证，则削弱此风险。", "若投影未真正匹配或评审认出型号，则无判别力。", "给偏好/生成基准加入可辨识性检查。", "对象配对设计和审美熟悉度会混淆。", "检验论文实验中生成质量和实例隐藏真值的逻辑边界，不否定其报告的 benchmark 指标。"),
            idea("传感器偏差是否被深度锚点传播", "反事实/失败诊断", "固定输入，仅对深度/外参施加分层可控扰动；比较完整 grounding、只保留初始化、两者均关。", "grounding 减少正常条件下的 visible drift，但有偏锚点会同步拉偏重建。", "每种扰动固定种子和采样数，报告 visible residual、hidden F、姿态与扰动方向回归。", "完整方法在无扰时好、误差随偏差方向增大，区分了观测依赖和先验补全。", "误差在大标定偏差仍不变，说明模型可能没使用锚点或对照无效。", "外参扰动若让对象匹配也失效，无法只归因于深度锚。", "识别明确 grounding 的收益和代价。", "需要可控仿真和真实传感器噪声拟合。", "源方法模块级反事实，不是新 amodal 性能宣称。"),
            idea("候选差异驱动的主动视角与完整三维 amodal", "三维 amodal 连接", "从多个背面候选取部件差异区域，规划可达视角；测量后仅用身份/位姿确认的新证据淘汰候选。", "在预算固定时，差异最大且可见的新视角比重复正面采样更能判别隐藏结构。", "同 K、同相机移动距离和总帧数，对比随机、固定轨迹与候选差异 NBV；完整扫描提供 hidden GT。", "错误拓扑淘汰率升、可见面不退且成本受控，支持迁移链。", "只提升前视轮廓或候选一致性而不提升 hidden scan 匹配，不支持实例恢复。", "所有可达视角都看不到横撑时必须留多解，结果无信号。", "把生成补全接到可证伪主动测量，而非让先验自证。", "对象追踪、相机标定和可达性均可能成主要瓶颈。", "用 CODA 场景候选作输入；主动观测为外接目标模块，不是源论文结论。"),
        ],
        "sources": ["https://arxiv.org/abs/2609.25654", "https://arxiv.org/html/2609.25654v1", "https://dongwon-son.github.io/coda-project-page/"],
        "evidence_status": "9-page selectable-text PDF fully read; equations and selected figures/tables checked; official project code/data still marked coming soon; transfer proposals unrun.",
    },
    {
        "id": "arxiv:2611.35636", "arxiv": "2611.35636", "slug": "libra", "role": "browse",
        "title": "Deconfounded Bellman Planning for Budgeted Active Feature Acquisition",
        "authors": ["Yifan Wang"], "source": "https://arxiv.org/abs/2611.35636", "first_public_date": "2026-11-26",
        "publication_year": 2026, "publication_month": "2026-11", "venue": "preprint; formal venue/date not verified", "venue_date": None,
        "version": "v1", "version_date": "2026-11-26", "reading_version": "arXiv v1 (2026-11-26)",
        "source_domain": "医院化验项目的预算型主动获取；医生选择造成临床 MNAR",
        "method_family": "因果去混杂 + Bellman 序贯规划 + budgeted active feature acquisition",
        "why": "只能有条件借鉴主动获取的决策结构：临床上未做某项化验可能包含医生判断，几何上未见某表面由形状、视角及遮挡物决定；二者都不是随机缺失，但生成机制并不同构。借鉴点是审查观察策略与缺失偏差，而非把临床 MNAR 公式直接用于遮挡恢复。",
        "paper_contribution": "LIBRA 以 within-available counterfactual centroid 和 Bregman 正交投影处理观测日志中的 MNAR 选择偏差，不用 propensity 比率除法；以闭式效用、EMA Double-Q 的梯形 Area-Bellman 备份和群体预算分配做多步特征获取。临床落地是选择下一化验/停止，另有七个公开数据集。",
        "problem_gap": "第一层：未测化验不等于随机空值，医生因未完整记录的病情判断选择检测。第二层：该潜在因素同时影响检测选择与结局，回顾日志容易把选择相关性误作检测的干预价值。源问题是临床指征混杂，不是相机射线遮挡。",
        "related_work_scope": "核对论文针对 feature acquisition、MNAR/selection bias 与 MDP/Bellman planning 的设定；重点比较静态缺失插补与逐步 acquisition 的目标区别。未做穷尽查新。",
        "author_evidence": "源文摘要报告 70 次盲测、七个公开数据集及 75,482 次 ICU stay/77 家医院的临床分析，并报告顺序获取 AUC、预算分配、MNAR 压力测试与诊断采血量；均为作者报告，本地未复现。没有二维 amodal mask 或隐藏几何实验，临床结果不能证明视觉迁移有效。",
        "unresolved": "从表格特征到视角/触觉动作不是变量替换：动作改变可见区域、代价和后续缺失模式，图像观察噪声/身份错配也可能违背其因果结构。",
        "causal_chain": "已测特征+检测指示+剩余预算 → 双尺度 belief predictor 与反事实质心 → Bregman 正交去偏、闭式潜势及 Area-Bellman 训练目标 → 获取下一特征组或停止 → 改善源协议的获取轨迹面积/群体配额折中 → 质心、可用组或迁移校准假设不满足会破坏效用解释。此链不把医生判断替换成几何遮挡真值。",
        "target_pipeline": "未运行目标改造：遮挡椅子 RGB-D → K=8 个形状候选及 measured/unknown 来源图 → 在候选后增加视角决策器，状态含相机轨迹、实际可见性、对象对应和剩余成本，动作仅为可达离散相机位姿。新帧通过标定/身份门控后更新可见表面，输出下一视角或停止，不输出隐藏真值。训练价值目标可由完整扫描离线衡量隐藏拓扑辨别增益，并扣移动/采集/推理成本；部署只用学习价值与新实测，不能查询扫描。观察策略的选择概率要实际记录，只有存在可识别混杂及覆盖时才考虑去混杂项，否则先用无去混杂规划基线。",
        "conditions": "序贯日志或模拟环境覆盖可达动作，记录动作/观测/奖励/预算；潜在混杂假设可审查且目标价值不外推到无覆盖动作；对象身份/相机坐标可靠。去混杂不能替代动作支持集。",
        "mismatch": "特征缺失和空间遮挡不是同一分布；主动动作会改变视场并可能改变物体状态，MNAR 模型外推和 reward proxy 可能错。",
        "counterexample": "策略反复去看模型最不确定但视角被玩具永久遮挡的方向；估计 acquisition reward 高，却永远没有新增几何证据。",
        "minimum_experiment": "同一 24 个完整扫描对象、同一初始视角、最多 4 次视角、相同总移动距离与推理预算比较 random、entropy-greedy、LIBRA直接视角离散化、候选 disagreement + LIBRA 改造、去掉 deconfounding 消融；报告新增可见面积、hidden part ambiguity reduction、真实拓扑识别、动作成本与失败组。",
        "applicability": {"2d_amodal": "只帮助决定再取哪张图；单图完整mask生成本身不能直接迁移。", "visible_3d": "适合把主动视角选择作为重建器外层策略，需有实际相机动作与观测增益。", "3d_amodal": "可选择能区分隐藏候选的视角；不能把 value 变成隐藏表面监督。"},
        "ideas": [
            idea("真实遮挡的 MNAR 是否比随机mask更改变视角价值", "检验隐含前提", "在同一对象上固定遮挡物/相机轨迹，构造随机删像素与真实结构遮挡两种缺失机制，观察同一策略偏好。", "在随机 mask 验证收益不能代表结构相关遮挡下的可识别视角价值。", "等训练/测试对象和4视角预算，按遮挡来源分组测 action regret、真新增可见面及拓扑区分。", "只有显式遮挡模式条件化后真实遮挡分组收益稳定，支持机制迁移。", "两种掩码下无差别则可能缺失机制不是瓶颈或实验强度不足。", "如果两个数据集的缺失结构没被控制，无法识别 MNAR 差异。", "把非模态里的 MNAR 问题变成动作层可测试变量。", "策略可能利用仿真渲染器偏差。", "LIBRA 的源目标是特征 acquisition，不等于形状补全准确率。"),
            idea("反事实动作日志是否能识别被遮挡视角的边际价值", "反事实/失败诊断", "记录可达候选动作及选择概率；随机化一部分低成本视角作覆盖，离线重放对比只看被选动作的估值。", "没有动作 overlap 的区域无法由 Bellman 估值安全外推。", "相同路径成本下统计 propensity 分层的 value calibration、动作 regret 与未观测候选误差。", "探索覆盖不足组的置信区间变宽并正确拒答，支持识别边界。", "若离线估值在无 overlap 视角也校准，可能依赖仿真 oracle 而非真实数据。", "支持集未覆盖待测动作则无信号，不算策略失败。", "避免把估值数值误解为真实信息。", "获取无偏探索数据会额外耗时。", "用源去混杂检查设计主动观测日志。"),
            idea("候选差异+预算 Bellman 规划用于 3D amodal", "三维 amodal 连接", "把 state 设为当前 RGB-D、K个完整候选、对象ID/pose、测量来源；动作取一个可达 view，奖励候选在扫描真值或新实测下的 posterior discrimination。", "候选差异视角能比通用 entropy 视角更快排除错误几何，但只在能看到分歧部件时成立。", "固定K=8和4视角/移动预算，比较随机、最大可见面积、LIBRA直接、目标 reward、删MNAR状态变量。", "真实隐藏拓扑辨别提升且可见表面无损、成本更低，才支持。", "若只提升面积/观感不提升扫描拓扑，reward proxy失败。", "所有候选差异都不可达则应输出未判定。", "将 active feature acquisition 落到具体视角决策。", "真值只可用于离线评价，不可泄漏部署 reward。", "这是未运行的外接视觉规划假设。"),
        ],
        "sources": ["https://arxiv.org/abs/2611.35636", "https://arxiv.org/html/2611.35636v1"],
        "evidence_status": "Official arXiv v1 record and source paper checked; no PDF downloaded; no local code or transfer experiment run.",
    },
    {
        "id": "arxiv:2512.04954", "arxiv": "2512.04954", "slug": "likelihood-weighted-normalizing-flows", "role": "browse",
        "title": "Amortized Inference of Multi-Modal Posteriors using Likelihood-Weighted Normalizing Flows",
        "authors": [], "source": "https://arxiv.org/abs/2512.04954", "first_public_date": "2025-12-04",
        "publication_year": 2025, "publication_month": "2025-12", "venue": "preprint; formal venue/date not verified", "venue_date": None,
        "version": "v1", "version_date": "2025-12-04", "reading_version": "arXiv v1 (2025-12-04)",
        "source_domain": "非线性逆问题中的多峰贝叶斯后验近似",
        "method_family": "likelihood-weighted normalizing flows + 多模态/混合先验的摊销后验采样",
        "why": "单视角隐藏形状不是一个唯一答案；最危险的是回归或单峰解码把两种拓扑平均成不存在的折中。该文研究多峰后验与观测似然怎样共同保留多种解释，结构上接近 shape prior 与 RGB-D/silhouette evidence 的分离。",
        "paper_contribution": "以 likelihood-weighted normalizing flow 做摊销后验近似，关注多模态逆问题而不是只输出单个 MAP/平均解。",
        "problem_gap": "逆问题观测对多个潜变量解都兼容；第一层是病态算子让多个解投影近似一致，第二层是单峰近似/普通误差最小化会压扁模式或偏向先验常见解。",
        "related_work_scope": "核对 flow posterior、inverse-problem likelihood conditioning 和 multimodal posterior sampling；与单点回归、MAP 和随机但未按似然评估的生成采样区分。",
        "author_evidence": "arXiv v1 题名、摘要、公式/实验段落提供后验近似及对比证据；论文不是 3D amodal 系统，候选是否对应真实物体仍取决于观测算子和独立真值。",
        "unresolved": "若 forward renderer、噪声或几何先验失配，似然权重会校准错误；模式丰富不代表模式覆盖了真实隐藏拓扑。",
        "causal_chain": "可见轮廓/深度 y → shape latent x 与明确 forward model g(x) → p(y|x) likelihood 与 p(x) prior 下加权训练/采样 → 输出按证据权重排序的多 mesh posterior candidates → 不再平均不可兼容形状 → renderer 或误差模型错时会自信地重排错误候选。",
        "target_pipeline": "输入一把被桌子挡住的椅子 mask、可见 RGB-D、相机参数；完整形状 latent x 经可微/可近似投影器产生可见 silhouette、depth、free-space residual。把 normalizing flow 插在现有 mesh prior 与观测拟合之间，输出 K 个 mesh 及权重；可见深度监督/渲染 likelihood 使用传感器误差，隐藏扫描只作训练和 held-out 评测。",
        "conditions": "需要可核 forward operator、真实深度/轮廓噪声模型、训练分布支持替代拓扑、候选权重和覆盖率有独立验证。",
        "mismatch": "论文逆问题测量模型与真实RGB遮挡、实例身份和结构相关缺失可能不同；渲染一致性不能充分监督背面真实外观。",
        "counterexample": "两种背面结构在所有已观察视角下投影完全相同，错误 prior 给某种椅子概率更大；后验多峰完整保留但没有新测量仍不能知道哪个实例是真的。",
        "minimum_experiment": "同一完整扫描椅子/遮挡视角和同参数预算比较单点回归、原 LWNF 映射、目标 likelihood+显式mask/unknown改造、删 likelihood weight 消融；固定K与总 flow evaluations。测可见残差、隐藏 surface/topology、mode coverage、权重校准、推理时延。",
        "applicability": {"2d_amodal": "可对完整mask/隐藏轮廓给候选集合；像素似然不验证被挡处外观。", "visible_3d": "适合多解位姿/表面后验，但深度forward model必须可信。", "3d_amodal": "概念上强对应：输出多种完整形状解释并按实测加权；无独立可辨证据时只能报告候选/不确定性。"},
        "ideas": [
            idea("隐藏结构候选是否覆盖真实扫描模式", "检验隐含前提", "构造可见投影几乎相同的椅子拓扑对，比较 flow posterior 的候选中是否包含对应完整扫描模式。", "可见似然只能排序投影差异，不能弥补 prior support 缺失。", "同K/采样步数，报告 hidden topology recall、posterior mass、visible fit 与两次独立视角验证。", "真值模式包含且新增视角后 posterior 质量转向真结构，说明似然驱动有效。", "只有可见F提高而真值模式缺席，说明候选支持集问题。", "扫描未覆盖或投影两模式未匹配时不构成检验。", "把多模态保留从视觉展示转化为真实模式覆盖检验。", "对相似物体拆分不严会泄漏形状记忆。", "与源后验逼近目标同构，但源未测试 amodal shape。"),
            idea("似然权重移除后错误先验是否伪装成多样性", "反事实/失败诊断", "同初始化和K，比较似然加权、无权重flow、随机 prior samples；逐级加传感噪声错配。", "候选熵高不是证据充分；没有有效 likelihood 时错误 prior modes也可显得多样。", "锁定模型量、训练更新、采样调用，测可见残差-隐藏真值联合校准和排序。", "加权在匹配噪声下提高真实扫描排序，错配噪声下变坏，能定位似然契约。", "无权重一样或更好且保真，源关键机制迁移依据不足。", "如果三种设置观测残差差异不够，试验无判别力。", "判定“模式数”与“有证据支持的候选”不是同一指标。", "必须建立可靠成像噪声模型。", "直接删除关键似然权重机制做反事实。"),
            idea("证据分层后验支持三维 amodal 候选", "三维 amodal 连接", "以可见 depth/silhouette/free-space作为likelihood，以shape prior作为base；输出 K mesh 和每面 measured/prior/unknown 标签，碰到新视角才更新。", "来源分离可避免未知区被错误当空或生成先验被当作观测。", "固定12个对象与K=8，直接源、目标forward model、移除source label三组；量visible/hidden误差、覆盖率与冲突。", "真值覆盖与来源校准同步提高且visible不退才支持。", "只提高可见渲染而隐藏扫描不改善，不能称真实恢复。", "所有模式同 projection 等价则应保留未判定。", "建立posterior candidates和per-face evidence的接口。", "似然模型、对象身份与相机误差会互相混淆。", "在生成器外部接多模态逆问题机制；研究假设未运行。"),
        ],
        "sources": ["https://arxiv.org/abs/2512.04954", "https://arxiv.org/html/2512.04954v1"],
        "evidence_status": "Official arXiv v1 public 2025-12-04; source method and evaluation inspected; no PDF download or target run.",
    },
    {
        "id": "arxiv:2505.06182", "arxiv": "2505.06182", "slug": "apple-active-perception", "role": "browse",
        "title": "Apple: Toward General Active Perception via Reinforcement Learning",
        "authors": ["Tim Schneider", "Cristiana de Farias", "Roberto Calandra", "Liming Chen", "Jan Peters"], "source": "https://arxiv.org/abs/2505.06182v6", "first_public_date": "2025-05-09",
        "publication_year": 2025, "publication_month": "2025-05", "venue": "preprint; formal venue/date not verified in this pass", "venue_date": None,
        "version": "v6", "version_date": "2026-05-11", "reading_version": "arXiv v6 (2026-05-11), Apple; v1 (2025-05-09) used the TAP acronym",
        "first_public_title": "Active Perception for Tactile Sensing: A Task-Agnostic Attention-Based Approach",
        "source_domain": "强化学习驱动的通用主动感知",
        "method_family": "任务奖励下的 sequential active perception / RL policy learning",
        "why": "补全器常把观察固定成一张图，但隐藏形状可能要通过转相机或触碰才能辨别。APPLE适合作为“下一步该观测什么”的来源方法；其 RL 策略不会自动成为完整三维形状生成器。",
        "paper_contribution": "以 reinforcement learning 统一学习主动感知行为，目标是跨任务的观测与动作决策而非单次静态识别。",
        "problem_gap": "被动视觉对遮挡结构缺少直接信息；第一层原因是传感器当前视角受遮挡，第二层原因是只优化当前预测会忽略动作改变未来可见证据与采集成本。",
        "related_work_scope": "核对官方 arXiv API 返回的版本化记录：v1 首发日/标题、v6 修订日/标题和作者一致性；区分主动感知决策与静态几何生成。正式会议记录本轮未独立核验。",
        "author_evidence": "官方 arXiv API 给出同一 ID 下 v1（2025-05-09）与 v6（2026-05-11）；标题从 Active Perception for Tactile Sensing: A Task-Agnostic Attention-Based Approach 改为 Apple: Toward General Active Perception via Reinforcement Learning，作者均为 Schneider、de Farias、Calandra、Chen、Peters。v1 摘要将 TAP 作为方法缩写，不能把 TAP 误写成 v1 论文标题。源评测针对主动触觉感知，不能直接证明隐藏几何正确。",
        "unresolved": "策略的奖励是否真实代表新几何证据，训练环境可达动作/视觉仿真与真实传感器之间的差异；同一策略也可能奖励容易但无判别价值的视角。",
        "causal_chain": "当前图像与任务状态 → action-conditioned belief/policy → RL reward及长期return → 选视角/动作 → 取得可能减少歧义的新观测 → 奖励或仿真偏差会学到方便但不揭示隐藏结构的动作。",
        "target_pipeline": "输入被遮挡的杯子/椅子 RGB-D 与 K 个 shape candidates；在第一次几何候选后插入policy，动作是可达相机位姿或一次触觉接触，状态含可见面、unknown mask、候选差异、identity/pose置信和成本。新观测仅写入可见证据层，输出更新后的候选分布。训练用带CAD/扫描与模拟遮挡的序贯轨迹，部署 reward 不读隐藏 GT。计入动作时间、可见面积与模型调用。",
        "conditions": "有可靠动作/观测模型、身份跟踪、可达性、不会改变目标几何或明确建模动作影响，reward不泄漏隐藏真值。",
        "mismatch": "active perception策略可以预测何时/看哪，不负责输出完整mesh；静态可见重建易得到 reward，但隐藏补全要用扫描另行评测。",
        "counterexample": "策略不断观察同一高纹理正面，因为它快速降低分类损失，却始终看不到椅背横撑；策略成功率上升，完整隐藏拓扑无进展。",
        "minimum_experiment": "冻结同一重建器和K=8候选，最多3次视角动作、同移动距离/采集时长/计算预算比较 random、entropy、active-RL原式离散视角、候选差异reward改造和去掉unknown状态消融。测可见面增益、扫描隐藏拓扑/几何、错误候选淘汰率和动作成本。",
        "applicability": {"2d_amodal": "能主动取另一张图辅助 mask 边界，但无新显露时不能提供隐藏外观真值。", "visible_3d": "较适合主动视角/触觉获取新表面；需计入时延和姿态质量。", "3d_amodal": "能挑选区分隐藏候选的证据动作；不能把策略 belief 当真实表面。"},
        "ideas": [
            idea("低可见性区域是否获得高信息价值动作", "检验隐含前提", "按遮挡比、候选结构差异和动作可达性分层，检验学习policy选择是否针对歧义部件，而不是纹理/分类捷径。", "任务回报高不必然表示隐藏形状信息增加。", "相同动作数/路程，记录所选视角实际新显露部件、候选淘汰和scan topology正确率。", "高收益动作同时显露候选分歧部件并改善隐藏扫描正确率，才支持。", "只提升分类reward或visible IoU，则不是 amodal 证据。", "场景根本无法看到差异部件时无信号。", "测量主动感知与形状任务目标一致性。", "需足量序贯轨迹与防止GT奖励泄漏。", "检验源active perception奖励能否表示amodal证据价值。"),
            idea("奖励捷径的反事实：高纹理但无新几何", "反事实/失败诊断", "在固定相机动作集合中加入只改变纹理信息、不改变可见几何的视角，与显露隐藏部件的动作配对。", "RL可能学到低代价的类别识别捷径，而非识别隐藏形状。", "控制动作数、奖励权重、候选生成量，分别计分类、visible、hidden scan指标。", "纹理动作赢得分类奖励但几何动作赢隐藏拓扑，说明原 reward不适合作 amodal。", "两动作都带来几何新证据且效果接近，则未证实捷径。", "如果两个动作可见域重叠，无法识别纹理因素。", "提示将任务reward绑定到新观测证据而非单一识别结果。", "奖励重设计可能降低原任务识别性能。", "源论文是策略学习，不把源任务成绩外推到重建。"),
            idea("用 RL 主动补拍来校验三维 amodal 多候选", "三维 amodal 连接", "输入RGB-D和mesh候选差异，动作选择能看到分歧部件的可达相机位姿；新深度更新候选权重并标记视角来源。", "candidate-aware reward比通用uncertainty更能降低拓扑歧义，但只在动作真的有新可见面时成立。", "同3次拍摄和路径长度，比 random、entropy、APPLE原式reward和target改造；leave-object-out扫描评价。", "hidden-topology error/错误候选存活率降且visible不退才支持。", "若只改善mask或mesh正面，则不支持隐藏几何证据。", "动作集没包含能区分候选的视角时正确结果是保持多解。", "让主动观测和 amodal 候选更新组成可测试闭环。", "policy deployment和相机运动成本可能超过收益。", "迁移的是动作决策机制，不是源策略当作mesh decoder。"),
        ],
        "sources": ["https://arxiv.org/abs/2505.06182v1", "https://arxiv.org/abs/2505.06182v6", "https://arxiv.org/html/2505.06182v6"],
        "evidence_status": "Versioned metadata checked via official arXiv API; v1 and v6 share authors but have different titles, with TAP appearing as the v1 method acronym. Venue not independently verified. No PDF downloaded and no transfer experiment run.",
    },
    {
        "id": "arxiv:2610.18113", "arxiv": "2610.18113", "slug": "pemix", "role": "browse",
        "title": "When Missingness Follows the Graph: Beyond Feature Propagation for Missing Features",
        "authors": [], "source": "https://arxiv.org/abs/2610.18113", "first_public_date": "2026-10-13",
        "publication_year": 2026, "publication_month": "2026-10", "venue": "preprint; formal venue/date not verified", "venue_date": None,
        "version": "v1", "version_date": "2026-10-13", "reading_version": "arXiv v1 (2026-10-13)",
        "source_domain": "图节点特征的结构相关缺失与图表示学习",
        "method_family": "graph-conditioned missingness representation / PEMix；区分 feature propagation 与缺失结构建模",
        "why": "遮挡缺失受空间图关系控制，不是均匀随机mask；目标可把节点换成部件、边换成接触/连接关系，研究缺失模式如何影响表示。它提供的是结构化推断机制，不会直接生成遮挡后的真实几何。",
        "paper_contribution": "针对 missingness follows graph 的节点特征缺失，不满足简单 feature propagation 的情形，提出 PEMix 结构化方法。",
        "problem_gap": "普通图传播从邻居复制特征；第一层问题是邻居特征本身可能也缺失/有偏，第二层是缺失事件沿图结构相关，传播会把一类局部缺失偏差扩散成全图表示偏差。",
        "related_work_scope": "核对图神经网络 feature propagation、图缺失值插补和 graph missingness 的设定，区分“利用已观察邻居补特征”与“显式建模缺失模式”。不把图上的mask指标直接当遮挡重建结果。",
        "author_evidence": "官方 arXiv v1 方法/基准针对图节点特征缺失；证据范围是图学习和给定缺失机制，未评估二维完整mask或三维隐藏表面。",
        "unresolved": "图结构本身若由错误几何或分割建立，结构先验会传播错误；missingness机制跨域/少见拓扑下表现需独立测。",
        "causal_chain": "部分观测节点特征+图结构+mask → 缺失机制条件化的表示/混合先验 → 图监督/缺失预测信号 → 对未知节点使用关系而非简单复制 → 可能减少结构相关missingness bias → 错图边、错误对象归属或无可观察邻居会形成先验泄漏与平滑过度。",
        "target_pipeline": "输入被遮挡家具的可见部件特征和候选部件图，节点=椅腿/横撑/座面、边=支撑/连接；visibility mask 单独作为缺失过程，unknown节点不当负样本。PEMix式表示插入部件特征编码器后、形状decoder前，输出部件属性/可见状态分布；训练用合成完整CAD遮挡标签和真实可见一致性，完整隐藏面仅由扫描评估。成本是图编码/边状态和拓扑构建。",
        "conditions": "部件图真实反映结构、节点/边有身份标签、遮挡过程作为条件输入、训练涵盖图拓扑变化。",
        "mismatch": "网络节点属性插补并不等于补空间几何；完整闭合外轮廓与开放部件链的拓扑不能统一平滑，缺失图特征统计也不一定代表像素遮挡。",
        "counterexample": "两个零件相互靠近但不连接，误建一条边后，图传播把遮挡物外观/错误部件属性复制给目标隐藏节点，结果拓扑更连贯却更错。",
        "minimum_experiment": "同一对象/图节点/hidden labels，匹配节点维数、边数、参数量、训练更新和候选数比较 source PEMix直接、部件图改造、删除缺失模式分支、普通feature propagation。按随机/MNAR/图拓扑偏移三组报告 missing attribute、mask/部件拓扑、visible depth、hidden scan误差和时延。",
        "applicability": {"2d_amodal": "可调节边界/部件关系特征，不能直接将缺失图节点预测改称完整像素外观。", "visible_3d": "帮助部件间关系表示；真实点云和相机对应仍由几何模块负责。", "3d_amodal": "可作为形状decoder前的关系条件/候选传播，必须避免错误图连接导致形状过平滑。"},
        "ideas": [
            idea("可见性缺失是否沿部件图传播", "检验隐含前提", "人工设置同总缺失率但不同遮挡顺序：按单部件、邻接部件成簇、远部件独立；比较模型对未见节点属性/结构的误差。", "整体缺失比例不足以描述结构相关遮挡，图条件缺失表示应在成簇模式显出差异。", "相同CAD图、节点数、缺失率、training budget，报每类隐藏部件F、topology和校准误差。", "PEMix式模型只在图相关缺失下超propagation且不破坏可见面，支持结构机制。", "无差异说明关系条件无增益或变量定义不对。", "没有把缺失分布/图拓扑独立操纵就不能归因。", "把MNAR的结构来源变成明确测试分组。", "合成遮挡过于规则可能不能代表真实遮挡。", "源论文缺失机制研究向部件图的迁移假设。"),
            idea("错误边的反事实传播", "反事实/失败诊断", "保持图节点与特征不变，随机反转/删除一条支撑边，跟踪错误预测是否沿消息传递扩大。", "图先验可把局部错误放大，尤其节点本身无观测时。", "同样参数/层数对比PEMix、feature propagation、无图；度数匹配并报告错误影响半径。", "边错时PEMix的误差范围/扩散可定位其失效触发器。", "若预测对边扰动不敏感，模型可能不使用图结构。", "若边破坏同时改了连通分量，需拆因子再判。", "寻找图方法在 amodal 迁移的最危险错配。", "边标签噪声需真实测量模型。", "反事实测试源图条件机制，而非主张所有结构先验都坏。"),
            idea("证据分级部件图用于三维 amodal", "三维 amodal 连接", "每个部件节点带measured/prior/unknown来源，边带contact/kinematic/appearance关系；只用measured点约束几何，图先验提出hidden部件候选。", "来源分层能防止邻居生成特征被当成真实几何传回。", "固定12类别对象、CAD扫描、遮挡比例和图预算，比source direct、target graph、删除source labels；测部件检出/拓扑/隐藏表面和成本。", "目标图减少hidden部件误差且能在错误边反例保持低信心，支持迁移。", "仅更平滑或mask连贯，扫描几何不改善则不支持。", "真值结构不在图表示或节点无法观测时无信号。", "用图作可审计关系先验，而不是直接当几何值。", "标注接触/连接关系昂贵且不同品类拓扑变异大。", "目标改造未运行，也不是PEMix提供三维重建证据。"),
        ],
        "sources": ["https://arxiv.org/abs/2610.18113", "https://arxiv.org/html/2610.18113v1"],
        "evidence_status": "Official arXiv v1 date/title and paper's graph-missingness scope checked; no PDF download or target experiment.",
    },
    {
        "id": "arxiv:2612.08018", "arxiv": "2612.08018", "slug": "delphi-4d-motion", "role": "browse",
        "title": "Beyond the Visible: Learning Dense 4D Motion in Contact-Rich Deformable Worlds",
        "authors": ["Li-Xuan Peng", "Po Yi Wu", "Yu-Tsen Tsai", "Tsung-Wei Ke", "Min Sun"],
        "source": "https://arxiv.org/abs/2612.08018", "first_public_date": "2026-10-01",
        "publication_year": 2026, "publication_month": "2026-10", "venue": "preprint; formal venue/date not verified", "venue_date": None,
        "version": "v1", "version_date": "2026-10-01", "reading_version": "arXiv v1 (official history says 2026-10-01; ID-month conflict unresolved)",
        "source_domain": "接触丰富可变形物体的稠密4D位移场预测",
        "method_family": "vision-conditioned implicit displacement fields + ADYTON volumetric material-point supervision",
        "why": "DELPHI明确预测可见点以外的变形位移场；和动态三维 amodal 状态有关，但它预测的是随时间变化的运动，不是静态完整外形生成器。它可启发如何让 query 坐标脱离输入点集，但不会凭空证明隐藏形状真值。",
        "paper_contribution": "ADYTON模拟基准为完整3D体内material points提供轨迹标签；DELPHI用vision-conditioned implicit displacement field把空间查询与输入几何解耦，并报告可见/未观测区域运动预测。",
        "problem_gap": "point-based动态模型依赖传感器已经看到的点并缺体内稠密轨迹监督；第一层因此无法查询不可见表面/内部，第二层真实传感器没有模拟器的privileged correspondence，而监督数据又往往只覆盖可见表面。",
        "related_work_scope": "核对point-based tracking/scene flow、deformable dynamics与implicit neural fields；区分动态位移场、完整静态mesh和material-point标签。",
        "author_evidence": "作者在十类接触丰富模拟变形任务提供全3D材料点轨迹；摘要报告可见面接近强基线并扩展至未观测区域。训练来自模拟器，现实物体/材质和跨实例隐藏几何不能由该摘要结论外推。",
        "unresolved": "静态几何初始状态、跨时间身份、接触/材料域差异和传感器对应需要分开验证；arXiv ID 2612 与官方 v1历史注明 2026-10-01 的月份不一致，具体最早公开日待进一步核对。",
        "causal_chain": "monocular RGB-D与时间状态 → 连续空间query q + vision-conditioned displacement field → 模拟材料点监督/动态损失 → 对visible或unobserved coordinate预测Δx(q,t) → 扩展到未观测的运动状态 → 若身份/接触/模拟材料错配，连续场也会平滑传播错误运动；其输出仍是motion，不是static hidden surface evidence。",
        "target_pipeline": "输入两帧被遮挡的可变形布料 RGB-D 与对象身份；在追踪器输出后，用候选初始形状 latent 提供 query coordinates，预测可见与未知区域 Δx(q,t)。可见深度/光流为传感器约束，模拟材料点轨迹只作训练监督；未知区域标prior-driven dynamics，不更新成measured geometry。输出动态候选场和残差，不把流场当完整网格。成本包括时间采样、连续query、材料/身份关联和模拟数据生成。",
        "conditions": "对象身份/时间对应可靠，材料与接触条件训练覆盖，模拟到真实域差用真实多视角/触觉验证，初始几何误差单独管理。",
        "mismatch": "4D motion field预测非静态形状；均匀平滑的位移可在隐藏连接错误时仍让动画好看。模拟中完整 material correspondence 是现实传感器通常没有的 privileged signal。",
        "counterexample": "布料背面真实有夹层/接触点，模拟训练没这种接触；模型生成连续平滑位移但把两个物理上分离层连成同一运动，visible flow看似准而隐藏结构错误。",
        "minimum_experiment": "同一动态扫描/CAD变形序列、相同帧/点数/implicit queries和参数预算比较 point baseline、原DELPHI可用公开实现、加静态shape/evidence labels改造、去contact或hidden query supervision消融。按可见/遮挡表面/体内分层测位移、拓扑、接触错误、跨材质泛化与时延。",
        "applicability": {"2d_amodal": "只能通过投影动态约束 mask 边界/时序连贯，不是隐藏外观补全。", "visible_3d": "可作为可见几何之后的动态场估计器，需有多帧相机/对象对齐。", "3d_amodal": "可研究隐藏部分随时间运动/形变；静态完整mesh还需独立生成和扫描验证。"},
        "ideas": [
            idea("隐式场是否因查询坐标解耦而覆盖未观测运动", "检验隐含前提", "按训练/测试可见比例与接触类型划分，在同一物体完整模拟材料点上评估任意query位移。", "coordinate-query能力需与visibility/contact分层表现关联，整体平均可能掩盖隐藏崩溃。", "匹配query数、帧数、训练计算和序列拆分，分别报告visible/occluded/interior误差与接触类别。", "隐藏区域误差随可见监督变化较小且新接触也保持，支持源结论范围。", "只在同材质/同接触模板好则跨域前提不成立。", "划分若泄漏同一模拟轨迹，结果无效。", "单独检验隐式query表示的可观测性边界。", "仿真材质参数和motion GT含系统误差。", "源结论是4D运动，不是静态 amodal mesh。"),
            idea("privileged correspondence移除的反事实", "反事实/失败诊断", "模拟训练时分别给/不给真实材料点对应，测试端只给真实RGB-D关联；逐步加身份错配与接触扰动。", "模型可能把模拟对应捷径当作视觉理解，部署到传感器点时失效。", "总网络/帧数/query budget相同，报告真实追踪误差、隐藏运动、分接触类别的结果。", "移除privileged correspondence后若大幅降分，需加入现实可用的显式关联机制。", "两设置无差别则强对应可能不是关键因素。", "如果测试关联质量未测，无法知道失败由模型还是tracker造成。", "揭示源训练信号和目标传感器证据的域差。", "现实体内位移GT获取很难。", "挑战作者摘要指出的点对应问题，不混同于生成形状。"),
            idea("动态隐藏候选的证据分层用于三维 amodal", "三维 amodal 连接", "给完整形状K个候选分别维护 measured surface与unknown surface；DELPHI式field预测每个候选在遮挡时段的运动，再由后续显露RGB-D排除不符合者。", "动态可见性可提供静态单帧没有的信息，但不能在不可靠身份/相机对齐时融合。", "同样本序列/候选数/帧预算，比较静态候选、直接motion field与source-separated dynamic候选；扫面作hidden geometry GT。", "后续显露观测能淘汰错误候选并降低隐藏扫描误差，且motion loss改善只是中介。", "motion变准但静态隐藏几何不变，不能宣称三维amodal提升。", "对象变形/拓扑切换使同一候选身份无定义时无信号。", "把动态场和完整形状估计拆成可追溯模块。", "身份、外参、接触材料与形状先验共变，消融要谨慎。", "目标方案是研究假设，不是DELPHI的原文任务结果。"),
        ],
        "sources": ["https://arxiv.org/abs/2612.08018", "https://arxiv.org/html/2612.08018v1"],
        "evidence_status": "Official arXiv page reports v1 2026-10-01; identifier month is 2612 and external records show later December timing, so exact earliest public date remains unresolved. 2026 year gate passes either way. Abstract/full-text source read; no PDF download or local experiment.",
        "metadata_anomaly": "arXiv identifier 2612 conflicts with displayed v1 history date 2026-10-01; preserve source-disclosed date but do not claim date is resolved.",
    },
]


def save_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def mini_markdown(record):
    first_title = record.get("first_public_title", record["title"])
    version_history = f"{record['reading_version']} · first-public version title: {first_title}"
    return f"""## {record['title']}\n\n- **ID / source:** `{record['arxiv']}` · {record['source']}\n- **First public date:** {record['first_public_date']} · **Version history:** {version_history}\n- **Formal venue date:** {record['venue_date'] or 'not verified'}\n- **Source domain / family:** {record['source_domain']} / {record['method_family']}\n- **Why it matters:** {record['why']}\n- **Transfer chain:** {record['causal_chain']}\n- **Concrete target pipeline:** {record['target_pipeline']}\n- **Necessary conditions:** {record['conditions']}\n- **Most dangerous mismatch:** {record['mismatch']}\n- **Strongest counterexample:** {record['counterexample']}\n- **Matched minimal experiment:** {record['minimum_experiment']}\n- **Evidence status:** {record['evidence_status']}\n\n"""


def build_daily_markdown(aris):
    deep = next(p for p in aris["entries"] if p["role"] == "deep")
    browse = [p for p in aris["entries"] if p["role"] == "browse"]
    parts = [f"# {DATE}｜1 篇精讀 + 5 篇跨領域泛讀\n\n本批全部按 **最早公开于 2025–2026** 的日期闸门选择。CODA 于 2026-09-22 首发。五篇泛读覆盖主动特征获取、贝叶斯多峰后验、强化学习主动感知、图缺失机制、可变形物体4D运动五个家族；不把跨域假设写成已验证收益。DELPHI arXiv编号月份与v1显示日期冲突，月份已明确标记未解。\n\n**精读与任务关系：** CODA 在未分割 RGB-D 场景中联合补全共享三维几何，再将环境和可移动对象分开。它与可见三维重建直接相关，也为三维 amodal 提供多候选结构，但“网格完整”不等于被遮挡的实例真实表面已测量。\n\n| 类型 | 论文 | 最早公开日期（已核/冲突） | 来源方法家族 |\n| --- | --- | --- | --- |\n"]
    for p in aris["entries"]:
        status = p["first_public_date"] + ("（官方日期冲突，见核验说明）" if p.get("metadata_anomaly") else "")
        parts.append(f"| {'精读' if p['role']=='deep' else '泛读'} | [{p['title']}]({p['source']}) | {status} | {p['method_family']} |\n")
    parts.append("\n## 精读\n\nCODA 图文读本与研究长文： [中英图文读本](longform/2026-12/coda-reader/paper.md) · [研究长文](longform/2026-12/coda.md)。PDF/Zotero哈希、来源映射和实验边界见 [audit](../../research/audit/2026-12-22.json)。\n\n")
    parts.append(mini_markdown(deep))
    parts.append("## 五篇泛读：机制映射与目标边界\n\n")
    for p in browse:
        parts.append(mini_markdown(p))
        parts.append("**三方向适用性：**\n\n")
        for k, value in p["applicability"].items():
            parts.append(f"- `{k}`：{value}\n")
        parts.append("\n**研究想法：**\n\n")
        for n, idea in enumerate(p["ideas"], 1):
            parts.append(f"{n}. **{idea['title']}（{idea['kind']}）**：{idea['steps']} 假设：{idea['hypothesis']} 最小实验：{idea['minimum_experiment']} 阳性/阴性/无信号：{idea['positive']} / {idea['negative']} / {idea['null']} 贡献与风险：{idea['contribution_and_risk']}；{idea['risk']}。与原论文关系：{idea['relation_to_source']}\n")
        parts.append("\n")
    parts.append("## 选择多样性与证据边界\n\n")
    parts.append("本批至少五种方法家族：预算 Bellman 决策、多峰逆问题后验、RL主动感知、图结构缺失、隐式4D运动。它们不是同一种生成骨干的换题。主动观测工作主要改变“下一步看哪里”，图缺失主要改变“关系怎样传播”，DELPHI主要输出位移场；后两者均不能替代静态隐藏几何测量。CODA代码/数据入口当前未可运行核验。六篇共18项迁移idea均未启动、未用GPU；无研究收益概率数字。\n")
    return "".join(parts)


def publish():
    aris_path = ROOT / "research/aris/2026-12-22.json"
    aris = {
        "date": DATE,
        "processed_at": datetime.now().astimezone().isoformat(),
        "effort": "lite/balanced; literature synthesis only",
        "order": ["research-lit", "idea-creator"],
        "experiment_status": "all transfer ideas unrun",
        "gpu_started": False,
        "entries": PAPERS,
        "method_family_count": 5,
        "date_gate": {"minimum": 2025, "all_selected_pass": True, "basis": "earliest source-disclosed public dates; Delphi exact month/date anomaly retained"},
        "limitations": ["No target transfer experiments were run.", "No GPU was started.", "Formal venue dates are null unless verified.", "DELPHI's arXiv identifier month and listed v1 date conflict.", "Idea novelty was not independently confirmed."],
    }
    save_json(aris_path, aris)
    deep = next(p for p in PAPERS if p["role"] == "deep")
    browse = [p for p in PAPERS if p["role"] == "browse"]
    selection = {
        "date": DATE, "deep": {"id": deep["id"], "title": deep["title"], "first_public_date": deep["first_public_date"], "why": deep["why"]},
        "browse": [{key: p[key] for key in ("id", "title", "first_public_date", "source_domain", "method_family", "why", "causal_chain", "target_pipeline", "conditions", "mismatch", "counterexample", "minimum_experiment", "evidence_status", "sources")} for p in browse],
        "method_diversity": {"count": 5, "families": [p["method_family"] for p in browse], "shortfall": None},
        "date_gate": {"minimum": 2025, "all_selected_pass": True, "delphi_anomaly": "arXiv ID month 2612 conflicts with v1 history date 2026-10-01; year remains 2026 under either date, exact first public date unresolved"},
        "not_selected": "Classical papers were background only. Selection favored transfer-mechanism diversity and verifiable source text; no old paper substituted for a recent one.",
    }
    save_json(ROOT / "research/selection-log/2026-12-22.json", selection)
    evidence = {"date": DATE, "sources": [{"id": p["id"], "title": p["title"], "first_public_date": p["first_public_date"], "first_public_title": p.get("first_public_title", p["title"]), "version": p["reading_version"], "sources": p["sources"], "evidence_status": p["evidence_status"], "metadata_anomaly": p.get("metadata_anomaly")} for p in PAPERS]}
    save_json(ROOT / "research/evidence/2026-12-22/primary-sources.json", evidence)
    batch = {
        "date": DATE, "deep_read": [deep["id"]], "browse": [p["id"] for p in browse],
        "status": "year gate passed; source-grounded; transfer experiments unrun; browser visual checks unavailable; static checks pending",
        "files": ["docs/md/2026-12-22.md", "docs/html/2026-12-22.html", "docs/md/longform/2026-12/coda.md", "docs/html/longform/2026-12/coda-reader.html", "docs/md/longform/2026-12/coda-reader/paper.md", "docs/md/longform/2026-12/coda-reader/source_map.json", "docs/md/longform/2026-12/coda-reader/translation_notes.md", "research/selection-log/2026-12-22.json", "research/aris/2026-12-22.json", "research/audit/2026-12-22.json", "research/audit/2026-12-22-reader-revision.json"],
        "papers": PAPERS,
    }
    save_json(ROOT / "data/daily_batches/2026-12-22.json", batch)
    daily_md = build_daily_markdown(aris)
    (ROOT / "docs/md/2026-12-22.md").write_text(daily_md, encoding="utf-8")
    page_html = markdown.markdown(daily_md, extensions=["tables", "fenced_code"])
    page = BeautifulSoup(page_html, "html.parser")
    for link in page.select("a[href]"):
        value = link["href"]
        if value.startswith(("#", "http:", "https:", "mailto:")):
            continue
        if value == "longform/2026-12/coda-reader/paper.md":
            link["href"] = "longform/2026-12/coda-reader.html"
        else:
            target = (ROOT / "docs/md" / unquote(value)).resolve()
            link["href"] = Path(os.path.relpath(target, ROOT / "docs/html")).as_posix()
    page_html = str(page)
    (ROOT / "docs/html/2026-12-22.html").write_text(
        '<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>2026-12-22 CV文献更新</title><style>'
        '*{box-sizing:border-box}body{max-width:1120px;margin:auto;padding:24px;color:#252b29;background:#fff;font:16px/1.8 system-ui,sans-serif;overflow-wrap:anywhere}a{color:#146a70}h1{font-size:28px;line-height:1.4}h2{font-size:23px;margin-top:2.1em;border-top:1px solid #d6dfdb;padding-top:18px}h3{font-size:19px}table{display:block;max-width:100%;overflow:auto;border-collapse:collapse}th,td{border:1px solid #bcc8c2;padding:8px 10px;min-width:120px;vertical-align:top}th{background:#edf4ef}li{margin:12px 0}code{overflow-wrap:anywhere}@media(max-width:520px){body{padding:15px;font-size:16px}h1{font-size:24px}h2{font-size:21px}}'
        '</style></head><body><p><a href="../index.html">文献归档</a> · <a href="../md/2026-12-22.md">Markdown</a></p>' + page_html + '</body></html>', encoding="utf-8")

    source_record = {"id": deep["id"], "arxiv": deep["arxiv"], "slug": deep["slug"], "title": deep["title"], "authors": deep["authors"], "role": "deep", "source": deep["source"], "original_source": deep["source"], "first_public_date": deep["first_public_date"], "publication_year": deep["publication_year"], "publication_month": deep["publication_month"], "venue": deep["venue"], "venue_date": deep["venue_date"], "version": deep["version"], "version_date": deep["version_date"], "reading_version": deep["reading_version"], "reading_date": DATE, "source_domain": deep["source_domain"], "method_family": deep["method_family"], "why": deep["why"], "pdf_downloaded": True, "pdf_downloaded_today": True, "pdf_path": ".work-2026-12-22/download-cache/CODA-2609.25654v1.pdf", "pdf_sha256": "74b3b2f199ff9fc2961199a61852a059720eb7c55756e77877845030e8daa963", "zotero": json.loads((ROOT / ".work-2026-12-22/zotero.json").read_text(encoding="utf-8")), "longform": "docs/md/longform/2026-12/coda.md", "reader": "docs/md/longform/2026-12/coda-reader/paper.md", "reader_html": "docs/html/longform/2026-12/coda-reader.html", "reader_source_map": "docs/md/longform/2026-12/coda-reader/source_map.json", "sources": deep["sources"], "evidence_status": deep["evidence_status"], "ideas": deep["ideas"], "research_lit": {"effort": "lite", "sequence": ["research-lit", "idea-creator"], "problem_gap": deep["problem_gap"], "author_contribution_and_evidence": deep["author_evidence"], "unresolved_gap": deep["unresolved"]}}
    browse_records = []
    for paper in browse:
        browse_records.append({"id": paper["id"], "arxiv": paper["arxiv"], "slug": paper["slug"], "title": paper["title"], "authors": paper["authors"], "role": "browse", "source": paper["source"], "original_source": paper["source"], "first_public_date": paper["first_public_date"], "first_public_title": paper.get("first_public_title", paper["title"]), "publication_year": paper["publication_year"], "publication_month": paper["publication_month"], "venue": paper["venue"], "venue_date": paper["venue_date"], "version": paper["version"], "version_date": paper["version_date"], "reading_version": paper["reading_version"], "source_domain": paper["source_domain"], "method_family": paper["method_family"], "why": paper["why"], "pdf_downloaded": False, "sections": [{"section": "核心机制和迁移边界", "content": paper["causal_chain"] + " " + paper["target_pipeline"]}, {"section": "反例与最小判别实验", "content": paper["counterexample"] + " " + paper["minimum_experiment"]}], "sources": paper["sources"], "evidence_status": paper["evidence_status"], "ideas": paper["ideas"], "applicability": paper["applicability"]})
    save_json(ROOT / "data/latest_papers.json", {"date": DATE, "count": 6, "deep_reads": [source_record], "browse": browse_records})
    save_json(ROOT / "data/daily_deep_read.json", {"date": DATE, "paper": source_record})
    save_json(ROOT / "data/daily_browse_notes.json", {"date": DATE, "count": 5, "downloaded": 0, "papers": browse_records})
    save_json(ROOT / "data/daily_paper_notes.json", {"date": DATE, "deep": source_record, "browse": browse_records})
    save_json(ROOT / "data/daily_longform_essays.json", {"date": DATE, "essays": [{"slug": "coda", "title": deep["title"], "path": "docs/md/longform/2026-12/coda.md", "reader": "docs/md/longform/2026-12/coda-reader/paper.md", "html": "docs/html/longform/2026-12/coda-reader.html", "status": "source-grounded; transfer hypotheses unrun"}]})
    monthly_path = ROOT / "data/monthly_deep_reads/2026-12.json"
    monthly = json.loads(monthly_path.read_text(encoding="utf-8"))
    if not any(item.get("id") == DEEP_ID for item in monthly.get("deep_reads", [])):
        monthly.setdefault("deep_reads", []).append({"id": DEEP_ID, "title": deep["title"], "slug": "coda", "original_source": deep["source"], "first_public_date": deep["first_public_date"], "publication_year": 2026, "publication_month": "2026-09", "reading_month": "2026-12", "path": "docs/md/longform/2026-12/coda.md", "reader": "docs/md/longform/2026-12/coda-reader/paper.md"})
    save_json(monthly_path, monthly)
    feed_path = ROOT / "data/feed_history.json"
    feed = json.loads(feed_path.read_text(encoding="utf-8"))
    if not any(item.get("date") == DATE for item in feed.get("days", [])):
        feed.setdefault("days", []).append({"date": DATE, "deep_read": DEEP_ID, "browse": [p["id"] for p in browse], "paper_count": 6, "method_families": 5, "year_gate_passed": True, "transfer_experiments_run": 0})
    feed["updated_at"] = DATE
    save_json(feed_path, feed)

    literature = ROOT / "docs/literature.md"
    text = literature.read_text(encoding="utf-8")
    if "## 2026-12-22" not in text:
        insertion = ("## 2026-12-22\n\n精读 **CODA**（arXiv v1 首发2026-09-22）：[研究长文](md/longform/2026-12/coda.md) · [图文中英读本](md/longform/2026-12/coda-reader/paper.md) · [交互网页](html/longform/2026-12/coda-reader.html)。重点是共享场景几何、可见深度锚和对象分解；生成隐藏面不是实例级真实测量。PDF已导入Zotero 2026/12，下载与storage SHA-256相同；代码/数据入口仍未核为可运行。\n\n五篇泛读（均2025–2026首发）：LIBRA（MNAR与预算Bellman）、Likelihood-Weighted Normalizing Flows（逆问题多峰后验）、APPLE（RL主动感知）、PEMix（图结构缺失）、DELPHI（稠密4D形变运动）。方法家族共五类；DELPHI官方v1日期与arXiv编号月份冲突，已保留未解状态。[当日分析](md/2026-12-22.md) · [ARIS](../research/aris/2026-12-22.json) · [审计](../research/audit/2026-12-22.json)。所有迁移实验未运行。\n\n")
        at = text.find("## 2026-12-21")
        text = text[:at] + insertion + text[at:] if at >= 0 else insertion + text
        literature.write_text(text, encoding="utf-8")
    index_path = ROOT / "docs/index.html"
    index = index_path.read_text(encoding="utf-8")
    line = '<li><a href="html/2026-12-22.html">2026-12-22 · CODA与五类迁移机制</a> · <a href="md/2026-12-22.md">Markdown</a></li>'
    if "html/2026-12-22.html" not in index:
        index = index.replace('<li><a href="html/2026-12-21.html">', line + '\n<li><a href="html/2026-12-21.html">', 1)
        index = index.replace("<li><a href=\"html/longform/2026-12/sam-3d-reader.html\">SAM 3D</a>", '<li><a href="html/longform/2026-12/coda-reader.html">CODA · 2026-12-22</a>：先补场景再分物体；可见深度锚与隐藏几何证据边界。</li>\n<li><a href="html/longform/2026-12/sam-3d-reader.html">SAM 3D</a>', 1)
        index_path.write_text(index, encoding="utf-8")
    long_index = ROOT / "docs/md/longform/2026-12/index.md"
    long_text = long_index.read_text(encoding="utf-8")
    if "coda.md" not in long_text:
        long_text += "- [CODA: Depth-Aligned Scene Completion and Object Decomposition](coda.md)｜阅读 2026-12-22，首发2026-09-22 · [中英图文读本](coda-reader/paper.md)\n"
        long_index.write_text(long_text, encoding="utf-8")
    zotero = json.loads((ROOT / ".work-2026-12-22/zotero.json").read_text(encoding="utf-8"))
    revision_audit = {
        "reading_date": DATE,
        "revision_date": datetime.now().astimezone().date().isoformat(),
        "paper": {"id": DEEP_ID, "title": deep["title"], "first_public_date": deep["first_public_date"], "reading_version": deep["reading_version"]},
        "reader_changes": [
            "Added a fully worked pixel-to-camera-to-world-to-coarse-voxel example with units and explicit axial-depth/calibration assumptions.",
            "Linked the example to DINO feature assignment and the coarse-support-to-fine-shape dependency; stated that occluded pixels are not hidden-surface measurements.",
            "Added a labelled toy nearest-code calculation showing that identity assignment changes ownership, not mesh geometry.",
            "Re-labelled English paragraphs and figure/table captions as independent paraphrases and kept Chinese teaching notes distinct.",
            "Preserved docs/md/longform/2026-12/coda.md; only the companion reader, renderer, source map, daily record and audit were revised."
        ],
        "evidence": {"paper_equation_E002": "PDF p.3 Eq. (1), checked against arXiv HTML v1.", "reader_derivation_E001": "Not a paper equation; standard pinhole teaching derivation with stated assumptions.", "input_example": "Hypothetical numbers only; not a CODA training example or reported result.", "assets": "Five locally extracted paper figures remain linked; selected tables are marked as partial transcriptions."},
        "zotero": zotero,
        "visual_acceptance": {"browser_access": "unavailable in this conversation", "desktop_screenshot": "not performed", "mobile_screenshot": "not performed", "directory_navigation": "not verified in a live browser", "language_toggle": "not verified in a live browser", "figure_zoom_and_close": "not verified in a live browser", "mathjax_rendering": "not verified in a live browser", "status": "unverified; do not interpret static checks as visual pass"},
        "static_validation": {"status": "pending", "note": "Filled by research/readers/validate_dec22.py after rebuilding the HTML."},
        "transfer_experiments": {"run": False, "gpu_started": False},
        "git": {"commit_and_push": "pending"}
    }
    save_json(ROOT / "research/audit/2026-12-22-reader-revision.json", revision_audit)
    daily_audit = {
        "date": DATE,
        "selection": {"deep_count": 1, "browse_count": 5, "minimum_first_public_year": 2025, "verified": True},
        "deep_read": {"id": deep["id"], "title": deep["title"], "first_public_date": deep["first_public_date"], "reading_month": "2026-12"},
        "source_version_check": {"id": "arxiv:2505.06182", "v1_date": "2025-05-09", "v1_title": "Active Perception for Tactile Sensing: A Task-Agnostic Attention-Based Approach", "v6_date": "2026-05-11", "v6_title": "Apple: Toward General Active Perception via Reinforcement Learning", "authors_consistent": True, "venue_verified": False},
        "zotero": zotero,
        "reader_revision": "research/audit/2026-12-22-reader-revision.json",
        "visual_acceptance": revision_audit["visual_acceptance"],
        "transfer_experiments_run": 0,
        "gpu_started": False,
        "static_validation": {"status": "pending"}
    }
    save_json(ROOT / "research/audit/2026-12-22.json", daily_audit)
    return {"date": DATE, "deep": deep["id"], "browse_count": len(browse), "ideas": sum(len(p["ideas"]) for p in PAPERS), "method_families": 5}


if __name__ == "__main__":
    print(json.dumps(publish(), ensure_ascii=False, indent=2))
