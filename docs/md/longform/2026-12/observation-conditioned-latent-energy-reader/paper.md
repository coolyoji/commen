# 观测条件潜在能量先验：全文中英对照

**原文：** Observation-Conditioned Latent Energy Priors for Sparse Implicit Neural Shape Completion

**作者：** Paul Büschl; Ezequiel de la Rosa; Julia Wolleb; Julian McGinnis; César Nombela-Arrieta; Bjoern Menze。

**出处与版本：** [arXiv:2609.03694v1](https://arxiv.org/abs/2609.03694v1)，最早核验公开日期2026-09-03；正式会议/期刊日期未核实。阅读批次2026-12-06，修订2026-12-07。

**许可：** 原论文CC BY 4.0；本材料为中文翻译、编排与阅读注释，保留作者署名和来源。英文与共享公式来自原文；中文“阅读注释”属于解释，迁移方案另见[精读长文](../observation-conditioned-latent-energy.md)。

**来源：** 可选中文本PDF全文12页，正文以作者arXiv HTML语义结构恢复顺序，并与PDF交叉核验。正文、图表、公式、致谢与利益披露均保留；22条书目保留原题名与作者。

<!-- teaching-guide:start -->

<a id="guide-start"></a>
## 从32个测量点开始：为什么“点上都对了”，整个形状还会错？

**2026-12-13重写。** 先沿一个例子理解方法，再读作者实验，最后判断能否迁移。下文的肝脏是教学对象，坐标与算分数字是自拟示例，不是作者新增样本或实验。English为独立教学释义，与紧随的中文语义对应；“讲解”专门补足理解步骤。后半部原有12页对照、图表、八式与书目保留，另有[研究长文](../observation-conditioned-latent-energy.md)展开调研和idea。

**English:** Imagine that a complete liver surface is hidden from the algorithm. We reveal only 32 spatial locations and their signed distances to that surface. The task is to infer a whole shape consistent with those measurements. A shape can satisfy all 32 measurements and still have the wrong boundary elsewhere.

**中文：** 设想算法看不到完整肝脏表面。我们只给它32个空间位置，以及每个位置到表面的带符号距离。任务是推断一个符合这些测量的完整形状。某个形状可以在32处全部答对，其他位置的边界却仍然错。

**讲解：先理解这里的“测量”。** 一条记录不是照片或类别标签，而是“在坐标 $(0.2,0.1,0.4)$ 查询时，距离值为 $0.03$”。这个数携带离表面多远和处于哪一侧的信息；符号与归一化遵循数据约定。普通RGB-D通常只量到前方表面，不会量到背后任意位置的真实距离，这是迁移时第一处差别。

为什么32点不能决定完整肝脏？第一层原因是没有检查绝大多数位置。再问一层：算法怎样改变那些位置？它用一个短编码控制整体形状；不同编码可能在32处给出近似相同的答案，却在未测边缘长出不同凸起。**本文要解决的是如何在这些候选之间作选择，没有增加新的背面测量。** 依据：[观测模型E001](#E001)、[问题说明S006](#S006)。

<a id="guide-input"></a>
## 同一个肝脏怎样经过五步，变成完整表面？

### 第一步：先有一个能被编码调节的形状模型

**English:** A pretrained decoder takes a spatial query and a code for one object, then predicts a signed distance. Its weights are shared across objects. Changing the code changes the resulting shape; asking more spatial queries reveals that shape in greater detail.

**中文：** 预训练解码器接收空间查询位置和物体编码，输出带符号距离。它的权重由不同物体共享。改变编码会改变形状；增加空间查询，只是更细地查看这个形状。

把 $f_\theta(x,z)$ 拆开看：$x$ 回答“问哪个位置”，$z$ 回答“问哪个实例”，$\theta$ 是训练好的共同规则。SDF（signed distance field，带符号距离场）就是这套“任意位置都能问距离”的表示。所有预测值为零的位置组成表面，称为零水平集。

训练时，完整形状提供距离监督，让解码器和各训练实例编码还原形状。测试新肝脏时解码器固定，待求的是新编码 $z$。如果解码器从来不能表示某种异常孔洞，后面的优选机制再好也不能把它变出来。这是表示支持不足，不能只靠更长优化解决。

### 第二步：把32条测量变成一个摘要

每个点的坐标和值先经过同一个小网络，变成逐点特征；再用不依赖点顺序的汇总操作合并；最后得到固定长度向量 $c$，称为context（上下文）。DeepSets让点集的顺序不重要：把第1和第32条交换，不应改变测量集合的含义。[E002](#E002)保留这个结构。

**English:** The context compresses the available measurements; it adds no observations. If compression removes the only clue to a small indentation, the energy model cannot use that clue to distinguish candidate shapes.

**中文：** 上下文压缩现有测量，不增加观测。如果压缩抹掉唯一暗示小凹口的线索，能量模型就无法用这条线索区分候选。

**讲解：错误怎样继续传？** 凹口线索被汇总淹没 → 原本可区分的点集得到近似 $c$ → 能量给出近似偏好 → 补全更依赖常见肝形。这是机制推得的风险，尚非作者测得的发生率。顺序无关只解决排列问题，不保证所有细节都被保存。

### 第三步：让当前测量参与候选评分

作者把标准化编码 $\tilde z$ 和 $c$ 送入能量网络 $E_\phi$，得到一个标量。可以先理解成可学习的相容性评分，训练让相容组合更受偏好。它既不输出网格，也不是“背面正确概率”。标准化使用训练编码统计量，不能拿测试隐藏真值反调。

同一编码在不同测量下可得到不同分数，这就是条件先验与全局L2的区别。L2只问编码离原点多远，无法问“当前测量更支持哪一侧凸起”。条件能量可能问后一个问题，前提是 $c$ 中确有线索，训练也学会利用它。

### 第四步：三个要求共同推动同一个编码

完整目标保留在[E003](#E003)，其后还有[一步步数值推演](#lesson-energy)。先用一句话读它：总目标等于观测拟合项，加上加权L2项，再加上加权条件能量；三项都对同一个编码提出要求。

32点组成 $\mathcal O$。第一项让这32处的预测接近实测；第二项限制编码幅度；第三项调整与当前测量相容的形状偏好。$\lambda_2,\lambda_C$ 是强弱权重。**测试只更新 $z$，解码器、上下文网络和能量网络都不重训。**

**English:** Each inference step queries the decoder at the measured coordinates, evaluates all three terms, and updates the same object code using their combined gradient. The energy can influence unmeasured regions because this code controls the whole decoded shape.

**中文：** 每一步推理在实测坐标查询解码器，计算三项，再由合成梯度更新同一个物体编码。能量能够影响未测区域，因为这个编码控制整个解码形状。

**讲解：可以手算的取舍。** 假设甲、乙的观测损失都为0.01，已加权L2贡献都为0.02，条件能量贡献分别为0.03、0.08，总目标便为0.06、0.11，会偏好甲。数字纯属教学，能量原值也不必非负。这只说明先验怎样打破平局，**没有证明甲的背面真实**。真实实例若恰好是罕见的乙，偏好仍可能选错。

删观测项会失去当前实例线索；令 $\lambda_C=0$ 退回L2；先验过强可能牺牲异常实测。增加迭代帮助求解当前目标，不会把有偏目标自动变成真实答案。

### 第五步：查询更多位置，提取表面

取得编码后，在稠密三维坐标上查询SDF，再取零水平集。增加的是查询密度，不是传感器信息量。精细网格可以是错误候选的高分辨率版本。整条链是：稀疏实测 → 点集摘要 → 条件评分 → 更新整体编码 → 稠密解码；每一处信息损失或偏好错误都会留到未测表面上。

<a id="guide-figures"></a>
## 图1带读：先分训练和测试，再跟箭头

![F001，PDF p.3：蓝色形状表示训练、绿色条件能量训练、紫色测试编码拟合](assets/F001.png)

**English:** The blue stage supplies the decoder and training codes. The green stage learns how observations and codes should agree. The purple stage fits a new code using the fixed learned components. The complete test shape is not passed along these arrows.

**中文：** 蓝色阶段提供解码器和训练编码。绿色阶段学习观测与编码怎样匹配。紫色阶段使用固定的已学组件拟合新编码。这些箭头没有把完整测试形状传给算法。

**讲解：按区域核对。** 左侧蓝色区域的完整形状属于训练数据，所以能监督距离。绿色区域用成对训练点集与编码学相容关系，不是测试时知道背面。右侧紫色区域只有少量观测进入新实例拟合，最终输出完整形状。颜色区分阶段，不表示可信度。

![F001右侧局部放大，PDF p.3：测试只优化编码，三项目标共同作用](assets/F001-inference.png)

找到观测、编码和总目标，再问“哪一项来自这次测量，哪一项来自训练常识”。图支持训练/推理分工；效果必须看独立测试和消融，不能用图中的完整输出本身证明。[C001](#C001)。

<a id="guide-math"></a>
## 能量怎样学来？八式实际上回答两个问题

E001–E003回答测试怎样求新编码；E004–E008回答此前怎样训练评分器。若所有输入都输出相同低值，正例也低，但无法选候选。因此作者还约束方向、配对和错误候选的相对次序。

**English:** Gradient matching uses known training codes to teach an energy gradient toward the paired code. Mismatch ranking asks whether the correct pairing is preferred over an incorrect code or an incorrect context. These training signals do not reveal a new test object's hidden surface.

**中文：** 梯度匹配用已知训练编码教能量梯度朝配对编码走。错配排序检查正确配对是否优于错误编码或错误上下文。这些训练信号不会揭露新测试物体的隐藏表面。

E004在噪声编码到真实训练编码的插值位置检查梯度方向：只学分数、不学方向，未必能推动测试优化。E005有两个方向：固定观测换编码，以及固定编码换观测。后者防止网络只学“编码像训练形状”，却忽略观测。

E006使正配对受偏好，E007用离训练编码区域的负例约束排序，包括短Langevin链生成的负样本。Langevin可先理解为带随机扰动的短编码更新，这里用于找训练负例，**不是最终补全的可信后验采样**。E008汇总目标并约束能量尺度，防止只靠数值漂移满足排序。删项效果须同预算消融，本段只解释目标作用。

最脆弱前提是同类观测差异有信息且评分器利用了它。两种完整形状若在全部32处完全一致，上下文也相同，本文仍只能按训练分布偏好选，不能识别真实实例。

<a id="guide-results"></a>
## 实验：先问比较了什么，再读改善多少

### 问题一：固定拟合条件，换先验有没有用？

作者固定解码器、测量、初始化与优化预算，比较L2、GMM和联合条件能量。GMM是训练编码分布的混合高斯先验，可表达多个常见簇，但不依赖当前测量。细胞核训练/验证/测试为2924/699/492个对象，拟合1000步Adam、学习率0.01、编码64维；MedShape六类合计960/120/120，拟合2000步。分母是对象，不能把每对象4096个SDF采样当独立病例。

| 作者设置与指标 | L2 | GMM | L2 + 条件能量 |
| --- | --- | --- | --- |
| 细胞核16点，Grid MAE ↓ | 0.0851 | 本导读未摘录 | 0.0838 |
| 细胞核16点，Surface Dice ↑ | 0.8590 | 本导读未摘录 | 0.8650 |
| 细胞核128点，Grid MAE ↓ | 0.0485 | 本导读未摘录 | 0.0485 |
| MedShape32点，Grid MAE ↓ | 0.1046 | 0.0998 | 0.0919 |
| MedShape32点，IoU ↑ | 0.4425 | 0.4587 | 0.4863 |

数据来自[T001](#T001)、[T002](#T002)，不是本地复现；未摘录不表示作者没报告。

**讲解：数字只支持有限结论。** 细胞核16点MAE下降0.0013，是小幅改善；128点这一项显示值相同，不能说所有条件严格更好。MedShape32点IoU绝对增加0.0438，支持该SDF协议下的重叠改善，不代表真实遮挡下的隐藏部件召回同样增加。区间与显著性须回原表及统计说明，不能从摘录自行补出。

### 问题二：它真的读取了当前观测吗？

**English:** Shuffling contexts weakens the method, supporting a role for correct observation–code pairing. Yet shuffled contexts still improve over L2. Part of the benefit may therefore come from a learned general preference rather than instance-specific information.

**中文：** 打乱上下文会削弱方法，支持正确观测—编码配对确有作用。但打乱后仍优于L2，所以部分收益可能来自一般形状偏好，而非实例信息。

真正拿掉的是正确配对，不是观测拟合项或解码器。[T003](#T003)比总分更有诊断价值。不过跨类别交换可能只是把肝脏配给心脏。更强检验应在同类、可见近似、隐藏凹口不同的对象间交换，这是后续建议，不是作者已有答案。

![F003，PDF p.9：按同一个MedShape对象比较参考与候选，不能跨器官用颜色判优劣](assets/F003.png)

先认参考，再横向检查对应候选的边界。示例解释可能改善哪里，不能替代120个测试对象的统计。PCA图[F004](#F004)是分布展示，也不是条件机制的因果证明。

<a id="guide-transfer"></a>
## 改成被桌沿挡住的椅子，需要换哪个接口？

**以下研究假设全部未运行。** 输入为RGB-D、相机内参和椅子mask。后腿与横撑被桌沿挡住。第一处改造在观测构造：深度反投影为可见表面，给近零SDF约束；可靠射线到达表面前给自由空间约束；遮挡后保持unknown。上下文输入增加证据类型、视角和噪声。

完整训练CAD提供训练编码与隐藏监督，不能把生成背面当实测。测试观测项换成表面残差与自由空间违例，能量只管先验偏好；输出固定K个候选及证据来源。成本包括条件网络前反向、K次拟合和稠密解码，需匹配总计算，不能只比迭代数。

**English:** The transferable structure is evidence-conditioned selection among underdetermined shapes. A depth ray constrains the visible surface and some free space, but supplies no signed distance behind an occluder. A generated back surface must remain a hypothesis.

**中文：** 可迁移结构是按证据在欠定形状间作选择。深度射线约束可见面和部分自由空间，却不提供遮挡后距离。生成背面必须继续作为假设。

二维完整mask可由候选投影，需可信相机；隐藏RGB不在本文范围。可见三维可借先验稳定稀疏拟合，但须防抹掉实测薄结构。完整三维amodal最直接相关，却仍无法仅凭相同正面区分有无背面横撑。

### Idea 1：读的是实例线索，还是类别？优先检验前提

固定同类对象、32条测量、解码器和总梯度预算，比较正确上下文、同类交换、跨类交换和无条件能量。另报可见残差及独立隐藏误差。同类交换破坏真实细节，支持实例条件化；仅跨类变差，可能主要学类别；各组相同为无信号，先查测量是否有判别力。贡献是定位信息来源，风险是测试输入本来不可辨。

### Idea 2：随机测点收益能扛住真实遮挡吗？优先失败诊断

同批CAD构造随机SDF和相机射线遮挡，匹配点数、噪声与总计算。比较忠实源接口、射线改造、删证据类型标记。仅随机组有效暴露观测结构错配；射线组隐藏误差下降且可见保持才支持迁移；若全组被解码器拓扑限制则无信号。贡献是分开先验缺陷与输入优势，风险是两类点所含信息仍不等量，需明确报告。

### Idea 3：新增视角能推翻先验吗？连接完整三维amodal

同正面异背面的椅子保留K=4候选，再加显露横撑的真实视角。比较多候选改造、直接单解、删新证据更新，匹配总解码与渲染。错候选退出且实测保持为阳性；仍固守常见形为阴性；新视角未看见差别为无信号。贡献是可撤销推断，风险是初始候选全同质；它扩展源方法，不是作者已验证能力。

### 深层诊断卡

**表面症状：** 点上误差低，完整边界错。**第一层根因：** 稀疏约束允许多编码。**第二层根因：** 不可观测多解、摘要丢线索、先验只学类别或解码器缺拓扑。**作用点：** 测试编码的梯度偏好。

**隐含前提：** 测量可辨、摘要保真、解码器可表达。**失败触发器：** 同观测异背面、异常拓扑、错相机、伪造隐藏SDF。**迁移条件：** 射线建模、实测/先验分开、独立隐藏评价。**反证：** 同类交换、真实遮挡、追加视角。**证据边界：** 两个源SDF数据集结果；目标迁移、校准概率和隐藏真实性未验证。

<a id="source-reading"></a>
## 完整逐段对照：回原页核验

以下保留来源正文、图表、八式与参考文献。导读English是教学释义；Original是许可范围内保留的原文，两者身份不同。


<!-- teaching-guide:end -->

## 页码与章节索引

- [PDF p.1](#P01)
- [PDF p.2](#P02)
- [PDF p.3](#P03)
- [PDF p.4](#P04)
- [PDF p.5](#P05)
- [PDF p.6](#P06)
- [PDF p.7](#P07)
- [PDF p.8](#P08)
- [PDF p.9](#P09)
- [PDF p.10](#P10)
- [PDF p.11](#P11)
- [PDF p.12](#P12)

## 公式索引

- [E001 · Eq. (1)](#E001)：p.4，观测损失
- [E002 · Eq. (2)](#E002)：p.4，置换不变上下文
- [E003 · Eq. (3)](#E003)：p.4，测试时联合目标
- [E004 · Eq. (4)](#E004)：p.5，条件梯度匹配
- [E005 · Eq. (5)](#E005)：p.5，双向错配排序
- [E006 · Eq. (6)](#E006)：p.5，匹配平均能量
- [E007 · Eq. (7)](#E007)：p.5，负样本损失
- [E008 · Eq. (8)](#E008)：p.5，完整训练目标

<a id="P01"></a>
### PDF p.1


## 用于稀疏隐式神经形状补全的观测条件潜在能量先验

<a id="S001"></a>
**Source:** p.1 S001

**Original:** Observation-Conditioned Latent Energy Priors for Sparse Implicit Neural Shape Completion

**中文:** 用于稀疏隐式神经形状补全的观测条件潜在能量先验

<a id="S002"></a>
**Source:** p.1 S002

**Original:** Implicit neural representations (INRs) can model continuous 3D shapes with a shared coordinate decoder and per-instance latent codes. At test time, autodecoder-style models commonly freeze the decoder and optimize a new latent code from sparse off-grid SDF samples. When these samples underconstrain inference, the latent can drift toward regions that fit the observations but decode implausible unobserved geometry. We propose a post-hoc observation-conditioned latent energy prior for frozen INR decoders. The energy scores standardized latents conditioned on a permutation-invariant encoding of the sparse observation set and is used as a residual expert alongside an L2 latent prior selected on validation data. We evaluate on a controlled cell-nucleus SDF dataset and a public MedShapeNet-derived SDF completion dataset. The proposed L2 objective augmented with conditional energy improves consistently over a validation-selected L2 baseline in the sparsest cell-nucleus regimes and, on MedShapeNet, outperforms both L2 and a six-component GMM latent-density prior across all reported readouts. A shuffled-context ablation is consistently weaker than matched context, supporting an observation-specific contribution. These results suggest that lightweight conditional energies can make pretrained INR decoders more observation-aware without retraining.

**中文:** 隐式神经表示（Implicit Neural Representations，INRs）通过共享坐标解码器与逐实例潜在编码表示连续三维形状。测试时，autodecoder 类模型通常冻结解码器，再用稀疏、非网格上的SDF样本优化一个新潜在编码。当这些样本不足以约束推断时，潜在编码可能漂移到能够拟合观测、却将未观测几何解码得不合理的区域。本文为冻结的INR解码器提出一种事后训练的观测条件潜在能量先验。该能量以稀疏观测集合的置换不变编码为条件，对标准化潜在编码评分；它与在验证集上选定的L2潜在先验共同使用，充当残差专家。作者在受控细胞核SDF数据集和由公开MedShapeNet构建的SDF补全数据集上评估方法。在最稀疏的细胞核观测设置下，在L2目标上加入条件能量持续优于经验证选择的L2基线；在MedShapeNet上，全部报告的评估量都优于L2与六分量GMM潜在密度先验。打乱上下文的消融持续弱于匹配上下文，支持观测特异性贡献。这些结果表明，轻量条件能量有望在无需重新训练解码器的情况下，使预训练INR解码器更好地利用当前观测。


## 1 引言

<a id="S003"></a>
**Source:** p.1 S003

**Original:** 1 Introduction

**中文:** 1 引言


<a id="P02"></a>
### PDF p.2

<a id="S004"></a>
**Source:** pp.1–2 S004

**Original:** Implicit neural representations (INRs) model signals as continuous functions of spatial coordinates [ 18 , 16 , 21 ] , making them well suited to off-grid medical images, volumes, and shapes [ 7 , 12 , 6 , 3 ] . Two paradigms are commonly distinguished: INRs optimized per instance, as e.g., in MRI reconstruction [ 15 , 8 , 11 ] and instance-wise image registration [ 20 ] , and latent-conditioned INRs, which learn population-level priors [ 21 , 6 ] and thereby enable applications such as atlas construction [ 4 ] . In the latent-conditioned setting [ 14 , 5 , 10 ] , a decoder shared across the population receives a coordinate $\mathbf{x}$ and an instance-specific latent code $\mathbf{z}$ and predicts a coordinate-wise quantity such as intensity, signed distance, or a segmentation logit [ 17 ]

**中文:** INRs将信号建模为空间坐标的连续函数[18,16,21]，因而适于表示非网格医学图像、体数据与形状[7,12,6,3]。通常区分两种范式：逐实例优化的INR，例如MRI重建[15,8,11]及逐实例图像配准[20]；以及学习群体级先验[21,6]、从而支持图谱构建[4]等应用的潜在条件INR。在潜在条件设置[14,5,10]中，群体共享的解码器接收坐标 $\mathbf{x}$ 与实例特定潜在编码 $\mathbf{z}$，预测强度、带符号距离或分割logit等逐坐标量[17]。

<a id="S005"></a>
**Source:** p.2 S005

**Original:** This decoder-plus-latent formulation underlies autodecoder shape models such as DeepSDF, which represent shapes as continuous signed-distance fields and support completion from partial or noisy observations [ 14 ] . Related medical and biological work has used INRs for sparse anatomical shape reconstruction, implicit segmentation, image fitting, or cell-shape modeling [ 1 , 17 , 11 , 19 ] .

**中文:** 这种“解码器加潜在编码”的形式支撑了DeepSDF等autodecoder形状模型；它们把形状表示为连续带符号距离场，支持从部分或含噪观测补全[14]。医学及生物学的相关研究已把INR用于稀疏解剖形状重建、隐式分割、图像拟合与细胞形状建模[1,17,11,19]。

<a id="S006"></a>
**Source:** p.2 S006

**Original:** In autodecoder-style INRs, training learns a shared decoder together with latent codes for the training instances. For a held-out instance, the decoder is kept fixed and inference optimizes a new latent code so that the decoded field matches the available observations. This test-time optimization is attractive for sparse shape completion: a small unordered set of off-grid SDF samples can be lifted to a full continuous field through the learned decoder. However, sparse inference is underconstrained. Many latent codes may explain the measured samples while decoding different unobserved geometry, so optimization can reduce the observation loss while moving toward a latent region that yields an implausible completion. We refer to this failure mode as latent drift .

**中文:** autodecoder类INR在训练时共同学习共享解码器与各训练实例的潜在编码。对留出实例，保持解码器固定，通过优化新潜在编码使解码场匹配已有观测。这种测试时优化适于稀疏形状补全：借助学到的解码器，少量无序、非网格SDF样本便可提升为完整连续场。然而，稀疏推断的约束不足。许多潜在编码都可能解释测得的样本，却解码出不同的未观测几何；因此，优化可能在降低观测损失的同时，移向产生不合理补全的潜在区域。本文把这一失效称为潜在漂移（latent drift）。

<a id="S007"></a>
**Source:** p.2 S007

**Original:** The standard lightweight stabilization is an L2 penalty on the optimized latent code, which corresponds to a zero-mean isotropic Gaussian latent prior [ 1 ] . This prior is useful because it controls latent scale and gives stable tail behavior, but it is global and observation-agnostic: the same radial preference is applied regardless of which sparse points were observed. Stronger global latent-density priors, such as covariance-aware penalties, Gaussian mixtures, or learned latent energy models, can capture anisotropy, multimodality, or higher-order structure in the train-latent distribution [ 13 ] . Yet these priors still score latent plausibility independently of the actual sparse observation set. Sparse shape completion is a conditional problem: among many plausible latent codes, inference should prefer latents that are plausible for the particular observed coordinate-value pairs.

**中文:** 标准的轻量稳定化办法是对待优化潜在编码施加L2惩罚，对应零均值各向同性高斯潜在先验[1]。它能控制潜在尺度并稳定尾部行为，但属于全局且不依赖观测的先验：无论观察到哪些稀疏点，都使用同一种径向偏好。协方差感知惩罚、高斯混合或学习式潜在能量模型等更强的全局潜在密度先验，可以捕获训练潜在分布的各向异性、多模态或高阶结构[13]。但这些先验仍独立于当前稀疏观测集合评价潜在编码的合理性。稀疏形状补全是条件问题：在许多合理潜在编码中，推断应优先选择对当前坐标与数值对也合理的编码。

<a id="S008"></a>
**Source:** p.2 S008

**Original:** This leaves a gap for lightweight post-hoc priors that can be attached to frozen latent-conditioned INRs while conditioning their latent preference on sparse off-grid measurements. We therefore study whether a post-hoc conditional energy, trained from frozen-decoder latents and sparse observation sets generated by subsampling coordinate/SDF pairs, can act as an observation-aware residual prior during test-time latent optimization. The energy is trained with an Energy-Matching-inspired objective and receives a permutation-invariant encoding of the sparse observation set, following the principle that functions on unordered sets should be invariant to input order [ 2 , 22 ] . At inference, the decoder remains fixed and only the latent code is optimized; the conditional energy is used alongside a tuned L2 prior rather than as a replacement for it.

**中文:** 因此，需要一种轻量的事后先验，能接到冻结的潜在条件INR上，并根据稀疏非网格测量调整潜在偏好。本文研究：用冻结解码器的潜在编码，以及从坐标/SDF对下采样得到的稀疏观测集合，训练一个事后条件能量，它能否在测试时潜在优化中充当感知当前观测的残差先验。该能量采用受Energy Matching启发的目标训练，并接收稀疏观测集合的置换不变编码，遵循无序集合函数应对输入顺序不变的原则[2,22]。推断时保持解码器固定，仅优化潜在编码；条件能量与调优后的L2先验共同使用，不替代L2。


<a id="P03"></a>
### PDF p.3

<a id="S009"></a>
**Source:** p.3 S009

**Original:** We evaluate the approach in sparse SDF shape-completion settings, including a controlled cell-nucleus testbed and a public heterogeneous MedShapeNet mesh/SDF track [ 9 ] . Our contributions are:

**中文:** 作者在稀疏SDF形状补全设置中评估此方法，包括受控细胞核测试平台与公开异质MedShapeNet网格/SDF设置[9]。贡献如下：

<a id="S010"></a>
**Source:** p.3 S010

**Original:** We identify latent drift as a failure mode of sparse test-time optimization in latent-conditioned INRs.

**中文:** 识别出潜在漂移这一潜在条件INR稀疏测试时优化的失效模式。

<a id="S011"></a>
**Source:** p.3 S011

**Original:** We introduce a post-hoc observation-conditioned energy prior that acts as a residual expert alongside a tuned L2 latent prior for frozen-decoder inference.

**中文:** 提出事后观测条件能量先验，在冻结解码器推断中作为残差专家，与调优的L2潜在先验共同作用。

<a id="S012"></a>
**Source:** p.3 S012

**Original:** We evaluate the method against lightweight global priors and context ablations in controlled and public SDF completion settings.

**中文:** 在受控与公开SDF补全设置中，与轻量全局先验及上下文消融进行比较。

<a id="S013"></a>
**Source:** p.3 S013

**Original:** Code and configuration files are available at https://github.com/pbueschl/latent-energy-priors_clean.git .

**中文:** 代码与配置文件公开于 https://github.com/pbueschl/latent-energy-priors_clean.git 。

<a id="F001"></a>
### F001 观测条件先验的三阶段流程

**Placed near:** S016；**Source:** p.3 C001

![观测条件先验的三阶段流程](assets/F001.png)

<a id="C001"></a>
**Source:** p.3 C001

**Original:** Figure 1: Observation-conditioned latent energy prior workflow. Block 1: a latent-conditioned INR/autodecoder provides a frozen decoder and training latents. Block 2: sparse observation sets are generated by subsampling coordinate/SDF pairs from training shapes and paired with their latents to train a conditional scalar energy. Block 3: for a new sparse observation set, only the latent is optimized while the decoder and energy remain fixed. The L2 prior weight is selected on validation data.

**中文:** 图1：观测条件潜在能量先验流程。模块1：潜在条件INR/autodecoder提供冻结解码器与训练潜在编码。模块2：从训练形状的坐标/SDF对下采样稀疏观测集合，与其潜在编码配对，训练条件标量能量。模块3：对新的稀疏观测集合，保持解码器与能量固定，仅优化潜在编码。L2先验权重由验证数据选择。

**阅读注释（解释）：** 训练解码器、训练条件能量、只优化测试潜在编码；不把训练时Langevin链误写成测试采样。


## 2 方法

<a id="S015"></a>
**Source:** p.3 S015

**Original:** 2 Method

**中文:** 2 方法

<a id="S016"></a>
**Source:** p.3 S016

**Original:** Figure 1 summarizes the proposed workflow. As shown in block 1, we start from a pretrained latent-conditioned INR decoder and its training latents. As shown in block 2, we train a post-hoc conditional energy on paired training latents and sparse observation sets generated by subsampling coordinate/SDF pairs from the same training shapes. As shown in block 3, test-time inference keeps the decoder and energy fixed and optimizes only the latent code using the observation loss, an L2 base prior, and the conditional energy.

**中文:** 图1概括整体流程。模块1从预训练潜在条件INR解码器及其训练潜在编码出发。模块2将同一训练形状的潜在编码，与从该形状坐标/SDF对下采样得到的稀疏观测集合配对，训练事后条件能量。模块3在测试时固定解码器与能量，仅优化潜在编码，目标由观测损失、L2基础先验和条件能量组成。


<a id="P04"></a>
### PDF p.4


## 2.1 冻结解码器与稀疏潜在推断

<a id="S017"></a>
**Source:** p.4 S017

**Original:** 2.1 Frozen Decoder and Sparse Latent Inference

**中文:** 2.1 冻结解码器与稀疏潜在推断

<a id="S018"></a>
**Source:** p.4 S018

**Original:** Let $f_{\theta}$ be a pretrained latent-conditioned decoder. In our SDF setting, $f_{\theta}(\mathbf{x},\mathbf{z})$ predicts the signed distance at normalized off-grid coordinate $\mathbf{x}$ for an instance latent code $\mathbf{z}$ . For a new instance, we observe a sparse set $\mathcal{O}^{\star}=\{(\mathbf{x}_{j},s_{j})\}_{j=1}^{m}$ where $\mathbf{x}_{j}$ is a coordinate and $s_{j}$ is the observed signed-distance value at that coordinate. With frozen decoder parameters, standard autodecoder inference optimizes only the latent:

**中文:** 设 $f_{\theta}$ 为预训练潜在条件解码器。在本文SDF设置中，$f_{\theta}(\mathbf{x},\mathbf{z})$ 预测实例潜在编码 $\mathbf{z}$ 对应形状在归一化非网格坐标 $\mathbf{x}$ 处的带符号距离。新实例提供稀疏集合 $\mathcal{O}^{\star}=\{(\mathbf{x}_{j},s_{j})\}_{j=1}^{m}$，其中 $\mathbf{x}_{j}$ 是坐标，$s_j$ 是该处观测到的带符号距离。冻结解码器参数后，标准autodecoder推断只优化潜在编码：

<a id="E001"></a>
**Source:** p.4 E001 · Eq. (1)

$$
\begin{aligned}
\min_{\mathbf z}\;&\mathcal L_{\mathrm{obs}}(\mathbf z;f_\theta,\mathcal O^\star),\\
\mathcal L_{\mathrm{obs}}&(\mathbf z;f_\theta,\mathcal O^\star)\\
&=\frac1m\sum_{j=1}^m
  \ell_{\mathrm{SDF}}\!\left(f_\theta(\mathbf x_j,\mathbf z),s_j\right).
\end{aligned}
$$

**中文说明：** 上式只最小化观测SDF拟合误差；逐点损失取平均，优化变量仅为潜在编码。

<a id="S020"></a>
**Source:** p.4 S020

**Original:** Latent drift occurs when this optimization is underconstrained: the optimized latent fits the observed samples but decodes implausible unobserved geometry.

**中文:** 当优化约束不足时就会发生潜在漂移：优化后的编码拟合观测样本，却把未观测几何解码得不合理。


## 2.2 观测条件专家乘积推断

<a id="S021"></a>
**Source:** p.4 S021

**Original:** 2.2 Observation-Conditioned Product-of-Experts Inference

**中文:** 2.2 观测条件专家乘积推断

<a id="S022"></a>
**Source:** p.4 S022

**Original:** After training the base decoder, we extract the training latents $\mathcal{Z}_{\mathrm{train}}=\{\mathbf{z}_{i}\}_{i=1}^{N}$ and compute per-dimension statistics $\mu_{\mathrm{train}}$ and $\sigma_{\mathrm{train}}$ . We standardize any latent as $\tilde{\mathbf{z}}(\mathbf{z})=(\mathbf{z}-\mu_{\mathrm{train}})/(\sigma_{\mathrm{train}}+\epsilon)$ . The L2 base prior is a standard squared latent penalty $R_{2}(\mathbf{z})$ . In practice, constant normalizations of this penalty, such as division by the latent dimension, can be absorbed into the validation-selected weight $\lambda_{2}$ .

**中文:** 训练基础解码器后，提取训练潜在编码 $\mathcal{Z}_{\mathrm{train}}=\{\mathbf{z}_{i}\}_{i=1}^{N}$，计算逐维统计量 $\mu_{\mathrm{train}}$ 与 $\sigma_{\mathrm{train}}$。任意潜在编码标准化为 $\tilde{\mathbf{z}}(\mathbf{z})=(\mathbf{z}-\mu_{\mathrm{train}})/(\sigma_{\mathrm{train}}+\epsilon)$。L2基础先验是标准潜在平方惩罚 $R_2(\mathbf{z})$。实践中，除以潜在维数等常数归一化可以并入验证选定的权重 $\lambda_2$。

<a id="S023"></a>
**Source:** p.4 S023

**Original:** To condition the prior on sparse observations, we encode the unordered set $\mathcal{O}$ with a DeepSets-style context encoder,

**中文:** 为使先验依赖稀疏观测，使用DeepSets式上下文编码器编码无序集合 $\mathcal{O}$：

<a id="E002"></a>
**Source:** p.4 E002 · Eq. (2)

$$
\mathbf{c}_{\psi}(\mathcal{O})=\rho_{\psi}\left(\operatorname{pool}_{(\mathbf{x},s)\in\mathcal{O}}h_{\psi}([\mathbf{x},s])\right),
$$

**中文说明：** 上式逐点嵌入坐标与SDF值，再以置换不变池化聚合集合，最后映射为上下文向量。

<a id="S025"></a>
**Source:** p.4 S025

**Original:** where $h_{\psi}$ embeds each coordinate and SDF value, the pooling operation is invariant to the order of observations, and $\rho_{\psi}$ maps the pooled vector to a context vector. The conditional energy $E_{\phi}:\mathbb{R}^{d}\times\mathbb{R}^{d_{c}}\rightarrow\mathbb{R}$ is a scalar network that scores a standardized latent in the context of this observation embedding, where $d$ is the latent dimensionality and $d_{c}$ is the context dimension.

**中文:** 其中 $h_{\psi}$ 嵌入每个坐标及SDF值，池化运算对观测顺序不变，$\rho_{\psi}$ 将池化向量映射为上下文向量。条件能量 $E_{\phi}:\mathbb{R}^{d}\times\mathbb{R}^{d_c}\rightarrow\mathbb{R}$ 是标量网络，以观测嵌入为上下文评价标准化潜在编码；$d$ 为潜在维数，$d_c$ 为上下文维数。

<a id="S026"></a>
**Source:** p.4 S026

**Original:** The main test-time objective is

**中文:** 测试时的主要目标为：

<a id="E003"></a>
**Source:** p.4 E003 · Eq. (3)

$$
\begin{aligned}
\min_{\mathbf z}\;&\mathcal L_{\mathrm{obs}}(\mathbf z;f_\theta,\mathcal O^\star)\\
&+\lambda_2R_2(\mathbf z)\\
&+\lambda_C E_\phi\!\left(
  \tilde{\mathbf z}(\mathbf z),\mathbf c_\psi(\mathcal O^\star)\right).
\end{aligned}
$$

**中文说明：** 上式把观测损失、L2基础先验与观测条件能量相加；三个部分共同影响待优化潜在编码。

<!-- worked-example:start -->

<a id="lesson-energy"></a>
### 算一遍：三个分数怎样决定选哪种形状？

**例子身份：** 以下候选、分数、梯度和学习率均为教学假设，不是论文实验、作者超参数或代码输出。它解释上面的[E003](#E003)；原始观测损失见[E001](#E001)，上下文表示见[E002](#E002)。

**English:** Keep the same 32 measurements and compare two candidate codes, A and B. Both fit the measured values equally well. Suppose the already-weighted observation, L2 and conditional-energy contributions are as follows. With L2 alone, B wins; adding the conditional energy reverses the ranking. This is a change in preference, not new evidence proving A's hidden surface.

**中文：** 固定同一组32个测量，比较候选编码A和B。它们对已测值拟合同样好。假设观测项、L2项和条件能量项在乘过权重之后得到下表。只用L2时选B，加上条件能量后改选A。这是偏好的改变，没有新增能证明A隐藏表面正确的证据。

![独立教学图：三个已加权分数怎样改变候选排序；所有数值是假设，不是作者实验](assets/TEACH-energy.png)

**讲解：按颜色读上图。** 蓝色观测项一样长，说明这两种假设对测量同样相容；橙色L2使B更便宜；加入绿色条件能量后，B的总代价反而更高。这里用长度显示目标贡献，不是用颜色显示空间误差或可信概率。下面保留精确数值，手机上可逐列核对。

| 教学候选 | 观测项 | 已乘权重的L2项 | 已乘权重的条件能量 | 只用观测 + L2 | 三项总和 |
| --- | --- | --- | --- | --- | --- |
| A | 0.02 | 0.08 | 0.04 | 0.10 | 0.14 |
| B | 0.02 | 0.02 | 0.30 | 0.04 | 0.34 |

**讲解：为什么必须说“已乘权重”？** 原始SDF误差、编码长度和网络能量没有天然统一的数值尺度。E003里的两个权重决定如何相加。表中先统一成目标函数里的贡献，再求和；不能把毫米误差与未经缩放的网络输出直接比较。能量也可以为负，表中取正数只是便于手算，不意味着它是概率。

**讲解：这个表没有说算法枚举两个候选。** 论文实际用梯度连续调整编码。表格是把这段连续搜索中的两种可能状态拎出来比较，帮助理解“为什么相同可见误差仍会选出不同背面”。它既没有给A贴真值标签，也没有把全局L2说成没有作用。

**English:** Now isolate one scalar coordinate of the latent code, initially 0.30. Assume the three weighted derivatives are −0.20, +0.06 and +0.10. Their sum is −0.04. A gradient-descent step with learning rate 0.5 changes the coordinate to 0.32. The coordinate is part of an object description, not a spatial position measured in millimetres.

**中文：** 再单看潜在编码中的一个标量，初值为0.30。假设三项乘过权重的导数分别为−0.20、+0.06、+0.10，总和是−0.04。学习率取0.5，一步梯度下降把它改为0.32。这个数是物体描述的一部分，并非毫米单位的空间位置。

| 手算步骤 | 计算 | 应当怎样理解 |
| --- | --- | --- |
| 相加导数 | −0.20 + 0.06 + 0.10 = −0.04 | 三项同时拉动同一个编码变量 |
| 减去梯度 | 0.30 − 0.5 × (−0.04) = 0.32 | 梯度为负，所以这一维增加 |
| 暂时拿掉条件能量 | 总导数为−0.14，新值为0.37 | 只说明这一步会走得不同，不证明误差必然更大 |
| 若条件项导数变为+0.30 | 总导数为+0.16，新值为0.22 | 先验足够强时，可以压过观测项的方向 |

**讲解：一个数改变，为什么整件物体都可能改变？** 解码器在任意查询坐标读取同一个实例编码。改了编码后，必须重新查询SDF才能知道哪些表面移动；不能把“编码增加0.02”翻译成“背面长出0.02毫米”。这也解释了错误怎样传播：先验把编码推向常见形状，可能同时改变未测背面与已测附近的细节，所以要同时检查两类误差。

**English:** For an occluded chair, the transferable idea is to rank or optimize complete-shape hypotheses under the actual visible evidence. RGB-D supplies surface and ray constraints, not the arbitrary coordinate–SDF pairs assumed here. If two chairs have identical visible evidence but different rear braces, the energy can express a learned preference; only additional discriminating evidence can identify which brace belongs to this instance.

**中文：** 对被遮挡椅子，可迁移的是在真实可见证据下评价或优化完整形状假设。RGB-D提供表面与射线约束，并不直接提供这里假设的任意坐标/SDF对。若两把椅子可见证据完全相同、后方横撑不同，能量可以表达训练所得偏好；要判断当前实例到底是哪一种，仍需能够区分它们的新证据。

**读完应能回答：** 测试时改的是编码，不是网络权重；条件能量改变解的选择，不增加测量；总目标下降不等于真实隐藏误差必然下降。对应原文分工见[S028](#S028)，真实遮挡的接口改造见[三任务迁移](#guide-transfer)。

<!-- worked-example:end -->

<a id="S028"></a>
**Source:** p.4 S028

**Original:** The L2 expert controls latent scale, while the conditional energy acts as an observation-aware residual expert. The decoder parameters $\theta$ are frozen; only the latent code $\mathbf{z}$ is optimized during inference.

**中文:** L2专家控制潜在尺度，条件能量充当依赖当前观测的残差专家。解码器参数 $\theta$ 保持冻结，推断时只优化潜在编码 $\mathbf{z}$。


## 2.3 条件能量训练

<a id="S029"></a>
**Source:** p.4 S029

**Original:** 2.3 Training the Conditional Energy

**中文:** 2.3 条件能量训练


<a id="P05"></a>
### PDF p.5

<a id="S030"></a>
**Source:** pp.4–5 S030

**Original:** The conditional energy and context encoder are trained after the decoder has been fitted. For each training shape $i$ , we pair its training latent $\mathbf{z}_{i}$ with sparse observation sets $\mathcal{O}_{i}$ generated by subsampling coordinate/SDF pairs from the same training shape. Each minibatch samples the number of observed SDF samples $m$ from the dataset-specific training values and then subsamples $m$ coordinate/SDF pairs. The conditional energy is trained only from train-split latents and train-split observations.

**中文:** 拟合解码器之后再训练条件能量与上下文编码器。对每个训练形状 $i$，将其训练潜在编码 $\mathbf{z}_i$ 与从同一形状坐标/SDF对下采样得到的稀疏集合 $\mathcal{O}_i$ 配对。每个minibatch先从该数据集的训练取值中采样观测数 $m$，再下采样 $m$ 个坐标/SDF对。条件能量仅使用训练划分中的潜在编码与观测。

<a id="S031"></a>
**Source:** p.5 S031

**Original:** We adapt Energy Matching to the conditional latent space. Let $\mathbf{c}_{i}=\mathbf{c}_{\psi}(\mathcal{O}_{i})$ denote the observation context and $\tilde{\mathbf{z}}_{i}=\tilde{\mathbf{z}}(\mathbf{z}_{i})$ the standardized training latent. We sample Gaussian noise $\tilde{z}_{0}\sim\mathcal{N}(0,I)$ and $t\sim\mathcal{U}(0,1)$ , form the interpolant $\tilde{\mathbf{z}}_{t}=(1-t)\tilde{\mathbf{z}}_{0}+t\tilde{\mathbf{z}}_{i}$ , and regress the energy gradient so that the negative gradient points toward the matched training latent:

**中文:** 作者把Energy Matching适配到条件潜在空间。设 $\mathbf{c}_i=\mathbf{c}_{\psi}(\mathcal{O}_i)$ 为观测上下文，$\tilde{\mathbf{z}}_i=\tilde{\mathbf{z}}(\mathbf{z}_i)$ 为标准化训练潜在编码。采样高斯噪声 $\tilde{z}_0\sim\mathcal{N}(0,I)$ 与 $t\sim\mathcal{U}(0,1)$，形成插值 $\tilde{\mathbf{z}}_t=(1-t)\tilde{\mathbf{z}}_0+t\tilde{\mathbf{z}}_i$，回归能量梯度，使负梯度指向匹配的训练潜在编码：

<a id="E004"></a>
**Source:** p.5 E004 · Eq. (4)

$$
\begin{aligned}
\mathcal L_{\mathrm{CEM}}={}&
\mathbb E\Bigl[\frac1d\\
&\left\|\nabla_{\tilde z_t}E_\phi(\tilde z_t,c_i)
+(\tilde z_i-\tilde z_0)\right\|_2^2\Bigr].
\end{aligned}
$$

**中文说明：** 上式匹配能量梯度与从噪声潜在编码到匹配训练潜在编码的方向；平方误差按潜在维数归一化。

<a id="S033"></a>
**Source:** p.5 S033

**Original:** We add ranking losses to make the matched latent-context pair lower energy than mismatched pairs. For $k\neq i$ and margin $m_{\mathrm{rank}}$ ,

**中文:** 再加入排序损失，使匹配潜在编码与上下文的能量低于错配组合。对 $k\ne i$ 与间隔 $m_{\mathrm{rank}}$，有：

<a id="E005"></a>
**Source:** p.5 E005 · Eq. (5)

$$
\begin{aligned}
\mathcal L_{\mathrm{rank}}={}&
\mathbb E_{i,k}\Bigl[
\operatorname{softplus}\bigl(\\
&E_\phi(\tilde z_i,c_i)+m_{\mathrm{rank}}\\
&\qquad-E_\phi(\tilde z_k,c_i)\bigr)\Bigr]\\
+{}&\mathbb E_{i,k}\Bigl[
\operatorname{softplus}\bigl(\\
&E_\phi(\tilde z_i,c_i)+m_{\mathrm{rank}}\\
&\qquad-E_\phi(\tilde z_i,c_k)\bigr)\Bigr].
\end{aligned}
$$

**中文说明：** 上式有两个项：同上下文下比较正确与错误潜在编码；同潜在编码下比较正确与错误上下文。两项均保留，不能只抄第一行。

<!-- nearby-lesson:start -->

<a id="lesson-energy-training"></a>
### 训练难点：为什么能量会看观测，而不是只偏爱常见椅子？

**出处与身份：** PDF p.5，[S031](#S031)、[E004](#E004)、[E005](#E005)。下文是独立教学解释；一维数值为手算假设，不是作者实验。先把上一节测试时“挑选编码”，与本节训练时“学习评分规则”分开。

**English:** During training, the endpoint code and sparse SDF observations come from the same training shape. The context encoder compresses these observations into a condition. The energy network receives that condition and an interpolated code, and learns a gradient field. At test time the endpoint is unavailable; the learned field is reused with the new observations.

**中文：** 训练时，终点编码与稀疏SDF观测来自同一个训练形状。上下文编码器把观测压成条件，能量网络同时接收该条件和插值编码，学习一个梯度场。测试时不知道终点，只能把学到的梯度场与新观测一起使用。

**讲解：每个变量为什么出现？** $\tilde z_i$ 是完整训练形状的标准化编码，提供“应该走向哪里”；$\tilde z_0$ 是噪声，让训练覆盖从杂乱编码到形状编码之间的位置；$t$ 决定这次在哪个中间位置练习；$c_i$ 说明“这次是哪组观测”。这里有完整训练形状提供监督，不能因为测试只优化编码，就误以为先验不需要训练数据。

**English:** In a scalar example, let the noise code be zero, the matched endpoint be two, and the interpolation time be one half. The current code is one and the desired energy gradient is minus two. If the network predicts minus one, Equation (4) gives a squared residual of one. A pure energy-descent step of size one tenth moves the code from one to 1.1, toward the endpoint.

**中文：** 一维例子取噪声编码为0、匹配终点为2、插值时刻为二分之一。当前编码为1，期望能量梯度为−2。若网络给出−1，式(4)的平方残差为1。单独沿能量下降、步长取十分之一，编码从1变为1.1，朝终点移动。

**讲解：负号怎样读？** 式(4)要求 $\nabla E+2$ 接近0，所以应学 $\nabla E=-2$，而下降方向是 $-\nabla E=+2$。别把“能量梯度”与“下降方向”读反。上述1→1.1只是展示能量项的作用；真实推理还含观测误差与L2项，完整更新不保证等于这个数。潜在坐标也没有毫米单位。

光学会“走向一个椅子编码”仍不够：若所有观测都被映射成相似上下文，网络可能只生成常见椅子。式(5)于是用两种错配询问：**这把椅子配这组观测，是否比换椅子或换观测更合理？**

| 教学组合 | 固定的输入 | 改变的输入 | 示意能量 | 它检查什么 |
| --- | --- | --- | --- | --- |
| 匹配 $(\tilde z_i,c_i)$ | 当前椅子及其观测 | 无 | 0 | 参照 |
| 错编码 $(\tilde z_k,c_i)$ | 当前观测 | 换另一形状 | 2 | 网络是否区分形状 |
| 错上下文 $(\tilde z_i,c_k)$ | 当前形状 | 换另一组观测 | 2 | 网络是否利用观测 |

**English:** With an illustrative margin of one, each ranking argument is minus one, giving softplus approximately 0.313. If the network ignores context, the matched and wrong-context energies can tie; that argument becomes one and softplus is approximately 1.313. The second ranking term penalizes this shortcut. These are soft penalties, not a proof that every hidden feature is identifiable.

**中文：** 示意间隔取1，两种排序项内部都为−1，softplus约为0.313。若网络忽略上下文，匹配与错上下文能量可能相同，该项内部变成1，softplus约为1.313。第二项便惩罚这种捷径。这些是软惩罚，不能证明每个隐藏特征都可辨识。

**讲解：为什么两个错配都保留？** 固定上下文只换编码，能惩罚不区分形状；固定编码只换上下文，能直接暴露不看观测。删去第二项并不必然让模型忽略观测，但会拿掉针对该捷径的明确约束。反过来，若两把椅子具有相同可见证据、不同隐藏横撑，把它们强排出高低也可能只强化先验偏好；排序监督不能创造区分当前实例的新测量。

**完整因果链：** 同形状的编码和SDF观测 → 条件与插值编码 → 梯度匹配教方向、双错配排序教依赖关系 → 测试优化受到观测相关的形状偏好引导 → 希望减少与观测无关的补全 → 当训练形状偏置、观测不具判别力或上下文丢失关键点时失效。随后[E007](#E007)用训练期离流形负样本限制不合理编码；其Langevin链不是测试时新增的传感器。

**针对你的任务的判别实验（未运行）：** 保持RGB-D可见证据相同，替换候选背面横撑；再补一帧能看到横撑的图。比较完整能量、去错上下文项、打乱上下文三组，同数据、参数、优化步数和候选数。新证据到来后仅完整组正确改变排序，才支持它利用实例证据；三组始终选择常见形状是阴性；新增视角仍看不到差异则是无信号，不能据此判模型失败。

<!-- nearby-lesson:end -->

<a id="S035"></a>
**Source:** p.5 S035

**Original:** The first term compares the correct latent with a mismatched latent under the same context; the second compares the correct context with a mismatched context for the same latent. Together, they discourage the energy from ignoring either the latent or the observation context. Finally, we include off-manifold negatives $\tilde{z}^{-}$ , initialized from broad latent noise or train-latent perturbations and refined by short Langevin chains. These negatives are used only during energy training. Let

**中文:** 第一项在同一上下文下比较正确与错配潜在编码；第二项对同一潜在编码比较正确与错配上下文。二者共同抑制能量忽略潜在编码或观测上下文。最后还加入离流形负样本 $\tilde{z}^{-}$：从较宽潜在噪声或训练潜在编码扰动初始化，再用短Langevin链精炼。这些负样本仅用于能量训练。令：

<a id="E006"></a>
**Source:** p.5 E006 · Eq. (6)

$$
\bar{E}_{\mathrm{pos}}=\frac{1}{B}\sum_{i=1}^{B}E_{\phi}(\tilde{z}_{i},c_{i})
$$

**中文说明：** 上式定义当前minibatch内匹配组合的平均能量。

<a id="S037"></a>
**Source:** p.5 S037

**Original:** denote the average matched-pair energy in the current minibatch. The negative calibration loss is

**中文:** 该量表示当前minibatch内匹配组合的平均能量。负样本校准损失为：

<a id="E007"></a>
**Source:** p.5 E007 · Eq. (7)

$$
\begin{aligned}
\mathcal L_{\mathrm{neg}}={}&
\mathbb E\Bigl[\operatorname{softplus}\bigl(\\
&\bar E_{\mathrm{pos}}+m_{\mathrm{neg}}\\
&\qquad-E_\phi(\tilde z^{-},c_i)\bigr)\Bigr].
\end{aligned}
$$

**中文说明：** 上式鼓励离流形负样本的能量超过当前匹配组合平均能量与指定间隔之和。此处的calibration为训练中的能量排序，不是概率覆盖率校准。

<a id="S039"></a>
**Source:** p.5 S039

**Original:** Thus, valid off-manifold negatives are encouraged to have higher energy than the average matched train pair in the current minibatch.

**中文:** 因此，有效的离流形负样本会被鼓励具有高于当前minibatch匹配训练组合平均值的能量。

<a id="S040"></a>
**Source:** p.5 S040

**Original:** The full training loss is

**中文:** 完整训练损失为：

<a id="E008"></a>
**Source:** p.5 E008 · Eq. (8)

$$
\begin{aligned}
\mathcal L_{\mathrm{energy}}={}&
\alpha_{\mathrm{CEM}}\mathcal L_{\mathrm{CEM}}\\
&+\alpha_{\mathrm{rank}}\mathcal L_{\mathrm{rank}}\\
&+\alpha_{\mathrm{neg}}\mathcal L_{\mathrm{neg}}\\
&+\alpha_{\mathrm{scale}}\\
&\quad\mathbb E_{(\tilde z,c)\in\mathcal B_{\mathrm{energy}}}
\left[E_\phi(\tilde z,c)^2\right].
\end{aligned}
$$

**中文说明：** 上式合并条件梯度匹配、两类错配排序、负样本损失与能量平方尺度正则。

<a id="S042"></a>
**Source:** p.5 S042

**Original:** Here, $\mathcal{B}_{\mathrm{energy}}$ denotes the set of energy evaluations used in the current training step, including matched pairs, mismatched latent-context pairs, and negative samples. The interpolated latents and Langevin-refined negatives are training-only samples; test-time inference uses the learned energy as a differentiable prior.

**中文:** 其中 $\mathcal{B}_{\mathrm{energy}}$ 是当前训练步骤使用的能量求值集合，包含匹配组合、错配潜在编码/上下文组合及负样本。插值潜在编码与Langevin精炼负样本只在训练时使用；测试推断把已学能量作为可微先验。


<a id="P06"></a>
### PDF p.6


## 3 实验

<a id="S043"></a>
**Source:** p.6 S043

**Original:** 3 Experiments

**中文:** 3 实验


## 3.1 数据集、稀疏观测与指标

<a id="S044"></a>
**Source:** p.6 S044

**Original:** 3.1 Datasets, Sparse Observations, and Metrics

**中文:** 3.1 数据集、稀疏观测与指标

<a id="S045"></a>
**Source:** p.6 S045

**Original:** We evaluate sparse SDF completion in a controlled cell-nucleus setting and a public MedShapeNet-derived SDF setting. The number of observed off-grid SDF samples is denoted by $m$ ; all remaining samples are held out for SDF-error evaluation. The nucleus split contains 2,924/699/492 train/validation/locked-test nuclei; each training nucleus contributes one latent code. Each nucleus has 4,096 off-grid SDF samples, and sparse inference uses $m\in\{16,32,64,128\}$ .

**中文:** 作者在受控细胞核设置与公开MedShapeNet衍生SDF设置上评估稀疏SDF补全。观测非网格SDF样本数记为 $m$，其余样本全部留出用于SDF误差评估。细胞核按训练/验证/锁定测试划分为2,924/699/492个，每个训练细胞核提供一个潜在编码。每个细胞核有4,096个非网格SDF样本；稀疏推断采用 $m\in\{16,32,64,128\}$。

<a id="S046"></a>
**Source:** p.6 S046

**Original:** MedShapeNet is a public collection of anatomical 3D meshes. We use bladder, brain, heart, liver, skull MRI, and vertebrae with a balanced 960/120/120 train/validation/test split. Meshes are normalized and converted to clipped off-grid SDF samples for autodecoder training and sparse inference with $m\in\{16,32,64,128,256\}$ .

**中文:** MedShapeNet是公开解剖三维网格集合。作者使用膀胱、脑、心脏、肝脏、skull MRI与椎骨六类，按类别平衡划分为960/120/120个训练/验证/测试形状。网格经归一化并转为截断非网格SDF样本，用于autodecoder训练与稀疏推断，采用 $m\in\{16,32,64,128,256\}$。

<a id="S047"></a>
**Source:** p.6 S047

**Original:** The primary metric is held-out SDF error on unobserved off-grid samples. Secondary grid readouts include Grid SDF MAE and occupancy Dice/IoU after thresholding the SDF at zero; the nucleus setting also reports surface Dice, which measures boundary agreement within the fixed distance tolerance of 0.1 in normalized coordinate units.

**中文:** 主要指标是在未观测非网格样本上的留出SDF误差。次要网格评估量包括Grid SDF MAE，以及将SDF按零阈值化后的占据Dice/IoU；细胞核还报告surface Dice，使用归一化坐标单位下固定0.1距离容差衡量边界一致性。


## 3.2 基线、消融与推断协议

<a id="S048"></a>
**Source:** p.6 S048

**Original:** 3.2 Baselines, Ablations, and Inference Protocol

**中文:** 3.2 基线、消融与推断协议

<a id="S049"></a>
**Source:** p.6 S049

**Original:** All methods use the same frozen decoder, matched sparse observations, latent initialization, optimization budget, and evaluation points within each setting. We distinguish baselines from ablations. The baselines are: No prior, which minimizes only $\mathcal{L}_{\mathrm{obs}}$ ; Tuned L2, which adds the validation-selected squared latent penalty; and GMM, a global latent-density baseline that fits a six-component Gaussian mixture to standardized training latents and uses $-\log p_{\mathrm{GMM}}(\tilde{z})$ as a prior ( $\lambda_{\mathrm{GMM}}=10^{-5}$ ). Our main method is L2 + Conditional Energy. The ablations are Conditional Energy only, which removes the L2 expert, and shuffled context, which evaluates the conditional energy with a mismatched observation context. For nuclei, latent optimization runs for 1,000 Adam steps with learning rate $10^{-2}$ and latent dimension $d=64$ . Grid-based metrics use a $32^{3}$ grid over normalized coordinates $[-1.5,1.5]^{3}$ . For MedShapeNet, locked-test inference runs for 2,000 Adam steps. Prior weights are selected by validation grid search using the setting-specific selection metric, and the locked test is evaluated once after freezing the selected weights and hyperparameters. For nuclei, final-step surface Dice selects $\lambda_{2}=0.3$ , $\lambda_{C}=3{\times}10^{-6}$ , and $\lambda_{2}+\lambda_{C}=0.3+10^{-5}$ . For MedShapeNet, validation Eval L1 selects $\lambda_{2}=10^{-3}$ , $\lambda_{C}=10^{-5}$ , and $\lambda_{2}+\lambda_{C}=10^{-3}+3{\times}10^{-5}$ . We report paired bootstrap confidence intervals; for nuclei, we additionally use paired Wilcoxon tests with FDR correction.

**中文:** 各设置内，全部方法使用相同冻结解码器、匹配稀疏观测、潜在初始化、优化预算与评价点。作者区分基线与消融。基线包括：仅最小化 $\mathcal{L}_{\mathrm{obs}}$ 的No prior；加入验证选择潜在平方惩罚的Tuned L2；以及在标准化训练潜在编码上拟合六分量高斯混合、以 $-\log p_{\mathrm{GMM}}(\tilde{z})$ 为先验的GMM，权重 $\lambda_{\mathrm{GMM}}=10^{-5}$。主方法为L2 + Conditional Energy。消融包括移除L2专家的Conditional Energy only，以及用错配观测上下文评价能量的shuffled context。细胞核潜在优化运行1,000步Adam，学习率 $10^{-2}$，潜在维数 $d=64$；网格指标使用归一化区域 $[-1.5,1.5]^3$ 上的 $32^3$ 网格。MedShapeNet锁定测试推断运行2,000步Adam。先验权重按各设置选择指标进行验证网格搜索，冻结所选权重与超参数后只评价一次锁定测试集。细胞核按最终步骤surface Dice选择：L2单独使用 $\lambda_2=0.3$，能量单独使用 $\lambda_C=3\times10^{-6}$，联合目标使用 $\lambda_2+\lambda_C=0.3+10^{-5}$。MedShapeNet按验证Eval L1选择：$\lambda_2=10^{-3}$，$\lambda_C=10^{-5}$，联合目标 $\lambda_2+\lambda_C=10^{-3}+3\times10^{-5}$。作者报告配对bootstrap置信区间；细胞核另使用经FDR校正的配对Wilcoxon检验。


<a id="P07"></a>
### PDF p.7


## 4 结果

<a id="S050"></a>
**Source:** p.7 S050

**Original:** 4 Results

**中文:** 4 结果


## 4.1 锁定测试性能

<a id="S051"></a>
**Source:** p.7 S051

**Original:** 4.1 Locked-Test Performance

**中文:** 4.1 锁定测试性能

<a id="S052"></a>
**Source:** p.7 S052

**Original:** On the locked nucleus test set, L2 + Conditional Energy gives the best or tied-best performance across sparse observation settings (Table 1 ). Conditional-Energy-only is reported as an ablation: it tests whether the learned energy can replace the L2 expert. It improves over No prior in sparse settings but remains below Tuned L2, supporting the product-of-experts design in which the conditional energy complements rather than replaces the L2 prior.

**中文:** 在锁定细胞核测试集上，L2 + Conditional Energy在各稀疏观测设置中取得最优或并列最优表现（表1）。Conditional-Energy-only作为消融，检验学习式能量能否替代L2专家。它在稀疏设置优于No prior，却仍弱于Tuned L2；这一结果支持专家乘积设计，即条件能量补充L2先验。

<a id="T001"></a>
### T001 细胞核锁定测试

**Placed near:** S052；**Source:** p.7 C002

![细胞核锁定测试](assets/T001.png)

<a id="C002"></a>
**Source:** p.7 C002

**Original:** Table 1: Nucleus locked-test performance. CondE: Conditional Energy; Ours: L2 plus CondE.

**中文:** 表1：细胞核锁定测试性能。CondE表示Conditional Energy；Ours表示L2加CondE。

**阅读注释（解释）：** 16点时MAE为0.0851→0.0838；128点时MAE并列，不能概括为所有指标均严格提高。

<a id="S054"></a>
**Source:** p.7 S054

**Original:** On MedShapeNet, the global GMM prior often improves over Tuned L2, indicating that modeling train-latent density is useful. However, L2 + Conditional Energy gives the best performance for all reported MedShapeNet readouts and numbers of observed samples (Table 2 ). This suggests that observation conditioning adds information beyond a global multimodal latent prior.

**中文:** 在MedShapeNet上，全局GMM先验常优于Tuned L2，表明建模训练潜在密度有用。但L2 + Conditional Energy在全部报告的MedShapeNet评估量与观测数量上取得最佳表现（表2）。这表明观测条件化可能提供全局多模态潜在先验之外的信息。

<a id="T002"></a>
### T002 MedShapeNet锁定测试

**Placed near:** S054；**Source:** p.7 C003

![MedShapeNet锁定测试](assets/T002.png)

<a id="C003"></a>
**Source:** p.7 C003

**Original:** Table 2: MedShapeNet locked-test performance. GMM K6: six-component global latent mixture; Ours: L2+CondE.

**中文:** 表2：MedShapeNet锁定测试性能。GMM K6是六分量全局潜在混合；Ours是L2+CondE。

**阅读注释（解释）：** m=32时L2/GMM/Ours的IoU为0.4425/0.4587/0.4863；这是随机稀疏SDF实验。


<a id="P08"></a>
### PDF p.8


## 4.2 相对全局先验的配对收益

<a id="S056"></a>
**Source:** p.8 S056

**Original:** 4.2 Paired Gains over Global Priors

**中文:** 4.2 相对全局先验的配对收益

<a id="S057"></a>
**Source:** p.8 S057

**Original:** Figure 2 reports paired locked-test gains. Positive values denote error reduction for L1/MAE metrics and score increase for Dice/IoU metrics. For nuclei, L2 + Conditional Energy improves most clearly over Tuned L2 at 16 and 32 observed samples, and gains shrink as observations become denser. FDR-corrected paired Wilcoxon tests show significant improvements over Tuned L2 for all four nucleus metrics at 16, 32, and 64 samples, with largest corrected $p$ -value $1.38{\times}10^{-2}$ ; at 128 samples, only surface Dice remains significant ( $p=8.0{\times}10^{-4}$ ). On MedShapeNet, L2 + Conditional Energy improves over Tuned L2 across 16–256 samples and improves over GMM K6 most clearly for Grid SDF MAE and overlap-based readouts.

**中文:** 图2报告锁定测试的配对收益。正值表示L1/MAE误差减少或Dice/IoU分数提高。细胞核在16和32个观测样本时，L2 + Conditional Energy相对Tuned L2改善最清晰；观测变密时收益缩小。经FDR校正的配对Wilcoxon检验显示，16、32、64样本时四种细胞核指标均显著优于Tuned L2，最大校正 $p$ 值为 $1.38\times10^{-2}$；128样本时只有surface Dice仍显著，$p=8.0\times10^{-4}$。MedShapeNet在16–256样本范围均优于Tuned L2，相对GMM K6的改进在Grid SDF MAE和重叠评估量上最清晰。

<a id="F002"></a>
### F002 配对收益与置信区间

**Placed near:** S057；**Source:** p.8 C004

![配对收益与置信区间](assets/F002.png)

<a id="C004"></a>
**Source:** p.8 C004

**Original:** Figure 2: Paired locked-test gains of L2 + Conditional Energy over Tuned L2 and, for MedShapeNet, over GMM K6. Positive values denote error reduction or score increase. Error bars show 95% paired-bootstrap confidence intervals; open markers cross zero.

**中文:** 图2：L2 + Conditional Energy相对Tuned L2以及MedShapeNet上相对GMM K6的锁定测试配对收益。正值表示误差减少或分数增加。误差条是95%配对bootstrap置信区间；空心标记的区间跨过零。

**阅读注释（解释）：** 空心点表示95%区间跨零，配对统计不能自动外推至真实遮挡或未测分布。


## 4.3 上下文消融与定性示例

<a id="S059"></a>
**Source:** p.8 S059

**Original:** 4.3 Context Ablation and Qualitative Examples

**中文:** 4.3 上下文消融与定性示例

<a id="S060"></a>
**Source:** p.8 S060

**Original:** The shuffled-context ablation tests whether the learned energy uses the matched observation set or only acts as an additional global prior. On MedShapeNet, shuffled context remains better than Tuned L2 on Grid SDF MAE, indicating a general latent-prior component. However, matched context improves over shuffled context at every observed-sample count, reducing Grid SDF MAE by 0.0026–0.0072 relative to shuffled context. This supports an observation-specific contribution of the DeepSets context. Figure 3 shows representative MedShapeNet reconstructions. Compared with Tuned L2 and GMM K6, L2 + Conditional Energy more consistently preserves the category-compatible shape structure under the same sparse observations.

**中文:** 打乱上下文消融检验学习式能量是否利用匹配观测集合，还是仅充当额外全局先验。MedShapeNet上，打乱上下文的Grid SDF MAE仍优于Tuned L2，说明含有一般潜在先验成分。但在每一种观测数量下，匹配上下文均优于打乱上下文，Grid SDF MAE额外减少0.0026–0.0072。这支持DeepSets上下文具有观测特异性贡献。图3展示代表性MedShapeNet重建。在相同稀疏观测下，相较Tuned L2与GMM K6，L2 + Conditional Energy更一致地保留与类别相容的形状结构。


<a id="P09"></a>
### PDF p.9

<a id="T003"></a>
### T003 上下文打乱消融

**Placed near:** S060；**Source:** p.9 C005

![上下文打乱消融](assets/T003.png)

<a id="C005"></a>
**Source:** p.9 C005

**Original:** Table 3: MedShapeNet shuffled-context ablation on Grid SDF MAE. Lower is better. $\Delta$ values denote reductions relative to Tuned L2.

**中文:** 表3：MedShapeNet上针对Grid SDF MAE的上下文打乱消融，越低越好。$\Delta$ 表示相对Tuned L2的减少量。

**阅读注释（解释）：** 匹配优于打乱，而打乱也可能优于L2；支持一般先验与观测条件两部分作用。

<a id="F003"></a>
### F003 六类解剖形状的定性重建

**Placed near:** S060；**Source:** p.9 C006

![六类解剖形状的定性重建](assets/F003.png)

<a id="C006"></a>
**Source:** p.9 C006

**Original:** Figure 3: Qualitative MedShapeNet reconstructions from sparse observations. Rows show ground truth, Tuned L2, GMM K6, and L2 + Conditional Energy. Columns show anatomical categories.

**中文:** 图3：由稀疏观测得到的MedShapeNet定性重建。各行依次为真值、Tuned L2、GMM K6、L2 + Conditional Energy；各列为解剖类别。

**阅读注释（解释）：** 类别相容结构更完整，并不等于实例不可见部分得到真实恢复。


## 5 讨论与结论

<a id="S063"></a>
**Source:** p.9 S063

**Original:** 5 Discussion & Conclusion

**中文:** 5 讨论与结论

<a id="S064"></a>
**Source:** p.9 S064

**Original:** The main takeaway is that observation conditioning is most useful when sparse test-time inference is underconstrained. Tuned L2 provides stable global shrinkage, while the conditional Energy acts as an observation conditioned complement. The shuffled context preserves a general latent-prior effect, while the matched context improves on it at all tested observation counts, which supports the additional observation-specific contribution interpretation. The GMM baseline indicates that modeling global train-latent density is useful on heterogeneous MedShapeNet.

**中文:** 主要认识是：稀疏测试时推断约束不足时，观测条件化最有用。Tuned L2提供稳定的全局收缩，条件能量补充当前观测相关的信息。打乱上下文保留一般潜在先验作用，匹配上下文在全部测试观测数下进一步改善，支持额外观测特异性贡献的解释。GMM基线表明，对异质MedShapeNet建模全局训练潜在密度确有帮助。


<a id="P10"></a>
### PDF p.10

<a id="S065"></a>
**Source:** pp.9–10 S065

**Original:** The latent space-comparison in Fig. 4 provides a descriptive view of the two latent distributions. Looking at the per-dimension standardized latents, MedShapeNet shows stronger category structure and larger nearest-neighbor distance than the nucleus dataset. This is consistent with the results that show that a single isotropic L2 prior is too coarse, especially for the latent space of the more heterogeneous MedShapeNet dataset. Together with the improvement of L2+CondE over GMM K6 on the reported MedShapeNet readouts, this suggests that the conditional energy adds information beyond a global multimodal latent prior.

**中文:** 图4的潜在空间比较描述了两种潜在分布。逐维标准化后，MedShapeNet的潜在编码比细胞核呈现更强类别结构和更大的最近邻距离。这与实验结果相符：单一各向同性L2先验较粗糙，对异质MedShapeNet潜在空间尤其如此。结合L2+CondE在MedShapeNet报告评估量上优于GMM K6的结果，可以推测条件能量提供全局多模态潜在先验以外的信息。

<a id="F004"></a>
### F004 潜在分布的描述性比较

**Placed near:** S065；**Source:** p.10 C007

![潜在分布的描述性比较](assets/F004.png)

<a id="C007"></a>
**Source:** p.10 C007

**Original:** Figure 4: Standardized latent-space comparison. MedShapeNet latents show stronger category structure and larger nearest-neighbor distances than nucleus latents. This is consistent with, but does not establish, the hypothesis that a conditional energy is useful when one isotropic L2 prior is too coarse.

**中文:** 图4：标准化潜在空间比较。MedShapeNet潜在编码比细胞核呈现更强类别结构和更大最近邻距离。这与“当单一各向同性L2先验过于粗糙时，条件能量有用”的假设相符，但并未确立该假设。

**阅读注释（解释）：** PCA与最近邻分布是描述性证据；不能单凭聚类推出条件能量的因果收益。

<a id="S067"></a>
**Source:** p.10 S067

**Original:** Several limitations remain. We evaluate one controlled cell-nucleus SDF setting and one public MedShapeNet-derived SDF setting. Broader context randomization, out-of-distribution tests, and comparisons to additional structured priors beyond GMM, such as PCA-Gaussian, normalizing-flow, or diffusion priors, remain important future work. Adaptive prior weights or uncertainty estimates may also help detect cases where sparse observations conflict with the learned prior. These results suggest that lightweight post-hoc priors can make pretrained INR decoders more observation-aware without retraining. Future work will study stronger conditional energy architectures, realistic observation patterns like partial surfaces or samples and broader medical and non-medical INR tasks, including topology-rich reconstruction problems such as vessel trees.

**中文:** 仍有若干限制。作者只评价一个受控细胞核SDF设置与一个公开MedShapeNet衍生SDF设置。更广泛的上下文随机化、分布外测试，以及GMM以外的结构先验比较，例如PCA-Gaussian、normalizing-flow或diffusion priors，仍是重要后续工作。自适应先验权重或不确定性估计也可能有助于识别稀疏观测与学习先验冲突的情况。结果表明，轻量事后先验有望在无需重训解码器的情况下使预训练INR更依赖当前观测。未来将研究更强的条件能量架构、部分表面等真实观测模式，以及更广泛的医学和非医学INR任务，包括血管树等拓扑丰富的重建。


## 致谢

<a id="S068"></a>
**Source:** p.10 S068

**Original:** Acknowledgements

**中文:** 致谢

<a id="S069"></a>
**Source:** p.10 S069

**Original:** This work has been supported by the Helmut Horten Foundation.

**中文:** 本研究得到Helmut Horten Foundation支持。


## 利益披露

<a id="S070"></a>
**Source:** p.10 S070

**Original:** Disclosure of Interests.

**中文:** 利益披露

<a id="S071"></a>
**Source:** p.10 S071

**Original:** The authors have no competing interests to declare that are relevant to the content of this article.

**中文:** 作者声明不存在与本文内容相关的竞争性利益。

## References / 参考文献

书目题名、作者及出版信息按原文保留；不将背景文献纳入每日六篇名额。

<a id="P11"></a>
### PDF p.11

<a id="R001"></a>
**Source:** p.11 R001

[1] T. Amiranashvili, D. Lüdke, H. B. Li, B. Menze, and S. Zachow (2022) Learning shape reconstruction from sparse measurements with neural implicit functions . In Proceedings of The 5th International Conference on Medical Imaging with Deep Learning , pp. 22–34 . Cited by: §1 , §1 .

<a id="R002"></a>
**Source:** p.11 R002

[2] M. Balcerak, T. Amiranashvili, S. Shit, A. Terpin, S. Kaltenbach, P. Koumoutsakos, and B. Menze (2025) Energy matching: unifying flow matching and energy-based models for generative modeling . arXiv preprint arXiv:2504.10612 . Cited by: §1 .

<a id="R003"></a>
**Source:** p.11 R003

[3] G. Coiffier and L. Béthune (2024) 1-lipschitz neural distance fields . In Computer Graphics Forum , Vol. 43 , pp. e15128 . Cited by: §1 .

<a id="R004"></a>
**Source:** p.11 R004

[4] M. Dannecker, V. Kyriakopoulou, L. Cordero-Grande, A. N. Price, J. V. Hajnal, and D. Rueckert (2024) Cina: conditional implicit neural atlas for spatio-temporal representation of fetal brains . In International Conference on Medical Image Computing and Computer-Assisted Intervention , pp. 181–191 . Cited by: §1 .

<a id="R005"></a>
**Source:** p.11 R005

[5] E. Dupont, H. Kim, S. Eslami, D. Rezende, and D. Rosenbaum (2022) From data to functa: your data point is a function and you can treat it like one . arXiv preprint arXiv:2201.12204 . Cited by: §1 .

<a id="R006"></a>
**Source:** p.11 R006

[6] P. Friedrich, F. Bieder, J. McGinnis, J. Wolleb, D. Rueckert, and P. C. Cattin (2026) MedFuncta: a unified framework for learning efficient medical neural fields . In Medical Imaging with Deep Learning , External Links: Link Cited by: §1 .

<a id="R007"></a>
**Source:** p.11 R007

[7] A. Gropp, L. Yariv, N. Haim, M. Atzmon, and Y. Lipman (2020) Implicit geometric regularization for learning shapes . arXiv preprint arXiv:2002.10099 . Cited by: §1 .

<a id="R008"></a>
**Source:** p.11 R008

[8] W. Huang, H. B. Li, J. Pan, G. Cruz, D. Rueckert, and K. Hammernik (2023) Neural implicit k-space for binning-free non-cartesian cardiac mr imaging . In International Conference on Information Processing in Medical Imaging , pp. 548–560 . Cited by: §1 .

<a id="R009"></a>
**Source:** p.11 R009

[9] J. Li, Z. Zhou, J. Yang, A. Pepe, C. Gsaxner, et al. (2023) MedShapeNet: a large-scale dataset of 3D medical shapes for computer vision . arXiv preprint arXiv:2308.16139 . Cited by: §1 .

<a id="R010"></a>
**Source:** p.11 R010

[10] H. D. Liu, F. Williams, A. Jacobson, S. Fidler, and O. Litany (2022) Learning smooth neural functions via lipschitz regularization . In ACM SIGGRAPH 2022 conference proceedings , pp. 1–13 . Cited by: §1 .

<a id="R011"></a>
**Source:** p.11 R011

[11] J. McGinnis, S. Shit, H. B. Li, V. Sideri-Lampretsa, R. Graf, M. Dannecker, J. Pan, N. Stolt-Ansó, M. Mühlau, J. S. Kirschke, D. Rueckert, and B. Wiestler (2023) Single-subject multi-contrast MRI super-resolution via implicit neural representations . Note: Preprint External Links: 2303.15065 Cited by: §1 , §1 .

<a id="R012"></a>
**Source:** p.11 R012

[12] A. Molaei, A. Aminimehr, A. Tavakoli, A. Kazerouni, B. Azad, R. Azad, and D. Merhof (2023) Implicit neural representation in medical imaging: a comparative survey . In 2023 IEEE/CVF International Conference on Computer Vision Workshops (ICCVW) , pp. 2373–2383 . Cited by: §1 .

<a id="R013"></a>
**Source:** p.11 R013

[13] B. Pang, T. Han, E. Nijkamp, S. Zhu, and Y. N. Wu (2020) Learning latent space energy-based prior model . In Advances in Neural Information Processing Systems , Vol. 33 , pp. 21994–22008 . Cited by: §1 .

<a id="R014"></a>
**Source:** p.11 R014

[14] J. J. Park, P. Florence, J. Straub, R. Newcombe, and S. Lovegrove (2019) DeepSDF: learning continuous signed distance functions for shape representation . In Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition , Cited by: §1 , §1 .

<a id="R015"></a>
**Source:** p.11 R015

[15] L. Shen, J. Pauly, and L. Xing (2022) NeRP: implicit neural representation learning with prior embedding for sparsely sampled image reconstruction . IEEE transactions on neural networks and learning systems 35 ( 1 ), pp. 770–782 . Cited by: §1 .

<a id="P12"></a>
### PDF p.12

<a id="R016"></a>
**Source:** p.12 R016

[16] V. Sitzmann, J. Martel, A. Bergman, D. Lindell, and G. Wetzstein (2020) Implicit neural representations with periodic activation functions . Advances in neural information processing systems 33 , pp. 7462–7473 . Cited by: §1 .

<a id="R017"></a>
**Source:** p.12 R017

[17] N. Stolt-Ansó, J. McGinnis, J. Pan, K. Hammernik, and D. Rueckert (2023) Nisf: neural implicit segmentation functions . In International Conference on Medical Image Computing and Computer-Assisted Intervention , pp. 734–744 . Cited by: §1 , §1 .

<a id="R018"></a>
**Source:** p.12 R018

[18] M. Tancik, P. Srinivasan, B. Mildenhall, S. Fridovich-Keil, N. Raghavan, U. Singhal, R. Ramamoorthi, J. Barron, and R. Ng (2020) Fourier features let networks learn high frequency functions in low dimensional domains . Advances in neural information processing systems 33 , pp. 7537–7547 . Cited by: §1 .

<a id="R019"></a>
**Source:** p.12 R019

[19] D. Wiesner, J. Suk, S. Dummer, D. Svoboda, and J. M. Wolterink (2022) Implicit neural representations for generative modeling of living cell shapes . arXiv preprint arXiv:2207.06283 . Cited by: §1 .

<a id="R020"></a>
**Source:** p.12 R020

[20] J. M. Wolterink, J. C. Zwienenberg, and C. Brune (2022) Implicit neural representations for deformable image registration . In International Conference on medical imaging with deep learning , pp. 1349–1359 . Cited by: §1 .

<a id="R021"></a>
**Source:** p.12 R021

[21] Y. Xie, T. Takikawa, S. Saito, O. Litany, S. Yan, N. Khan, F. Tombari, J. Tompkin, V. Sitzmann, and S. Sridhar (2022) Neural fields in visual computing and beyond . In Computer graphics forum , Vol. 41 , pp. 641–676 . Cited by: §1 .

<a id="R022"></a>
**Source:** p.12 R022

[22] M. Zaheer, S. Kottur, S. Ravanbakhsh, B. Poczos, R. R. Salakhutdinov, and A. J. Smola (2017) Deep sets . Advances in neural information processing systems 30 . Cited by: §1 .

## 术语表

| English | 中文 | 直觉、作用、删除与失效 |
|---|---|---|
| INR | 隐式神经表示 | 坐标到场值的连续函数；在此为冻结SDF解码器。删去连续查询会改变任务表示；训练形状支持外的拓扑容易失败。 |
| autodecoder | 自动解码器 | 逐形状潜在编码与共享解码器共同训练，测试优化新编码；观测不足时目标不可辨识。 |
| SDF | 带符号距离场 | 零水平集为表面，符号区分内外。去掉符号会失去占据含义；非水密网格的内外判定需另审计。 |
| latent drift | 潜在漂移 | 观测误差下降但未见几何失真，根因是稀疏约束不足；条件能量约束潜在优化，不能扩大冻结解码器表达支持。 |
| DeepSets | 集合编码 | 逐点嵌入、对顺序不变池化、上下文映射。删除上下文退为全局先验；结构相关缺失或细线索被池化稀释时易失败。 |
| product of experts | 专家乘积 | 在本文优化中叠加观测、L2及条件能量；L2控制尺度，能量细化偏好。删L2已在消融中变差；不等于经过概率校准的后验。 |
| Energy Matching | 能量匹配 | 训练能量梯度朝匹配潜在方向，根因为需要可微的潜在引导。删去后失去此方向监督；冲突或多解上下文可能给出相互竞争的梯度。 |
| off-manifold negatives | 离流形负样本 | 用短Langevin链寻找训练潜在区域外的样本并提高能量；只在训练使用。负样本覆盖不足时未知区域能量仍可能异常。 |
| shuffled context | 打乱上下文 | 保持潜在与推断预算不变、交换条件观测；检查收益是否真正依赖当前实例。若跨类别交换会混入类别识别效应，迁移应加同类对照。 |
| locked test | 锁定测试 | 先用验证集定权重再一次评价测试；反复按测试挑设置会破坏独立性。 |
| surface Dice | 表面Dice | 在指定距离容差内比较边界；宽容差可能掩盖细拓扑错误，本文容差为归一化0.1。 |

## 阅读提示与证据边界

【论文事实】条件能量补充而非取代L2；匹配上下文优于打乱上下文。结果仅覆盖两个稀疏SDF设置。

【基于证据的解释】表3把全局先验作用与观测相关作用部分分开，但并未排除类别识别和数据采样偏差；图4是描述性支持。

【我们的迁移推断】真实遮挡应输入可见表面、射线确认自由空间与未知区的不同证据，不可把未知区填成已测SDF。需在目标缺失分布训练上下文，并检验新证据能否推翻先验；尚未运行。

【复现边界】公开仓库含代码、配置及流程说明，未随仓库提供可直接核验的训练权重、数据、原始日志和结果文件；需准备网格与manifest并取得权重或重训。非水密MedShape网格的占据重叠指标依赖额外处理，不能静默当作严格闭合体积真值。

【未解决问题】真实部分表面/OOD、解码器不含真实拓扑、校准多解、同类相似观测反例、能量与似然权重失衡均未由本文充分回答。无GPU、无模型训练、无迁移实测。
