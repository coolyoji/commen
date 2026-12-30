"""Build the SAMVAS evidence-linked teaching reader and independent longform."""
from __future__ import annotations
import importlib.util
import json
import os
from pathlib import Path

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('reader29',HERE/'publish_dec29.py')
previous=importlib.util.module_from_spec(spec);spec.loader.exec_module(previous)
ROOT,DATE,BASE=previous.ROOT,'2026-12-30','docs/md/longform/2026-12'
WORK=ROOT/('.work-'+DATE);RD=ROOT/BASE/'samvas-reader'
pair,equation=previous.pair,previous.equation
BLOCKS,EQUATIONS=previous.BLOCKS,previous.EQUATIONS
core,shell=previous.core,previous.shell

def make_reader():
    t='''<a id="guide-start"></a>

# SAMVAS：车完全被挡住后，怎样不丢目标，又不把上一帧的猜测当事实？

2026-12-30精读 · 中文先行教学伴读 / English explanatory companion

**论文：** Adapting SAM2 for Video Amodal Segmentation with Self-Guided Temporal Propagation。作者Eunjin Son、Sang Jun Lee，原始出处arXiv:2612.04970，**首发2026-12-03**，读v1，PDF共8页。当前核到的是预印本；正式会刊与出版月份未核实，不借会议年份包装首发。阅读归档月份2026-12。

**与你任务的真实联系：** 本文直接做**视频二维完整mask**，输出被遮挡车身在每一帧的完整投影，不生成隐藏RGB纹理，也不输出深度、mesh或完整三维。对可见三维重建，值得借的是“哪些历史证据有资格被融合、目标身份如何跨遮挡保持”，不能把amodal mask内部所有像素抬成表面点。对完整三维amodal，它最多是多视角实例与投影约束接口，仍须相机、深度、三维表示与独立观测；二维轮廓相同的背面可以完全不同。

**贯穿输入，教学假设：** 行车视频中跟踪一辆小轿车。第1帧能看到大部分车，第2帧卡车挡住约七成，第3帧完全遮住，第4帧在右侧重新出现。给第1帧一个完整目标框，逐帧输出完整车mask。后文的像素坐标、可见比例和手算数是教学数字，不是作者新增实验。必须分清“当前直接看到”“过去同一实例看到”“模型根据先验补出”三类信息。

**阅读与许可：** 源PDF可提取文本，8页均提取并渲染；方法和关键图表用PDF图像与官方HTML互核，文本双栏错序以HTML/视觉为准。中文与英文为逐段对应的独立释义，额外中文教学另列，非整篇英文转载或全文翻译。覆盖摘要、引言、相关工作、全部方法编号式、结果、结论与局限；引用4处必要图摘录作批评讲解，不重刊全图集及参考文献。官方摘要页标明CC BY-NC-ND 4.0，不能当作允许改编或商业使用的CC BY许可；独立评论与有限图摘录不代表获得更广泛转载授权。无模型/GPU运行；全部目标改造、反事实和ideas均是未运行研究假设。

## 1. 摘要与引言：不是把“看不见”判断为“不存在”
'''
    t+=pair(1,'Abstract; §I pp.1–2',
        'SAMVAS从RGB视频和一个初始提示预测同一目标的逐帧完整mask。它基于SAM2，改用可见比例预测与可靠记忆筛选，并把上一帧完整mask的外接框作为下一帧提示。作者在MOVI-B、MOVI-D和KITTI报告优于表中对照的方法，不要求每帧提供外部可见mask、光流、位姿或深度。',
        'SAMVAS predicts framewise complete masks of one target from RGB video and an initial prompt. Built on SAM2, it predicts visibility, selects reliable memories, and uses the bounding box of the previous amodal prediction as the next prompt. The reported MOVI-B, MOVI-D, and KITTI results exceed the listed baselines without externally supplied visible masks, flow, poses, or depth in every frame.',
        '先问两层为什么：车被卡车挡住时，直接症状是mask缩成可见车头或消失；第一层原因是当前像素不足，旧记忆还可能混入卡车；第二层原因是预训练目标把可见性/存在性绑定，配合预测再入记忆产生闭环自强化。目标任务却要求“存在但不可见也继续估计”。改变存在判定与记忆路径解决这种目标错配，不会从没有观测的地方创造真形证据。')
    t+=pair(2,'§I–II pp.1–3',
        '作者将现有方案分为生成式补全与依赖逐帧辅助输入的视频方法。扩散方法有迭代采样开销；带可见mask、光流、位姿或深度的方案会受这些输入的获取与误差影响。SAM2本来具有记忆传播，但其可见区域偏好和目标存在分数会抑制完全遮挡目标。',
        'The paper contrasts generative completion with video methods that need auxiliary inputs in each frame. Diffusion entails iterative sampling, while visible masks, flow, poses, or depth require acquisition and can introduce errors. SAM2 already propagates memory, but its visible-region preference and object-presence score can suppress a fully occluded target.',
        '反向重建设计路径（我们的解释）：先保留SAM2现成的视频身份与图像表示；再把“该不该继续预测”和“该不该信这一帧”分开；最后只传粗位置而非整张旧mask，让当前形状有重新估计的余地。核心直觉用三句讲完：看不见不等不存在；低证据预测可以暂时输出，却不宜自动成为可靠记忆；下一帧需要位置线索，不必继承上一帧每个边界错误。这是基于源机制的解释，不是作者思考过程的可考记录。')
    t+='''## 2. 跟一辆车走完整pipeline

<a id="F001"></a>

![Figure 2，PDF第4页：上方编码/解码，下方绿色SPP与粉色VGMS](assets/pipeline.png)

**图注中文独立释义：** 当前帧特征读取筛选后的历史记忆，与提示一起解码完整mask、IoU和可见比例；绿色SPP由上次预测生成新框，粉色VGMS筛选历史帧且保留首帧。

**English paraphrase of figure caption:** Current features read selected memories and combine with a prompt to decode an amodal mask, IoU, and visibility; green SPP derives a new box from the preceding prediction, while pink VGMS selects memories and retains the first frame.

| 时间 / 步骤 | 输入证据→表示 | 操作与输出 | 新信息与错误传递 |
|---|---|---|---|
| t=1初始化 | RGB、初始完整框→图像/提示embedding | mask decoder给完整mask和分数；编码首帧记忆 | 框指定身份和空间范围；框错会长期锚定错目标 |
| t=2读历史 | 当前RGB特征+通过门槛的旧记忆/身份pointer | memory attention产生带时间上下文特征 | 历史观测补当前遮挡；错身份会把卡车当车 |
| t=2解码 | 上步特征+由t=1mask取出的框 | 当前完整mask、预测IoU、预测可见比例 | 车尾被挡仍可能由历史/先验估出；不等当前实测 |
| t=2写记忆 | 当前RGB特征+预测mask | 记忆编码后候选入库，再按双分数取用 | 低可见/低质量历史被过滤，首帧例外 |
| t=3全遮挡 | 当前无车像素+旧可靠记忆+前帧框 | 保持身份并给完整mask估计 | 没新车身证据；位置突变可使闭环失效 |
| t=4重现 | 新像素与旧状态冲突或吻合 | 重新估mask、更新提示/记忆 | 真重现可纠错，错prompt也可能持续锁错 |

'''
    t+=pair(4,'Figure 2; §III pp.3–5',
        '读图先看上方蓝色冻结模块与橙色可训练部分，再看下方两条回路。绿色框是mask到box再到prompt；粉色框是按IoU和visibility双条件选历史，蓝色虚线标出被选帧，首帧有锁定标记。火焰/雪花表示训练状态，绿色勾号表示筛选通过，不是实验成功率。',
        'Read the blue frozen and orange trainable modules at the top before the two lower loops. Green maps a mask to a box and then a prompt. Pink selects history using both IoU and visibility; blue dashed borders mark selected frames, and the first frame is locked. Flames and snowflakes denote training status, and green checks denote eligibility rather than empirical success rates.',
        '图里没有额外三维重建器，也没有独立传感器真值回路。memory-conditioned不是“真实条件”，只是读取了历史表示。t=3输出仍是状态估计/补全假设；只有t=4确实看见对应部位，才增加可反证的观测。图支持数据流设计，不能单独证明它抵抗任意长遮挡或未知物体运动。')
    t+='## 3. 输入与可训练部分：为什么不是零样本SAM2\n'
    t+=pair(3,'§III-A/B p.3; §IV-A p.5',
        '输入帧先经图像编码器，初始框的左上/右下角经位置编码形成提示embedding。实验框由第1帧GT完整mask导出，而不是GT可见mask。模型以SAM2.1 Hiera Base+初始化，在图像编码器attention中插LoRA，原权重冻结；完整微调mask decoder，prompt encoder与memory system冻结。',
        'The image encoder processes each frame, while positional embeddings of the initial box corners form prompt embeddings. The experimental initial box is derived from the first-frame ground-truth amodal mask, not its visible mask. SAM2.1 Hiera Base+ is adapted with LoRA in image-encoder attention, a fully tuned mask decoder, and frozen original encoder weights, prompt encoder, and memory system.',
        '车的GT完整框在首帧已经给出一部分隐藏空间范围，因此“只有一个prompt”不等于“完全不含隐藏标注线索”。部署若用户只框可见车头，输入分布就变了；需另测可见框、人工框、噪声框，而不能直接照搬表I收益。LoRA是低秩增量，约束可训练方向并省参数；删掉增量仅冻结编码器会减少任务适配能力，原文TableIII确有对照，但没证明唯一原因是保留知识。')
    t+='## 4. 记忆怎样把上一帧带进当前帧\n'
    t+=equation(3,'Eq.(1)',r'\begin{aligned}(\hat M_t,\hat s_{t,\mathrm{iou}},\hat s_{t,\mathrm{obj}})\\=\operatorname{MaskDecoder}(\tilde F_t,P_t,Q).\end{aligned}',
        r'这是源文介绍SAM2解码接口的定义，不是训练loss。$\tilde F_t$是读过记忆的当前图像特征，$P_t$是提示特征，$Q$是共享可学习token；输出mask及质量/存在分数。**适配后存在头换为可见比例头**，不能把原式obj与vis当同一个量。原SAM2的modal任务与此处amodal监督也须分开。')
    t+=equation(3,'Eq.(2)',r'E_t=\operatorname{MemoryEncoder}(F_t,\hat M_t).',
        r'$F_t$是当前图像embedding，$\hat M_t$强调预测目标区域，$E_t$保存空间特征，另存对象pointer $o_t$以表示身份。记忆是“图像特征经过预测mask组织”的结果，非直接把完整真值形状存入。t=2若错mask覆盖卡车，污染可经$E_t$传向后续；冻结记忆网络不等于冻结其输入错误。')
    t+=equation(3,'Eq.(3)',r'\tilde F_t=\operatorname{MemoryAttention}(F_t,\mathcal B_t).',
        r'$\mathcal B_t$为选出的$(E_i,o_i)$集合，实验$N_{\rm mem}=7$；当前特征读旧空间/身份线索后进入decoder。t=3完全遮挡时，历史可支持继续估计但不知车是否突然转弯。删记忆就更依赖当前像素/先验；本论文未给独立“无记忆全部删除”的同预算消融，不能报其精确代价。')
    t+=pair(3,'§III-A pp.3–4',
        '空间记忆来自图像特征与预测mask，对象pointer提供紧凑身份表示；memory attention在当前图像与选中历史之间交互。SAMVAS不重新训练prompt encoder或memory system，而是调整其接收的预测、提示与记忆选择。',
        'Spatial memory combines image features with predicted masks, and an object pointer supplies a compact identity representation. Memory attention relates current features to selected history. SAMVAS leaves the prompt encoder and memory system frozen while changing predictions, prompts, and memory selection at their interfaces.',
        '因果链：RGB证据→带预测区域标记的历史特征→完整mask/质量/可见监督间接改变记忆输入→筛选后跨帧读取→连续目标mask→错身份或相关误判触发自强化。第一层错误是坏帧被反复读，第二层是系统把内生预测当可靠证据，没有独立来源标签；SAMVAS过滤能缓解，但两个分数仍由同一个模型产生，相关自信错误不一定被挡住。')
    t+='## 5. VGMS：输出可以继续，写入和读取却要谨慎\n'
    t+=equation(4,'Eq.(4)',r'\begin{aligned}\hat s_{i,\mathrm{iou}}&>\tau_{\mathrm{iou}},\\\text{and}\quad\hat s_{i,\mathrm{vis}}&>\tau_{\mathrm{vis}}.\end{aligned}',
        r'这是**推理记忆准入条件**，两个严格大于必须同时成立。候选按时间近优先，最多选7帧；**首帧无条件保留是明确例外**。默认两阈值均0.5。**教学手算：** 帧A=(0.85,0.8)通过；B=(0.9,0.3)因遮挡多不通过；C=(0.4,0.9)因预测质量低不通过；D=(0.5,0.8)严格大于不成立。若首帧=(0.2,0.1)，仍保留。因此门槛不等于全部记忆都可靠，也不等于禁止输出被遮挡目标mask。')
    t+=pair(4,'§III-B Visibility-guided memory selection pp.3–4',
        'VGMS把存在预测改为可见比例估计，visibility token经双向transformer和三层MLP、sigmoid输出0到1分数。该分数与预测IoU共同筛历史；最近但严重遮挡的帧可不被采用，提示首帧则始终保留以维持初始目标参照。',
        'VGMS replaces presence prediction with visibility estimation: a visibility token passes through the two-way transformer, a three-layer MLP, and a sigmoid. Visibility and predicted IoU jointly filter history, so a recent heavily occluded frame can be skipped. The prompted first frame is always retained as the initial target reference.',
        '为什么有两个量：可见很多仍可能分错目标，所以可见比例不能代替质量；完整mask看似好也可能几乎全靠先验，所以质量不能代替直接可见证据。可是一个标量比例只计面积，不说明露出的是独特车牌还是相似车门。首帧保留避免彻底丢身份，也可能永久保存错误初始化，这是稳定性与可纠错性的冲突。两个head共享上游，不可把两次高分当两个独立证据。')
    t+=equation(4,'Eq.(7)',r's_{t,\mathrm{vis}}=\frac{\sum_{x,y}V_t(x,y)}{\sum_{x,y}M_t(x,y)}.',
        r'$V_t$为GT可见mask，$M_t$为GT完整mask；比值是训练可见比例目标，不是由预测mask相除得到独立真值。**教学手算：** 完整车1000像素、可见300像素，$s_{t,\rm vis}=0.3$；它并不表示完整预测有30%概率正确。若完整GT面积本身错了，比例标签也随之错。空完整mask分母为0时的实现处理未明述，不补造。')
    t+=equation(5,'Eq.(8)',r'\mathcal L_{\mathrm{vis}}=\frac1{|\mathcal V|}\sum_{t\in\mathcal V}\operatorname{SmoothL1}(\hat s_{t,\mathrm{vis}},s_{t,\mathrm{vis}}).',
        r'$\mathcal V$是有有效标注的帧集，不是上式可见mask $V_t$。这是**训练**visibility head的回归loss。若仅为教学采用常见$\beta=1$的SmoothL1，目标0.3、预测0.7，误差0.4进入二次区，单项为$0.5(0.4)^2=0.08$；两个有效帧另一项0.02，则均值0.05。原文未给$\beta$和具体reduction实现，不把教学约定冒充源码。删此监督后head缺乏可见比例训练约束，但删监督与保存在头/删筛选是不同对照。')
    t+='''**车例在t=2发生了什么？** 车头只露30%，高IoU预测也可能是借t=1记忆估出的整车。VGMS不把t=2自动选作高可靠参照，t=3继续读取t=1等可靠帧。它没有保证t=2整车位置一定正确；只是降低“遮挡猜测变成后续证据”的机会。若所有后续帧都严重遮挡，记忆会变旧；若首帧本来有错误，过滤也无法创造新的正确身份。

## 6. SPP：只传位置框，为什么比照搬整张旧mask更灵活
'''
    t+=equation(4,'Eq.(5)',r'\begin{aligned}\mathcal S_{t-1}&=\{(x,y)\mid\hat M_{t-1}(x,y)>0\},\\p_t&=\big(\min_{\mathcal S_{t-1}}x,\min_{\mathcal S_{t-1}}y,\\&\qquad\max_{\mathcal S_{t-1}}x,\max_{\mathcal S_{t-1}}y\big).\end{aligned}',
        r'源文先定义前景集合再取四个极值；为手机分行，原四元组顺序不变。**教学手算：** 上帧前景包含(100,80)、(160,90)、(110,120)，本帧prompt为(100,80,160,120)。若误检点在(300,100)，框会变成(100,80,300,120)，即使仅一像素也把范围拉宽；若车跳到x=400，旧框并无运动预测。原文写$\hat M>0$，未清楚交代这里是logit还是二值化mask；不能把所有sigmoid概率>0解释成全图前景。空集合时min/max没有定义，fallback未核到。')
    t+=pair(4,'§III-B Self-prompt propagation p.4; Table V p.8',
        'SPP把上一帧完整预测的空间范围转成框，再由冻结prompt encoder编码给当前帧。传播的是粗范围，不是旧mask的每个像素，因此当前形状可依据当前图像与记忆重新估计。Table V中稀疏box提示优于dense mask提示，也优于不使用SPP。',
        'SPP converts the spatial extent of the preceding amodal prediction into a box encoded by the frozen prompt encoder for the current frame. It propagates coarse extent rather than every old mask pixel, allowing shape to be re-estimated using current imagery and memory. In Table V, a sparse box prompt outperforms a dense mask prompt and no SPP.',
        '第一层原因是整张旧mask会强绑定旧轮廓，第二层是时间变化/预测误差经密集条件再注入，形成路径依赖。框减少形状锁定，但没有取消自举：错框也可锁错目标，离群像素影响极值且没有鲁棒性保证。删SPP不是删全部时间信息，memory还在；dense-vs-sparse差异也不能证明所有误差都因形状锁定，提示编码机制和容量同时不同。因果链：旧预测→四极值粗提示→完整mask监督训练的decoder重新估计→位置连续→完整mask；触发器是大位移、同类交叉、离群前景和空mask。')
    t+='## 7. 损失怎样把“可见分割器”训练成“完整分割器”\n'
    t+=equation(4,'Eq.(6)',r'\begin{aligned}\mathcal L={}&\lambda_{\mathrm{focal}}\mathcal L_{\mathrm{focal}}+\lambda_{\mathrm{dice}}\mathcal L_{\mathrm{dice}}\\&+\lambda_{\mathrm{iou}}\mathcal L_{\mathrm{iou}}+\lambda_{\mathrm{vis}}\mathcal L_{\mathrm{vis}},\\\lambda_{\mathrm{focal}}&=20,\quad\lambda_{\mathrm{dice}}=1,\\\lambda_{\mathrm{iou}}&=1,\quad\lambda_{\mathrm{vis}}=1.\end{aligned}',
        r'这是**训练目标**，不是对测试视频做逐帧拟合。focal/Dice用预测与GT完整mask；IoU回归用预测mask相对GT的IoU作目标；可见loss用GT visible/full面积比。**教学手算：** 四项原值为0.03、0.2、0.04、0.08时，总loss=$20\times0.03+0.2+0.04+0.08=0.92$；去可见项成0.84，去focal项成0.32。这只是loss标量，不能据权重20断言其梯度/贡献恰为20倍，也不代表性能提升。')
    t+=pair(4,'§III-C Loss function pp.4–5',
        'focal的前景/背景alpha分别0.25/0.75，gamma为2；soft Dice的epsilon为1e-6；预测IoU用L2监督；visibility用有效标注帧上的SmoothL1。完整mask监督教模型把隐藏区域也判为目标，可见比例监督则教它区分当前真正可见程度。',
        'Focal uses foreground/background alpha values of 0.25/0.75 and gamma two; soft Dice uses epsilon 1e-6. Predicted IoU receives L2 supervision, and visibility uses SmoothL1 on valid annotated frames. Amodal mask supervision teaches hidden pixels to remain part of the object, while visibility supervision estimates how much is directly observable now.',
        '为何完整mask loss还不够：监督改变输出目标，但若存在头仍把全遮挡判无物体，推理路径就会抑制正确学习；若坏记忆照常回流，错误仍积累。loss与推理接口必须一致。反过来，训练时知道完整GT不等当前部署知道车尾真形：完全未观测且异形的车尾由数据先验决定。源文给了loss种类和超参，未给完整实现细节、所有reduction/mask阈值和异常情况，精确复现仍有缺口。')
    t+='''## 8. 数据、训练与分母：一万个序列不是一万个新物体真值

<a id="T001"></a>

| 条件 | 源文明确给出的量 | 解释边界 |
|---|---|---|
| 初始化/硬件 | SAM2.1 Hiera Base+；单RTX 6000 Ada；seed42 | 单种子，不是多次均值/方差 |
| 训练 | 10epochs，AdamW，lr1e-4，weight decay0.1 | 不是测试时优化；不同数据量的步数不能凭epochs认定相等 |
| LoRA | rank64，scaling128；8.3M可训练参数 | 参数量不等总模型规模、显存或速度 |
| 图像/记忆 | 512×512，Nmem=7 | 不等任意原分辨率效果；最多7个选中历史而非7个独立观测 |
| MOVI-B训练/测试 | 10,494 / 3,503序列；训练每序列取12帧 | 简单形状，对象固定、相机绕拍；不是任意动态视频 |
| MOVI-D训练/测试 | 8,992 / 3,018序列；训练取12帧 | 更复杂外观/遮挡，仍沿用固定物体相机轨迹设置 |
| KITTI训练/测试 | 905 / 215样本；训练取12帧 | 仅car类别，含未标注帧，测试每样本帧数不同 |
| 评价 | 仅有GT完整标注帧；raw prediction无后处理 | 未明列有效帧总数、全遮挡比例及occ空集的聚合规则 |

'''
    t+=pair(5,'§IV-A/B p.5',
        '实验在三个全监督基准上评价完整区域mIoU和遮挡区域mIoU，只在有GT完整标注的帧计算。SaVos使用全监督版本；Diffusion-VAS在统一评价协议下重新实现。MOVI设置中物体固定而相机运动，KITTI只测汽车。',
        'The three fully supervised benchmarks report full-mask and occluded-region mIoU only on frames with amodal ground truth. SaVos uses its supervised variant, and Diffusion-VAS is reimplemented under a unified evaluation protocol. In the MOVI setting objects are fixed while cameras move, and KITTI evaluates cars only.',
        '不能把全监督结果称zero-shot；“少辅助输入”也不是“少标注训练”。遮挡由几何/物体结构决定，真实缺失并非随机挖洞；固定物体绕拍给过去视角的价值，和UAV上相机/目标均快速运动的对应难度不同。跨帧样本高度相关，评价分母应按独立序列和遮挡段分组。本文没有逐遮挡时长/可见比例分层或完整不确定性覆盖评价，这限制了严重遮挡泛化的结论。')
    t+='''## 9. 主实验：最好的是哪个指标、哪个对照？

<a id="T002"></a>

**Table I关键行重排，PDF第5页；数值按百分数尺度，↑，只摘录EoRaS、Diffusion-VAS和本文。**

| 方法 / 逐帧辅助输入 | B full / occ | D full / occ | KITTI full / occ |
|---|---:|---:|---:|
| EoRaS / pose | 79.22 / 47.89 | 69.44 / 36.96 | 87.07 / 52.00 |
| Diffusion-VAS重实现 / visible mask+depth | 78.62 / 55.74 | 63.98 / 43.59 | 未报告 |
| SAMVAS / 仅首帧GT完整框 | 85.34 / 57.82 | 70.55 / 45.38 | 88.43 / 56.53 |

'''
    t+=pair(5,'Table I; §IV-C pp.5–6',
        'SAMVAS在Table I列出的三个基准、两类mIoU均最高。MOVI-B完整mIoU比EoRaS高6.12pp，隐藏mIoU比Diffusion-VAS高2.08pp；MOVI-D完整mIoU比Diffusion-VAS高6.57pp，但相对该列更强的EoRaS只高1.11pp；KITTI相对EoRaS分别高1.36pp和4.53pp。',
        'SAMVAS leads both mIoU metrics on all three benchmarks in Table I. On MOVI-B it gains 6.12pp full mIoU over EoRaS and 2.08pp occluded mIoU over Diffusion-VAS. On MOVI-D its full mIoU gain is 6.57pp over Diffusion-VAS but only 1.11pp over the stronger EoRaS in that column. KITTI gains over EoRaS are 1.36pp and 4.53pp.',
        '问题→实验→答案：在作者训练/初始化与提示协议下，一个只需初始框的系统能否有竞争力？表I给肯定证据。但它不是同参数/同预训练/同算力地只替换VGMS的实验；不同输入、backbone和重实现预算没完全配平，不能把跨方法全部增益归因给过滤。隐藏区分数明显低于full也提醒：大面积可见区域可以掩盖补全部分困难，不能拿88.43 full当88.43隐藏恢复。pp是百分点，不是相对百分比。')
    t+='''<a id="F002"></a>

![Figure 3右半摘录，PDF第6页：两个序列的三帧，保留输入/GT/方法列与底部标签](assets/movi-excerpt.png)

**图注中文独立释义：** 摘录上方MOVI-B与下方MOVI-D各一组序列，时间从上往下。蓝色是GT可见mask，绿色是GT完整mask，红色是各方法预测；只展示原图右半，不代表全测试集。

**English paraphrase of figure caption:** The excerpt shows one MOVI-B sequence above and one MOVI-D sequence below, with time running downward. Blue marks ground-truth visible masks, green ground-truth complete masks, and red each method’s prediction; only the right half of the source figure is shown, not the test population.

'''
    t+=pair(6,'Figure 3; §IV-C p.6',
        '看图按RGB、蓝色可见GT、绿色完整GT、三个红色预测列横向比较，再沿同一序列向下追踪。原图中SAMVAS在所示遮挡例子上更接近完整范围；这些是代表性可视化，并没有逐例数值或置信区间。',
        'Compare each row from RGB to blue visible ground truth, green complete ground truth, and the three red prediction columns, then follow the same sequence downward. SAMVAS is closer to the complete extent in the illustrated occlusion cases. These are representative visualizations without per-example scores or confidence intervals.',
        '颜色不表示深度、概率或误差热图。右半上组环状物体的孔洞/朝向和下组复杂物体的细结构，要对照绿色GT看，而不只是看红色面积大不大。连续红色mask可来自旧状态维持，也可来自真实新证据；这张图不分两者，不能证明完全不可见时恢复了真实运动或所有拓扑。')
    t+='''## 10. 消融：最大收益并不来自“过滤”这一项本身

<a id="T003"></a>

**Table II全部四行，PDF第7页；full/occ，百分数尺度↑。**

| 累加配置 | MOVI-B full / occ | MOVI-D full / occ | 实际比较 |
|---|---:|---:|---|
| amodal监督微调SAM2 | 78.36 / 51.00 | 60.69 / 37.16 | 已训练基线，不是原封不动SAM2 |
| +visibility head | 82.81 / 54.64 | 68.10 / 42.88 | 存在行为更换、head与新监督绑定 |
| +memory selection | 82.94 / 54.79 | 69.42 / 43.59 | 在head已有时追加双分数筛选 |
| +SPP完整系统 | 85.34 / 57.82 | 70.55 / 45.38 | 在VGMS已有时追加自提示 |

'''
    t+=pair(7,'Table II; §IV-D pp.6–7',
        'MOVI-B中head阶段增4.45pp full和3.64pp occ；在其上加筛选只再增0.13pp与0.15pp；SPP再增2.40pp与3.03pp。MOVI-D筛选阶段增1.32pp与0.71pp，SPP增1.13pp与1.79pp。全系统相对微调基线D提高9.86pp full、8.22pp occ。',
        'On MOVI-B, the head stage adds 4.45pp full and 3.64pp occluded mIoU; selection then adds only 0.13pp and 0.15pp, and SPP adds 2.40pp and 3.03pp. On MOVI-D, selection adds 1.32pp and 0.71pp, and SPP adds 1.13pp and 1.79pp. The complete system gains 9.86pp full and 8.22pp occluded mIoU over the tuned baseline on MOVI-D.',
        '表II能回答累加阶段在该协议下是否增益，不能单独回答visibility监督、取消存在抑制、head结构各贡献多少，因为head阶段捆绑改变。也不能声称memory filtering单项带来全部4.58/3.79pp，那个是head+selection对基线的总差。只有单seed42，0.13pp是否超过训练随机波动未知。最好补独立因素消融，先测行为变化，再决定要不要加更复杂门控。')
    t+='''<a id="T004"></a>

**Table III–V重排，PDF第7–8页；只摘关键行，B full/occ↑。**

| 问题 / 配置 | full / occ | 条件和不能证明的事 |
|---|---:|---|
| 编码器冻结，4.2M可训练 | 80.81 / 52.36 | 与LoRA最终配置对照，不是TableII第一行 |
| LoRA，8.3M可训练 | 85.34 / 57.82 | 效果/参数更佳；没有墙钟/显存保证 |
| 全微调，73.3M可训练 | 84.25 / 56.06 | 不能仅由此断定灾难遗忘是原因 |
| 双阈值(0.5,0.5) | 82.94 / 54.79 | TableIV对应VGMS无SPP，不是完整系统分数 |
| (0.3,0.5)/(0.7,0.5) | 82.87/54.72；82.76/54.63 | 固定另一阈值，幅度很小，无种子误差 |
| (0.5,0.3)/(0.5,0.7) | 82.89/54.68；82.86/54.62 | 不是二维全搜索或校准证明 |
| 无SPP / dense mask / sparse box | 82.94/54.79；83.73/55.64；85.34/57.82 | memory仍在；dense与sparse编码接口不同 |

'''
    t+=pair(7,'Tables III/IV p.7; Table V p.8',
        'LoRA在报告中兼顾更少可训练参数与更高分数。阈值表以0.5/0.5最好，但列出的差异很小且该表没有SPP收益。SPP中box优于mask，作者解释为粗位置让当前形状更容易重新估计、较少复制旧误差。',
        'LoRA combines fewer trainable parameters with higher reported scores. Thresholds 0.5/0.5 perform best among the listed settings, but differences are small and the threshold table excludes SPP gains. Box-based SPP outperforms mask-based SPP; the paper interprets coarse localization as allowing shape re-estimation with less copying of previous errors.',
        '“为什么有效”的证据强度分层：数值排序是论文事实；粗提示降低轮廓锁定是与设计相容的解释；对离群像素、大位移或UAV有效仍是未检验推断。TableIII73.3M/8.3M约8.83倍是可训练参数比，不能当总耗时比。TableIV最高只是当前网格局部最优，不是所有域都该用0.5，也不说明预测IoU/visibility经过校准。')
    t+='''## 11. 真实视频读图与失败诊断：没标注的车尾不能拿来证明准确

<a id="F003"></a>

![Figure 4，PDF第6页：KITTI三例，N/A是真值缺失](assets/kitti.png)

**图注中文独立释义：** 四列依次为GT可见mask、GT完整mask、EoRaS与SAMVAS；蓝、绿为对应GT，红为预测。N/A表示完整标注不可用，不是空mask或预测失败。

**English paraphrase of figure caption:** Columns show ground-truth visible masks, ground-truth complete masks, EoRaS, and SAMVAS. Blue and green mark the respective ground truth and red predictions. N/A means the amodal annotation is unavailable, not an empty mask or a prediction failure.

'''
    t+=pair(6,'Figure 4 p.6',
        'KITTI例子展示相似汽车遮挡和较差照明下的目标保持。先比较第一列的可见车部，再看第二列是否有绿色完整GT，最后对照两个红色预测。第一/第三行完整GT是N/A，因此这两行只能支持定性身份/范围判断，不能直接量出隐藏mask准确率。',
        'KITTI examples illustrate tracking amid similar cars and poor illumination. Inspect visible target parts first, check whether green amodal ground truth exists in the second column, and then compare red predictions. The first and third rows have N/A amodal ground truth, so those rows support qualitative identity/extent observations rather than measured hidden-mask accuracy.',
        '不要把红色“更完整”自动理解为“更真实”。首帧错误框、重现时同类交叉、车被挡期间急转弯，是最强失败触发器：可观测证据不足加内生prompt/记忆相关，可能使模型稳定跟错车。源文没有系统失败图集或按全遮挡时长的失败率；这里提出的车急转弯不是作者已展示失败，明确是反例设计。')
    t+='''<a id="F004"></a>

![Figure 5，PDF第7页：沿横轴时间比较可见GT、完整GT、微调SAM2和本文](assets/sam2-comparison.png)

**图注中文独立释义：** 时间从左向右，前两行分别是蓝色可见GT和绿色完整GT，后两行红色显示微调SAM2与SAMVAS。所示全遮挡阶段，本文仍输出完整目标估计。

**English paraphrase of figure caption:** Time runs left to right. The first rows show blue visible ground truth and green complete ground truth; red predictions from tuned SAM2 and SAMVAS follow. In the illustrated full-occlusion stage, SAMVAS continues to output an amodal target estimate.

'''
    t+=pair(7,'Figure 5; §IV-D p.7',
        '先沿第一/二行比较同一时刻可见区域和完整范围，再向下看SAM2与SAMVAS。图中后者在严重遮挡时较能保留目标范围，呼应存在机制与传播路径的适配。它没有把head、筛选和SPP分别可视化，也没有给出所有全遮挡序列的统计。',
        'Compare visible and complete ground truth at each time in the first two rows, then read downward to SAM2 and SAMVAS. The latter retains target extent more effectively in the shown severe-occlusion cases, consistent with adapting presence handling and propagation. The figure does not visualize the head, selection, and SPP separately or quantify every fully occluded sequence.',
        '最重要的区分：保持一个连贯估计是有用工程能力；真正恢复完全不可见期间的实例轮廓是更强主张。若同样的历史后车可以右转或左转，而遮挡期像素完全相同，两个未来都兼容输入；单mask无法证明唯一真解。该不可识别性来自观测结构，不是增加训练loss就能消除。')
    t+='## 12. 复现与证据边界：少输入不等于低成本、易复现\n'
    t+=pair(8,'§V p.8; implementation §IV-A; official abs/HTML checked 2026-12-30',
        '论文支持的结论是：在这三个监督基准与初始完整框协议下，对SAM2的head、记忆和提示接口作适配能提高视频完整mask指标。正式会刊月份未核实，官方abs/HTML没有提供本方法代码或权重入口；未核到不等于断言绝不存在。论文也未报告FPS、端到端延迟、训练小时或峰值显存。',
        'The evidence supports improved video amodal-mask metrics through head, memory, and prompt adaptations to SAM2 under three supervised benchmarks and an initial amodal-box protocol. Formal publication month is unverified, and the checked official abstract/HTML provide no SAMVAS code or weight link; this does not prove none exists. FPS, end-to-end latency, training hours, and peak memory are not reported.',
        '为何仍选作精读：它比继续选一个三维生成器更直接回应“遮挡期间身份/完整范围怎样传播”，8页方法/实验可核，且能具体定位假设与消融误读。相对公开代码优先条件存在不足，本次明确记录，不冒称可直接复现。源SAM2代码公开不等SAMVAS代码已发布；手工实现属于独立重建，空mask、分数阈值、prompt细节需作者确认。没有自动装环境、下载权重或启动GPU。')
    t+='''## 13. 三任务迁移：具体怎么接，哪里不能接

以下为**我们的未运行研究假设**，不是论文额外结果；源模型已做视频amodal，不把原样复用称新贡献。

### A. 二维完整mask / 隐藏外观：先验证提示资格

**目标输入：** 上述四段遮挡车视频，部署首帧人工可见框而非GT完整框。**插入位置：** 初始prompt、SPP生成框与VGMS记忆候选接口。保留可见证据来源、当前可见预测和完整预测分离；SPP用完整候选框提供搜索范围，同时做空mask/离群像素日志，不把这些新增处理声称源实现。**输出：** 完整mask与unknown标记；未知遮挡期可保K=4位置/形状候选，而非把单mask当真实轮廓。训练用同实例完整mask和可见mask，原四loss保留；新增可靠性/候选覆盖loss需独立定义和配平，不能用部署未知GT筛候选。

**因果链：** 首帧可获得框与视频→有来源的记忆/粗位置候选→完整mask与可见监督、可靠性约束→当前像素冲突时可撤回旧提示→更少锁错目标；触发器是首帧可见框漏真实范围、同类交叉或真轨迹不在候选内。成本为候选解码/记录与可能少量人工纠正，按总wall-clock预算匹配单结果源方法。隐藏RGB外观不在本文输出里；另接inpainting只能生成先验纹理，不能叫真恢复。**最强反例：** 首帧只露一个通用车灯，两个同款车后续交换位置且始终遮住身份部件，RGB不足判定原目标。

### B. 可见三维重建：完整mask不是深度

**目标输入：** 标定RGB-D多帧，同一辆静态/刚体物体、逐帧可见mask与SAMVAS身份/完整mask候选。**插入位置：** 跨帧实例关联与深度融合前。只对真实深度且确实可见的像素反投影；amodal区域标unknown，不把遮挡卡车深度写成目标表面。输出带时间/相机/实例来源的可见点云，完整mask只作候选投影包络。监督用独立实例mask/正确对应，融合检查真实可见深度与自由空间，不能凭完整mask构造伪深度GT。

**因果链：** RGB-D实测→可见点+身份记忆→可见/关联监督及重投影约束→拒绝错对象点→更干净可见几何；触发器为相机错、目标非刚体、mask错分和高置信度错深度。成本加入标定、深度和投影，源“无需辅助输入”的便捷性不再成立。必要条件是可靠跨视角身份/几何；只有RGB的源模型不能直接输出metric3D。**反例：** 车mask轮廓完全对，但玻璃深度系统错；身份连续不保证点云正确。

### C. 完整三维amodal：作为投影约束而非完整形状证据

**目标输入：** 多视角RGB-D、相机及有来源的可见点，部分车身始终不可见。**插入位置：** 三维补全候选的观测管理/选择接口，而不是用2Dmask替换3D生成器。三维模型给K=4完整mesh假设，投影与可靠可见mask/深度比较；SAMVAS完整mask仅作带不确定性的先验投影提示，不能与生成mesh互相评分自证。训练可用同实例完整扫描与分视角mask；新增可见保持/投影损失仅用合法观测，隐藏GT只在训练/独立测试使用。推理仍无新增真背面，需真实新侧视才能反证部分候选。

**因果链：** 观测/历史身份→可追溯多视角mask与点→投影/深度约束→筛除被实测反证的mesh→兼容完整几何集合；触发器为错对应、错误amodal提示被高权重当真值、真拓扑不在支持。成本为K次mesh生成/渲染与新视角采集，必须总预算匹配。**最强反例：** 同可见投影、不同车背/凹槽的两个完整物体在所有已拍视角相同，单mask时序再稳定也无法唯一判真。这里不能直接迁移的部分是metric深度、隐藏表面拓扑与真实隐藏纹理。

### 一周最小复现实验与判别

第1天核数据许可/作者实现情况，若无官方代码仅标“机制代理独立实现”；第2天整理20个独立刚体视频及遮挡时长/首帧框质量；第3–4天固定同SAM2底座、相同数据/训练步数、参数量和每帧最多7历史、总解码次数；第5天加入错框/同类交叉/离群mask受控干预；第6–7天核失败和分组分母。不自动启动GPU，实际运行需另行手动安排。

A直接源式完整框/SPP/VGMS；B仅把首帧换成部署可获得框并引入可撤回来源；C同参数删除来源/撤回机制；另做GT完整框与可见框配对来分离输入先验。若研究K候选，A也给等总解码预算，报告采集/人工时间。评价full/occ mIoU、ID切换、完全遮挡段逐序列误差、重现恢复延迟、空/离群比例、候选覆盖与实际可部署选择、墙钟/显存。3D扩展另报可见深度、隐藏扫描F1和自由空间侵入，不借2D分数代3D真恢复。

**阳性：** 可撤回版只在坏初始化/污染历史组改善独立GT，且不靠多算力，支持证据管理。**阴性：** 更稳定却持续跟错车、隐藏/身份指标变差，说明自举锁定或错误可靠性。**无信号：** 干预未穿过提示编码、候选都无真轨迹或全程无区分证据，不能宣称机制已被否定。结果一律未运行，不给成功概率。

## 14. 三个深层idea：把脆弱前提变成可证伪实验

1. **隐含前提检验：首帧锚点应该永远可信？** 步骤：同20独立视频配GT完整框、可见框、偏移框和同类误框；固定所有训练、参数、7历史/解码预算，比较始终保留首帧、仅分数过滤、遇独立重现证据可撤回首帧。假设：永久锚点在正确初始化时稳定，在错初始化时产生不可纠正身份锁。最小实验先重放缓存记忆/预测并记录哪个帧被读，随后才训练可撤回门控。阳性：正确框不损失，坏框在真重现后恢复，且ID切换下降；阴性：撤回误伤长遮挡或改跟邻车；无信号：没有独立重现、原错框未改变被编码目标。贡献是把初始GT假设与算法增益拆开；风险为用GT决定撤回、代理实现不等原代码；与原文关系为挑战首帧例外，不是作者已实现。**高优先诊断，未运行。**

2. **反事实诊断：高可见比例真意味着有信息吗？** 同一对象做两组等可见面积遮挡，分别露独特车牌/结构与重复车门纹理，保持RGB统计/遮挡面积/预算；再植入共享head的相关错分。比较原双标量门控、加入独立身份一致性信号的目标改造、打乱该信号但保持分布的等参数消融。假设：面积比例不是目标判别信息，两个同源高分无法发现相关错误。阳性：等面积但低判别组源失败、独立信号只在该组改善后续身份/隐藏GT；阴性：新信号也跟随伪纹理甚至伤害；无信号：数据中部件本身不区分实例、遮挡干预改变了目标几何。贡献是拆可见量、证据内容与内生置信；风险是独立信号不真独立、增加传感器/模型预算；与原文关系为细化VGMS可靠性前提。**高优先试验，未运行，新颖性未穷尽确认。**

3. **amodal/3D连接：记忆能否拒绝自己生成的“证据”？** 对有独立完整扫描的20物体构造同可见异背面配对，SAMVAS输出投影候选，3D补全器给K=4mesh。记录observed/past-observed/model-prior/unknown来源，只有真实新侧视的可见深度能否定旧候选；比源单结果、等总预算多候选来源版、删来源版。假设：把预测amodal mask作为硬几何监督会形成2D↔3D闭环自证，来源分离能让真正新证据改变选择。阳性：无信息时保持多解，新侧视后排错且隐藏扫描改善；阴性：只变得保守而不提高真候选保留，或新帧仍被先验覆盖；无信号：真mesh不在候选中、相机错或侧视仍挡。贡献是从单mask传播转向可撤回的完整对象状态；风险为多候选同一先验错、选择器偷看隐藏GT；与原文关系为新增三维接口，绝非论文已有结果。**有条件研究，未运行。**

非增量方向：把视频完整对象表示为“有来源、可撤回、保留不可辨识多解”的状态，而不是给同一单mask递归加更复杂分数。先通过上面三个反证测试确认问题真实，再谈新模型。所有ideas是同系分析后的初步假设，不当外部实证或已确认新颖性。

## 15. 术语表：直觉、根因、作用与删掉后的行为

| 术语 | 直觉 / 根因 / 作用位置 | 删除后 / 最易失败场景 |
|---|---|---|
| video amodal segmentation | 同一实体每帧完整2D投影，处理遮挡欠定 | 只分可见部不算amodal；全遮挡异运动多解 |
| modal bias 可见偏置 | 训练目标/存在抑制偏向可见区域，落在输出与推理路径 | 不纠正会消失/缩mask；监督改变不等门控自动正确 |
| object presence / visibility | 存不存在与露出多少是两变量；后者监督可靠性 | 混用会全遮挡判无物体；面积高仍可身份错 |
| predicted IoU | 模型估计mask质量，源GT目标由预测与完整标注算 | 去掉少质量筛选；高置信相关错误仍危险 |
| memory feature / object pointer | 空间区域与紧凑身份，解决逐帧孤立 | 去记忆更靠当前像素；错mask/同类交叉污染 |
| VGMS | 双分数选历史，改纯时间近邻推理 | 不筛坏历史可自强化；首帧例外/全历史低可见 |
| SPP sparse box | 由上帧完整mask取粗范围，减少密集轮廓锁定 | 不传框仍有memory；离群点/空mask/大位移 |
| LoRA | 低秩权重增量限制适配自由度，省可训练参数 | 无增量适配不足；不保证域外/墙钟效率 |
| focal / Dice | 前者重加权难例/类不平衡，后者整体重叠，训练完整mask | 删除会改像素/面积权衡；GT形状错被监督放大 |
| SmoothL1 visibility regression | 比平方对大残差更稳的回归，训练比例head | 删除失比例约束；标签比例不等信息或校准 |
| identifiability 可识别性 | 同输入能否兼容不同真目标，给恢复能力上限 | 不分析会把连贯估计当唯一真值；同可见异背面 |
| evidence/prior separation | 现观测、历史真观测、生成假设分离，管理推理资格 | 删除易闭环自证；预测mask和3D互相打分 |

## 16. 真正留下的结论与深层诊断卡

论文最可靠的贡献不是“解决看不见的一切”，而是把SAM2的可见存在逻辑改成可持续amodal传播，并用可见/质量门控和粗提示管理历史。TableI给系统表现，TableII暴露head阶段与selection的不同贡献，TableV支持稀疏提示接口；初始GT完整框、单种子、缺运行时、有限基准/类别和未隔离捆绑因素限制因果/部署结论。本文没有hiddenRGB、3D几何、拓扑或真实全遮挡运动恢复证据。

未解决：错误首帧是否可撤回；可见面积能否代表身份信息；分数相关自信错；空mask/极值框实现；长遮挡/大运动/非刚体/UAV；评价有效帧与occ空集口径；多种子显著性；官方实现/权重与正式发表月份。8页文本均提取，关键3–8页视觉核对，不臆补缺失实现或失败率。

| 深层诊断项 | 本篇回答 |
|---|---|
| 表面症状 | 遮挡后mask缩小/消失、错跟邻车、轮廓漂移后反复自证 |
| 第一层根因 | 当前缺测、坏历史进入记忆、旧提示偏移、存在分数抑制 |
| 第二层根因 | 可见任务目标错配、内生预测反馈相关、不可观测多解、初始化/指标盲区 |
| 方法作用点 | amodal监督/LoRA与head→双分数选记忆→旧mask取框→重估当前mask |
| 隐含前提 | 首帧可靠；可见比例/IoU与信息质量相关；运动在粗框/历史可覆盖范围 |
| 失败触发器 | 错完整框、等面积低信息、相关自信错、空/离群mask、全遮挡急转弯 |
| 迁移必要条件 | 跨帧身份/相机对应可靠；2Dmask与3D深度分开；来源保留；数据预算匹配 |
| 反证实验 | GT完整/可见/错误首框；等面积异信息；同可见异背面和真实新侧视 |
| 证据边界 | v1 PDF/官方HTML；无官方代码入口核实、无吞吐/多种子；3D与全部ideas未运行 |

**出处：** [官方元数据](https://arxiv.org/abs/2612.04970) · [v1 HTML](https://arxiv.org/html/2612.04970v1) · [研究长文](../samvas.md) · [来源映射](source_map.json) · [提取说明](translation_notes.md)。
'''
    return t+'\n## 公式索引\n\n'+'\n'.join(f"- [{e['id']}](#{e['id']})：p.{e['page']}，论文{e['original_number']}" for e in EQUATIONS)+'\n'

def main():
    BLOCKS.clear();EQUATIONS.clear();text=make_reader()
    RD.mkdir(parents=True,exist_ok=True);(RD/'assets').mkdir(exist_ok=True)
    pdf=WORK/'download-cache/SAMVAS-2612.04970v1.pdf';doc=core.fitz.open(pdf)
    figures=[]
    for i,(page,box,name,desc) in enumerate([
        (4,(53,50,558,265),'pipeline.png','Figure 2 pipeline, caption excluded'),
        (6,(307,49,558,302),'movi-excerpt.png','Figure 3 right-half panels with column labels'),
        (6,(311,354,559,542),'kitti.png','Figure 4 KITTI panels and labels, caption excluded'),
        (7,(53,159,299,409),'sam2-comparison.png','Figure 5 panels with temporal and row labels')],1):
        doc[page-1].get_pixmap(matrix=core.fitz.Matrix(3,3),clip=core.fitz.Rect(*box)).save(RD/'assets'/name)
        figures.append(dict(id=f'F{i:03d}',page=page,file='assets/'+name,crop_pdf_points=box,source=desc,
            license='CC BY-NC-ND 4.0 per official abstract; limited attributed excerpt for criticism, not blanket adaptation permission',modifications='crop and 3x rasterization'))
    core.write(RD/'paper.md',text)
    mapping=dict(paper_title='Adapting SAM2 for Video Amodal Segmentation with Self-Guided Temporal Propagation',arxiv='2612.04970v1',source_format='pdf-text',date=DATE,
        source_pdf_sha256=core.sha(pdf),pages=[dict(page=i,block_ids=[],status='text extracted; independent companion, not full translation',visually_checked=i in [3,4,5,6,7,8]) for i in range(1,len(doc)+1)],
        blocks=BLOCKS,equations=EQUATIONS,figures=figures,bilingual_pairs=[],
        tables=[dict(id='T001',page=5,source='§IV-A/B setup and datasets'),dict(id='T002',page=5,source='Table I selected rows'),dict(id='T003',page=7,source='Table II all rows'),dict(id='T004',page=7,additional_pages=[8],source='Tables III–V key rows')],
        glossary=[dict(term=x) for x in ['video amodal segmentation','modal bias','object presence / visibility','predicted IoU','memory feature / object pointer','VGMS','SPP sparse box','LoRA','focal / Dice','SmoothL1 visibility regression','identifiability','evidence/prior separation']],
        rights=dict(license='CC BY-NC-ND 4.0',license_url='https://creativecommons.org/licenses/by-nc-nd/4.0/',evidence='official abstract .abs-license link',mode='independent bilingual explanation and limited critical figure excerpts; no broader adaptation authorization claimed',full_text_translation=False),
        omissions=['not a full source translation','full qualitative galleries and references not reproduced','official SAMVAS implementation/weights not verified','FPS/latency/memory and multiseed uncertainty not reported','empty-mask and mask-logit semantics unspecified','no model/GPU/target-transfer run'])
    dest=ROOT/'docs/html/longform/2026-12/samvas-reader.html'
    shell.READER=RD/'paper.md';shell.READER_HTML=dest;stats=shell.build_reader_html(mapping)
    output=dest.read_text(encoding='utf8').replace('agt-reader/','samvas-reader/').replace('2026-12/agt.md','2026-12/samvas.md').replace('2612.12136v1','2612.04970v1').replace('AGT · 图文双语精读','SAMVAS · 图文双语精读')
    soup=core.BeautifulSoup(output,'html.parser')
    for a in soup.select('main a[href]'):
        href=a['href']
        if not href.startswith(('#','https:','http:','mailto:')):
            path,sep,fragment=href.partition('#');a['href']=os.path.relpath((RD/path).resolve(),dest.parent).replace(os.sep,'/')+(sep+fragment if sep else '')
    for a in list(soup.select('.source-nav a')):
        if a.get('href')=='#guide-start':a.decompose()
    aside=soup.select_one('.contents');aside.find('strong',recursive=False).decompose()
    details=soup.new_tag('details',attrs={'class':'reader-toc','open':''});summary=soup.new_tag('summary');summary.string='目录';details.append(summary)
    for c in list(aside.contents):details.append(c.extract())
    aside.append(details)
    style=soup.new_tag('style');style.string='.reader-toc>summary{cursor:pointer;font-weight:600;padding:8px 0}.source-nav{display:flex;flex-wrap:wrap;gap:8px}.source-nav>strong{flex-basis:100%}main [id]{scroll-margin-top:78px}'
    soup.head.append(style)
    script=soup.new_tag('script');script.string='if(matchMedia("(max-width:900px)").matches)document.querySelector(".reader-toc").open=false;';soup.body.append(script)
    for b in mapping['blocks']:b.update(type='prose',confidence='high',order=text.find('id="'+b['id']+'"'))
    for cap in mapping['bilingual_pairs']:
        if cap['source_anchor'].startswith('F'):
            f=next(x for x in figures if x['id']==cap['source_anchor']);cap['page']=f['page']
            mapping['blocks'].append(dict(id=f['id'],page=f['page'],type='caption',chinese_text=cap['chinese_text'],english_text=cap['english_text'],source_location=f['source'],confidence='high',order=text.find('id="'+f['id']+'"')))
    for e in EQUATIONS:e.update(type='equation',order=text.find('id="'+e['id']+'"'))
    mapping['blocks'].extend(EQUATIONS);mapping['blocks'].sort(key=lambda b:b['order'])
    for p in mapping['pages']:p['block_ids']=[b['id'] for b in mapping['blocks'] if b['page']==p['page']]
    core.write(dest,str(soup));core.save(RD/'source_map.json',mapping);core.save(WORK/'reader-stats.json',stats)
    core.write(RD/'translation_notes.md','''# SAMVAS提取、许可与核验范围

- arXiv2612.04970v1，首发2026-12-03；PDF8页均文字提取和页面渲染。实际视觉核对3/4/5/6/7/8页；双栏错序以官方HTML与页面图像互核，没有缺页，未把机器排序当段落顺序。
- 独立中文先行/英文逐段释义，额外中文教学另列，非全文翻译/源英文转载。官方摘要页.abs-license链接为CC BY-NC-ND 4.0，不当CC BY，不声称获得改编或商业使用授权。4处必要图摘录仅服务就近批评讲解，Fig3只取右半；非完整图集重刊。
- 方法8个源编号式均解释，读本顺序按教学先后编号，original_number保留原Eq1/2/3/4/7/8/5/6。Eq5前景集合为同段原定义。长式逻辑分行，源latex可在官方HTML核对。SmoothL1 beta1手算是教学约定，源未给beta；不存在自编部署loss冒充原式。
- 图2绿色SPP、粉色VGMS、火焰/雪花按源解释；图3/4/5蓝visibleGT、绿amodalGT、红prediction；Fig4 N/A为GT缺失。图像不是不确定性/深度热图。源无系统失败案例集，文内急转弯等明确为反例设想。
- TableI分开最近强对照，D full相对EoRaS只+1.11pp；TableII最大B增益在head阶段，filter单项仅+.13/.15pp；TableIV为无SPP82.94/54.79。单seed42，无方差/时延/显存报告。
- 首帧框来自GT完整mask，含隐藏范围；不能等同部署可见框。head替换、取消presence行为与监督绑定，不能单独归因visibility回归。7历史含首帧无条件保留；空mask、logit语义、SmoothL1具体实现仍未核。
- 官方abs/HTML无SAMVAS代码/权重入口核到，不宣称全网不存在；源SAM2公开不等本方法可复现。正式会刊/出版月份未核实。全部GPU/模型/目标实验未运行。
- source_map逐块对应实际发布正文及图注；独立研究长文另外存档，不缩短旧文，只完成2026-12-30本篇新稿。静态/数学/桌面手机验收见当日audit。
''')
    intro='''# SAMVAS研究长文：可持续视频完整mask与可验证隐藏状态的距离

阅读2026-12-30，原始出处arXiv2612.04970v1，首发2026-12-03，作者Eunjin Son、Sang Jun Lee。正式会刊/月份与官方实现未核实。独立研究长文与[中文先行双语伴读](samvas-reader/paper.md)分别归档，本文保留全部机制、证据、反证与迁移论证，不用短摘要替代长文。

## 研究定位与先验条件

这篇直接关联二维视频amodal mask，间接关联多视角3D的实例/记忆资格，但没有3D输出。比昨日FIRE3D的实例→完整mesh接口，本篇把注意力前移到时间身份、可见量与错误自举。真正的研究问题不是“再接一个SAM2”，而是何时允许过去的预测成为当前证据，和什么条件下能够撤回过去。车的完整mask连续不代表隐藏车尾真形，必须分清观测可识别性与状态平滑。

## 机制到可证伪实验

源研究把监督适配、存在逻辑更换、双分数历史筛选与稀疏自提示结合。要推进研究，先把首帧GT完整框的外部信息量、head阶段捆绑因素、筛选微小增量和SPP编码方式分开。首帧错误、等可见面积异信息、同可见异背面是比一般加噪声更强的诊断。以下完整保留逐模块解释、表格证据、三任务改造与最小实验，所有ideas未运行，创新性不作已确认主张。

'''
    body=text[text.index('## 1.'):text.index('**出处：**')].replace('(assets/','(samvas-reader/assets/')
    core.write(BASE+'/samvas.md',(intro+body).rstrip()+'\n')
    print(json.dumps(stats,ensure_ascii=False))

if __name__=='__main__':main()
