# AGT: Amodal 4D Reconstruction from Obstructed Driving Videos

**原始出处：** arXiv:2612.12136v1（首次公开 2026-12-07；正式会议/期刊日期未独立核验）  
**作者：** Bodong Bi, Nuo Chen, Hongyu Xu, Xiaoqiang Kong, Baoru Huang, Anh Nguyen, Yang Zhou, Zhiwen Fan  
**版本：** arXiv HTML/PDF v1；PDF 26 页；原文与本地 PDF SHA-256：`572406016db640edf7214993101f4e25e5bb16d8688063fbb1b6cd65f631a163`  
**许可与写法：** 下文的英文段落是逐段语义对应的独立释义（independent paraphrase），不是整篇英文转载；中文教学解释另列。论文事实、证据解释和迁移假设严格分开。

## 先给结论：它和你的任务到底有什么关系

AGT最直接处理的是**可见三维重建在视频遮挡下的失真**：车载相机固定遮挡物（车盖、仪表台、挡风玻璃反光、水印）会被普通重建器误当成世界的一部分。它用跨帧几何把“这一帧被挡、但另一帧看见”的像素恢复为观测证据，再把“所有输入帧都没看见”的区域交给生成模型。因此，它对你的三条主线的关系不是同等强：

1. **二维 amodal 补全：有条件联系。** 可把 `observed/unobserved` 分层用于隐藏外观或完整 mask，但AGT输出的主要对象是场景几何、相机和Gaussian，不是实例级 mask 真值。
2. **可见三维重建：直接联系。** 这是论文的核心任务：遮挡不应污染深度、相机位姿和动态地图。
3. **完整三维 amodal：研究假设。** AGT只对所有帧未看见的区域做 diffusion completion；这些内容是先验生成，不是独立测量的真实背面。若你的目标是“真实实例完整形状”，必须额外保留候选多解、独立扫描或新视角验证。

贯穿例子：四帧车载视频中，车盖挡住了前方道路和卡车底部。第1帧看不到卡车底部，第3帧车辆前进后底部露出。AGT应把第1帧被挡像素投影到第3帧，并标成“已观测”；如果四帧都没露出，则只标成“未观测”，最后的图像生成只能提出一个可用外观假设。

## 阅读目录

- [任务、输入输出和用户任务关系](#guide-start)
- [带数字的完整输入例子](#lesson-pipeline)
- [AmodalDrive 数据引擎](#sec-dataset)
- [几何阶段：masked attention 与 teacher distillation](#sec-geometry)
- [可观测性传播与 observed appearance](#sec-observability)
- [生成补全与写回 Gaussian scene](#sec-generation)
- [公式索引](#equation-index)
- [实验：问题→对照→答案](#sec-experiments)
- [失败诊断、迁移边界与三类任务](#sec-transfer)
- [三条未运行 idea 与深层诊断卡](#sec-ideas)

<a id="guide-start"></a>
## 1. 任务、输入输出和用户任务关系

<a id="S001"></a>
**原文定位（独立伴读，非逐字译文）：** p.1 S001

**中文独立释义：** 论文的实际问题是：网络视频规模大、地域和罕见事件丰富，但车盖、仪表台、反光和水印附着在相机上；普通三维/四维重建假设每个像素都属于世界，于是会把遮挡物重建进场景。AGT试图在一次前向推理中恢复相机、深度、动态和Gaussian场景，并只对永远不可见的部分做生成补全。

**English paraphrase (not original wording):** The paper asks how to reconstruct a usable 4D driving scene from abundant but obstructed web videos. Camera-attached occluders violate the usual assumption that every pixel belongs to the world; AGT therefore separates recoverable scene evidence from regions that remain unobserved and must be generated.

**中文教学解释：**
AGT的关键不是“用一个生成模型把洞补上”，而是先回答一个证据问题：被挡住的像素对应的三维点，是否曾经在另一帧真实出现？如果出现过，应该用几何复原它；如果从未出现，应该把它标为先验驱动区域，避免把生成结果伪装成观测。

### Fig. 1：先看两条路径

<a id="F001"></a><a id="C001"></a>

![AGT teaser](assets/teaser.png)

**原文定位：** p.1 Figure 1 · 图与图注已核原页

**图注中文独立释义：** AGT把有车盖、反光或水印的野外驾驶视频变成可供驾驶仿真的4D Gaussian场景。先用跨帧几何重建能观测的内容，再给所有输入帧都未看到的区域做生成补全。

**English paraphrase of figure caption:** AGT converts obstructed in-the-wild driving videos into 4D Gaussian scenes for driving simulation. It first reconstructs content supported by cross-frame geometry, then generatively fills regions unseen in every input frame.

  
**读图：** 左侧输入里车盖/反光占据固定图像位置；中间是“observed reconstruction”和“unobserved completion”的分工；右侧比较普通DGGT把遮挡当场景与AGT去除伪影的差异。图能支持“遮挡物不应写入场景”的可视化论点，但不能单凭清晰外观证明生成的背面是真实实例表面。

### 逐段英文释义的阅读规则

下面每个 `Source` 块都保留页码锚点。`中文`先讲清原文语义；`English paraphrase`只做对应释义；其后的`中文教学解释`才是为了让你跟上变量、监督、失效传播而加入的教学内容。

<a id="lesson-pipeline"></a>
## 2. 带数字的完整输入例子（教学数字，不是作者实验）

假设四帧输入的分辨率为 518×294，车盖 mask 覆盖像素 `p=(260,220)`。第1帧网络预测深度 `z=12.0 m`，相机内参简化为 `fx=fy=500, cx=259, cy=147`。则像素先反投影到相机坐标：`X=(u-cx)z/fx=0.024 m`，`Y=(v-cy)z/fy=1.752 m`，`Z=12.0 m`。这个数值只是说明“像素→三维点”的操作，不是AGT报告的样本。

把该点用第3帧的相机位姿投影得到 `p'=(248,218)`。若 `p'` 在第3帧 mask 外，且预测深度 `D_3(p')=11.98 m`，则相对深度差 `|12.0-11.98|/12.0=0.0017<0.05`，点被认定为在第3帧真实可见。第1帧的红色“未知”像素因此改成黄色“跨帧已观测”像素。错误会怎样传递？深度或位姿错会让投影落到错误物体；错误mask会把真正遮挡误判为可见；二者都会让 appearance loss 监督到错误目标。

**English paraphrase (not original wording):** A teaching example lifts a masked pixel to 3D, reprojects it into another frame, and accepts it only when the reprojection is outside the occluder and its depth agrees within a relative threshold. The numbers are illustrative and are not reported measurements from the paper.

**中文教学解释：** 这一步把“遮挡”从二维矩形问题变成了“同一个三维点是否在别的时间出现”的问题。它新增的是跨帧证据，不是生成先验；如果四帧都看不到该点，算法不能从这一步获得任何真实表面信息。

## 3. AmodalDrive 数据引擎

<a id="sec-dataset"></a>
<a id="S003"></a>
**原文定位（独立伴读，非逐字译文）：** p.3 S003

**中文独立释义：** 作者从互联网驾驶视频中分离相机附着的遮挡层，再把这些层合成到Waymo、nuScenes等有相机、深度和运动标注的干净驾驶片段上，形成像素对齐的遮挡/干净配对数据。

**English paraphrase (not original wording):** The dataset pipeline harvests camera-attached occluder layers from web dashcam videos and composites them onto clean, fully annotated driving clips. This creates pixel-aligned obstructed and clean counterparts together with geometry and motion supervision.

**中文教学解释：**
这解决的是监督缺口，而不是直接解决不可观测性。作者先用多帧 photometric reconstruction 分解 `I_t ≈ (1-α)B_t(G)+αO`，其中 `G` 是场景Gaussian、`B_t(G)` 是第t帧渲染、`α,O` 在图像坐标中固定。再用概念分割器和视觉语言验证器把车盖/仪表台等实心区域的 opacity 修正为1，最后人工筛掉“场景内容被吸进遮挡层”的坏样本。

<a id="F002"></a><a id="C002"></a>

![AmodalDrive data curation](assets/data_wide.png)

**原文定位：** p.3 Figure 2 · 图与图注已核原页

**图注中文独立释义：** AmodalDrive从互联网行车视频分离相机固定的遮挡层，修正不透明区域，再合成到有干净图像和几何标注的驾驶片段，形成遮挡/干净配对。

**English paraphrase of figure caption:** AmodalDrive extracts camera-attached occluder layers from web dashcam videos, refines opaque regions, and composites them onto annotated clean driving clips to create paired obstructed and clean data.

  
**读图：** 先看左侧 raw dashcam 与 layer pool，再看中间的 opaque/translucent 判定，最后看右侧 clean frame + layer 得到 composed frame。它支持“遮挡层可以与干净场景配对”的数据设计，但不能证明互联网遮挡层分解对所有夜间反光、动态雨滴或水印都无偏。

### Eq. (1)：把移动世界和相机固定图层分开

<a id="E001"></a>
**原文定位：** p.4 E001 · Eq. (1)

$$
\min_{\mathcal G,\alpha,O}\sum_t\left\|I_t-\left[(1-\alpha)B_t(\mathcal G)+\alpha O\right]\right\|_1.
$$

**中文独立释义：** 对每一帧$t$，用移动的场景Gaussian渲染$B_t(\mathcal G)$和图像坐标中固定的遮挡层$(\alpha,O)$一起解释输入$I_t$，并最小化L1重建残差。$\alpha$是遮挡层不透明度，$O$是它的颜色。

**English paraphrase (not original wording):** Across frames, the method jointly fits a moving Gaussian scene and an image-coordinate-fixed occluder layer to the observed video using an L1 reconstruction objective. The layer has opacity $\alpha$ and color $O$.

**中文教学解释：** 这是遮挡图层采集阶段的逐视频优化目标，不是AGT推理阶段的新训练损失。它要利用视差区分“随车辆运动的世界”与“固定在画面上的仪表台/反光”。如果相机基本不动，两者缺少可辨运动，场景内容可能被吸进$O$；论文因此删除静止相机来源、去重低质量层并人工检查。这个数据筛选是在补可辨识性，不是多加一个神经网络模块。

**手算混合像素（教学值）：** 假设某像素通道的观测$I_t=0.25$，场景渲染$B_t=0.20$，图层颜色$O=0.30$且$\alpha=0.5$，则合成值$0.5\cdot0.20+0.5\cdot0.30=0.25$，该帧残差为0。单帧虽拟合完美，却不能判断画面里到底有一层半透明反射还是两部分场景；跨帧固定性/运动差异才提供分解线索。

**English paraphrase (not original wording):** In an illustrative single-channel example, a scene value of 0.20 and layer value of 0.30 mixed with opacity 0.5 produce 0.25, exactly matching the observed pixel. A perfect single-frame fit does not identify which content belongs to the layer; temporal motion provides the separating evidence.

### 数据量与实验分母

作者报告从 4,121 个输入视频筛得 1,178 个遮挡层并放入图层池。论文的Waymo训练/验证/测试场景数另按场景划分报告；这里不把图层池规模误当作训练样本数。Waymo 训练使用 798 个场景；Waymo 测试的 150 个场景切成 1,303 个有效2秒片段。每个片段20帧、10 Hz，输入第1/6/11/16帧，中间12帧留作 novel-view evaluation。这些分母必须保留，否则“提升3 dB”无法知道是按帧、片段还是场景平均。

## 4. 几何阶段：masked attention 与 teacher distillation

<a id="sec-geometry"></a>
<a id="S004"></a>
**原文定位（独立伴读，非逐字译文）：** p.4 S004

**中文独立释义：** AGT沿用前向4D重建器：每个像素由深度和相机提升到3D并成为一个Gaussian中心；动态头预测运动概率。遮挡输入会先经过masked attention和干净输入教师蒸馏，目标是恢复正确深度、相机和动态地图。

**English paraphrase (not original wording):** AGT starts from a feed-forward 4D reconstruction pipeline. Pixels are lifted with predicted depth and camera parameters into 3D Gaussian centers, while a dynamic head predicts motion. Geometry is trained first so that later appearance reconstruction does not build on corrupted depth or poses.

### Eq. (2)：mask只阻断 key/value，不阻断 query

<a id="E002"></a>
**原文定位（独立伴读，非逐字译文）：** p.5 E002 · Eq. (2)

$$
\operatorname{Attn}(Q,K,V)=\operatorname{softmax}\left(\frac{QK^\top}{\sqrt d}+\mathbf{1}b^\top\right)V.
$$

**中文说明：** $Q,K,V$ 是跨帧token，$M$ 是遮挡patch集合。$b_j=-\infty$ 让任何token不能读取遮挡token的内容，但遮挡token仍能作为query去读取可见token。删掉该项，车盖的颜色/纹理就会进入其他token，几何预测可能把车盖当路面；把query也删掉，则遮挡位置无法从跨帧可见信息得到深度。

**English paraphrase (not original wording):** The attention bias sets the key/value contribution of masked patches to negative infinity. Masked patches cannot contaminate other tokens, yet they may still query visible tokens from other frames and infer geometry for their locations.

**中文教学解释：** 这是一个有方向的“信息隔离”：不是把遮挡区域整块丢弃，而是禁止它向外传播伪证据，同时保留从外部可见区域向内推断的通道。

**用三个token手算Eq. (2)（示意数值）：** 令遮挡token、路面、卡车这三个key的缩放后logit都为0，因此未屏蔽时softmax权重各为$1/3$。假设它们的value依次为`[9,0]`、`[0,9]`、`[0,9]`：不屏蔽输出为$\frac{1}{3}[9,0]+\frac{1}{3}[0,9]+\frac{1}{3}[0,9]=[3,6]$。遮挡token被设为$-\infty$后，它的权重变成0，另外两项重新归一为$1/2$，输出变成$\frac{1}{2}[0,9]+\frac{1}{2}[0,9]=[0,9]$。所以被挡token的伪特征不再拉动表示；这只是对attention门控的教学计算，不是论文实测，也不证明路面和卡车token一定对应正确。

**English paraphrase (not original wording):** In an illustrative three-token calculation, all scaled logits are zero, so the unmasked attention weights are one third each. With the stated values, the output is `[3, 6]`. Setting the occluder key's bias to negative infinity removes its weight and renormalizes the road and truck weights to one half each, producing `[0, 9]`. This isolates the effect of the attention gate; it is not a paper-reported measurement and does not verify the cross-frame matches.

**中文教学解释：** 这个门控只改变信息可达性：它没有造出一条新射线，也没增加帧数。query保留意味着遮挡位置仍可从别处取证；若mask误把真实物体也盖住，它会隔绝有用证据。

### Eq. (3)：clean-input teacher只在训练时提供几何目标

<a id="E003"></a>
**原文定位（独立伴读，非逐字译文）：** p.6 E003 · Eq. (3)

$$
\mathcal L_{geo}=\|\log D-\log\hat D\|_1+\|\Pi-\hat\Pi\|_1.
$$

**中文说明：** 式 (3) 是几何蒸馏损失：$D,\Pi$ 是遮挡输入学生网络的深度和相机预测，$\hat D,\hat\Pi$ 来自对应干净片段的冻结教师；对数深度项使误差按比例而非绝对米数比较。紧接着的原文另说明，动态头用AmodalDrive运动标签计算二元交叉熵，阶段总损失为 $L_{geo}+L_{dyn}$；这两项不是都印在式 (3) 中。教师和干净片段只在训练时提供监督，推理时没有它们。

**English paraphrase (not original wording):** Equation (3) contains the geometric distillation loss for depth and camera prediction. The following prose separately specifies a binary cross-entropy loss for the dynamic head and states that the stage objective is their sum. The frozen clean-input teacher is available during training, not inference.

**中文教学解释：** 这是第一阶段训练目标：干净片段经过冻结的DGGT teacher，产生深度和相机监督；学生接收带遮挡帧并预测同类输出。推理时没有teacher或clean frame。动态头的motion BCE另外用AmodalDrive运动标签监督。教师在新域或动态物体上若有偏差，学生可能照样学进来；它修的是训练监督接口，不是测出从未出现的表面。

<a id="F003"></a><a id="C003"></a>

![AGT architecture](assets/pipeline_v10.png)

**原文定位：** p.5 Figure 3 · 架构图；流程图局部逐步带读

**图注中文独立释义：** AGT先用遮挡token屏蔽和clean-input teacher恢复几何，再按跨帧可观测性重建有证据的外观，最后对始终未观测区域生成补全并写回Gaussian场景。

**English paraphrase of figure caption:** AGT first recovers geometry using occluder-token masking and a clean-input teacher, then reconstructs appearance where cross-frame evidence exists, and finally generates and writes back completion only for regions never observed.

**逐区读图：** 左侧橙色输入帧和mask进入聚合器；紫色Masked Global Attention只禁止遮挡token作为key/value被读取，仍允许它作为query从别帧取证。下方clean frames送入冻结teacher，深度/相机预测作为训练目标。中间observability map把mask内像素分成“别帧看过”和“所有帧没看过”。右侧Observed Appearance用训练帧/留出帧的clean target只监督前者；Generative Completion才填后一类，并只调Gaussian颜色与opacity。图支持这个分阶段数据流，但图示本身不能证明各阶段在真实视频上都获得几何真值。

**English paraphrase (not original wording):** The input frames and occluder mask feed the aggregator. Masked global attention prevents occluder tokens from being read as keys or values while allowing them to query visible evidence in other frames. A frozen clean-input teacher provides geometry targets during training. The observability map separates occluded pixels that another frame has revealed from pixels never seen in any input. Appearance loss supervises the former; generative completion fills the latter and optimizes only Gaussian color and opacity. The diagram documents this staged design, not ground-truth recovery of every hidden surface.

**中文教学解释：** 按图中的数字顺序读比按模型模块名背更重要：第1步保证三维位置不过早写错；第2步判断某个被挡点有没有跨帧真证据；第3步只对确实见过的内容施加外观损失；第4步承认剩余区域没有观测，只能用生成先验提出候选。若第1步位姿错误，错误会沿投影进入第2步，进而在第3步把错像素当成监督；所以后续阶段并不会自动修复前面几何错配。

## 5. 可观测性传播与 observed appearance

<a id="sec-observability"></a>
<a id="S005"></a>
**原文定位（独立伴读，非逐字译文）：** p.6 S005

**中文独立释义：** 被遮挡目标像素分为两类：另一帧真实看到的场景点，以及所有输入帧都没有看到的场景点。AGT只在前一类上训练外观重建，把后一类留给生成补全。

**English paraphrase (not original wording):** Occluded target pixels are split into points that another input frame truly observes and points that no input frame observes. Appearance reconstruction is supervised only on the first set; the second set is deferred to generative completion.

<a id="F004"></a><a id="C004"></a>

![Observability propagation across frames](assets/observability.png)

**原文定位：** p.6 Figure 4 · 可观测性传播示意

**图注中文独立释义：** 上帧绿色点被直接看到；下一帧同一点被遮挡，但由于它曾在上帧出现，仍属于已观测区域。红色点在任何输入帧中都没有出现，因此留给生成补全。

**English paraphrase of figure caption:** The green point is visible in the upper frame. It is occluded in the next frame but remains observed because it appeared earlier. Red points unseen in every input frame are left for generative completion.

**读图：** 先看上帧绿点和相机射线，再沿虚线定位到下帧同一三维点。下帧中黄色不是当前帧可见，而是“另一个输入帧曾经看见”；红色才表示所有输入都缺观测。图解释的是监督资格，不是像素颜色传播或hidden geometry推断。

### Eq. (4)：observability不是二维mask

<a id="E004"></a>
**原文定位（独立伴读，非逐字译文）：** p.6 E004 · Eq. (4)

$$
\mathcal{U}_{t}=\{p\in M\mid\text{no frame }t^{\prime}\neq t\text{ observes }p\},\qquad
\mathcal{S}_{t}=\Omega\setminus\mathcal{U}_{t}.
$$

**中文说明：** $U_t$ 是所有帧都没观测的像素；$S_t$ 是其余区域，包括本帧直接可见和跨帧可见区域。关键是“scene point”而不是“pixel location”：必须用深度和相机把像素抬到3D，再投影到其他帧，并通过遮挡mask和深度一致性检查。

**English paraphrase (not original wording):** The unobserved set contains pixels inside the occluder whose corresponding 3D point is not seen by any other input frame. The observed set is the complement in the image domain.

**中文教学解释：** 如果只用mask，那么所有车盖下的像素都被当成未知，会错过跨帧已经显露的道路；如果不做传播，则外观网络会在有真实证据的地方被迫“猜”。

### Eq. (5)：外观损失只在 S 上计算

<a id="E005"></a>
**原文定位（独立伴读，非逐字译文）：** p.7 E005 · Eq. (5)

$$
\mathcal L_{pho}=\mathcal L_1^{\mathcal S}+\lambda\mathcal L_{LPIPS}^{\mathcal S}.
$$

**中文说明：** 原式只定义在已观测区域 $S$ 上的光度项：$L_1$ 保留像素级颜色，$L_{LPIPS}$ 约束感知相似。论文紧接着说明，这个阶段的总损失还额外加入 $L_{sky}$（天空由sky model承载）和 $L_{life}$（寿命正则）；它们不是式 (5) 里省略号或右侧的另一项。删除 $S$ gate 后，clean target会强迫模型拟合没有观测的区域，生成误差可能污染可见内容。

**English paraphrase (not original wording):** Equation (5) defines the photometric term as L1 plus LPIPS over the observed set. The surrounding text separately states that the full stage objective also includes sky and Gaussian-lifespan terms. The observation mask prevents never-observed pixels from being treated as measured appearance.

**中文教学解释：** 这是论文最值得迁移的“证据分层”机制：监督范围本身就是归纳偏置。对你的完整三维amodal任务，可以把 `measured / free-space / prior-generated / unknown` 四类来源写进训练标签，而不是只用一个binary occlusion mask。

## 6. 生成补全与写回 Gaussian scene

<a id="sec-generation"></a>
<a id="S006"></a>
**原文定位（独立伴读，非逐字译文）：** p.7 S006

**中文独立释义：** 对于U区域，AGT在第一输入视角渲染空洞R1，用FLUX.1 Fill依据U1 mask完成图像，再仅优化Gaussian的颜色和opacity把补全写回场景。因为相机向前移动，后续帧仍未见的区域是第一帧未知区域的子集。

**English paraphrase (not original wording):** For the never-observed set, AGT renders a hole at the first input view, fills it with FLUX.1 Fill, and writes the result back by optimizing Gaussian colors and opacities. The authors exploit the forward motion of the camera so later never-observed regions are contained in the first-frame unknown area.

### Eq. (9)：深度一致性阈值

<a id="E006"></a>
**原文定位（独立伴读，非逐字译文）：** p.20 E006 · Eq. (9)

$$
\frac{|z'-D_{t'}(p')|}{z'}<0.05.
$$

**中文说明：** `z'`是从源帧投影到目标帧的点深度，`D_{t'}(p')`是目标帧预测深度。0.05是相对误差阈值；无有效深度直接算未观测。阈值不是新的传感器信息，只是把几何预测转成可见性判定的程序规则。

**English paraphrase (not original wording):** A reprojected point is accepted as visible in another frame only when its relative depth disagreement is below 0.05; missing depth is treated as unobserved.

**中文教学解释：** 这一步很容易被误读成“模型知道真实背面”。实际上它只知道某个点是否和另一帧的深度表面一致。对复杂遮挡和薄结构，阈值会在对应误差与漏检之间折中。

### Eq. (10)：生成图只在一处直接拟合，其余帧要保持

<a id="E007"></a>
**原文定位（独立伴读，非逐字译文）：** p.21 E007 · Eq. (10)

$$
\mathcal L_{opt}=\frac1T\left[\mathcal L_1(R'_1,\hat C_1)+0.2\mathcal L_{LPIPS}(R'_1,\hat C_1)+\sum_{t=2}^{T}\mathcal L_1^{\mathcal S_t}(R'_t,R_t)\right].
$$

**中文说明：** 第一视角对齐扩散完成图 $ \hat C_1 $；后续帧在 $S_t$ 上用 preservation term 保持原有可观测内容。作者在实现中固定几何，只优化颜色和opacity，再重新估计运动。这个约束避免“补一个洞”时把已正确重建的道路和车辆一起改坏。

**English paraphrase (not original wording):** The first view is matched to the diffusion-completed image, while later views are constrained to preserve their previously reconstructed observed content. Geometry is frozen during this write-back stage.

**中文教学解释：** 生成是“写入表示”的后处理，不是把扩散图当新的真实传感器。最危险的错配是：后续新视角出现真实证据时，系统没有机制自动推翻已经写入的先验。

<a id="equation-index"></a>
## 公式索引

下表按读本顺序编号；“原式”一列保留论文中的式号，避免把本读本锚点和论文公式编号混为一谈。

| 原式 | 页码 | 类型 | 变量与行为 | 去掉/错用后的退化 |
|---|---:|---|---|---|
| Eq. (1) | 4 | 数据分解优化 | $I_t$是输入帧，$B_t(\mathcal G)$是潜在场景渲染，固定图像坐标的$\alpha,O$表示相机附着层；联合降低重建残差 | 低视差会把场景吸进遮挡层；不做质量筛选会造错监督 |
| Eq. (2) | 5 | 推理中的注意力约束 | $Q,K,V$跨帧token；mask只令遮挡key/value权重为零，query仍能读可见token | 不屏蔽会让伪纹理污染；把query也删掉会失去跨帧恢复入口 |
| Eq. (3) | 6 | 第一阶段训练损失 | clean-input teacher预测$\hat D,\hat\Pi$，学生拟合深度/相机；动态头另用BCE | 无teacher时学生可能从遮挡图自拟合；teacher错会将错蒸馏进去 |
| Eq. (4) | 6 | 可观测性定义 | $U_t$是目标帧mask内、其他输入帧均未见的像素；$S_t=\Omega\setminus U_t$ | 只用二维mask会错丢别帧已见证据；错深度/位姿会错分层 |
| Eq. (5) | 7 | 第二阶段光度损失 | 原式仅在$S$上组合$L_1$与LPIPS；段落另说明阶段总损失还加$L_{sky}$和$L_{life}$ | 去掉$S$门控会把未观测像素当作测量；把相邻总损失误并入原式会造成来源不准 |
| Eq. (9) | 20 | 推理时可见性判定阈值 | 投影深度与目标帧深度的相对差小于0.05才接受同点可见 | 阈值太宽会误配前景/背景，太严会漏掉真实对应 |
| Eq. (10) | 21 | 每场景补全后的拟合目标 | 第一视角拟合扩散图；其他视角仅在$S_t$上保持原render | 没有保持项会连已正确内容一起改；不能把拟合项当隐藏面真值监督 |

**Eq. (9)再跟算一次（示意值）：** 投影到下一帧的点深度$z'=12.00$ m，目标图该像素$D_{t'}(p')=11.98$ m，则相对差$0.02/12.00=0.00167$，小于0.05。若目标像素在遮挡mask内或没有有效深度，即使数值接近也不满足可见条件。阈值只决定接受哪条几何证据，不会改善深度本身。

**English paraphrase (not original wording):** Equation (9) accepts a reprojected point only when the target-frame depth differs by less than five percent relative to the projected depth. In the illustrative example, a 12.00 m point compared with 11.98 m gives a relative difference of about 0.00167. The point must also land inside the image, outside the occluder mask, and have valid depth. This rule audits a correspondence; it does not create a new measurement.

**中文教学解释：** 这里的优化目标不是新增训练损失，而是每个场景补全后的 test-time fitting。第一项让首帧render贴合扩散候选图，第二项较轻地匹配感知特征；后续帧只在已观测区域保持之前的render。论文把Gaussian几何冻结，只更新颜色和opacity，所以这些迭代能调外观，却没有为隐藏面新增几何测量。

## 7. 实验：问题→对照→答案

<a id="sec-experiments"></a>
<a id="S007"></a>
**原文定位（独立伴读，非逐字译文）：** p.9 S007

**中文独立释义：** 作者在Waymo AmodalDrive测试集上用四帧输入、12帧留出帧进行novel-view synthesis，分别报告full frame、observed region S、unobserved region U和深度指标；真实BDD100K/MM-AU没有clean ground truth，只做定性比较。

**English paraphrase (not original wording):** The main evaluation uses four obstructed frames and twelve held-out frames on the Waymo split, reporting full-frame, observed-region, unobserved-region, and depth metrics. Real BDD100K and MM-AU clips have no clean ground truth and are evaluated qualitatively only.

### Table 1 的可核对结论

| 方法 | Full PSNR | Observed PSNR | Unobserved PSNR | AbsRel |
|---|---:|---:|---:|---:|
| DGGT | 18.52 | 20.05 | 13.63 | 0.177 |
| AGT w/o completion | 21.87 | 22.65 | 19.52 | 0.122 |
| AGT | 22.46 | 22.65 | 22.90 | 0.114 |

**读表：** `AGT w/o completion → AGT`主要改变U区域（19.52→22.90 PSNR），而observed PSNR保持22.65，支持“生成补全只填洞、不应损伤已观测内容”的局部结论。它不能证明U区域的几何是真实例，因为U区域的评测仍以合成clean frame的图像相似度为主。

**关键消融：observability传播到底贡献什么？** 论文Table 9让其他配置相同，只换外观监督区域：full-frame监督在$S/U$区域PSNR为22.46/22.39；把分割mask直接当observability是22.63/21.36；跨帧传播的AGT为22.65/22.90。最清楚的差异在$U$：只用当前mask会把“别帧已经看到”的目标像素也留给生成/缺监督，跨帧传播后U区PSNR提高1.54 dB，而S区变化很小。它支持“划分监督区域很重要”的结论，不证明所有$U$区几何正确，因为这里仍用合成clean frames评测像素相似度。

**预算与公平性边界：** 四帧输入的基础几何网络用teacher监督训练；几何stage训练1,400步，appearance stage训练3,600步。部署补全还调用FLUX.1 Fill（50步采样；LoRA另训2,500步）并对每个场景做300步Adam，只优化Gaussian颜色/opacity。于是“前向重建器”不代表端到端零优化；与只跑一次前向的基线比较质量时，额外扩散和逐场景优化的时延/显存必须另算。作者给出的主要量化NVS指标不等于同墙钟预算的比较。

作者还比较了 LaMa/FLUX.1 Fill 先逐帧inpaint再交给DGGT。该对照的问题是：如果只把遮挡图像先补平，是否足以恢复跨帧几何？论文报告AGT在大多数指标上仍优于两种 inpaint-then-reconstruct 管线，说明“几何先验、可观测性传播和生成写回”不能简单替换成逐帧图像修补。

<a id="F005"></a><a id="C005"></a>

![AGT qualitative comparison](assets/ours.png)

**原文定位：** p.9 Figure 5 · 图与图注已核原页

**图注中文独立释义：** 上方是AmodalDrive合成片段，下方是没有clean ground truth的真实行车视频。与几种基线相比，AGT画面中的道路连续性更好。

**English paraphrase of figure caption:** The upper rows show synthetic AmodalDrive clips; the lower rows show real dashcam videos without clean ground truth. AGT produces visually more continuous roads than the displayed baselines.

  
**读图：** 先比较普通方法在车盖下方留下的颜色团或结构断裂，再看AGT的道路连续性。图支持视觉伪影差异，但没有独立深度扫描，不能证明隐藏三维形状逐点正确。

## 8. 迁移到你的三条主线：能做什么、不能做什么

<a id="sec-transfer"></a>
### 8.1 二维完整mask/隐藏外观

可以迁移“observability propagation”的思想：输入多帧RGB和实例mask，先通过光流/深度/相机把同一实例点对齐；只在至少一帧真实看见的像素上训练外观和边界，所有帧都未见区域输出 `prior` 标记和多候选，而不是单一真值。监督可用真实无遮挡帧，额外记录 visible/hidden 分层指标。不能直接照搬Gaussian completion，因为Gaussian表示和车载前向运动假设不是二维mask的必要结构。

### 8.2 可见三维重建

这是最直接的复用方向：把遮挡token从key/value读路径中屏蔽，保留query跨帧取证；先蒸馏深度/相机，再传播可观测性，最后做appearance。必要条件是多帧身份对应、相机运动和可校准深度；最危险错配是把动态物体的短时遮挡误当静态世界。

### 8.3 完整三维amodal

只能作为**证据分层框架**，不能声称直接恢复真实背面。目标输入应变为“被遮挡RGB-D+相机+可见surface+free-space rays+对象身份候选”。输出至少四层：`measured surface`、`free-space constraint`、`cross-view observed`、`generated prior`。生成补全只能在第四层工作；独立扫描、后续新视角或多传感器才可把第四层升级为验证后的表面。

**最强反例：** 两辆车的前脸和所有输入帧都相同，一辆有贯穿式后保险杠，另一辆没有。AGT的观测传播和扩散模型都无法从同样的证据唯一判断后者。若系统给出单一完整网格，正确的标记应是“一个先验候选”，不是“真实恢复”。

## 9. 深层诊断卡

- **表面症状：** 遮挡视频重建出现车盖、反光、模糊洞或道路断裂。
- **第一层根因：** 普通模型把相机附着遮挡token当成场景证据，且对所有clean target像素施加同样外观监督。
- **第二层根因：** 真实可观测性是结构相关、跨视角的；二维mask不能区分“另一帧看到”与“所有帧都没看到”，未知区域又存在多解。
- **方法作用点：** masked attention修复信息流；teacher distillation修复几何监督；observability propagation修复监督范围；diffusion completion填入先验假设。
- **隐含前提：** 相机/深度足够准、对象身份可对应、前向运动保证U1覆盖后续U、训练合成遮挡接近真实遮挡。
- **失败触发器：** 动态物体形变、薄结构、深度错配、mask漏标、后续新证据与已写入生成冲突。
- **迁移必要条件：** 证据来源分层、跨帧对应审计、独立隐藏表面验证、可见与未知指标分开。
- **反证实验：** 同一可见前表面、不同隐藏拓扑的对象对；在没有新视角时比较模型是否错误地给出过高置信度。
- **证据边界：** 论文的定量结果证明合成驾驶视频上的NVS和深度指标改善；真实视频无GT，完整实例背面真实性和三维amodal唯一性未被证明。

<a id="sec-ideas"></a>
## 10. 三条未运行的后续 idea

### Idea A：把观测来源标签写进三维amodal训练

**方法：** 在Gaussian/occupancy token上显式附加 `measured / free-space / cross-view / prior / unknown` 来源标签；几何损失只作用于measured和可验证free-space，先验区域用多候选一致性而非单一L1。  
**假设：** 来源分层能减少生成先验反向污染可见表面。  
**最小实验：** 同一遮挡渲染、参数量和训练步数，对比原AGT式全场监督、二元mask监督和五类来源监督；报告visible depth、hidden scan error、候选覆盖率、置信度校准。  
**阳性/阴性/无信号：** visible不降且hidden scan改善为阳性；只提高PSNR不提高扫描为阴性；若候选支持集已漏真则无信号。  
**状态：** 未运行，不宣称已验证。

### Idea B：反事实检查“生成写回能否被新证据推翻”

**方法：** 先用四帧生成隐藏区域，再加入第五帧真实显露表面；比较允许回滚、只加权、不回滚三种策略。  
**假设：** 如果生成先验被当成硬几何，新增证据会在visible/hidden交界处留下不可修复冲突。  
**最小实验：** 统一候选数、采样步数和优化预算，按冲突面积、显露表面误差、回滚次数评估。  
**状态：** 未运行；这是对系统约束的反事实诊断。

### Idea C：把observability propagation扩展到非刚性对象

**方法：** 由几何点对应改为对象坐标/scene flow对应；同一布料点在另一帧显露时才升级为observed，否则保持unknown。  
**假设：** 对应正确时可减少“所有遮挡都生成”的面积；对应错误时会把运动误差传播到隐藏结构。  
**最小实验：** 真实/模拟布料或行人多帧，固定帧数与算力，对比二维mask、刚性深度传播和scene-flow传播，分可见、跨帧可见、永未可见报告。  
**状态：** 未运行，不能把运动场预测当静态完整形状证据。

## 11. 术语表

| Term | 直觉 | 在流程中的作用 | 删除后的行为 | 最易失败场景 |
|---|---|---|---|---|
| amodal reconstruction | 看不全仍要描述完整对象/场景 | 区分观测部分与补全部分 | 普通模型把遮挡物写入场景 | 未知区多解被当单解 |
| masked attention | 让伪证据不能向外传播 | 几何阶段的信息隔离 | 车盖纹理污染道路token | mask错或动态遮挡 |
| observability propagation | 追踪三维点是否在别帧出现 | 选择appearance监督区域 | 只用二维mask，错把跨帧证据丢掉 | 深度/位姿/身份错配 |
| teacher distillation | 用干净输入的预测当训练目标 | 修复遮挡下几何监督 | 学生直接从污染输入自拟合 | teacher跨域错误 |
| generative completion | 对没有观测的区域提出先验 | 填补U区域并写回场景 | 留下空洞 | 生成幻觉、后续证据冲突 |

## 12. 证据说明

本读本的论文事实来自 arXiv v1 HTML/PDF、作者公开代码README和inference.py；作者代码和权重入口已核到，但本地没有运行模型，也没有启动GPU。图表中的论文数字保留原表分母与区域定义；教学数字明确标为示意。未运行的迁移与实验均是研究假设。
