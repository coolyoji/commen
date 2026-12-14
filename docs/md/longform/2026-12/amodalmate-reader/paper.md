# AmodalMate：从被遮住的孔，到可以检验的三维补全

**Amodal 3D Completion for Assembly via Mating-Guided Interface Repair**

首发：2026-12-07 · 阅读：2026-12-09 · 本次重写：2026-12-11 · 所读版本：arXiv v1，PDF 16页。作者：Hongxing Fan、Zhe Huang、Xiaofan Wang、Chaoyan Hu、Lu Sheng。正式会议或期刊日期尚未核实。

[论文全文](https://arxiv.org/html/2612.10420v1) · [原始PDF](https://arxiv.org/pdf/2612.10420v1) · [研究分析长文](../amodalmate.md) · [作者代码](https://github.com/huanngzhe/AmodalMate)

这篇论文最值得你读的地方，是它怎样用**图像以外的几何证据，发现并修正隐藏部分的错误**。它的目标是机械零件的三维非模态补全（amodal completion）：既补出被遮住的部分，又让零件与一个已知配件装得上。已知配件是额外输入，也是迁移到普通自然物体时最大的条件差异。

**双语说明：** 下文English是依据原文重新组织的释义，中文与这段英文逐段对应；随后单列“讲解”展开推理。这是覆盖摘要、引言、方法、实验和附录A–F的独立图文伴读，并非原文全文翻译。论文事实、我们的解释与未运行的迁移假设分别标明。图表数字为作者报告，本地没有复现实验。

<!-- teaching-guide:start -->

<a id="guide-start"></a>
## 先跟一个错误走完整流程

**2026-12-13扩写。** 后文2026-12-11重写的28个来源单元、36组释义和图表均保留。本节先用一个数值可跟踪的例子串起各阶段；数字是教学假设，**不是作者量测或新增实验结果**。English与中文对应，额外讲解单列。

**English:** Suppose an occluded bracket must receive a known shaft of diameter 4 mm. A generated bracket has a 3 mm socket. Moving the bracket can align the socket centre but cannot enlarge the bore. The error must be assigned to geometry rather than repaired only through pose search.

**中文：** 假设被遮挡支架要接入一个已知直径4 mm的轴，生成支架的孔径只有3 mm。移动支架可以对齐孔中心，却不能扩大内孔。必须把错误归到几何，不能只靠位姿搜索修复。

**讲解：这一例先排除尺度混淆。** 只有先将归一化候选转换到可信真实尺度，“3 mm对4 mm”才有意义。若整件都缩小了，直接把孔挖大可能掩盖全局尺度错误，其他尺寸仍错。因此先看[尺度公式E001](#E001)与[生成阶段](#generation)，不要一见碰撞就立即改孔。

| 步骤 | 此刻拿到什么，输出什么 | 为什么必须有这一步 | 错误传递与回退位置 |
| --- | --- | --- | --- |
| 读取证据 | 校准图像、可见mask、遮挡mask、完整有尺度配件 | 区分哪里真看见、哪里未知，以及有哪些外部尺寸约束 | mask错把遮挡物当目标会污染轮廓，先回输入检查 |
| 生成与尺度拟合 | 归一化候选 → 与可见轮廓对齐的尺度候选 | 生成坐标不等于毫米；轮廓只约束未被挡住的部分 | 全局比例错应回尺度/生成，不先修局部孔 |
| 实体检查 | 网格 → 可量测、可布尔编辑的目标实体 | 重复壳、非实体会破坏碰撞和减材判断 | 实体结构错，局部编辑可能反复制造伪修复 |
| 接口量测 | 目标孔、轴与候选对应 → 尺寸/方向/位置诊断 | 区分3 mm孔太窄、孔中心偏移、孔轴方向错 | 对应错会在错误位置开孔，回量测与候选解释 |
| 受限编辑 | 诊断 + 获准区域 $\Omega$ → 修复实体 | 扩孔需要几何变化，同时保护已见结构 | 超出区域或破坏可见面，撤销编辑而非继续试装 |
| 位姿搜索 | 修复实体 + 固定配件 → 刚体变换 $T$ | 几何合适后仍须摆对；刚体不会改变孔径 | 几何正确但位置错，回位姿；孔仍错，回量测/修复 |
| 试装和验收 | 几何检查 + 视觉检查 → 接受或rollback | 小碰撞不等于正确接口，需综合检查 | 按错误源返回；验收通过也未证明无约束背面真实 |

**English:** The mate contributes dimensions and contact constraints that the image does not contain. These constraints reduce ambiguity around the interface. They do not determine every non-contact surface of the bracket, so functional assembly success and complete instance recovery remain different evaluation targets.

**中文：** 配件提供图像中没有的尺寸与接触约束，减少接口附近的歧义。它们不能决定支架每一处非接触表面，因此装配功能成功与完整实例恢复仍是不同评价目标。

### 读图时，带着这条错误链核对

![F002局部放大：生成、接口修复和验收之间的信息流；来源PDF p.4，完整图与原图注在后文](assets/F002-detail.png)

先沿候选生成进入几何编辑，再顺着检查反馈看回退箭头。每次问：“这一阶段新增了哪条独立约束？”配件量测是额外几何条件；视觉检查是诊断信号；从经验库取出旧程序只是复用操作，**不是重新测量当前零件**。如果程序能复用但尺寸不再适用，仍应重新量测和验收。

颜色与框线在这里区分阶段，不是隐藏表面真实概率。图示能说明如何组织流程，是否提高成功率仍要看后文同预算对照。本文没有为这些工具回路增加新的神经网络训练损失；[E002](#E002)是空间编辑约束，[E003](#E003)描述剩余位姿任务。

### 第一步：先确认修哪里，而不是立即执行编辑

![F002定位局部，PDF p.4：从图像与配件判断接口位置；窄裁剪须结合上方完整流程阅读](assets/F002-localize.png)

**English:** Localisation converts an image-level suspicion into a geometric region to inspect. In our teaching example, a collision near the socket could arise from a narrow bore, a displaced centre, an incorrect axis, or a global scale error. These diagnoses imply different next actions.

**中文：** 定位把图像上的怀疑转换成待检查的几何区域。在教学例中，孔附近的碰撞可能来自孔太窄、中心偏移、孔轴错误，也可能是整件尺度错误。这些诊断对应不同的后续动作。

**讲解：输入怎样变成下一步可用的记录？** 输入是可见轮廓、遮挡区域、当前候选和有尺度配件；输出应是“哪个接口、在哪个坐标系、怀疑哪种错误”。这里新增的是可检验的错误假设，尚未改变实体。若接口对应错了，后面即使成功执行程序，也只是在错误位置精确开孔。因此要保存诊断依据，允许检查失败后回到这里，而不是继续叠加修改。

### 第二步：修改几何时，同时守住不许修改的部分

![F002编辑局部，PDF p.4：在实体表示上执行接口修改；对应空间编辑约束E002](assets/F002-edit.png)

**English:** Editing changes the solid, whereas localisation only names a region. A local bore enlargement must produce executable geometry and preserve the solid outside the allowed region. A plausible instruction alone is not evidence that this preservation was achieved.

**中文：** 编辑改变实体，定位只是指出区域。局部扩孔必须得到可执行的几何结果，并保留允许区域外的实体。指令听起来合理，本身不能证明保留约束已经满足。

**讲解：为什么要有实体检查？** 图像生成的网格可能有重复壳、自交或不封闭边界；这些问题会使“里面”“外面”和减材含义不稳定。先得到可量测实体，再执行编辑，最后对执行结果核对区域外差异。教学中孔从3 mm变为4.2 mm，是改变局部表面；若可见30 mm主体也变大，就不能称为局部修复。没有新增神经网络训练损失，约束作用在程序执行及验收。

### 第三步：几何合适后，才解决怎样摆放

![F002位姿局部，PDF p.4：修复后的实体进入装配对齐；刚体变换见E003](assets/F002-pose.png)

**English:** Pose search chooses a rotation and translation for the edited part. It can align axes and move the part toward its intended seat. It preserves dimensions, so a remaining diameter error should return to measurement or editing rather than be hidden by more pose trials.

**中文：** 位姿搜索为编辑后零件选择旋转和平移，可以对齐轴线并把零件送到预期就位位置。它保留尺寸，所以剩余孔径错误应回到量测或编辑，不能用更多姿态尝试掩盖。

**讲解：两个失败看起来相近，回退位置却不同。** 孔已足够大但偏心，调整位姿可能有效；孔仍小于轴，位姿不能修好。反过来，把零件移远会让相交体积变小，却完全没有装配。因此优化目标必须同时约束正确接口、接触或就位关系，不能只追求低碰撞。下面的[数值例子](#lesson-geometry-pose)专门把这三种操作分开。

### 第四步：验收信号必须能推翻刚才的判断

![F002验收局部，PDF p.4：几何和视觉检查决定接受还是回退；不是隐藏真实性概率](assets/F002-verify.png)

**English:** Verification checks the executed geometry and the assembly state, then either accepts the result or sends a specific failure back to an earlier stage. Passing a functional check constrains the interface. It does not identify the true shape of every surface that neither the image nor the mate observes.

**中文：** 验收检查执行后几何与装配状态，接受结果，或把具体失败送回前面某一步。通过功能检查约束了接口，却不能确定图像和配件都没有观察到的每一处表面的真实形状。

**讲解：区分三个层次的“对”。** 程序执行成功只表示操作完成；接口正确就位表示功能条件通过；完整隐藏实例恢复还要与独立真值或新显露视角比较。若视觉判断与几何量测冲突，应该保留冲突并回查尺度、接口或编辑，而不是用一句“看起来合理”覆盖量测。经验库复用能省工具调用，但旧案例的成功不能替当前案例完成验收。

### 对你的三条主线，先记住这三句

| 方向 | 能用到的机制 | 必须改造或补充的条件 |
| --- | --- | --- |
| 二维完整mask / 隐藏外观 | 候选先满足可见证据，再用独立条件否决；三维候选可投影完整mask | 配件不直接约束隐藏RGB；二维任务也未必有已知配件 |
| 可见三维重建 | 限制编辑区域，保留高可信可见面，检查尺度和坐标 | mask、相机、深度错误需先修；不让功能约束无边界地覆盖实测 |
| 完整三维amodal | 让接触/装配等外部证据检验隐藏假设；按错误源回退 | 完整有尺度配件是强额外条件，非接触背面仍多解 |

**最小试验，未运行。** 固定候选生成器、候选数、工具调用和总时间，比较直接生成后位姿搜索、带受限接口修复、删掉配件量测或回退的版本。按可见几何保持、正确接口就位、隐藏形状误差与工具成本分别报告。若只是换更强生成器或多给调用，不能归因修复机制；能装上但无约束背面仍错，应如实记为功能阳性、完整恢复未证实。

下面继续原有图文伴读：每节保留对应英文释义、中文与教学解释，实验分母、失败图和三项可反驳idea在原位置展开。

<!-- teaching-guide:end -->

## 阅读目录

[1. 问题与直觉](#problem) · [2. 输入与流程](#pipeline) · [3. 候选与尺度](#generation) · [4. 修复与验收](#repair) · [5. 实验怎么读](#experiments) · [6. 附录与失败](#appendix) · [7. 你的任务怎么用](#transfer) · [8. 术语与诊断](#glossary)

### 公式索引

[式1：轮廓与尺度](#E001) · [式2：限定修改区域](#E002) · [式3：装配位姿](#E003)

原PDF页码：[1](#page-1) · [2](#page-2) · [3](#page-3) · [4](#page-4) · [5](#page-5) · [6](#page-6) · [7](#page-7) · [8](#page-8) · [9–10](#page-9) · [11](#page-11) · [12](#page-12) · [13](#page-13) · [14](#page-14) · [15](#page-15) · [16](#page-16)

<a id="problem"></a>
<a id="page-1"></a>
<a id="S001"></a>

## 1. 摘要：补全得像，为什么仍然不能用？

**出处：** p.1，摘要；原文块B002。

**English:** Imagine reconstructing a bracket whose socket is hidden. An image-conditioned model may produce a convincing bracket, yet its socket can be too narrow or point in the wrong direction. AmodalMate starts with a generated shape and uses the known mating part to diagnose and repair the hidden interface.

**中文：** 设想要重建一个插口被挡住的支架。图像条件生成模型可能造出一个很像支架的物体，但插口可能过窄，也可能朝向错误。AmodalMate先生成形状，再利用已知配件诊断并修复隐藏接口。

**English:** The system writes executable geometry edits, checks a trial assembly, and returns to an earlier generation stage when local repair is insufficient. Verified procedures can be reused through a frozen library; the completion models themselves are not retrained.

**中文：** 系统把修复写成可执行的几何编辑程序，再检查一次试装。如果局部修补解决不了，就回到更早的生成阶段重做。通过核验的过程可以从冻结的经验库中复用，补全模型本身不重新训练。

**讲解：先把两种“正确”分开。** “形状正确”问的是预测几何是否接近真实零件；“装配正确”问的是它能否在正确接口、正确方向上就位。一个孔很小，却可能决定整件能不能用。全局外形分数即使不错，也可能掩盖孔位误差。反过来，造出一个能插上的替代件，也没有证明它的整个背面就是原零件的真实形状。

本文的新增信息是一个已知完整配件。图像看不到孔内壁，但配件的轴径、肩部、槽形能限制孔的某些参数。后面的流程都围绕这条信息如何变成可检查的约束展开。实验支持的是这一条件任务，不能直接改写为“只靠一张图恢复全部未知几何”。

<a id="page-2"></a>
<a id="S002"></a>

### 1.1 第一层与第二层根因

**出处：** p.2，引言；B005–B006。

**English:** Hidden interfaces are not measured by the visible image. A generic shape prior supplies details that may look typical without matching the particular counterpart. A pose estimator can rotate and translate a shape, but it cannot change a wrong bore diameter or restore an omitted cavity.

**中文：** 可见图像没有量到隐藏接口。通用形状先验只能补出一些“通常如此”的细节，未必匹配当前配件。位姿估计器能够旋转和平移形状，却不能修改错误孔径，也不能补回遗漏空腔。

**讲解：为什么换一个更强的模型还不够？** 第一层是几何参数错了：孔径、位置、接合面不相容。第二层是信息和目标的问题：当前视角可能对应多个隐藏形状，而常见外形不等价于当前零件的精密配合要求。更强的先验可能更会猜，仍没有增加这件物体的实测信息。

两个物体正面完全一样，后方一个有圆孔、一个有方槽。若那里完全不可见，单图无法唯一判别。配件若有方形截面，会排除部分圆孔假设；但仍未必确定非接触区域的壁厚或背面加强筋。**额外约束缩小解集，不保证解集只剩一个元素。** 这是本文与你的完整三维amodal任务的关键共同点。

<a id="S003"></a>

### 1.2 为什么不直接把配件从目标里“减掉”？

**出处：** p.2，引言；B006–B008。

**English:** A subtraction can carve space for a counterpart only after its placement is known. It cannot add material to close an oversized hole, and it does not repair a duplicated shell. The system therefore chooses between creating a feature, reshaping it, moving it, and correcting its upstream source.

**中文：** 只有先知道配件放在哪里，减法才能沿正确位置挖出空间。它不能加回材料来缩小过大的孔，也修不好重复内壳。因此，系统要在创建特征、改形、移位和修正上游错误之间选择。

**讲解：布尔操作就是对实体做集合运算。** “差”相当于挖走材料，“并”相当于补入材料。孔太窄可以挖大；孔太宽要补料后重建；孔中心错了，要填旧孔再开新孔。若整个壳体被生成成两层，反复挖孔可能掩盖症状，却没有修好表示本身。

| 缺陷 | 必须改变什么 | 只预测位姿为何不够 | 处理方向 |
| --- | --- | --- | --- |
| 接口不存在 | 局部拓扑或材料 | 搬动实体不会凭空出现孔或肋 | Create，创建 |
| 接口尺寸错 | 局部尺寸 | 刚体变换不改变尺寸 | Reshape，增材或减材 |
| 接口位置错 | 特征在零件内部的位置 | 整体平移会让其他部位一起跑掉 | Reposition，填回并重建 |
| 壳体重复或深度塌陷 | 生成阶段的结构 | 修孔不能可靠纠正整个坏壳 | Rollback，返回错误源头 |

这张表解释原文设计，没有给出完美的症状分类器。相似外观可能由不同源头造成，错误诊断仍会导致错误修复。

<a id="S004"></a>

### 1.3 相关工作缺的到底是哪一环？

**出处：** p.2–3，§2；B015、B017、B019。

**English:** Recovering a complete object, placing complete parts, designing a connector, and generating a missing part are related tasks. They differ in what is observed, which geometry is fixed, and what the algorithm may change. The paper combines visible-target evidence with a fixed mate and bounded edits.

**中文：** 完整物体恢复、完整零件摆放、连接器设计和缺失件生成是相关任务，但看到什么、固定哪些几何、算法允许改什么，并不相同。本文结合当前目标的可见证据、固定配件与受限编辑。

| 方法类别 | 已有能力 | 本文认为仍缺的能力 |
| --- | --- | --- |
| Amodal3R、SAM 3D Objects等 | 从图像与mask产生完整候选 | 不自动保证与固定配件精密相容 |
| RPF、CMNet等位姿估计 | 决定给定零件如何摆放 | 搬动已有形状，不能直接改正错孔 |
| 连接器设计 | 设计新的连接几何 | 可自由设计连接，不一定恢复原目标 |
| PhysPart一类缺件生成 | 从其他物体和物理条件生成缺件 | 条件与保留当前可见图像的要求不同 |
| 工具驱动的几何编辑 | 以程序和视觉反馈修改模型 | 还需连通配件量测、受限修复和试装 |

**讲解：这是任务条件比较。** 不能仅凭本文引用，就认为上述论文都在本次独立复现或全面审计过。关键组合是保留目标可见证据、固定另一件几何，再允许有边界的修复；不意味着其他方法在所有重建任务上都无效。

<a id="pipeline"></a>
<a id="page-3"></a>
<a id="S005"></a>

## 2. 输入与输出：先认清谁是已知量

**出处：** p.3，§3；B023、B025；流程图见p.4。

**English:** Inputs include a calibrated image, a visible-target mask, an occluder mask, and a complete mating mesh with metric scale. Outputs include both the completed target solid and a rigid transform placing it in the mate's coordinate frame.

**中文：** 输入包括校准图像、目标可见区域mask、遮挡物mask，以及有真实尺度的完整配件网格。输出同时包含补全后的目标实体，以及把它放入配件坐标系的刚体变换。

| 符号 | 白话含义 | 提供的信息 |
| --- | --- | --- |
| $I$ | 被遮挡目标的校准图像 | 可见外观与轮廓，没有直接看见隐藏接口 |
| $M_{\text{vis}}$ | 属于目标且当前可见的像素 | 哪些区域应保持一致 |
| $M$ | 遮挡物的像素区域 | 哪些像素不能直接用于目标轮廓拟合 |
| $\mathcal{B}$ | 已知完整、有尺度的配件 | 接口与尺寸约束，不能随意改造 |
| $\bar{\mathcal{A}}$ | 归一化生成网格 | 形状候选，单位尚非直接可用的毫米 |
| $\mathcal{A}$、$\mathcal{A}'$ | 修复前、后的目标实体 | 可进行量测与布尔运算的三维表示 |
| $\Omega$ | 获准修改的三维区域 | 本次编辑的空间边界 |
| $T$ | 旋转加平移 | 装配摆放，不改变尺寸 |

**讲解：有两个不同坐标问题。** 将网格投影回输入图像需要相机视角；将网格装在配件上需要装配变换。先让网格在相机里看着对，不等于它已经在配件坐标系中摆对。

<a id="F002"></a>

### Fig. 2：沿图里的箭头走一遍

**出处：** 原Fig.2，p.4，图注B021；放在任务变量之后。

![Fig.2：候选生成、接口定位、受限修复、位姿与试装](assets/F002.png)

**English caption paraphrase:** The upper-left route creates a candidate. The lower route tests an interface hypothesis, edits a bounded region, estimates a pose, and inspects the assembly. Structural failures can return to an earlier stage.

**中文图注释义：** 左上产生候选，下方检验接口假设、限制区域编辑、估计位姿并检查装配；结构失败可以回到更早阶段。

**第一步看左上。** 遮挡图像经过2D补全，再经TRELLIS.2升维。此时隐藏几何主要来自先验，箭头只表示产生了一个可检查的假设。

**第二步看左下蓝色和金色实体。** 蓝色是待修目标，金色是给定配件；剖面显示内部接合形状。Interface localization提出“哪一面对应哪一面”的假设，再用截面等操作量测。

**第三步看虚线框 $\Omega$。** 它限制可改区域。图中48.48 mm与85.00 mm是示例量测，不是整体性能分数。改好之后仍要试不同摆放，再检查区域外体积变化、刚体合法性、参考件不变等条件。

**第四步看回退箭头和经验库。** 回退针对源头，经验库复用带前提程序；二者都不构成新的物理观测。当前图像、配件与执行检查决定复用是否适用。

<a id="F002-detail"></a>

![Fig.2下半部放大：量测、允许编辑区域与试装核验](assets/F002-detail.png)

**局部放大说明：** 同一原图的下半部，便于分辨量测、修复和核验。绿色勾是系统内部接受决定，不能与后面的独立人工Acc混用。

### 把整条流程走完：一个看不见的插口

**English:** Consider a teaching example, not an experiment reported in the paper. A bracket's front face is visible, its socket is occluded, and the supplied mate has a 4 mm shaft. A generated bracket with a 3 mm socket is a candidate, not a measurement. After scale calibration, the system must identify the intended socket, measure it, authorize a local edit, enlarge it according to the mating requirements, and test the assembled pose. If the candidate contains a duplicated inner wall, changing only the socket diameter may not solve the obstruction; the system must revisit the faulty geometry. Passing a trial assembly still leaves the bracket's unconstrained back surface uncertain.

**中文：** 下面是教学例子，不是原文报告的实验：支架正面可见、插口被遮挡，给定配件有一根直径4 mm的轴。生成器产出一个孔径3 mm的支架，这只是候选，并不是测量。完成尺度校准后，系统还要认出真正的配合孔、测量孔径、批准局部编辑范围、按配合要求扩孔，再检查试装位姿。如果候选内部有重复壳层，只改孔径可能仍然插不进去，需要回查生成几何。通过试装后，没有约束到的支架背面仍然不确定。

沿这个例子看，**信息在每一步都有不同身份**。正面像素是观测；生成孔径是先验给出的假设；轴径是来自另一零件的额外证据；“孔需要多大”还取决于配合方式和公差，不能自动宣布孔径必须恰好等于4 mm。系统把这些信息放进同一流程，并不意味着它们具有同等可信度。

**检查顺序也有原因。** 若尺度错了，3 mm和4 mm就没有比较意义；若选错孔，扩得再准也无效；若孔已经合适而方向摆反，再挖材料只会破坏形状。因此要先检查尺度和对应，再修改几何，最后搜索摆放并验收。后面三个公式分别约束其中一部分，不能互相替代。

<a id="generation"></a>
<a id="S006"></a>

## 3. 图像变成网格之后，还缺什么？

**出处：** p.3，§3.1；B028、B030；式1。

**English:** Visible structure and qualitative hints from the mate guide image inpainting. A frozen image-to-3D model creates a normalized mesh; cleanup, silhouette fitting, and solidification prepare it for metric measurement and editing.

**中文：** 可见结构和配件的定性提示引导图像修复。冻结的图像到三维模型产生归一化网格，再经清理、轮廓拟合和实体化，用于有尺度的量测与编辑。

**讲解：定性提示不等于精确量测。** 2D阶段可以提示“这里可能有槽”，但原文说此时配件只作定性语义指导；不能说轴径已经以精确毫米注入图像模型。精确配合主要由后续量测与程序处理。

实体化解决的是操作基础：面片需要能稳定界定材料内外，才可做体积与布尔运算。封闭实体也可能有通孔，封闭指材料边界没有破洞，不是把所有空腔堵死。这个处理可能伤细孔或薄壁，表示合法仍不等于隐藏几何正确。

<a id="E001"></a>

### 式1：用可见轮廓校准尺度

**出处：** p.3，Eq.(1)，B029；保留原记号。

$$
\begin{aligned}
s^{*}&=\arg\min_{s>0}\min_{V}\;\mathcal{L}_{\text{sil}}\!\big(\\
&\qquad\Pi_{V}(s\bar{\mathcal{A}})\setminus M,\;M_{\text{vis}}\big).
\end{aligned}
$$

**English:** The objective compares the candidate's projection with the visible target silhouette, excluding occluder pixels. It fits uniform scale and view at inference time. It does not train the generator or directly supervise a hidden bore.

**中文：** 目标比较候选投影与目标可见轮廓，排除遮挡物像素，在推理时拟合统一尺度和视角。它不训练生成器，也不直接监督隐藏孔。

**逐项拆开。** $s\bar{\mathcal{A}}$ 是整体放大或缩小；$\Pi_V$ 是从视角 $V$ 投影；$\setminus M$ 去掉落在遮挡物区域的部分；$\mathcal{L}_{\text{sil}}$ 衡量剩余投影与 $M_{\text{vis}}$ 的轮廓差异；$\arg\min$ 寻找误差更小的尺度。原式没有给出可擅自展开的固定轮廓损失实现，不能自行补成某种交叉熵。

**数值直觉，以下为教学例子。** 固定视角时，当前投影宽100像素，目标宽120像素，增大尺度可能减小误差。但不能宣布物体因此宽120毫米：像素不是毫米。如果拟合视角能改变距离，大物体放远、小物体放近可能有相似投影。公式本身不消除所有尺度/距离歧义，本次没有独立验证完整标定实现。

**能修什么？** 它帮助对齐外部可见轮廓，不能因为外轮廓对了就判隐藏孔径对了。不同后孔可以有同一正面投影。删掉拟合会让后续尺度不一致；过度相信拟合，又会把没有观测支持的内部形状当真。

<a id="S007"></a>

### 3.1 为什么先修平面，再量孔？

**出处：** p.3–4，§3.1；B032。

**English:** Before fitting interfaces to mate dimensions, the agents regularize visible-supported lines, ellipses, planes, and cylinders. Programs correct distorted primitives or remove spurious layers, followed by a new single-part inspection.

**中文：** 在按配件尺寸修接口前，代理先规整有可见支持的直线、椭圆、平面和圆柱。程序纠正基本几何变形或移除伪层，再对单独零件重新检查。

**讲解：量测依赖表示质量。** 起伏板面会使截面孔宽不稳定；重复内壳可能让探孔碰到错层。第一层是测量不稳，第二层是生成表示没有保持机械基本结构。规整为后续量测提供更可靠对象。

它也引入平面、圆柱和对称等归纳偏置：若真实目标不规则，强制规整可能抹掉真细节。因此原文要求可见支持，不能为了迎合配件先随意改主体。**规整处理候选，没有增加传感器证据。**

**模块因果链：** 可见边缘与网格→基本几何与实体→可见支持、程序和轮廓约束→清理规整→稳定量测→错误对称假设、薄结构损坏或伪壳未识别时失效。无新增权重训练。

<a id="repair"></a>
<a id="page-4"></a>
<a id="S008"></a>

## 4. 接口诊断：先问修哪里，再问怎么修

**出处：** p.4，§3.2；B034、B036。

**English:** The agent proposes correspondences between candidate and mate features, ranks them using image and geometry evidence, and measures the active hypothesis. Alternatives remain available. A compatible candidate can proceed directly to pose estimation.

**中文：** 代理提出候选与配件特征的对应，结合图像与几何证据排序，再测量当前假设，同时保留备选。已相容的候选可以直接进入位姿估计。

**讲解：对应错和尺寸错不同。** 配件有一根轴、目标有两个疑似插孔，即使把其中一个孔量得很准，也不能证明选中了正确接口。对应错了，精确修复也会在错误位置制造新孔。保留备选方便失败后换解释，不保证真对应必然被列出。

轴向探孔可理解为沿候选轴逐段查看内壁；截面切片像在固定高度切开实体，看孔形、跨度和层数。这些操作把“装不上”转成可量差异，再决定创建、改形、移位或回退。诊断输出直接决定允许改变什么。

<a id="S009"></a>

### 4.1 怎样防止为了装配把主体改坏？

**出处：** p.4，§3.2；B038、B040；式2。

**English:** The assembly agent proposes a bounded edit region, approved by the coordinator. Mate measurements parameterize additions and subtractions inside it. An executor reruns the program and checks unchanged geometry outside the region, a valid solid, fixed mate geometry, and fixed scale.

**中文：** 装配代理提出有边界的编辑区域，协调器批准；配件量测决定区域内增减材料的参数。执行器重跑程序，核验区域外几何不变、实体合法、配件和尺度固定。

<a id="E002"></a>

### 式2：允许局部修复，同时限制修改范围

**出处：** p.4，Eq.(2)，B039。

$$
\begin{aligned}
\mathcal{A}^{\prime}&=\mathcal{F}_{\text{edit}}\!\big(\mathcal{A},\,\Omega;\,\theta(\mathcal{B})\big)\\
\text{s.t.}\quad&\mathcal{A}^{\prime}\setminus\Omega=\mathcal{A}\setminus\Omega.
\end{aligned}
$$

**English:** The edit uses the current solid, a permitted region, and dimensions from the mate. The equality freezes the region outside the edit. It is a constraint on an executable program, not an end-to-end training objective.

**中文：** 编辑使用当前实体、允许区域及配件尺寸；右侧等式冻结编辑区之外。它约束可执行程序，不是端到端训练目标。

**符号怎么对应操作？** $\mathcal{F}_{\text{edit}}$ 是具体程序，$\theta(\mathcal{B})$ 是孔径、宽度或偏移等参数，$\Omega$ 是获准修改区域。区域外相等防止靠缩小整个零件、改变主体或移动无关特征取巧。

孔过大时，要先填料再重开小孔。简单减去配件不能加回材料；式2允许增材与减材，但改动必须留在区域内。执行器核验实际结果，不仅听程序声称自己“只改了局部”。

**易误读点：区域外不变，不等于可见面全部不变。** 三维 $\Omega$ 并非天然等同于图像遮挡区。若包含已看到的孔边，那里仍可能被改，所以后续还需回到相机下检查可见几何。

**模块因果链：** 配件量测与接口假设→缺陷类别及区域→区域外不变、固定配件/尺度→增减材料或重建→局部相容→错配件、误对应、误划区域或坏拓扑时失败。

<a id="S010"></a>

### 4.2 几何修好了，为什么还要搜索位姿？

**出处：** p.4–5，§3.2；B042、B044；式3。

**English:** Feature alignment may leave motion unconstrained. Matching two bore axes need not determine rotation about their shared axis. The pose program resolves the remaining freedom before testing an assembly.

**中文：** 特征对齐后仍可能有未约束运动。两孔轴重合，不一定确定绕共同轴的转角；位姿程序还要处理剩余自由度再试装。

<a id="E003"></a>

### 式3：已确定的对齐，加上尚未锁定的自由度

**出处：** p.4，Eq.(3)，B043；解释延续至p.5。

$$
\begin{aligned}
T&=T_{\text{align}}(f_{\mathcal{A}^{\prime}},f_{\mathcal{B}})\circ G,\\
G&\in\mathcal{G}_{\text{free}}\subseteq\mathrm{SE}(3).
\end{aligned}
$$

**English:** Feature alignment determines the constrained part of the transform. The residual transform is chosen from motions still allowed by those features. A rigid transform preserves shape and therefore cannot fix an incompatible hole diameter.

**中文：** 特征对齐确定已经约束的变换部分，剩余变换从特征仍允许的运动中选择。刚体变换保持形状，因此不能修正不相容孔径。

**符号与直觉。** $f_{\mathcal{A}'}$ 与 $f_{\mathcal{B}}$ 是匹配特征；$T_{\text{align}}$ 对齐它们；$G$ 是剩余运动；$\circ$ 是组合；$\mathrm{SE}(3)$ 是三维旋转和平移集合。“剩余自由群”可先理解成现有证据还没锁死的那些摆法。

圆轴穿圆孔可能仍能绕轴转；非圆截面可能进一步固定转角，并非所有接口都留同一种自由度。若遮挡还使配合端不确定，找到了看似接触良好的摆法，也不代表找到了真实方向。

<!-- worked-example:start -->

<a id="lesson-geometry-pose"></a>
### 算一遍：为什么摆正、扩孔和整体缩放不能混为一谈？

**例子身份：** 延续4 mm轴、3 mm孔的教学支架。下列尺寸、公差和计算均为假设，不是作者案例、工程装配建议或新实验结果。原式[E003](#E003)只讨论刚体位姿；允许改几何的边界由[E002](#E002)另行约束。

**English:** A rigid transform rotates and translates every point together. It preserves the distance between any pair of points. Two opposite points on a 3 mm circular bore therefore remain 3 mm apart after any rigid pose change. Searching more poses cannot turn this bore into one that admits a 4 mm shaft.

**中文：** 刚体变换把所有点一起旋转和平移，任意两点间距保持不变。因此，3 mm圆孔上相对的两点，无论怎样改变刚体位姿，间距仍是3 mm。多搜几个姿态，不能把这个孔变成能容纳4 mm轴的孔。

![独立教学图：同轴3 mm孔与4 mm轴的冲突，以及假设4.2 mm孔；不是作者尺寸或工程公差建议](assets/TEACH-assembly.png)

**讲解：按截面读，不要把红色当碰撞概率。** 灰色表示支架材料，绿色圆边是孔壁，蓝色圆边是轴。左图红色环带是轴会占据的支架材料，因此即使同轴仍有冲突；右图扩大孔壁后出现空白间隙。右图只消除了这个理想截面的尺寸冲突，还没有验证三维插入路径与正确就位。

**讲解：这句话能推到哪里？** 它说明的是刚性、已标定、无形变的几何条件。若零件会弹性变形、尺度尚未校准或配合方式不同，问题条件已经改变，不能仍用这一个直径判断全部装配行为。本文把目标当作可编辑实体，几何编辑与刚体摆放因此需要分开。

| 操作 | 在教学支架上实际改了什么 | 能否解决当前错误 |
| --- | --- | --- |
| 平移到同轴 | 孔中心位置改变，孔径仍3 mm | 解决偏心，解决不了孔太窄 |
| 绕轴旋转 | 整个零件朝向改变，孔径仍3 mm | 可能解决方向，解决不了尺寸 |
| 整体放大1.4倍 | 孔变4.2 mm；原本30 mm的可见正面变42 mm | 能扩大孔，却可能破坏已观测主体 |
| 在允许区域内局部扩孔 | 示例把孔变4.2 mm，保留区域外主体 | 可消除这个直径冲突，但还须检查孔轴、深度与就位 |
| 把目标移到很远处 | 两件不相交 | 没有发生正确装配，不能以“零碰撞”验收 |

**English:** For concentric ideal cylinders, the shaft radius is 2 mm and the original bore radius is 1.5 mm. Their cross-sectional material conflict has area pi times (4 minus 2.25), approximately 5.50 square millimetres. This explains why the conflict persists after axis alignment; it is not a reported intersection-volume metric.

**中文：** 对同轴理想圆柱，轴半径为2 mm，原孔半径为1.5 mm。截面上的材料冲突面积为π乘以(4−2.25)，约5.50平方毫米。这个计算解释了轴线对齐后为什么仍有冲突，它不是论文报告的相交体积指标。

**讲解：面积不是体积，更不是成功率。** 上述计算还没有乘接触长度，也没有考虑倒角、间隙、肩部和装入路径。把例子改成4.2 mm孔，只是人为给出0.2 mm直径间隙，便于区别“改尺寸”与“改位置”；论文没有要求所有4 mm轴都配4.2 mm孔。可靠的系统仍应从当前配件、配合要求和实体量测获得参数。

**English:** Even a local edit needs two checks. First, compare the executed solid outside the permitted region with the original solid. Second, render the edited object in the input camera and check the visible evidence. A three-dimensional edit region is not automatically identical to the image's occluded pixels.

**中文：** 即使只做局部编辑，也要两项检查。首先比较执行后的实体与原实体在允许区域外是否相同；其次把编辑后物体渲染回输入相机，检查可见证据。三维编辑区域并不自动等于图像中的遮挡像素。

**讲解：与你的三维amodal联系最具体的地方。** 目标不是让整个候选任意变化直到“某处能插上”，而是把外部几何约束加到证据不足的局部，同时保护可信观测。相同配件可能适配两种不同背面支架；二者都能通过装配，仍不能确定当前实例背面是哪一种。这里借用的是局部可检验约束与错误回退，完整实例恢复还需独立真值或新视角。

**读完应能回答：** 尺度、局部几何、位姿分别改变什么；为什么无碰撞不等于正确就位；为什么能装上仍不等于隐藏表面真实。作者指标的分母与对齐方式继续见[实验部分](#experiments)。

<!-- worked-example:end -->

<a id="page-5"></a>
<a id="S011"></a>

### 4.3 验收失败之后，应该回到哪一步？

**出处：** p.5，§3.2；B046。

**English:** Program checks precede two inspections of global and close-up renders. Inconclusive views trigger additional renders. Local failures revisit pose, correspondence, or the edit; structural failures can return to 2D completion or 3D processing.

**中文：** 程序检查后，两个角色分别查看整体和接口近景；视图不足就补渲染。局部失败重查位姿、对应或编辑，结构失败可返回2D补全或3D处理。

**讲解：回退要匹配错误源头。** 孔在2D补全图就消失了，继续修三维坏壳可能很浪费；2D图正常而升维复制内壳，应在3D纠错；实体正常只是摆反，则无需重生整个模型。回退不是泛泛地让模型再想一遍。

**验收不是真值。** 确定性检查只能证明满足已写出的条件。两位视觉评审仍可能共享盲区，漏掉浅穿透或错误就位。内部“通过”与独立人工Acc不同；附录给出的正是内部审核漏错反例。

**模块因果链：** 编辑实体与试装视图→检查与故障解释→合法刚体、可见保持、接合/就位要求→接受、补视图或按来源回退→可检查输出→审核盲区、路由错或预算耗尽时失效。

<a id="S012"></a>

### 4.4 经验库复用的是什么？

**出处：** p.5，§3.3；B048、B050、B052；开发设置见p.6。

**English:** An entry records the stage, procedure, prerequisites, exclusions, and parameters. Retrieval matches issue codes and filters applicability; dimensions and locations are rebound to the current parts. Every adapted program is checked again.

**中文：** 条目记录阶段、过程、前提、排除条件和参数。检索匹配问题编码并筛适用性，尺寸和位置重新绑定到当前零件；每个改造程序仍要重新核验。

**English:** Failed attempts become negative records. The library is distilled on 50 separate development pairs and frozen before evaluation. Reuse means transferring a conditional procedure, not treating a previous successful shape as a new answer.

**中文：** 失败尝试成为负例。库从50对独立开发样本提炼，测试前冻结。复用是迁移有条件的程序，不是拿上次成功形状直接回答新样本。

**讲解：同症状未必同根因。** 探孔不通可能是孔太小、探轴错、重复内壳或接口选错。只按关键词复用“扩大孔”很可能修坏。前提/排除规则先筛，当前量测与重执行再验证。删库不代表不能修，而是更多从头搜索；平均效率收益仍需匹配样本成本比较。

**模块因果链：** 当前症状→分阶段编码与程序候选→前提及实例量测→重参数化和核验→减少重复搜索→歧义症状或不可靠前提时复用失败。测试时冻结避免悄悄积累答案。

<a id="experiments"></a>
<a id="S013"></a>

## 5. 看数字之前，先分清指标在问什么

**出处：** p.5–6，§4.1–4.2；B057、B059、B061、B063、B065。

**English:** The benchmark uses 100 synthetic CAD pairs with occlusion placed over interfaces. Reconstruction metrics align the target to its reference; assembly metrics retain the submitted pose. They test different errors and should not substitute for each other.

**中文：** 基准使用100组合成CAD，遮挡专门放在接口上。重建指标把目标与参考对齐，装配指标保留提交位姿；它们检验不同错误，不能替代。

| 指标 | 怎么测、好坏方向 | 能回答什么 | 盲区 |
| --- | --- | --- | --- |
| CD-R | 刚体ICP对齐后的双向表面距离，越小越好 | 排除装配摆放后，整体形状多接近GT | 平均值稀释小接口错误 |
| F-R | 对齐后，阈值为GT对角线1%的表面F-score，越大越好 | 多少表面在容差内匹配 | 全局尺度与阈值影响细节敏感性 |
| IoU、NC | 体积交并比、法向一致性，越大越好 | 体积及局部朝向是否相符 | 不保证正确接合 |
| CD-A、F-A | 不对齐，在提交装配姿态下计算 | 形状与位姿共同误差 | 差分数可能有不同来源 |
| Acc | 匿名化多视角人工判断，越大越好 | 接口、方向、就位是否正确，是否有阻碍装配的干涉 | 与内部接受不同，限于规定任务 |
| IVR | 平均相交体积占两件总体积的比例，越小越好 | 重叠总体量 | 薄干涉比值很小仍可能影响就位 |
| IPR | 非接触重叠超过较小件体积0.01%的案例比例，越小越好 | 多少案例超过穿透阈值 | 完全分离也不穿透 |

**量纲与分母。** 距离按GT目标包围盒对角线 $L$ 归一，CD显示值再乘 $10^3$；17.84不能念成17.84毫米。作者用 $10^5$ 个面积均匀表面点。Acc/IPR覆盖全部样本，连续网格指标使用各方法共同完成子集，本伴读不补造该子集确切数量。

把目标摆到很远处，IPR可为零，却没发生接合；ICP对齐降低CD-R，也不意味着原装配位姿正确。要联读形状、就位和穿透，不能挑最好看的数字代表全部能力。

<a id="page-6"></a>
<a id="S014"></a>

### 5.1 六个基线控制了什么？

**出处：** p.6，§4.3；B068、B070；附录B。

**English:** Three reconstruction routes are paired with two pose estimators. Within each generator row the same shape is provided to both estimators, and neither repairs it. The full system additionally diagnoses and edits geometry using frozen generation models.

**中文：** 三条重建路线搭配两个位姿估计器。同一生成器行内，两摆放器接收同一形状，都不修几何；完整系统在冻结生成模型之外增加诊断和编辑。

三条路线为Amodal3R、SAM 3D Objects、2D补全后TRELLIS.2升维，两个摆放器为RPF与CMNet。该设计便于看只换生成器或摆放器的局限，但完整系统还多工具、反馈和计算，主表不单独隔离各机制贡献。

原系统使用GPT-6 Astra，固定种子、每例请求/token/重试预算，经验库在独立开发集产生。没有一个新增端到端训练loss可直接抄到你的网络。更接近机制控制的是后面的同预算消融。

<a id="page-7"></a>
<a id="S015"></a>

### 5.2 主结果：改善体现在哪里？

**出处：** p.7，§4.4，表1；B072、B075、B078。

**English:** The complete system reports higher accuracy and less interpenetration than the tested completion-assembly combinations. Shape scores also improve, but their changes differ in magnitude. These results support the system with a known mate, not universal recovery of hidden geometry.

**中文：** 完整系统报告的准确率更高、穿透更少，形状分数也改善，但变化幅度不同。它支持已知配件条件下的系统，不证明通用隐藏几何恢复。

<a id="T001"></a>

### Table 1：先读装配，再读形状

**出处：** 原表1，p.7，B072。

![表1：重建和装配完整主比较](assets/T001.png)

**English caption paraphrase:** Reconstruction scores remove predicted-placement error; assembly scores retain it. Preferred directions are marked by arrows, and the metrics do not all use the same denominator.

**中文图注释义：** 重建分数排除预测摆放误差，装配分数保留；箭头标明好坏方向，各指标并非同分母。

下面摘录同一表三行，避免缩小后读不清。其余行可在上图核对。

| 作者报告 | CD-R ↓ | F-R ↑ | IoU ↑ | Acc ↑ | IPR ↓ |
| --- | --- | --- | --- | --- | --- |
| 2D→3D + RPF | 22.82 | 0.5531 | 0.4340 | 12% | 59% |
| 2D→3D + CMNet | 22.82 | 0.5531 | 0.4340 | 1% | 77% |
| AmodalMate | 17.84 | 0.5664 | 0.4628 | 59% | 3% |

**只换摆放器够吗？** 前两行重建相同，所以形状分数一样，装配却不同；两者均未解决接口相容。不能把该条件下CMNet失败推广到所有任务。

**只是视觉看上去更好吗？** Acc从RPF对照12%到59%，IPR从59%到3%，功能与穿透共同改善；CD-R与IoU也更好，表明并非只有摆放评价变化。但F-R仅从0.5531到0.5664，不能把所有指标描述成等幅飞跃。

**为何还不能说背面真实？** 全局与装配指标没有分开统计隐藏接口和隐藏非接触区误差。接触外仍可能有多个兼容形状；你的完整三维amodal任务正需要额外测这一部分。

<a id="page-8"></a>
<a id="S016"></a>

### 5.3 消融：哪个环节有证据，证据多强？

**出处：** p.8，§4.5，表2；B076、B081。

**English:** On the same first 30 pairs with identical per-case budgets, removing any of four components lowers accuracy. The variant without upstream correction has lower IPR than the full system, but worse accuracy and assembly distance.

**中文：** 同一前30对、同每例预算下，移除四个组件中的任一个都降低Acc。无上游纠错版本甚至比完整系统IPR更低，却准确率与装配距离更差。

<a id="T002"></a>

### Table 2：低穿透不足以证明补全对了

**出处：** 原表2，p.8，B076。

![表2：相同30对、相同预算的组件消融](assets/T002.png)

**English caption paraphrase:** Each variant removes a specified part of the pipeline. Metrics can move in opposite directions, so collision alone cannot determine whether a component helps the task.

**中文图注释义：** 各版本移除流程中特定部分；指标可能反向变化，不能只用碰撞判断组件价值。

| 设置 | Acc | IPR | CD-A | 实际删掉什么 |
| --- | --- | --- | --- | --- |
| 完整 | 66.67% | 6.67% | 184.15 | 对照 |
| 无配合引导修复 | 43.33% | 40% | 276.65 | 局部编辑和回退都关闭 |
| 无基本几何规整 | 46.67% | 40% | 207.88 | 跳过2D/3D规整，保留清理、尺度和实体化 |
| 无上游纠错 | 43.33% | 3.33% | 294.40 | 保留局部编辑，禁止上游回退 |
| 无经验库 | 53.33% | 6.67% | 235.04 | 程序从头产生，仍有修复能力 |

**关键行是无上游纠错。** 30例中约13例正确，完整约20例；但前者IPR更低。局部调整可以减少相交，却留下坏主体或错误就位。定性例中的塌陷框架就是不能靠局部修孔彻底解决的结构问题。

**证据边界。** 消融支持组件在本系统与这些样本上的作用；但“无修复”同时关闭编辑与回退，差值不能全归给布尔操作。一组固定种子、30对也不能确定所有分布下的稳定收益。作者报告不等于本地因果复现。

<!-- nearby-lesson:start -->

<a id="lesson-ablation-evidence"></a>
### 表2难点：装对20例，能把功劳分给哪个机制？

**出处与身份：** PDF pp.5–8，§4.2–4.5，[T001](#T001)、[T002](#T002)。这是对作者结果的独立释义与因果解释；下文提出的对照实验没有运行。先看表的样本，再看删了什么，最后看不同指标是否在回答同一个问题。

**English:** Table 2 uses the same first 30 benchmark pairs under identical per-case budgets. Full accuracy of 66.67 percent corresponds to 20 successes; removing upstream correction gives 43.33 percent, or 13 successes. This is a seven-case difference on the shared cohort. It does not establish seven identical cases changing outcome, because the paired outcome table is not reported.

**中文：** 表2在同样前30个基准配对、相同每例预算下比较。完整准确率66.67%对应20例成功，去上游纠错43.33%对应13例成功，同样本组净差7例。但论文没有逐例配对结果表，不能认定恰好是同样7例由失败变成功。

**讲解：为什么先数分母？** 20/30与主表59/100不是同一批完整样本的前后提升。前30例可能更容易或接口构成不同；把66.67%减59%称“优化又提升7.67个百分点”，是把样本选择当成方法收益。这里的同预算也只说明表2组内控制，不代表所有主表生成器与装配器耗时、调用数完全相同。

| 想回答的问题 | 论文中的对照 | 可以得到的答案 | 尚不能排除什么 |
| --- | --- | --- | --- |
| 整个修复闭环是否有用？ | 完整 vs 无配合引导修复 | 该系统中完整闭环较好 | 此对照同时关局部编辑与回退 |
| 只在局部修能否修好坏主体？ | 完整 vs 无上游纠错 | 保留局部编辑时，上游纠错仍有作用 | 逐例错误类型、随机波动未充分分离 |
| 经验库是否比从头生成程序有用？ | 完整 vs 无经验库 | 源设置下复用与准确率有关 | 不同案例平均速度不能当配对加速 |

**English:** The no-upstream variant retains local interface edits but cannot return to repair a malformed earlier candidate. Its lower IPR, 3.33 percent versus 6.67 percent, corresponds to one penetrating case rather than two. Yet its assembly accuracy is lower and its CD-A is worse. Removing overlap can leave a floating or incorrectly seated part.

**中文：** 去上游纠错仍保留局部接口编辑，却不能返回早期阶段修正坏候选。其IPR为3.33%，低于完整的6.67%，对应1例穿透与2例穿透；但它的装配准确率更低、CD-A更差。消除相交后，零件仍可能悬空或就位错误。

**讲解：两层为什么。** 第一层，局部挖孔可以让两网格不相交，却修不好塌陷的框架。第二层，“无穿透”只排除一种几何不兼容，既不奖励正确接触位置，也不保证主体形状；这是局部操作范围与评价目标双重错配。若优化只追碰撞最小，最容易的退化解甚至是把零件移远。已知配件给接口约束，仍不唯一确定非接触背面。

**English:** Acc and IPR use all benchmark pairs. Continuous mesh metrics instead use the common subset of completed runs across methods. CD-A is normalized by the ground-truth target's bounding-box diagonal and multiplied by one thousand; 184.15 is not a distance of 184.15 millimeters. The available report does not give the exact common-subset count, limiting assessment of completion-selection effects.

**中文：** Acc和IPR按全部基准配对计算，连续网格指标则使用各方法均完成的共同子集。CD-A先除以真值目标包围盒对角线，再乘1000；184.15不是184.15毫米。可用报告没有给出共同子集的确切数量，限制了对完成样本筛选效应的判断。

**讲解：沿原表阅读。** 先看表头Reconstruction Quality：CD-R先撤去装配变换并刚性对齐，主要问形状；再看Assembly Quality：CD-A直接按预测位姿评价，混合形状与姿态错误。随后看Acc的人类独立判断，再看IPR的碰撞阈值。图中红色表示相交，不是总重建误差；红色消失只支持碰撞减少，不能替代正确就位与真值形状评价。

**对你的任务怎样用？** 对遮挡机械件，已知准确配件可放在三维候选生成之后，约束局部接口；可见RGB-D与相机投影保护外露部分，几何执行器检查修复区域外不变，最终分开报告“能装配”“隐藏几何正确”“外露证据保持”。二维mask收益只是重投影结果，隐藏外观不能由配合推导；普通可见三维任务若没有配件，则不能直接使用该额外约束。源系统使用冻结生成器与程序修复，没有新增神经网络训练损失；调用、重渲染、布尔编辑与回退是主要额外成本。

**一周最小判别实验（未运行）：** 固定一组30对、初始候选、配件、调用和时间上限，交叉控制“局部修复开/关”和“上游回退开/关”；全部记录逐例成功、隐藏表面误差、可见残差、接触、碰撞、完成率及耗时，不只保留共同完成子集。若回退只在主体畸形组救回结构且不破坏可见区域，是机制阳性；仅IPR下降而形状与就位更差是阴性；候选原本都没有上游缺陷则为无信号。再换一个能同样装配、背面却不同的真值作为最强反例，检验系统是否把功能可用误称真实恢复。

<!-- nearby-lesson:end -->

<a id="S017"></a>

### 5.4 打印和破损恢复说明什么？

**出处：** p.8，§4.6、§5；B082、B085、B087、B089、B091。

**English:** Fabrication and damaged-part examples illustrate physical usefulness. They do not replace a large real-world evaluation. The formulation still assumes provided masks, synthetic benchmarking, and rigid pairwise fits with a complete counterpart.

**中文：** 打印和破损件例子展示物理用途，却不能代替大规模真实评估。任务仍主要假设给定mask、合成基准，以及完整配件下的双刚体配合。

<a id="F005"></a>

### Fig. 5：哪个零件是生成的？

**出处：** 原Fig.5，p.8，B082。

![Fig.5：破损恢复和实物打印](assets/F005.png)

**English caption paraphrase:** The upper examples concern restoration; lower examples concern fabrication. Orange distinguishes restored or generated parts, with white counterparts in the fabrication examples.

**中文图注释义：** 上方是恢复，下方是制作；橙色区分恢复或生成件，下方白色为实体配件。

**讲解：功能证据与实例恢复证据分开。** 插入、贴合是功能证据；背面不同的另一件若也能插入，照片不能区分哪一个是真实背面。少量打印也不足以外推到所有公差、柔性材料或野外遮挡。局限必须与成功图一起读。

<a id="page-9"></a>
<a id="S018"></a>

### 参考文献页：怎样继续追证据

**出处：** p.9–10，参考文献。

**English:** A bibliography provides routes to earlier evidence. Citation in this paper does not establish that a method has been independently checked in this companion.

**中文：** 书目提供早期证据入口，被本文引用不等于在本伴读独立核验过。

要复用生成器，追mask、尺度和输出表示；要复用装配器，追姿态与接口；要复用程序库，追前提和执行检查。不要只扩背景论文列表，掩盖“当前配件能提供哪些实例证据”的核心问题。原书目保留在PDF，不重复出版完整参考文献。

<a id="page-10"></a>
<a id="S019"></a>

**English:** Earlier work can explain a mechanism without qualifying as a new selected paper. Reading date, first public release, and venue date are different metadata.

**中文：** 旧工作可解释机制，但不因此成为新选文。阅读日期、最早公开日期和会议日期是不同元数据。

本篇核验的首发为2026-12-07，阅读归档2026-12；最早非arXiv版本未穷尽排查，正式发表日期未核。经典背景不占每日六篇名额。书目页导航不冒充新的方法分析。

<a id="appendix"></a>
<a id="page-11"></a>
<a id="S020"></a>

## 6. 附录A：遮挡怎样构造？

**出处：** p.11，附录A；B094、B096、B099；表3在p.12。

**English:** The 100 pairs include 48 test and 52 mix-test cases. Occlusion is measured over the projected interface, not the whole object. Low, Medium, and Full contain 40, 40, and 20 assigned pairs at 20%, 65%, and 100% interface coverage.

**中文：** 100对含48对test与52对mix-test。遮挡率相对于投影接口而非整个物体。Low、Medium、Full分别有40、40、20对，接口覆盖率20%、65%、100%。

**讲解：Full不是整个目标不可见。** 它指接口全挡住，主体仍部分可见。作者先选可看主体与接口的视角，再放一个连通遮挡物，不沿接口轮廓描边。这样检验的是功能关键区缺失，而不是随便遮角落。

这是结构相关的合成缺失，不等于真实邻近物体遮挡、自遮挡和感知错误。接口分布也不均衡：57平面安装、10腔体插入、8非圆插口、3开放槽、3角座、2轴孔、17未分组；不能把它当各类接口均衡覆盖。

<a id="S021"></a>

### 6.1 附录B：预算与复现边界

**出处：** p.11–12，附录B；B103、B105–B107。

**English:** Four agents share 150 requests per case, with a seven-million reported-token threshold checked between actions. Recovery allows at most three upstream returns overall, two for one issue, and one return to 2D completion. Generation begins at seed 42.

**中文：** 四代理共享每例150请求，行动间检查700万报告token阈值；上游恢复总计最多三次，同问题两次，回2D一次；生成种子42。

**English:** The 2D-to-3D route uses a 512-to-1024 cascade. RPF and CMNet independently pose the generated part. These describe the authors' setup, not a locally reproduced run.

**中文：** 2D到3D采用512到1024级联，RPF与CMNet分别摆放生成件。这是作者设置，不是本地复现运行。

**讲解：有限额不等于算力相同。** 完整系统反复测量、渲染、修复；普通生成加摆放没有同闭环。表2的系统内消融预算控制，与主表所有方法的端到端成本匹配，是两件事。代码公开也不等于本机已可复现：依赖、权重、完整执行未全部核验。

<a id="page-12"></a>
<a id="S022"></a>

### 6.2 接口全不可见，为何还有55%？

**出处：** p.12，表3；B100、B101。

**English:** The Full-interface group reports 55% accuracy and zero IPR on 20 assigned pairs. The complete mate remains an input. This demonstrates benefit under that constraint, not recovery from image evidence alone.

**中文：** 全接口遮挡组20对报告55%Acc、零IPR，完整配件仍是输入。这支持给定约束下的作用，不是仅凭图像恢复。

<a id="T003"></a>

### Table 3：不同组不是同对象的难度曲线

**出处：** 原表3，p.12，B100。

![表3：分接口遮挡组的装配表现](assets/T003.png)

**English caption paraphrase:** Accuracy and IPR use the assigned cases in each group; distance metrics retain their completed-mesh condition.

**中文图注释义：** Acc/IPR按组内分配案例计，距离仍受完成网格条件限制。

| 组 | 样本 | AmodalMate Acc | AmodalMate IPR |
| --- | --- | --- | --- |
| Low，20% | 40 | 52.5% | 0% |
| Medium，65% | 40 | 67.5% | 7.5% |
| Full，100% | 20 | 55% | 0% |

**Medium为何比Low高？** 不同样本分组不能证明遮挡越多越容易。形状、接口类别和样本量可影响结果；要测遮挡因果曲线，应在同批对象上改变遮挡作配对比较。Full约11/20正确，零穿透并未让余下9例自动成功。

<a id="page-13"></a>
<a id="S023"></a>

### 6.3 附录C：速度与多代理收益该怎样表述？

**出处：** p.12–14，附录C；表5–6；B110、B112、B113、B116。

**English:** Reported mean runtime is 21.34 minutes for the full system and 27.26 without the library, but these means use separate cohorts. Individual faster-reuse examples do not establish a paired average speedup.

**中文：** 完整系统平均21.34分钟、无库27.26分钟，但来自不同样本组。个例复用更快，不能确定配对平均加速。

<a id="T005"></a>

### Table 5：先看是不是同一批样本

**出处：** 原表5，p.13，B110。

![表5：每例平均用时与报告token](assets/T005.png)

**English caption paraphrase:** Each setting averages 30 assigned cases, including early-stopped runs. Full and no-library runtime cohorts differ.

**中文图注释义：** 每设置30例，含提前停止；完整与无库计时样本组不同。

**English:** On the same 30 ablation pairs the full pipeline solves 20 cases, versus 12 for an isolated agent. Tools and compute differ, so this compares complete systems rather than isolating agent count.

**中文：** 同30对消融样本，完整系统装对20例，独立代理12例；工具和计算不同，比较的是完整系统，不是隔离代理数量。

**讲解：念完整数字。** “20对对12对”描述作者设置下系统表现；“多代理本身提高26.7个百分点”省略了工具、候选历史、经验库与预算差异。单代理最多12轮、每轮6000输出token，也没有完整系统中间结果。要验证角色分工本身，应匹配这些条件再比较，本次未运行该实验。

<a id="S024"></a>

### 6.4 附录D：修复到底改了哪些几何？

**出处：** p.13–14，附录D；B119–B122；图11在p.14。

**English:** The examples add a rib, enlarge a bore, and reposition bores. Their before-and-after coloring marks changes in visible surface depth, not collision with the mate.

**中文：** 实例添加肋、扩大孔、移动孔，前后着色表示可见表面深度变化，不是配件碰撞。

**讲解：这里的可见有特定视角。** 指固定诊断渲染中看得到的表面，不能直接等同于最初输入图像中的已观测表面。橙色阈值为深度变化超过0.05 mm，定位改动，不是穿透热图，也不能仅凭橙色宣布原可见证据被破坏。

<a id="page-14"></a>
<a id="S025"></a>
<a id="F011"></a>

### Fig. 11：按列比较，再按行比较

**出处：** 原Fig.11，p.14，图注B115；量测B119–B122。

**English:** Figure 11 makes the editing operations inspectable. Its examples add material to create a rib, remove material to enlarge a bore, and relocate holes without translating the entire part. The reported measurements quantify those local changes; they do not establish that all unobserved geometry is correct.

**中文：** 图11让几何编辑的具体操作可以被检查：三个例子分别加料形成肋、去料扩大孔，以及在不平移整个零件的情况下移动孔位。作者给出的量测刻画了这些局部改动，但没有证明所有未观测几何都正确。

![Fig.11：创建、改形、移位的前后及装配](assets/F011.png)

**English caption paraphrase:** The columns show creation, reshaping, and repositioning. Compare the original and edited target in each column before examining the assembled result below.

**中文图注释义：** 三列分别创建、改形、移位；每列先比较原目标与修改后目标，再看下方装配。

**左列Create。** 恒定内半径半壳增加5 mm宽肋；肋中点内半径22.29降至7.00 mm。这是加料形成阶梯，说明创建接口可能需要增加材料。

**中列Reshape。** 在 $z=-1.3$ mm截面，孔沿 $x$ 跨度从2.14增至4.50 mm。这是孔尺寸变化。固定切片量测比只看最终似乎插入，更能说明改动。

**右列Reposition。** 移动四孔，不平移整件；正 $x$、正 $y$ 的孔在 $z=0$ 中心偏差1.025降至0.002 mm。刚体变换做不到只移孔、保持主体不动。

<a id="F011-detail"></a>

![Fig.11中列放大：孔扩大前后与装配](assets/F011-detail.png)

**局部放大说明：** 从上到下依次为修改前、修改后和装配；前两排右侧是左侧方框处的细节。先对照前两排确认孔变大，再看最下面轴是否穿入。三个挑选的成功案例证明存在这些操作，不代替全部失败和非接触区误差统计。

<a id="page-15"></a>
<a id="S026"></a>

### 6.5 附录E：过了核验，为什么还装错？

**出处：** p.14–15，附录E；B118、B124、B125；图12在p.15。

**English:** One failure uses the wrong mating end and orientation. Another flattens the target and places it on the wrong side, while shallow overlap escapes inspection. Correspondence, upstream geometry, and verification contribute different errors.

**中文：** 一例选错配合端和方向；另一例生成过平目标、放错一侧，浅重叠逃过检查。对应、上游几何与验收分别有不同错误。

<a id="F012"></a>

### Fig. 12：成功图之外，盯住这两种失败

**出处：** 原Fig.12，p.15，B118。

![Fig.12：方向错误与深度塌陷后的就位错误](assets/F012.png)

**English caption paraphrase:** Each row compares the reference, submitted assembly, and a detail. The upper row concerns orientation; the lower row concerns seating.

**中文图注释义：** 每行是参考、提交装配和细节；上排方向，下排就位。

**上排先看长轴。** GT近乎共线，预测却接到另一端，接近直角。第一层是方向错误；第二层是单视角遮挡下端点身份与轴向不充分可辨识。量孔再精确也不自动补足端点信息。

**下排看厚度与所在侧。** 目标更平，位于另一侧，浅重叠IVR为0.1444%。第一层是形状/就位错误；第二层是上游深度塌陷叠加审核对小体积干涉的盲区。仅写“遮挡困难”会漏掉不同纠错路径。

**对你的启发是诊断。** 分开未知多解、错误对应、错误几何与错误验收，再分别测试新视角、对应干预、结构回退与独立评测。原文未证明加一个视觉评审就能消除失败。

<a id="S027"></a>

### 6.6 附录F：换骨干也100%，为何要保留条件？

**出处：** p.15，表7、附录F；B127、B129–B131。

**English:** A second backbone reuses the geometry tools and a frozen 502-skill library. Both variants obtain 100% accuracy on ten pairs selected from the reference system's successes. This is a conditional transfer test, not all-benchmark robustness.

**中文：** 第二骨干复用几何工具与502条冻结经验；两版本在参考系统成功集挑出的10对上均为100%。这是有条件迁移测试，不是全基准鲁棒性。

<a id="T007"></a>

### Table 7：100%的分母和选样方式一起说

**出处：** 原表7，p.15，B127。

![表7：成功集中10对骨干替换比较](assets/T007.png)

**English caption paraphrase:** These ten matched cases come from the reference pipeline's success set. Human accuracy and overlap statistics describe this selected cohort.

**中文图注释义：** 十例来自参考管线成功集，人工准确率与重叠统计仅描述所选样本组。

在原系统能解决的10例上，Gemini 4 Carbon保留工具和库，也能找到解，且不看原预测、自行生成几何姿态。它未检验原系统主测试失败能否被另一骨干解决，也未证明所有骨干普适。

两行Acc均100%，IPR却均10%，显示人工功能判断与阈值穿透统计不是同一事件。不能为了讲得整齐而抹去这些差别。

<a id="page-16"></a>
<a id="S028"></a>

### 6.7 图13与尚未解决的问题

**出处：** p.16，Fig.13，B128；局限见p.8。

**English:** Matched views help compare the backbones' successful assemblies, but they do not identify all hidden geometry. Uncertain mate identity, metric errors, real perception, and non-contact geometry remain outside the demonstrated conclusion.

**中文：** 匹配视角便于比较骨干成功装配，却不识别全部隐藏几何。配件身份不确定、尺度错误、真实感知与非接触几何仍超出已建立结论。

全文最有用的是把候选变成可量、可改、可反复检查的对象。实验支持给定完整配件的机械任务，没有把代理验收升级成任意场景的完整实例真值认证。

<a id="transfer"></a>

## 7. 与你的三条任务线怎么连接？

以下为**我们的迁移分析，未运行，新颖性未确认**。判断的是信息链可以保留什么、必须重做什么，不把作者Acc搬到目标任务。

| 目标 | 可保留机制 | 必须改造条件 | 不能声称 |
| --- | --- | --- | --- |
| 二维完整mask / 隐藏外观 | 可见证据保持，下游矛盾触发2D回退 | 几何约束投影到图像，外观单独建模 | 配件尺寸不能决定隐藏颜色纹理 |
| 可见三维重建 | 相机、尺度、对应核查和观测面保护 | 用实测深度/多视角作证据 | 迎合接触而改坏测量，不是恢复更真 |
| 完整三维amodal | 候选→独立证据反驳→局部更新/回退 | 无配件时用新视角、深度或可信接触；保留未知多解 | 可装配、无穿透不等于全实例真形状 |

### 7.1 一把被桌子挡住后腿的椅子

输入RGB-D、相机、实例mask，以及后续两个可能显露后腿的视角。固定生成器给8个完整SDF候选。候选数是建议实验设置，不是原文设置。

1. **证据分层。** 深度邻域是surface，射线前段是free-space，其余是unknown。unknown不是空，也不能用生成结果给自己制造真值。
2. **配准同一实例。** 相机、尺度、身份和刚体假设要可靠；动态变化或对象串了先诊断，不能把对应错误当形状证据。
3. **生成器之后插约束模块。** 各候选渲染深度，查surface残差和free-space冲突。更新限于未观测区及独立证据确认的错误邻域，保护已测表面。
4. **排除或局部修复。** 新视角真的量到后腿位置，才据此改腿；没触达的背部继续多解。可靠接触能约束穿透或支撑，但不等价于完整配件网格。
5. **按源头回退。** 实例边界错查mask，视角深度不合先查配准，整根腿丢失才考虑重生结构；不能都交给局部平滑。

**监督与成本。** 可用实测深度鲁棒残差、自由空间占据惩罚、已测表面保护与局部几何正则。这是目标改造，不是原文训练loss。独立完整GT用于评测，实测unknown不赋伪真值；额外8候选渲染、配准和搜索要计入同预算比较。

### 7.2 最强反例：两个都装得上，哪个是真的？

正面与接口相同，背面一个有筋、一个无筋，同一配件都可试装。现有证据无法区分，系统输出常见背面可能功能正确而实例错误。另若给的是外观相似的错配件，系统可能非常精确地把孔修成假尺寸。更多优化只会更好满足错误条件。

因此不可辨识区应保留多解，可疑约束应允许拒绝或撤销。这是后续研究方向，不是原文已验证能力。

### 7.3 三个可以反驳的idea

**Idea 1：让约束本身受检验。** 固定20–30对CAD和初始候选，加入错配件与±1/3/5%尺度扰动。比较原式修复、带观测冲突拒绝、去拒绝；匹配候选/编辑/时间。阳性需错配下减少真形状损伤且正确配件仍获益；阴性是仍修假孔或全部拒绝；无信号是扰动未触及可观测或接触区。贡献指向可撤销条件推断，风险是完全隐藏时无冲突也识别不了错配。它挑战原文准确配件前提。

**Idea 2：相同症状，不同源头。** 对同CAD注入2D缺孔、3D重复壳与姿态错配，使表面症状相近。比较正确/打乱回退和仅局部修；固定预算与候选分布，测隐藏误差、可见改变量和重复操作。阳性是正确路由更好且打乱退化；阴性是随机重试同样好；无信号是所有错误都容易局部修。贡献是错误源头干预，风险是人工错误不代表自然失败。它深化原文回退消融。

**Idea 3：只更新新证据触达的自由度。** 椅子8候选，比较直接输出、独立观测修复、去独立观测但同搜索次数；所有组同视角、参数和总预算。测新显露面误差、旧观测损伤、未显露候选覆盖与成本。阳性是触达区更准、未触达区不错误收窄；阴性是接触好而真几何更差；无信号是新视角看不到争议处。贡献是有来源的解集更新，风险是配准错误和初始候选无真解。它迁移验证机制，不是已完成自然场景实验。

**推荐：** 已知准确CAD配件可优先验证局部机制；普通单图自然物体优先借鉴证据保护和失败诊断，不宜直接用整套系统作无需改造的baseline。先验证最小机制，再决定是否投入更复杂闭环。

<a id="glossary"></a>

## 8. 术语：在流程里做什么？

| English / 中文 | 直觉与根因 | 作用、删掉后与失败 |
| --- | --- | --- |
| Amodal completion / 非模态补全 | 从部分可见推完整，观测本身缺失 | 提候选；只重建可见面不含隐藏推断；歧义区不保证唯一 |
| Mating interface / 配合接口 | 真正接合的孔槽面，不是所有近邻面 | 决定量哪；错对应会精确修错 |
| Metric mesh / 有尺度网格 | 单位对应物理尺度 | 让尺寸可比较；尺度错使约束失真 |
| Watertight solid / 封闭实体 | 材料边界可界定内外 | 用于布尔/体积；不等于堵住所有通孔；实体化可能伤薄壁 |
| Boolean union/difference / 布尔并/差 | 加或减材料 | 填料、挖孔；只有差不能缩小过大孔；错位会挖坏主体 |
| Primitive regularization / 基本几何规整 | 有支持的平面圆柱便于量测 | 无它量测不稳；过强会删真细节；没有新增观测 |
| Residual free subgroup / 剩余自由群 | 对齐后还允许的运动 | 限定搜索；不处理会乱选，真对称仍无法唯一识别 |
| Rollback / 上游回退 | 到引错阶段重做 | 避免在坏壳补孔；错诊断和预算不足使它无效 |
| Skill library / 带前提经验库 | 程序及正负经验 | 少重复搜索；相似症状不同根因会误用 |
| ICP / 迭代最近点对齐 | 刚体配准后比较形状 | 分离形状/位姿；低CD-R不代表原姿态对 |
| IPR / IVR | 超阈值案例比例 / 平均相交量 | 联读Acc；无碰撞的漂浮物也会失败 |
| Surface / free-space / unknown | 已测表面 / 已知空域 / 未观测 | 目标改造中区分证据与先验；unknown不是空或伪真值 |

## 深层诊断卡

| 字段 | 诊断 |
| --- | --- |
| 表面症状 | 外形像但孔槽不配；无穿透仍方向、接口或就位错。 |
| 第一层根因 | 尺寸/位置不容、对应错，或上游深度拓扑损坏。 |
| 第二层根因 | 不可观测多解、生成与功能目标错配、刚体不能改形、审核/平均指标盲区。 |
| 方法作用点 | 配件量测→接口假设→受限编辑/回退→位姿试装；生成权重冻结。 |
| 隐含前提 | 配件正确完整、尺度可信，mask、相机、对应、实体与审核可靠。 |
| 失败触发器 | 错配件/尺度/公差、对称多解、误划区域、坏壳、浅穿透漏检、预算耗尽。 |
| 迁移必要条件 | 新增独立几何证据与正确对应；分开观测/空域/未知；独立完整GT测隐藏面。 |
| 反证实验 | 同接口异背面、错B/尺度、同症状异来源、去独立观测；匹配数据/参数/候选/预算。 |
| 证据边界 | 100组合成CAD、给定配件；连续指标共同完成子集，消融30对、骨干10对成功集；未本地复现，迁移与idea未运行。 |

## 图表出处与覆盖

| 原对象 | 页 | 处理 |
| --- | --- | --- |
| Fig.1 | 1 | 任务依据，原图见PDF |
| Fig.2 | 4 | 全图与局部放大，逐区解释 |
| Fig.3–4 | 6–7 | 定性基线/消融结合表分析，原图见PDF |
| Fig.5 | 8 | 打印/恢复，分开用途与真值 |
| Fig.6–7 | 11 | 接口类别与遮挡构造已解释，原图见PDF |
| Fig.8–10 | 12–14 | 基线、计时个例、单代理比较条件已解释，原图见PDF |
| Fig.11 | 14 | 全图与中列放大，逐列核量测与颜色 |
| Fig.12 | 15 | 原图、方向与就位的两层根因 |
| Fig.13 | 16 | 骨干成功图边界，原图见PDF |
| Table1–2 | 7–8 | 原表与清晰摘录、对照和结论 |
| Table3 | 12 | 原表及摘录，不混成配对难度曲线 |
| Table4 | 13 | 六组合设置已解释，原表见PDF |
| Table5 | 13 | 原表，保留非配对组和提前停止 |
| Table6 | 14 | 20/30与12/30及预算不匹配已解释，原表见PDF |
| Table7 | 15 | 原表，保留成功集选样 |

**核验范围：** 复用已下载并哈希核验的16页PDF、官方HTML快照及已查代码记录；公式、关键表和图按PDF页图复核，文本可提取。未复制对象有原页导航。未独立审计各篇书目、完整依赖、权重与执行。保留S001–S028及E001–E003锚点，跨页材料标页范围。
