# 观测条件潜在能量先验：全文中英对照

**原文：** Observation-Conditioned Latent Energy Priors for Sparse Implicit Neural Shape Completion

**作者：** Paul Büschl; Ezequiel de la Rosa; Julia Wolleb; Julian McGinnis; César Nombela-Arrieta; Bjoern Menze。

**出处与版本：** [arXiv:2609.03694v1](https://arxiv.org/abs/2609.03694v1)，最早核验公开日期2026-09-03；正式会议/期刊日期未核实。阅读批次2026-12-06，修订2026-12-07。

**许可：** 原论文CC BY 4.0；本材料为中文翻译、编排与阅读注释，保留作者署名和来源。英文与共享公式来自原文；中文“阅读注释”属于解释，迁移方案另见[精读长文](../observation-conditioned-latent-energy.md)。

**来源：** 可选中文本PDF全文12页，正文以作者arXiv HTML语义结构恢复顺序，并与PDF交叉核验。正文、图表、公式、致谢与利益披露均保留；22条书目保留原题名与作者。

<!-- teaching-guide:start -->

<a id="guide-start"></a>
## 导读一：这篇究竟补什么，与你的任务有什么关系？

**阅读说明：** 本导读于2026-12-12补写。English为独立教学释义，与紧随的中文逐段对应；“讲解”是额外中文解释。后半部原有12页逐段对照、公式、图表和参考文献完整保留。来源为本地已核验的v1 PDF与对应HTML；没有新跑实验。下面的肝脏例子是源任务的教学实例，不是新增实验样本。

**English:** The method completes a continuous three-dimensional signed-distance field from a small set of coordinate–distance measurements. It keeps a pretrained decoder fixed and changes the latent code describing the new object. The conditional energy is an additional preference over codes, not a new measurement of the hidden surface.

**中文：** 方法从少量“坐标—距离”测量补出连续三维带符号距离场。它固定预训练解码器，修改描述新物体的潜在编码。条件能量是对编码的额外偏好，不是对隐藏表面的一次新测量。

**讲解：先把四个东西分开。** 空间坐标 $x$ 是“问哪个位置”；SDF值 $s$ 是“该位置离表面多远、在内还是在外”；潜在编码 $z$ 描述整个实例；解码器 $f_\theta(x,z)$ 接收前两类查询信息中的坐标和实例编码，预测该处SDF。预测为零的位置组成表面。因此，优化一个较短的 $z$，会同时改变整个空间的形状。

源任务直接获得若干真实SDF值。普通RGB照片没有这些数；RGB-D反投影也通常只给出表面位置，不会直接告诉你遮挡后方任意点的有符号距离。**源方法与你最直接的联系是完整三维补全中的“欠定解选择”，输入接口仍须改造。** 二维完整mask可以由候选三维形状投影获得；隐藏外观则没有在本文中建模。出处：[摘要S002](#S002)、[欠定性S006](#S006)、[观测式E001](#E001)。

<a id="guide-input"></a>
## 导读二：拿32个肝脏测量点，一步一步走

### 1. 输入究竟是什么？

设完整训练肝脏已有归一化网格和可靠SDF。测试时，只向算法开放32个坐标/值对，记为 $\mathcal O$；完整测试网格只交给评价程序。这里“32”对应论文所测稀疏设置之一，**没有声称图中某个肝脏正好就是这32点**。

**English:** Two codes can fit the same 32 measurements while predicting different unmeasured boundaries. Lower observation loss alone cannot choose the correct boundary. A global L2 prior stabilizes code magnitude, whereas the proposed energy also depends on which measurements were supplied.

**中文：** 两个编码可以同样拟合这32个测量，却在未测边界上预测不同。只降低观测损失无法选出正确边界。全局L2先验稳定编码的大小，本文能量还取决于提供了哪些测量。

**讲解：两层为什么。** 第一层，32个位置没有检查整个三维空间；第二层，解码器用同一个 $z$ 控制全局，未测位置仍存在许多可动方向。优化器可以沿这些方向走，测量点几乎不变，背面却鼓起。这叫latent drift，根因是可观测性不足，而非“迭代次数不够”。L2只偏爱离原点较近的编码，不知道当前肝脏的哪一侧被测到了。

### 2. 从点集到上下文：新增的是表示，不是证据

将每个 $[x_j,s_j]$ 送入同一个小网络 $h_\psi$，得到逐点特征；pool把所有点汇总；$\rho_\psi$ 再输出固定长度的上下文 $c$。32点顺序打乱，$c$ 不应改变。这个DeepSets结构解决“点集没有天然顺序”，没有解决“缺失点没有信息”。

如果一个小凹口只被一个点暗示，池化可能把这条线索淹没。后续能量即使训练很好，也无法利用已被上下文表示抹掉的差异。错误传播是：**微小测量线索被压缩掉 → 两种实例得到近似上下文 → 能量给出近似偏好 → 补全退回常见形状。** 出处：[E002](#E002)、[S025](#S025)；最后这条错误链是表示机制的解释，不是作者已测得的失败率。

### 3. 从上下文和候选编码到一个标量

训练集编码先用训练均值、尺度标准化为 $\tilde z$，再与 $c$ 一起送入 $E_\phi$。输出是一个能量值：在训练目标下，更相容的组合应当较低。它不是一个网格，也不是“正确概率80%”。对同一个候选编码，换一组观测应允许能量改变；这正是它区别于全局GMM或L2的地方。

### 4. 测试时到底更新谁？

固定当前32点、上下文网络、能量网络和解码器，只更新新实例的 $z$。每一步先在32个坐标查询SDF，再计算观测项、L2项和条件能量项，合成梯度更新 $z$。结束后在更密的三维网格查询解码器，取零水平集作为完整表面。

| 阶段 | 输入 → 中间表示 → 输出 | 监督或约束 | 上一步为何还不够 / 错误怎样传下去 |
| --- | --- | --- | --- |
| 预训练形状表示 | 完整训练形状 → 共享解码器与逐实例编码 | 训练SDF监督 | 没学过的孔洞拓扑可能无法表达；后面评分再好也补不出 |
| 编码当前观测 | 32个真实坐标/SDF对 → 无序集合特征 → $c$ | 与同一训练形状编码配对 | 只汇总可用信息；不能恢复从未观测的差异 |
| 学习条件偏好 | 标准化编码与 $c$ → 标量能量 | 梯度匹配、两类错配排序、负样本 | 错配不够难时，可能只学类别而非实例细节 |
| 拟合新对象 | 当前点集与固定先验 → 反复更新 $z$ | 观测 + L2 + 条件能量 | 先验过强会压掉真实异常；观测过弱会留下多解 |
| 提取完整表面 | 稠密坐标查询 → 连续SDF → 零水平集 | 无额外测量 | 看起来平滑完整，不代表背面已被证实 |

<a id="guide-figures"></a>
## 导读三：沿着图1读，不要把训练和推理混起来

![原图F001：左侧训练形状表示，中间训练条件能量，右侧拟合测试编码；来源PDF p.3](assets/F001.png)

**English:** Read the blue block first: it supplies a decoder and training codes. The green block learns an energy from matched observations and codes. The purple block uses the fixed networks to optimize a new code. Arrows between these stages transfer models or representations; they do not expose the complete test shape.

**中文：** 先读蓝色模块：它提供解码器和训练编码。绿色模块利用配对观测与编码学习能量。紫色模块使用固定网络优化新编码。阶段之间的箭头传递模型或表示，并没有把完整测试形状交给算法。

**讲解：按图中区域核对。**

1. 左下方蓝色散点是训练编码分布，不是测试点云。它回答“先验从哪里来”。
2. 中上方从同一个训练形状产生稀疏点和上下文，强调二者与正确编码配对。若拿另一器官的上下文训练，监督含义会变。
3. 中下方绿色能量曲面是“对潜在表示评分”的示意，不是实物表面高度，也不能拿它读出隐藏误差数值。
4. 右下方紫色框有三个不同职责：拟合已测值、控制编码尺度、施加当前观测条件下的偏好。右侧输出形状是解码结果，不能独立验证自身。

<a id="F001-inference"></a>

![F001右侧放大：只优化测试编码的目标；从原图对应区域裁切，完整原图保留](assets/F001-inference.png)

**图能证明到哪里？** 图解释网络分工；是否改善补全必须看独立测试和消融。训练中出现的短Langevin链只用于构造负样本，不是测试时对真实后验采样。[原图注C001](#C001)、[训练/推理边界S042](#S042)。

<a id="guide-math"></a>
## 导读四：八个公式，先理解两个阶段

### 推理目标：三项各管一件事

先读[E003](#E003)，再回看[E001](#E001)和[E002](#E002)。这不是训练解码器的损失，而是在新对象上求一个 $z$ 的目标。

| 项或符号 | 从哪里来，改变什么行为 | 删掉或极端取值会怎样 |
| --- | --- | --- |
| $\mathcal L_{\mathrm{obs}}$ | 当前测量；让解码SDF在已测位置对上真实值 | 删去就没有当前实例的数据拟合；先验可以生成常见但不匹配的肝脏 |
| $\lambda_2R_2(z)$ | 全局尺度偏好；抑制编码跑太远 | 太大趋向平均形状；删去后条件能量未必能控制尾部，原文CondE-only消融也较弱 |
| $\lambda_CE_\phi(\tilde z,c)$ | 用当前上下文调整编码偏好 | 设为零退回L2基线；太强时可能用训练常识覆盖异常测量 |
| $\tilde z$ | 由训练统计标准化的编码 | 不是新增数据；错用测试统计会改变协议，也可能泄漏分布信息 |
| $\lambda_2,\lambda_C$ | 验证集选择的权重 | 若看测试隐藏真值反调权重，就不再是有效泛化评估 |

**English:** At inference, the gradient of each term acts on the same code. A lower total objective can improve compatibility with observations and learned shape statistics, but it does not certify the unmeasured surface. The weights determine how conflicts between measurements and the prior are resolved.

**中文：** 推理时，每一项的梯度都作用于同一个编码。总目标下降可以改善对观测与已学形状统计的相容性，却不能认证未测表面。权重决定测量和先验冲突时如何取舍。

**讲解：一个退化情形。** 若两个完整肝脏在所有32点具有相同SDF，观测项无法区分；条件上下文也相同。能量仍可偏好其中一个，但偏好来自训练分布。它没有凭空获得区分这两个真实实例的新证据。原式采用专家相加的优化目标，并不自动给出归一化或校准概率。

### 训练能量：为什么不能只让正确编码能量低？

能量网络若把所有输入都输出低值，就满足了“正例低”却没有区分能力。作者用[E004–E008](#E004)约束方向和相对次序：

- **梯度匹配E004：** 对噪声编码和正确训练编码之间的插值，要求负能量梯度指向配对训练编码。监督来自已知训练形状的编码，不是测试背面。
- **双向错配E005：** 一项固定上下文，换错误编码；另一项固定编码，换错误上下文。只做第一项，网络仍可能忽略上下文，漏掉论文设计的一半。
- **负样本E006/E007：** 将离训练编码区域的负样本能量抬高。这里calibration指能量排序约束，不是“95%形状覆盖率”。
- **尺度项E008：** 约束能量数值尺度，避免只靠整体数值漂移改善排序；不是对真实形状增加观测。

这些项训练的是 $E_\phi$ 及其上下文表示。测试时不重训它们，也不把Langevin负样本当多个可信补全。完整原式保留在后半部；长式仅为手机阅读分行，canonical LaTeX保存在来源映射中。

<a id="guide-results"></a>
## 导读五：实验到底回答了什么？

### 问题一：收益是否只是多算了几步？

作者固定解码器、稀疏测量、初始化和优化预算，再比较调优L2、GMM与联合条件能量。细胞核采用1000步Adam、学习率0.01、64维潜在编码；MedShape采用2000步。细胞核训练/验证/测试为2924/699/492；MedShape六类合计960/120/120。这些是对象划分口径，不应把每个对象抽出的SDF点都当独立测试对象。[原文表1](#T001)、[表2](#T002)。

| 数据与测量数 | 指标及方向 | L2 | GMM | L2 + 条件能量 | 能得出的答案 |
| --- | --- | --- | --- | --- | --- |
| 细胞核，16点 | Grid MAE，越低越好 | 0.0851 | 此处未摘录 | 0.0838 | 最稀疏条件有小幅改善，不能包装成大幅突破 |
| 细胞核，16点 | Surface Dice，越高越好 | 0.8590 | 此处未摘录 | 0.8650 | 表面重叠也改善；不是隐藏部件召回率 |
| 细胞核，128点 | Grid MAE，越低越好 | 0.0485 | 此处未摘录 | 0.0485 | 此项相同，不能说所有情况严格更好 |
| MedShape，32点 | Grid MAE，越低越好 | 0.1046 | 0.0998 | 0.0919 | 异质对象上比两种全局先验更好 |
| MedShape，32点 | IoU，越高越好 | 0.4425 | 0.4587 | 0.4863 | 仅对应原文所测SDF补全协议 |

**表格说明：** 仅摘录决定上述判断的行列，数值均为作者报告，非本地复现。没有把原文未提供的方差、显著性或真实遮挡结果补进来；完整表格裁剪仍在[T001](#T001)、[T002](#T002)。

### 问题二：它真的读取了“当前”观测吗？

**English:** Shuffling contexts weakens the method while leaving the observation-fitting term in place. This supports an observation-dependent effect. However, shuffled contexts still improve over L2, so the total gain cannot be attributed entirely to instance-specific conditioning.

**中文：** 打乱上下文会削弱方法，而观测拟合项仍保持不变。这支持存在依赖观测的作用。不过，打乱上下文仍优于L2，因此不能把全部收益都归于实例特定条件化。

**讲解：真正删掉了什么？** 打乱不是删除所有点，也不是删除解码器，而是破坏“当前实例的测量摘要与当前编码”的正确配对。若只在肝脏和心脏之间交换，变差可能来自错类别。更强的反证应在同类、可见形状近似但背面不同的对象之间交换。后者是我们的实验建议，作者没有完成这一目标验证。[表3](#T003)。

![F003：MedShape重建示例；来源PDF p.9。比较方法结果与参考形状，不能以几个示例代替全测试统计](assets/F003.png)

**讲解：怎么读示例。** 先辨认每个对象的参考形状，再在同一对象内横向比较不同方法，最后看局部边界是否改善。不要跨不同器官比较颜色深浅后判断“置信度”。图中形状展示帮助理解哪些几何受影响；不能证明未展示病例、异常拓扑或真实相机遮挡均有效。潜在空间PCA图[F004](#F004)同样是分布展示，不是条件机制的因果证据。

<a id="guide-transfer"></a>
## 导读六：怎样改成你能用的非模态补全方案？

**研究假设，未运行：** 输入“桌沿挡住下半部椅子”的单帧RGB-D、实例mask和相机内参。先冻结一个能表示完整椅子的SDF解码器。改动插在原始观测构造和上下文编码处，不能把未知区预先填成实心或空。

1. 从深度反投影可见表面点，给表面SDF≈0约束；只在可靠射线到达表面之前加自由空间约束。遮挡后方保持unknown。
2. 上下文输入由坐标/SDF改成坐标、证据类型、视角和噪声。完整生成候选进入先验部分，不冒充实测点。
3. 用独立训练CAD渲染真实遮挡；完整CAD只提供训练编码与训练隐藏监督。以相应可见输入重新训练条件能量。
4. 测试目标保留L2，把观测项替换为真实表面残差和自由空间违例；能量负责候选偏好。输出固定数量候选，并标记哪些面来自实测、哪些来自先验。
5. 若得到新视角，仅用新实测淘汰冲突候选。若新视角仍看不见背面横撑，就继续保留歧义。

| 你的方向 | 可借什么 | 还缺什么 |
| --- | --- | --- |
| 二维完整mask / 隐藏外观 | 用完整SDF候选投影得到完整轮廓，检查可见mask一致性 | 需要可信相机；隐藏RGB没有本文机制或监督，不能声称恢复 |
| 可见三维重建 | 在少量深度点下稳定潜在拟合 | 必须守住实测表面细节；观测充分时先验可能收益很小甚至伤细节 |
| 完整三维amodal | 观测条件先验直接对应欠定几何选择 | 必须改真实缺失模型、处理训练支持外拓扑，并分开评价隐藏真实性 |

**最小判别实验，未运行：** 同一解码器、同一批独立对象、同32个可见点、同K=4候选、同总梯度求值，比较忠实源接口、射线改造、改造后打乱条件及L2。匹配参数与调参预算，并报告额外网络前反向、K次稠密解码的真实时间；“同迭代数”不足以保证同算力。

三个优先问题分别是：①随机SDF换成真实射线后，收益是否还在；②同类交换上下文后，隐藏小结构是否随真实线索变化；③给新视角后，错误候选是否能撤销。隐藏误差下降且可见残差不增是阳性；只改善常见类、抹掉异常部件是阴性；所有组接近或候选同质是无信号，不能归功于条件化。详细三项idea与风险保留在[研究长文](../observation-conditioned-latent-energy.md)。

### 深层诊断卡

| 字段 | 本文应记住的内容 |
| --- | --- |
| 表面症状 | 已测32点拟合很好，未测形状仍错 |
| 第一层根因 | 稀疏约束允许多个编码 |
| 第二层根因 | 测量不可辨识与全局先验不依赖当前证据；真实遮挡另有结构相关缺失 |
| 方法作用点 | 改变测试编码的梯度偏好，而非增加测量 |
| 隐含前提 | 上下文有判别线索，冻结解码器能表示目标 |
| 失败触发器 | 同可见异背面、异常拓扑、错误坐标、伪造隐藏SDF、过强先验 |
| 迁移必要条件 | 测量/先验分账、射线观测模型、独立完整评价 |
| 反证实验 | 同类条件交换、随机与真实遮挡对照、新视角候选淘汰 |
| 证据边界 | 两个源SDF数据集的报告结果；迁移、校准概率和真实隐藏恢复未验证 |

<a id="source-reading"></a>
## 完整逐段对照：按原页核对

以下保留原有正文、图表、八个公式与参考文献。导读中的English是教学释义；以下Original是许可范围内保留的原文，两者身份不同。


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
