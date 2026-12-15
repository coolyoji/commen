# ReGIC｜从一张图到完整场景，怎样读懂双向几何约束

Jaehyeok Kim、Dan Xu；首发 **2026-12-04**，所读arXiv **2612.07983v1**；阅读归档 **2026-12-15**。正式会议/期刊日期未独立核实。

从一张遮挡照片同时补出完整物体和周围场景。本文用“桌子挡住椅子后腿”贯穿：先看每一步得到什么，再看为什么需要这一步，最后检验它究竟恢复了证据还是强化了猜测。

<details class="provenance" markdown="1"><summary>来源、阅读范围与许可</summary>

**阅读方式与许可**：这是有来源定位的独立中英伴读，不是论文全文转载或全文翻译。论文采用arXiv nonexclusive-distrib，未取得全文再版许可。模板标记 **Original:** 在本读本中专指**我们独立撰写的英文释义（English paraphrase）**，不是作者原句；中文与该英文逐段语义对应。额外中文教学段另列。少量关键原图/表裁剪仅用于必要评论，保留来源；其余原图、书目与逐段原文请到[作者PDF](https://arxiv.org/pdf/2612.07983v1)核对。不能把释义冒充原文。

**已核验**：22页可选文本PDF、官方全文HTML、11个编号公式、关键图表和附录失败例。未扫描/OCR；没有缺失PDF页。未复现作者实验，所有迁移/idea均未运行；公开仓库固定修订只含README和宣传图，**实现未发布**。本读本覆盖摘要、引言、方法、结果、讨论及附录的独立分析，未复制全部正文和全部插图。

</details>

### 原PDF导航

[p1](#page-1) · [p2](#page-2) · [p3](#page-3) · [p4](#page-4) · [p5](#page-5) · [p6](#page-6) · [p7](#page-7) · [p8](#page-8) · [p9](#page-9) · [p10](#page-10) · [p11](#page-11) · [p12](#page-12) · [p13](#page-13) · [p14](#page-14) · [p15](#page-15) · [p16](#page-16) · [p17](#page-17) · [p18](#page-18) · [p19](#page-19) · [p20](#page-20) · [p21](#page-21) · [p22](#page-22)

### 公式索引

按教学顺序展开，括号内保留原论文编号。

[原式(7)](#E001) · [原式(8)](#E002) · [原式(9)](#E003) · [原式(1)](#E004) · [原式(2)](#E005) · [原式(3)](#E006) · [原式(4)](#E007) · [原式(10)](#E008) · [原式(11)](#E009) · [原式(5)](#E010) · [原式(6)](#E011)

<a id="guide-start"></a>

## 先把任务和你的任务接起来

<a id="S001"></a>

**Source:** p1–2；摘要、§1 · S001

**Original:** ReGIC takes one RGB image and reconstructs complete object meshes together with background geometry in a common camera frame. Its main concern is compatibility: an object should match the photograph and fit its surroundings. The method does not acquire a new view of the hidden surfaces.

**中文:** ReGIC输入一张RGB图像，在同一个相机坐标系里输出完整物体网格和背景几何。它的重点是“彼此兼容”：物体既要符合照片，也要放得进周围环境。方法没有采集隐藏表面的新视角。

**中文教学解释（我们的分析）：** 【先用直觉理解】照片里一把椅子的两条前腿落在地板上。独立生成器可能补出合理椅子，但腿长与单目预测的地板不匹配。把整把椅子往下移，只能让某些腿落地，另一些腿可能穿地；统一缩放也不能随意改变座面与腿之间的内部比例。所以问题不仅是“放在哪里”，还包括“各部分之间有多长”和“周围地板是不是估错了”。

<a id="S002"></a>

**Source:** p1–2；摘要、§1 · S002

**Original:** The closest connection is complete 3D amodal reconstruction: a complete shape prior and scene geometry constrain each other. For visible 3D reconstruction, this is useful only if prior-driven corrections do not overwrite reliable observations. For 2D amodal masks, projecting reconstructed meshes can produce hypotheses; hidden appearance is not independently observed.

**中文:** 它与你的完整三维amodal重建最直接相关：完整形状先验和场景几何相互约束。对可见三维重建，只有先验驱动的修正不覆盖可靠观测时才有价值。对二维完整mask，可以投影完整网格得到候选；隐藏外观没有被独立观测。

**中文教学解释（我们的分析）：** 【与你课题的关系】值得借的不是“把整套模型接上就有真实后背”，而是三条可以分别检验的机制：共享真实表面先对齐；完整先验只传相对结构并锚住位置；环境约束区分已测、生成和未知。后文把这三条各自放到损失、表示和反例中。

<a id="guide-evidence"></a>

## 证据、先验、假设分别来自哪里

<a id="S003"></a>

**Source:** p3 §3.1；p21–22附录E/F · S003

**Original:** Successive object removal and inpainting create image layers with different occlusion configurations at the same viewpoint. Shared unchanged pixels can constrain cross-layer consistency. Newly inpainted pixels are model-generated hypotheses, not additional camera measurements.

**中文:** 逐次移除物体并修补，得到同一视点、不同遮挡配置的图层。未改变的共享像素可约束层间一致性。新修补像素是模型生成假设，不是相机新增测量。

**中文教学解释（我们的分析）：** 【避免一个关键误读】原照片里没看到的椅子后腿，去桌子的修补图里可能出现了，但它仍是猜出来的。把这个图再交给深度估计器，只是给同一个猜测增加三维表示；不会因为“RGB→深度→mesh”走了三次就变成三份独立证据。

<a id="S004"></a>

**Source:** p3 §3.1；p21–22附录E/F · S004

**Original:** MoGe-3 supplies monocular scene geometry and a frozen scene refiner; Pixal3D supplies complete object priors and regeneration. All pretrained weights remain fixed. ReGIC optimizes image-conditioning features during inference, so its optimization objectives are not new supervised training losses.

**中文:** MoGe-3提供单目场景几何和冻结的场景细化器，Pixal3D提供完整物体先验与再次生成。所有预训练权重保持冻结。ReGIC在推理时优化图像条件特征，因此这些优化目标不是新加的有监督训练损失。

**中文教学解释（我们的分析）：** 【为什么必须区分】“training-free”不等于没有梯度或计算成本。这里不更新网络权重θ，却要对特征扰动Δ求梯度；每层多次调用细化器，再重新生成物体。用户若想迁移到自己的模型，首先要检查能否对条件特征反传，而不是先寻找所谓训练标签。

<a id="guide-pipeline"></a>

## 同一把桌下椅子走完整流程

<a id="S005"></a>

**Source:** p3–5 §3；教学输入非作者实验 · S005

**Original:** Consider a chair whose seat and front legs are visible while a table hides the rear legs. First obtain instance masks and same-view image layers. Couple persistent patches to estimate compatible point maps, rectify the chair's off-axis crop, and generate an initial complete chair prior.

**中文:** 考虑一把椅子：座面和前腿可见，桌子挡住后腿。先得到实例mask及同视点图层；耦合持久patch，估计相容的点图；再校正椅子偏离画面中心的crop，生成初始完整椅子先验。

**中文教学解释（我们的分析）：** 【逐步追踪表示】输入是H×W×3的颜色，不是三维；mask把哪些像素属于椅子指明。点图为每个有效像素存一个相机坐标三维点。完整物体prior则是mesh，包含看不到的后腿。二者的表示不同，只有经过相机投影/渲染，才能在同一像素位置比较深度。

<a id="S006"></a>

**Source:** p3–5 §3；教学输入非作者实验 · S006

**Original:** Next, use relative depths rendered from the prior to adjust the frozen scene refiner's image features. Preserve object placement and inherited context through anchors. Encode the refined geometry into latent targets, regenerate the object with surface and exclusion guidance, and apply final projection-preserving clearance.

**中文:** 接着，把先验渲染的相对深度用于调整冻结场景细化器的图像特征，同时用锚定保留物体位置及继承背景。把修正几何编码为潜空间目标，用表面和排除引导重新生成物体，最后作保投影的间隙修正。

**中文教学解释（我们的分析）：** 【让一个错误贯穿全程】若mask把桌腿误标成椅子，点对应首先混入另一实例；相对深度目标把桌腿与椅座绑在一起；特征优化会努力满足错比例；重新生成又把错点图当表面目标。后续模型“更一致”可能恰好意味着错误被强化。反证应从mask身份开始，而非只调采样强度。

<a id="D001"></a>

### 原创流程图：每一步增加了什么

![证据、假设与表示的完整路径](assets/D001.png)

绿色是原始证据入口，棕色表示生成/推理假设，蓝色表示表示或一致性处理，紫色是核验。颜色为本读本教学分类，不对应作者图的颜色。

| 阶段 | 输入 | 输出 | 为什么存在 | 失败怎样传下去 |
| --- | --- | --- | --- | --- |
| 图层 | RGB+mask | 去物/修补层 | 显露背景的生成假设 | 错mask改变身份；修补错占据 |
| TRIC | 图层+移除mask | 耦合特征/点图 | 先减少共享表面局部不一致 | 漏mask让不同表面交换token |
| H-Rect | crop+K+点 | 相机一致prior | 保住像素与3D射线对应 | K或crop错造成几何错条件 |
| RGG反向 | prior相对深度 | 修正点图 | 改内部比例但锚位置/context | 错prior经梯度进入点图 |
| RGG正向 | 场景latent+约束 | 完整mesh | 可见贴合与环境兼容 | 假背景排除真部件 |
| 后处理 | mesh+背景 | 留1mm间隙 | 保投影并减穿插 | 间隙不等于真实材料接触 |

<a id="F002"></a>

### 总流程：双向约束发生在哪里

**Source:** 原PDF p3 · HTML S1.F2

![总流程：双向约束发生在哪里](assets/F002.png)

<a id="C001"></a>

**Source:** p3；S1.F2；独立图表释义，非原图注逐字转载 · C001

**Original:** The framework couples same-view image layers and lets object priors and scene geometry constrain each other. Arrows describe information flow; they do not represent independent observations.

**中文:** 框架耦合同视点图层，让物体先验与场景几何相互约束。箭头表示信息流，不代表独立观测。

**读图/读表（我们的解释）：** 先看左侧image layers，它们由同视点去物得到；中间上方是物体prior，下方冻结SSR接收图像特征。紫色RGG是名称；沿橙色object-to-scene箭头看prior相对深度怎样修场景，再沿青绿色scene-to-object箭头看场景怎样引导右上对象重新生成。最后右侧是组装场景。箭头标流程，不是误差热图；图本身不能证明每次双向纠正都更真实。

<a id="lesson-tric"></a>

## TRIC：为什么先让共享表面说同一种几何

<a id="S007"></a>

**Source:** p5 §3.3；p21附录E · S007

**Original:** Independent depth inference can disagree locally on a shared wall even after one global scale is aligned. TRIC identifies patch chains that remain unchanged across intervening removals. A patch crossing any removal mask cannot be treated as persistent.

**中文:** 即使对齐一个全局尺度，独立深度推断对同一墙面的局部形状仍可能不一致。TRIC寻找在中间每次移除中都未改变的patch链。只要patch跨过一次移除mask，就不能当作持久表面。

**中文教学解释（我们的分析）：** 【两层为什么】第一层：不同图层的视觉上下文变了，网络对同一墙面给出不同深度。第二层：单目深度依靠上下文先验，误差不是只差一个倍数，而可能是局部弯曲；因此最后拟合一个scale没有能力消掉所有局部错位。TRIC把约束放进编码阶段，试图在错误形成时减少差异。

<a id="S008"></a>

**Source:** p5 §3.3；p21附录E · S008

**Original:** Within each of the 24 frozen ViT blocks, cyclic permutations exchange eligible tokens across layer streams before attention. The update is inverse-routed before it is added to the original residual. Sequence length is unchanged; a scalar alignment and common camera rays remain necessary afterward.

**中文:** 在24个冻结ViT块的每一块里，循环置换在attention之前交换合格token；更新在加回原始残差前作逆路由。序列长度不变，之后仍需单尺度对齐和共同相机光线。

**中文教学解释（我们的分析）：** 【为什么必须逆路由】设墙面token原本来自层0，暂时借到层1的上下文里计算。attention产生的增量属于原墙面token，必须还给层0后再加到原特征上。若只交换输入、不把增量送回原身份，残差会把不对应的内容相加。路由不是把多个视角三角化，来源仍是同视点图层。

<a id="F003"></a>

### TRIC：共享patch路由与逆路由

**Source:** 原PDF p5 · HTML S3.F3

![TRIC：共享patch路由与逆路由](assets/F003.png)

<a id="C002"></a>

**Source:** p5；S3.F3；独立图表释义，非原图注逐字转载 · C002

**Original:** Persistent patches define eligible cross-layer token exchanges. Inverse routing restores token identity before the attention update is added to the original residual.

**中文:** 持久patch规定哪些token可以跨图层交换。逆路由先还原token身份，再把attention增量加回原残差。

**读图/读表（我们的解释）：** 先看(a)左侧图层，相同位置未改patch用绿色连线，红叉表示中间移除边界阻断连接；再看(b)token在多个stream之间交换，attention后按逆置换还原增量，最后加原残差。×24表示重复编码块，并非24个新视角。颜色区分层/token身份，不是表面可信概率。

<a id="E001"></a>

### 式(7)｜原PDF p5

**Source:** S3.E7 · E001

$$
C_{ij}(p)=\prod_{k=i}^{j-1}\bigl(1-B_k(p)\bigr)=1.
$$

**变量、来源与行为：** 持久关系判据，不是概率。B_k是投到patch并扩张的移除mask；从层i到j所有中间边界均未影响该patch，乘积才等于1。

**就地手算：** 【教学手算】三次边界B=(0,0,0)，乘积1，可连接；B=(0,1,0)，乘积0，不连接。这里0/1是规则，不是80%置信度。删中间边界检查，只比首尾可能把修补后看似相同但来源不同的表面接起来。mask漏标时乘积仍会错给1。

<a id="E002"></a>

### 式(8)｜原PDF p5

**Source:** S3.E8 · E002

$$
\widetilde X_{b,i}=X_{b,i}+\delta X_{b,i}.
$$

**变量、来源与行为：** 残差更新定义。X为第b块第i层原始token，δX为路由attention之后逆路由回原层的增量；MLP仍在原流中。原式很短，关键操作在正文，不应从式子虚构新网络。

**就地手算：** 【教学手算】层0/1原token为10/20，借位attention后对应增量为.3/.7；逆路由归位后应为10.3/20.7。若增量归属交换会成10.7/20.3。删逆路由不是仅“少一道置换”，而是身份对应改变。数字仅特征示意，不能换算成深度。

<a id="lesson-camera"></a>

## H-Rect：crop没有改变光心，生成器却可能理解错光线

<a id="S009"></a>

**Source:** p5 §3.4；p20图J；p21附录D · S009

**Original:** Cropping can preserve source rays if the intrinsics are updated correctly. However, an off-axis crop interpreted by an object-centered generation camera changes feature back-projection. H-Rect rotates the virtual camera toward the object while keeping its optical center fixed.

**中文:** 正确更新内参时，裁剪可以保留原相机光线；但把偏轴crop按物体居中的生成相机来解释，会改变特征反投影。H-Rect把虚拟相机转向物体，同时保持光心不动。

**中文教学解释（我们的分析）：** 【具体错在哪里】椅子在画面最右侧，原像素对应一条向右斜的射线。简单把crop中心当新相机正前方，就把这条斜射线误当中心射线。若生成器用相机参数把图像特征投到三维，错误会直接进入三维条件，不是多训练几个epoch就自动消失。

<a id="S010"></a>

**Source:** p5 §3.4；p20图J；p21附录D · S010

**Original:** Adaptive framing expands the appearance crop when observed 3D points would fall outside the generator's volume. It solves a different constraint from camera rectification. In the reported ablation, framing alone worsens CD, while the combined adaptation performs best.

**中文:** 当已观测三维点落在生成体积之外时，自适应取景扩大外观crop。它解决的问题与相机校正不同。作者消融中，单独取景让CD变差，两项结合才最好。

**中文教学解释（我们的分析）：** 【为什么不是crop越大越好】扩大crop能容纳更多几何，但也改变物体占图比例和有效细节。若光线约定仍错，更大crop不会纠正反投影，甚至稀释条件。图J的红绿蓝是像素集合交并，不是深度或置信度，读图时不要混色。

<a id="F010"></a>

### 偏轴相机的轮廓错配

**Source:** 原PDF p20 · HTML S2.F10

![偏轴相机的轮廓错配](assets/F010.png)

<a id="C003"></a>

**Source:** p20；S2.F10；独立图表释义，非原图注逐字转载 · C003

**Original:** The comparison tests projection agreement under off-axis crops. The overlay separates input-only, shared, and render-only pixels; it does not show hidden-surface accuracy.

**中文:** 对比检验偏轴裁剪条件下的投影一致性。叠加图分开仅输入、共有、仅渲染像素；它不显示隐藏表面的准确度。

**读图/读表（我们的解释）：** 逐行看同一场景：左是输入，中间两列按图底部标签为Pixal3D†与Pixal3D+H-Rect，右侧是对应前景mask叠加。红色仅输入有，绿色为交集，蓝色仅渲染有，黑为背景。H-Rect绿色区域增多支持投影对应改善；它不能证明图像背后所有表面真实，也不把颜色解读成深度。图中百分数按行报告源视图IoU，不是隐藏表面准确率；其聚合定义以附录D为准。

<a id="E003"></a>

### 式(9)｜原PDF p5

**Source:** S3.E9 · E003

$$
\bar p_j\sim H_j\bar p,\qquad H_j=K_jR_j^\top K^{-1}.
$$

**变量、来源与行为：** 投影几何定义。K/K_j为源/虚拟内参，R_j为旋转，齐次像素p经homography映射，∼表示比例相等。光心不平移，所以无需未知深度；有平移时不能普遍这样做。

**就地手算：** 【教学手算】只看无旋转的简化例，源K焦距100、主点(50,50)，目标焦距200、同主点；源像素(60,50)先变归一化(.1,0)，目标为(70,50)。若直接把crop像素60当目标坐标，射线错。实际H-Rect还含旋转，不能把这个简例当作者所有相机参数。

<a id="lesson-rgg"></a>

## RGG第一半：完整形状只把相对结构传给场景

<a id="S011"></a>

**Source:** p4 §3.2；p21附录E · S011

**Original:** A generated object prior has useful relative structure but unreliable absolute placement. ReGIC compares pairs of depths through a log ratio, which cancels global object scale. It then anchors mean object log-depth and inherited context to prevent unconstrained drift.

**中文:** 生成物体先验可能有有用的相对结构，却没有可靠绝对位置。ReGIC以深度对的对数比进行比较，消去物体整体尺度；再锚住物体平均对数深度和继承背景，防止无约束漂移。

**中文教学解释（我们的分析）：** 【为什么上一步不够】TRIC处理同一表面跨层不一致，不能保证椅腿与座面的内部比例正确。物体prior可以补这个结构，但把prior绝对深度直接复制会把整个椅子搬错。相对项允许改变内部深度关系，位置锚则约束“别为了形状把整物体推远”。

<a id="S012"></a>

**Source:** p4 §3.2；p21附录E · S012

**Original:** The refiner consumes the current point map and image features. Only normalized feature perturbations are optimized; pretrained weights are frozen. Each layer uses ten updates with at most three Adam steps per update, learning rate .02, and perturbation RMS bounded by .05. Perturbations and optimizer state reset at each update.

**中文:** 细化器接收当前点图和图像特征。被优化的只有归一化特征扰动，预训练权重冻结。每层十次更新，每次至多三步Adam，学习率.02，扰动RMS上界.05；每次更新重置扰动和优化器状态。

**中文教学解释（我们的分析）：** 【代价和错误路径】这是“借用一个学过的几何更新器”，而非直接自由移动每个三维点。特征改变经过冻结网络才能影响点图，因而保留一部分模型先验；但错误prior仍能经梯度进入。30步是每层上限，不含初始生成、重新生成和重加噪成本；无公开实现无法独立确认所有细节的执行。

<a id="E004"></a>

### 式(1)｜原PDF p4

**Source:** S3.E1 · E004

$$
Q_i^{(0)}(p)=\begin{cases}P_i(p),&p\in S_i,\\Q_{i+1}(p),&p\notin S_i.\end{cases}
$$

**变量、来源与行为：** 定义/推理初始化。P_i是本层点图，S_i为当前物体有效对应并集；非S_i区域继承已重建的更深层Q_{i+1}。后向前处理使背景先成为约束。

**就地手算：** 【教学手算，非作者数据】像素p属于椅子，P_i(p)=(1,0,3)米，继承层该处=(1,0,4)米，则初值选3米；像素q不属于S_i，本层预测2.8米、继承层3米，选3米。删继承规则后每层可重新改已处理背景，误差会层层漂移。此规则只选择来源，不证明来源真。

<a id="E005"></a>

### 式(2)｜原PDF p4

**Source:** S3.E2 · E005

$$
\widehat Q_i^{(t+1)}(\Delta)=\mathcal R_\theta\!\left(Q_i^{(t)},\,\Phi_i+r_i\odot\Delta\right).
$$

**变量、来源与行为：** 推理时前向算子。θ冻结；Φ_i为图像条件，r_i为按通道RMS归一化的尺度，Δ为待优化扰动，⊙为逐元素乘。更新的是条件特征，不是θ。

**就地手算：** 【教学手算】某特征Φ=10、r=2、Δ=.03，则输入变10.06；Δ归零回10。10.06是特征单位，不能说点移动.06米。特征经过冻结R才能变成点图，故梯度行为取决于R。删Δ后只剩原生细化，物体prior无法通过该接口反向纠正场景。

<a id="E006"></a>

### 式(3)｜原PDF p4

**Source:** S3.E3 · E006

$$
\begin{aligned}\mathcal L_{\rm rel}&=\sum_{j\in\mathcal J_i}\frac{1}{|\mathcal J_i||E_j|}\\&\quad\cdot\sum_{(p,q)\in E_j}\rho_\beta\!\left(\log\frac{\widehat D_\Delta(p)d_j(q)}{\widehat D_\Delta(q)d_j(p)}\right).\end{aligned}
$$

**变量、来源与行为：** 推理拟合目标。D为修正场景深度，d_j为先验渲染深度，E_j是同物体像素对；ρ为smooth-L1。比值对应两者内部深度比例，log使倍数偏差对称；没有绝对位置。

**就地手算：** 【教学手算】场景深度(2,4)米、prior深度(1,1.5)任意共同单位，log比=log(2×1.5/(4×1))=log(.75)≈−.288；把场景整体乘2成(4,8)，仍−.288。改为(2,3)才使残差0。删锚定时(20,30)同样零loss，说明相对项自己不能定位椅子。

<details markdown="1"><summary>原式完整表达（仅显示分行不同）</summary>

$\mathcal{L}_{\mathrm{rel}}=\sum_{j\in\mathcal{J}_{i}}\frac{1}{|\mathcal{J}_{i}||E_{j}|}\sum_{(p,q)\in E_{j}}\rho_{\beta}\!\left(\log\frac{\widehat{D}_{\Delta}(p)\,d_{j}(q)}{\widehat{D}_{\Delta}(q)\,d_{j}(p)}\right),$

</details>

<a id="E007"></a>

### 式(4)｜原PDF p4

**Source:** S3.E4 · E007

$$
\begin{aligned}\min_\Delta\quad&\mathcal L_{\rm rel}+\lambda_{\rm obj}\mathcal L_{\rm obj}\\&+\lambda_{\rm ctx}\mathcal L_{\rm ctx}+\lambda_f\operatorname{mean}(\Delta^2),\\\text{s.t.}\quad&\operatorname{RMS}(\Delta)\leq\epsilon_f.\end{aligned}
$$

**变量、来源与行为：** 推理优化/约束，非训练loss。作者取λ_obj=λ_ctx=10、λ_f=.1、ε_f=.05。物体均值锚防整体深度漂，context锚保继承背景，L2与RMS限制特征远离分布；式10/11定义两个锚。

**就地手算：** 【教学手算】示意Lrel=.04、Lobj=.001、Lctx=.002、meanΔ²=.0004，则目标=.04+.01+.02+.00004=.07004；RMS=.02合法。另一个Δ即使loss更小、RMS=.08也不合法，投影到上界需乘.05/.08=.625。删context项可用移动地板来满足腿；删obj项可整体推远。

<details markdown="1"><summary>原式完整表达（仅显示分行不同）</summary>

$\min_{\Delta}\mathcal{L}_{\mathrm{rel}}+\lambda_{\mathrm{obj}}\mathcal{L}_{\mathrm{obj}}+\lambda_{\mathrm{ctx}}\mathcal{L}_{\mathrm{ctx}}+\lambda_{f}\operatorname{mean}(\Delta^{2}),\qquad\operatorname{RMS}(\Delta)\leq\epsilon_{f}.$

</details>

<a id="E008"></a>

### 式(10)｜原PDF p21

**Source:** S5.EGx1 · E008

$$
\mathcal L_{\rm obj}=\frac{1}{|\mathcal J_i|}\sum_{j\in\mathcal J_i}\left(\frac{1}{|\Omega_j|}\sum_{p\in\Omega_j}e_\Delta(p)\right)^2.
$$

**变量、来源与行为：** 推理锚。eΔ(p)=log DhatΔ(p)−log D_i^(0)(p)，Ω_j为物体有效像素；先平均再平方，主要保物体整体对数深度，而非逐点钉死原形状。

**就地手算：** 【教学手算】同物体两点e=(+.1,−.1)，平均0，Lobj=0；允许一前一后作相对结构改变。若两点都是+.1，Lobj=.01，惩罚整体漂远。删此项，式3对所有点乘同scale仍不变；把它误写成平均e²则会更强限制内部形状，已是不同方法。

<a id="E009"></a>

### 式(11)｜原PDF p21

**Source:** S5.EGx1 · E009

$$
\mathcal L_{\rm ctx}=\frac{1}{|C_i|}\sum_{p\in C_i}e_\Delta(p)^2.
$$

**变量、来源与行为：** 推理context锚。C_i是继承且不属于当前支持的有效点；先平方再平均，逐点保背景。C为空时置0，不能除零。它与式10的统计顺序不同。

**就地手算：** 【教学手算】背景两点e=(+.1,−.1)，Lctx=(.01+.01)/2=.01，不会互相抵消。若去掉它，细化器可把地板上移来减少椅腿冲突，即使腿本身不改。若继承背景来自错误修补，高权锚也会保住错误；来源正确性仍需外部检验。

<a id="lesson-regenerate"></a>

## RGG第二半：场景怎样改变完整物体

<a id="S013"></a>

**Source:** p4–5 §3.2；p21附录E · S013

**Original:** Refined scene points provide a clean latent target for object regeneration. Sampling starts at τ=.91. After the native flow update, surface anchors pull selected coordinates toward the observed latent, while exclusion anchors pull valid forbidden occupancy toward an empty latent.

**中文:** 修正后的场景点为物体重新生成提供干净潜空间目标，采样从τ=.91开始。在原生flow更新之后，表面锚把选定坐标拉向观测潜码，排除锚把有效禁占区域拉向空占据潜码。

**中文教学解释（我们的分析）：** 【先把四个东西分开】点图是三维坐标；编码后z_obs是潜特征；m_o/m_e选择哪些潜位置接受哪种约束；解码后的mesh才是几何。潜码差.1不能说成移动10厘米。这里目标保持干净，而非每一步把目标加同样噪声；其行为与通用扩散inpainting并不自动相同。

<a id="S014"></a>

**Source:** p4–5 §3.2；p21附录E · S014

**Original:** Exclusion requires the full projected footprint of a cell to have valid context coverage; unknown regions are not empty. Exclusion takes precedence over surface anchoring. Strengths are .18, with surface and exclusion cutoffs .65 and .15; ten renoising cycles apply per eligible interval. A final radial correction provides 1 mm background clearance while preserving projection.

**中文:** 排除要求一个格子的完整投影足迹都被有效context覆盖；未知区不能判为空。排除优先于表面锚。两种强度均为.18，截止值分别为.65和.15；合格区间使用十个重加噪周期。最后径向修正保留投影，并提供1毫米背景间隙。

**中文教学解释（我们的分析）：** 【最危险处】“那里有背景”也可能来自修补。若修补树叶长到真椅子的位置，排除项会努力删除真椅子。完整足迹检查只保证有context数值，不保证context来源真实；这正是你做三维amodal时需要额外来源门控的地方。1mm间隙是几何后处理，不是测得真实接触材料。

<a id="E010"></a>

### 式(5)｜原PDF p4

**Source:** S3.E5 · E010

$$
z_\tau=(1-\tau)z_{\rm obs}+\sigma_\tau\epsilon,\qquad \epsilon\sim\mathcal N(0,I).
$$

**变量、来源与行为：** 推理初始化。z_obs为场景点编码的干净latent，τ=.91，σ_τ遵循生成器原生噪声调度；不能擅自设σ_τ=τ。高噪声给先验调整余地，后续锚保留几何。

**就地手算：** 【教学手算】只演示一个latent坐标：zobs=2、τ=.91、ε=−1，保留调度符号得zτ=.18−στ。若为了演示另外假设στ=.5，则为−.32；.5不是作者公布在本式的调度值。删场景初始化退向更无条件采样，不代表所有观察约束消失，因为式6仍可能保留。

<a id="E011"></a>

### 式(6)｜原PDF p4

**Source:** S3.E6 · E011

$$
\begin{aligned}\mathcal A_t(z)={}&z+\lambda_o(t)m_o\odot(z_{\rm obs}-z)\\&+\lambda_e(t)m_e\odot(z_\emptyset-z).\end{aligned}
$$

**变量、来源与行为：** 推理时在native flow更新之后施加的latent锚。m_o为表面，m_e为排除，z_empty为空占据编码；排除优先，冲突位置不同时双重施加。目标保持干净，λ按时间关闭。

**就地手算：** 【教学手算】表面位置z=.2、zobs=1、mo=1/me=0、λo=.18，更新=.2+.18×.8=.344；排除位置若zempty=0、me=1/mo=0，则=.164。没有新测量，只有向已有目标靠近。若背景目标错，反复更新只会更接近错误；把unknown设me=1会删掉真实隐藏后腿。

<details markdown="1"><summary>原式完整表达（仅显示分行不同）</summary>

$\mathcal{A}_{t}(z)={} z+\lambda_{o}(t)m_{o}\odot(z_{\mathrm{obs}}-z)+\lambda_{e}(t)m_{e}\odot(z_{\emptyset}-z),$

</details>

<a id="lesson-results"></a>

## 实验到底回答了什么

<a id="S015"></a>

**Source:** p6表1；p8表2–4；p16表B；p17表C · S015

**Original:** The principal synthetic evaluation uses 80 MIDI-preprocessed 3D-FRONT scenes. Native-input 3D-RE-GEN has only 78 scenes for the complete physics and GT-ICP results. Native and shared-layer comparisons use different input conditions, and the shared-layer block better controls the information supplied to methods.

**中文:** 主要合成评估使用80个MIDI预处理的3D-FRONT场景。原生输入的3D-RE-GEN在完整物理和GT-ICP结果中只有78场。原生与共享图层两组输入条件不同，共享图层组更能控制各方法得到的信息。

**中文教学解释（我们的分析）：** 【先问对照公平不公平】一组方法自己构建场景，另一组得到预处理图层，输入信息不同，差距不能全部归因算法。作者另给shared-layer组有助于拆这个因素，但工具、先验和系统成本仍不同。未看到某个预算控制就写“未控制”，不要把所有表格当严格单变量实验。

<a id="S016"></a>

**Source:** p6表1；p8表2–4；p16表B；p17表C · S016

**Original:** ReGIC reports source-view IoU 97.31%, GT-ICP CD 4.57 cm, F@5 cm 74.38%, stability 84.48%, and drift 3.64 cm. Source-view agreement, aligned geometry, and simulation retention answer different questions. GT-ICP applies only to geometric scores, not to the physics results.

**中文:** ReGIC报告源视图IoU97.31%、GT-ICP后CD4.57厘米、F@5厘米74.38%、稳定率84.48%和漂移3.64厘米。源视图一致、对齐后几何、模拟中保持姿态回答不同问题。GT-ICP仅用于几何评分，不用于物理结果。

**中文教学解释（我们的分析）：** 【不能混成一个“准确率”】97.31%表示源相机里轮廓贴合；后腿在前腿背后时，错误后腿也可能不影响这个值。CD先用真值作相似变换对齐，更宽容整体尺度/位置差。稳定率是在给定质量、摩擦等模拟设置下一秒内位移≤.1m、旋转≤.1rad的协议，不是现实长期物理正确。

<a id="S017"></a>

**Source:** p6表1；p8表2–4；p16表B；p17表C · S017

**Original:** The full combination improves mean results, but TRIC-only and RGG-only do not independently improve stability over independent inference. For one-way + TRIC versus full ReGIC, post-simulation GT-ICP F improves from 65.45 to 67.15, yet only 35 of 80 scenes win and 45 lose.

**中文:** 完整组合改善均值，但TRIC-only和RGG-only相对独立推断并未单独提高稳定率。one-way+TRIC到完整ReGIC，模拟后GT-ICP F从65.45提高到67.15，但80场中仅35场赢、45场输。

**中文教学解释（我们的分析）：** 【均值为何会上升而多数场景输】少数大幅收益可以抵消多数小幅损失。作者逐场统计进一步显示：稳定12赢/57平/11输；碰撞指标仅2场改善、78场平。不能把平均碰撞2.71→.63说成80场普遍少碰撞。下一步应按支撑类型/遮挡/基模错误分层，而不是只报一条均值。

<a id="S018"></a>

**Source:** p6表1；p8表2–4；p16表B；p17表C · S018

**Original:** TRIC reduces shared-surface relative error from .0132 to .0025 and camera disagreement from 2.585° to .250°, but hidden-background AbsRel changes from .0183 to .0192. Better cross-layer agreement is therefore not equivalent to more accurate hidden geometry.

**中文:** TRIC把共享表面相对误差从.0132降至.0025，相机差异从2.585°降至.250°；隐藏背景AbsRel却从.0183变成.0192。因此层间更一致不等于隐藏几何更准确。

**中文教学解释（我们的分析）：** 【两种“好”要拆开】一致性问两个预测是否互相同意；准确性问它们是否接近独立真值。两个预测可以一起向错方向移动。表3原表误差列单位为10^-2，1.32应读.0132，不能把百分数/原比例混用。

<a id="T002"></a>

### 模块消融：几何、碰撞、稳定分开

**Source:** 原PDF p8 · HTML S4.T2

![模块消融：几何、碰撞、稳定分开](assets/T002.png)

<a id="C004"></a>

**Source:** p8；S4.T2；独立图表释义，非原图注逐字转载 · C004

**Original:** The ablation separates geometric scores, collision, and simulated stability over 80 scenes. Removing a named component does not remove every other guidance mechanism.

**中文:** 消融在80个场景上分开报告几何评分、碰撞和模拟稳定性。删除一个具名组件，不等于同时删除其他全部引导机制。

**读图/读表（我们的解释）：** 先读80场分母和各列方向：CD/Collision低好，F/Stable高好。逐行对比Independent、TRIC only、RGG only、One-way+TRIC和Full。排除guidance在五组均保留，删某模块并非取消所有场景约束。相机策略也随配置说明，不能据单行把所有提升归给单独RGG。清晰数值摘录在正文。

<a id="T006"></a>

### 逐场输赢：均值没有回答普遍性

**Source:** 原PDF p16 · HTML S2.T2

![逐场输赢：均值没有回答普遍性](assets/T006.png)

<a id="C005"></a>

**Source:** p16；S2.T2；独立图表释义，非原图注逐字转载 · C005

**Original:** Scene-wise wins, ties, and losses qualify the mean improvement. Post-simulation aligned F improves on average even though 35 scenes win and 45 lose.

**中文:** 逐场赢、平、输限定了均值提升的含义。模拟后对齐F均值提高，但逐场是35场赢、45场输。

**读图/读表（我们的解释）：** 从Metric开始确认每行对象，再读One-way与ReGIC均值，最后W/T/L合计80。Post GT-ICP F均值上升但35赢45输；Collision只有2赢78平。Post native F反而22.56→21.95。这里W/T/L为按指标方向计算的场景数，不能读成对象数或随机种子数。

### 清晰数值摘录：保留协议、分母和单位

| 表2，80场 | CD↓ cm | F@5cm↑ % | Collision↓ % | Stable↑ % | 模拟后GT-ICP F↑ % |
| --- | --- | --- | --- | --- | --- |
| Independent | 5.26 | 70.47 | 2.71 | 82.94 | 63.19 |
| TRIC only | 4.91 | 72.41 | 3.96 | 82.60 | 64.90 |
| RGG only | 4.96 | 71.81 | 2.29 | 82.25 | 64.24 |
| One-way + TRIC | 4.68 | 73.54 | 2.71 | 83.54 | 65.45 |
| Full | 4.57 | 74.38 | .63 | 84.48 | 67.15 |

只摘录表2以上行列。Independent/TRIC-only仅在τ=1开始且无surface锚；RGG-only无token routing但保留反向更新；One-way+TRIC用未反向修正的点图重新生成；五组均保留exclusion。差异不应缩成一句“去掉某模块”。

| 表B，逐场均值/输赢；80场 | One-way+TRIC | ReGIC | ReGIC赢/平/输 |
| --- | --- | --- | --- |
| GT-ICP CD↓ cm | 4.68 | 4.57 | 42/0/38 |
| GT-ICP F↑ % | 73.54 | 74.38 | 45/0/35 |
| 模拟后GT-ICP F↑ % | 65.45 | 67.15 | 35/0/45 |
| 模拟后native F↑ % | 22.56 | 21.95 | 32/0/48 |
| Collision↓ % | 2.71 | .63 | 2/78/0 |
| Stability↑ % | 83.54 | 84.48 | 12/57/11 |
| Drift↓ cm | 3.88 | 3.64 | 38/0/42 |

表B摘录全部七行数值，中文仅重述行名。每行赢/平/输合计80；不同指标的赢可以发生在不同场景，不能把它们相加为一个统一成功率。native一行不作GT-ICP对齐，均值下降与aligned均值提高可以同时发生。

| 表3，80场；已将10^-2列转回原比例 | Independent | TRIC |
| --- | --- | --- |
| ΔFoV↓，度 | 2.585 | .250 |
| 共享表面relative error↓ | .0132 | .0025 |
| 隐藏背景AbsRel↓ | .0183 | .0192 |
| 图层AbsRel↓ | .0198 | .0194 |
| 表4，相机消融，80场 | 源IoU↑ % | GT-ICP CD↓ cm |
| --- | --- | --- |
| 无Rect/无Frame | 88.57 | 6.77 |
| 仅Rect | 95.70 | 6.50 |
| 仅Frame | 88.40 | 7.13 |
| 两项 | 95.73 | 5.76 |

表4只摘两列；F/B-IoU原列见PDF。它与表1中适配Pixal3D的整体配置不同，不能把不同表直接相减归因。

<a id="lesson-realistic"></a>

## 真实感例子与失败：证据够到哪里

<a id="S019"></a>

**Source:** p7图4；p11–16附录A；p21图K/p22附录F · S019

**Original:** The additional inputs are three AI-generated Custom Dataset scenes and two captured SPIn-NeRF scenes. They provide visual and simulated-retention checks, but no complete 3D ground truth. The larger image set should not be described as five captured real scenes.

**中文:** 额外输入包括三个AI生成的Custom Dataset场景，以及两个实拍SPIn-NeRF场景。它们提供视觉和模拟姿态保持检查，没有完整三维真值。不能把这五个场景统称为五个实拍真实场景。

**中文教学解释（我们的分析）：** 【单位也变了】这组漂移和速度使用预测场景单位u及u/s，而非已标定米制。图中从Step0到60是一秒模拟，不是视频里的真实物体运动。看起来站住了是有用现象，但没有完整扫描不能据此给隐藏表面精度。

<a id="S020"></a>

**Source:** p7图4；p11–16附录A；p21图K/p22附录F · S020

**Original:** The appendix shows inpainted foliage overlapping a visible bench after layer assembly. Neither reciprocal guidance nor token routing explicitly verifies newly completed background against occupied space. A shared error can therefore survive better geometric agreement.

**中文:** 附录展示了修补树叶在组装图层后侵入可见长椅的例子。双向引导和token路由都没有显式验证新修补背景是否侵占已占空间。因此共同错误可能在几何更一致后仍保留。

**中文教学解释（我们的分析）：** 【这比“泛化差”更具体】第一层是背景占据错；第二层是方法把修补和真实context放进同一个几何约束接口，未保留足够来源差别。反向guidance会把假占据当排除证据。修复点应在约束入场前的来源/冲突门控，而非盲目加强排除项。

<a id="F011"></a>

### 修补背景侵占长椅：共同错误

**Source:** 原PDF p21 · HTML S2.F11

![修补背景侵占长椅：共同错误](assets/F011.png)

<a id="C006"></a>

**Source:** p21；S2.F11；独立图表释义，非原图注逐字转载 · C006

**Original:** The failure example shows inpainted foliage overlapping the visible bench. Agreement between generated layers cannot by itself validate the completed background.

**中文:** 失败例展示修补树叶侵占可见长椅。生成图层之间的一致，本身不能验证补出的背景真实。

**读图/读表（我们的解释）：** 先看输入与背景层的区别，再看红框和放大圈：修补树叶进入长椅可见占据位置，组装后发生交叠。红色在此是作者标注问题区域，不是图J的input-only集合。这个例子说明来源错误可以保留；单个例子不量化全部场景的失效率。

| 表A，作者报告 | 来源 | 场景数 | ReGIC源IoU↑ % | 稳定↑ % | 漂移↓，预测单位u |
| --- | --- | --- | --- | --- | --- |
| Custom | AI生成 | 3 | 96.99 | 80.56 | .0348 |
| SPIn-NeRF | 实拍 | 2 | 97.92 | 80.00 | .0342 |

这不是完整三维GT评测。附录图A–E给每个场景逐步模拟，图G–I给3D-FRONT可视例；本伴读不重复所有网格拼图，避免以图片数量代替证据解释。

<a id="lesson-transfer"></a>

## 怎样改造成你的实验

<a id="S021"></a>

**Source:** 基于§3/附录E/F的研究假设，未运行 · S021

**Original:** A target adaptation can keep measured geometry separate from generated priors. For the occluded chair, retain the original visible point map, attach source labels to constraints, and gate relative-depth correction using uncertainty and boundary consistency. Output multiple complete meshes and a conflict map rather than a single unexplained completion.

**中文:** 目标改造可把实测几何与生成先验分开。对遮挡椅子，保留原始可见点图，为约束附来源标签，以不确定度和边界一致性门控相对深度修正；输出多个完整网格与冲突图，而非一个无法解释来源的补全。

**中文教学解释（我们的分析）：** 【具体插入点】放在你现有生成器的“可见点图→几何条件”接口。输入RGB、可见mask、相机K及原点图；第二支输入完整prior渲染深度。输出修正点图、每像素来源与K个mesh。真实深度若存在，给可见一致性项高权；只有单目估计时，它仍是预测，不要改称传感器测量。训练门控才需要合成完整mesh/真实遮挡标签；冻结版本只作测试时约束。

<a id="S022"></a>

**Source:** 基于§3/附录E/F的研究假设，未运行 · S022

**Original:** Compare direct ReGIC, source-gated adaptation, and an equal-budget ablation that removes source gating. Keep data, masks, image layers, seeds, generator steps, and refiner calls matched. Use same-projection objects with different hidden crossbars and deliberately corrupted priors or backgrounds.

**中文:** 比较直接ReGIC、来源门控改造，以及删除来源门控的同预算消融。匹配数据、mask、图层、随机种子、生成步数和细化器调用；加入同投影但隐藏横撑不同的物体，并主动污染prior或背景。

**中文教学解释（我们的分析）：** 【阳性/阴性/无信号】阳性要同时满足可见误差不增、隐藏F或校准改善、错先验时能拒绝；只更稳定而隐藏误差变大是阴性，说明prior压过证据；干净样本上没差先检查门控是否触发，不能直接说来源无用。K候选需与同总采样预算的单路线比较，多采样不能偷算机制收益。

<a id="S023"></a>

**Source:** 基于§3/附录E/F的研究假设，未运行 · S023

**Original:** A chair with a hidden crossbar and one without it can have identical visible evidence and both remain stable. ReGIC may return the same common completion for both. Stable and plausible reconstruction is useful, but it does not identify the true hidden instance.

**中文:** 有隐藏横撑和无隐藏横撑的两把椅子，可以有完全相同的可见证据且都稳定。ReGIC可能给两者同一个常见补全。稳定、合理的重建有价值，但不能据此识别真实实例的隐藏结构。

**中文教学解释（我们的分析）：** 【一周计划】先固定12个有完整mesh的合成遮挡场景，完成公式/相机检查与缓存；再比较one-way、full、来源门控三组并做逐场错误追踪。若基模依赖/权重拿不到，只完成可运行的相机与约束单元检查，标明未复现完整系统。当前仓库只有README和图片，代码未发布；不要在研究计划里假定已能直接跑源系统。

<a id="lesson-conclusion"></a>

## 讨论、结论与尚未解决的问题

<a id="S024"></a>

**Source:** p8 §5；p21–22附录E/F · S024

**Original:** The paper supports reciprocal use of complementary pretrained priors under a specific pipeline and evaluation protocol. It leaves open reliable mask construction, verification of inpainted context, support for unusual object structures, real-scale physical validation, and calibrated ambiguity over hidden geometry.

**中文:** 论文支持在特定流程和评估协议下，双向使用互补预训练先验。可靠mask构建、修补context核验、罕见物体结构、真实尺度物理验证，以及隐藏几何多解的校准，仍未解决。

**中文教学解释（我们的分析）：** 【真正值得带走】先验并不是不能用，而是应说明它改了哪一份表示、哪条约束阻止它胡乱改、什么新证据能够推翻它。ReGIC提供相对深度+锚定的可分析实例，也给出修补背景失败。你的后续方向可以围绕“有来源的约束与可撤销先验”形成可反驳贡献，而不是仅换一个生成器。

## 三方向改造与成本（研究假设，未运行）

| 方向 | 具体输入/插入点 | 输出/监督与约束 | 成本及最强反例 |
| --- | --- | --- | --- |
| 二维完整mask/隐藏外观 | 遮挡椅RGB+K；mesh生成之后投影 | K个完整mask；以可见mask和真实完整mask训练/评测，不假造隐藏纹理GT | 固定总K采样；同投影异背面仍不可辨 |
| 可见三维重建 | RGB-D+K；场景特征优化之前加测量锚 | 只评有测量支持的点；实测深度loss/重投影，生成点另存 | 细化器反传计入；错prior可能降低可见精度 |
| 完整三维amodal | RGB/可见点+mask；RGG两向接口加来源gate | K完整mesh+来源/冲突图；独立完整mesh或新显露视角评测 | 每层10×≤3步+两次生成/重噪；隐藏横撑多解 |

## 术语：直觉、根因、作用、删除和失败

| English term | 中文解释 |
| --- | --- |
| image layer / 图层 | 固定视点下逐次去物并修补的RGB。解决共享区域被独立编码后不一致的根因；用于持久组/路由而不是新增测量。去掉层耦合仍能预测但对齐后局部会错位；修补改变未mask像素最危险。 |
| relative depth / 相对深度 | 同物体两点深度之比，去掉全局scale；在loss中传内部形状。删它SSR少了物体结构参考；错误prior或两点属于不同实例时会把错比例刻进点图。 |
| test-time feature optimization | 冻结权重，只改图像条件特征。把几何目标传进学习过的更新算子；删它是单向引导。若条件偏离训练分布或锚定弱会漂移。 |
| TRIC / cyclic token routing | 把未变patch的token暂借到另一层attention上下文，再把更新还给原层。避免加长attention序列；删它只剩后验scale对齐，局部非刚性误差仍在；mask或patch跨边界会混错表面。 |
| exclusion guidance / 排除引导 | 把可靠context背后整格判为不可占据，再拉向空占据编码；不是所有不可见区。去掉可能穿背景，误判会删除真隐藏部件。 |
| GT-ICP | 用真值把整个场景作similarity对齐，仅用于几何评分。它缓解整体坐标差但不能修物体相对错位；少了它更暴露native定位误差，不能把对齐后的CD当传感器原始尺度精度。 |

## 三个后续idea：怎样反驳而不是怎样许愿

### 1. 相对深度prior何时有权改写可见点图（隐含前提检验）

步骤：缓存同一个椅子prior，分别对腿长/横撑位置作可控扰动；在可见观测保留时比较full、one-way、残差门控，按prior误差分层。

假设：反向通道的收益取决于prior相对结构更可靠；残差来源门控能在坏prior下拒绝而在好prior下保留收益。

最小实验：12个完整mesh场景，3级prior扰动，固定SSR/采样预算；报告可见/隐藏F、拒绝率与逐场差值。

阳性：好prior保留收益、坏prior拒绝且隐藏误差不恶化。

阴性：full与门控均把观测拉错，先验/测量来源未分开。

无信号：prior扰动未进入有效correspondence或门控恒常关闭，先查干预是否生效。

贡献：明确双向约束的可信条件及可拒绝机制。；风险：可见残差小的错误隐藏prior仍可能通过门控。；与原文关系：检验式3/4所依赖的prior可信性，非原文结果。

状态：未运行，新颖性未独立确认。

### 2. 修补背景从辅助信息变成删真部件的阈值（反事实/失败诊断）

步骤：对同一RGB固定物体、相机和生成噪声，只将背景修补向隐藏横撑区域逐级侵入；记录m_e变化与真mesh被删区域。

假设：排除guidance把生成背景误差转成强空域约束，TRIC一致性无法阻止。

最小实验：8场景×4级侵入；比较无排除、原排除、来源加权排除，匹配采样和forward次数，输出体素误删率和稳定。

阳性：错误排除随侵入增加而增加，来源加权降低误删且不过度新增碰撞。

阴性：未受影响说明排除mask保守条件已挡住此类错误，不应强求新模块。

无信号：侵入没有覆盖有效context footprint，记录干预无效而非机制鲁棒。

贡献：用因果干预区分几何对齐与背景真实性。；风险：人工侵入分布不代表真实inpainting错误，需要真实失败例复核。；与原文关系：针对附录F的来源冲突，扩展诊断而非宣称修复。

状态：未运行，新颖性未独立确认。

### 3. 能主动索取证据的来源占据图（amodal/三维连接）

步骤：输出两种同投影隐藏mesh，标注观测/先验/修补约束；在两者分歧的体素上选择可见性最大的候选相机，再用新真实深度更新权重。

假设：显式维护不可辨多解并只通过新观测消歧，比反复让冻结先验自洽更能恢复真实隐藏结构。

最小实验：6组同投影异背面mesh、固定两次生成与一次新视角预算；对比原单mesh、双假设随机视角、双假设分歧视角，评估真实隐藏F与总成本。

阳性：相同新视角预算下消除错误假设且不损可见几何。

阴性：新视角只见同一表面或对应错，无法支持主动消歧。

无信号：两候选实际相同或所选相机遮挡，先审可辨性与可达性。

贡献：将完整3D amodal由单猜测转成可验证假设与主动证据。；风险：相机规划/跨视角实例对应成本高，不能从单图凭空保证真值。；与原文关系：建立在RGG的双向机制上改变证据语义；新颖性未核实。

状态：未运行，新颖性未独立确认。

## 深层诊断卡

| 字段 | 诊断 |
| --- | --- |
| 表面症状 | 输入视角像真，换视角/加重力却穿地、倒塌或露出错误背面。 |
| 第一层根因 | 独立物体生成与单目场景深度在形状、位置和支撑上不兼容。 |
| 第二层根因 | 单视图结构相关缺失导致多解；预训练先验各自优化不同目标，图层修补又引入未观测伪证据。 |
| 方法作用点 | 冻结encoder的持久token路由、SSR条件特征、生成latent与相机投影约定。 |
| 隐含前提 | 未变patch真对应；object prior相对结构可信；修补背景适合作空间排除参考。 |
| 失败触发器 | mask漏边、罕见隐藏结构、背景幻觉、错误K、非刚体或物性/长时评价超出协议。 |
| 迁移必要条件 | 分开观测/先验/修补来源，保留可靠相机与实例对应，用完整/新视角真值验证。 |
| 反证实验 | 同投影异隐藏结构对+错背景注入；冻结预算看是否一致地删掉真部件，比较one-way/full/来源门控。 |
| 证据边界 | 作者80合成场景与5个真实感输入场景，后者只有2个实拍且无完整几何GT；自定义3图为AI生成。原始权重与GPU实验未复现，迁移均为研究假设。 |

## 来源覆盖与未复制内容

<a id="page-1"></a>

### 原PDF p1

摘要/主图。原页请在作者PDF定位；本页导航不是原文复制。

<a id="page-2"></a>

### 原PDF p2

引言/相关工作。原页请在作者PDF定位；本页导航不是原文复制。

<a id="page-3"></a>

### 原PDF p3

方法/相关工作。原页请在作者PDF定位；本页导航不是原文复制。

<a id="page-4"></a>

### 原PDF p4

方法/相关工作。原页请在作者PDF定位；本页导航不是原文复制。

<a id="page-5"></a>

### 原PDF p5

方法/相关工作。原页请在作者PDF定位；本页导航不是原文复制。

<a id="page-6"></a>

### 原PDF p6

主要结果/消融/结论。原页请在作者PDF定位；本页导航不是原文复制。

<a id="page-7"></a>

### 原PDF p7

主要结果/消融/结论。原页请在作者PDF定位；本页导航不是原文复制。

<a id="page-8"></a>

### 原PDF p8

主要结果/消融/结论。原页请在作者PDF定位；本页导航不是原文复制。

<a id="page-9"></a>

### 原PDF p9

参考文献：仅导航，未复制。原页请在作者PDF定位；本页导航不是原文复制。

<a id="page-10"></a>

### 原PDF p10

参考文献：仅导航，未复制。原页请在作者PDF定位；本页导航不是原文复制。

<a id="page-11"></a>

### 原PDF p11

附录模拟/协议与个例；独立分析见真实感章节。原页请在作者PDF定位；本页导航不是原文复制。

<a id="page-12"></a>

### 原PDF p12

附录模拟/协议与个例；独立分析见真实感章节。原页请在作者PDF定位；本页导航不是原文复制。

<a id="page-13"></a>

### 原PDF p13

附录模拟/协议与个例；独立分析见真实感章节。原页请在作者PDF定位；本页导航不是原文复制。

<a id="page-14"></a>

### 原PDF p14

附录模拟/协议与个例；独立分析见真实感章节。原页请在作者PDF定位；本页导航不是原文复制。

<a id="page-15"></a>

### 原PDF p15

附录模拟/协议与个例；独立分析见真实感章节。原页请在作者PDF定位；本页导航不是原文复制。

<a id="page-16"></a>

### 原PDF p16

附录模拟/协议与个例；独立分析见真实感章节。原页请在作者PDF定位；本页导航不是原文复制。

<a id="page-17"></a>

### 原PDF p17

附加几何/可视化结果；不重复所有拼图。原页请在作者PDF定位；本页导航不是原文复制。

<a id="page-18"></a>

### 原PDF p18

附加几何/可视化结果；不重复所有拼图。原页请在作者PDF定位；本页导航不是原文复制。

<a id="page-19"></a>

### 原PDF p19

附加几何/可视化结果；不重复所有拼图。原页请在作者PDF定位；本页导航不是原文复制。

<a id="page-20"></a>

### 原PDF p20

附加几何/可视化结果；不重复所有拼图。原页请在作者PDF定位；本页导航不是原文复制。

<a id="page-21"></a>

### 原PDF p21

相机/实现/失败边界，独立释义与公式。原页请在作者PDF定位；本页导航不是原文复制。

<a id="page-22"></a>

### 原PDF p22

相机/实现/失败边界，独立释义与公式。原页请在作者PDF定位；本页导航不是原文复制。
