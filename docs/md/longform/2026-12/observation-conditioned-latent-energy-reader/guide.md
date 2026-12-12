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
