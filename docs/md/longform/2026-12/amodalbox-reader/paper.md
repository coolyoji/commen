# AmodalBox: 可见点稀少时，怎样推断物体完整包围盒

**作者：** In-Jae Lee、Namtae Kim、Robert Exley、Kwonyoung Ryu、Jaesik Park<br>
**阅读版本：** arXiv v1；最早公开日期 **2026-11-07**；本次阅读日期 **2026-12-16**<br>
**会议线索：** 论文首页标注 CoRL 2026；确切会议论文上线日期未独立核实。<br>
**PDF：** [arXiv 2611.10821v1](https://arxiv.org/pdf/2611.10821v1) · [作者项目页](https://oliver0922.github.io/AmodalBox/) · [代码仓库](https://github.com/oliver0922/AmodalBox)

**来源、范围与许可**

**本读本怎么写：** 论文发布为 CC BY 4.0。这里是逐段对应的独立英文释义与中文释义，加上另外标出的中文教学解释；不是论文全文翻译，也不把释义伪装成作者原句。图像裁剪保留原页、图号与图注线索。涉及作者实验时写“论文报告”；涉及教学数字、迁移方案和复现实验时写“示意”或“研究假设”。

**覆盖范围：** 摘要、引言、相关工作、方法、主实验、消融与鲁棒性、局限、附录中的小目标/稀疏点、运行成本、跨视角关联和可见度评测。正文保留本读本用到的关键公式和表格数值；没有重印完整参考文献或未讨论的全部附录材料。

**提取核验：** PDF 有可选文本，共19页；下载件与独立校验件 SHA-256 相同：`d8527325eed4025b58534b6ca9533650c1c32331673a58226ed82bbb0fc6bd75`。所有页面均已渲染抽查，未发现缺页或扫描页；表格数值在PDF页面图像上复核。未运行作者代码或实验。项目页可访问，但仓库说明代码、权重和标注流水线尚待发布，所以不能声称实现已复现。

### 原文页码导航

[p.1–3：问题](#guide-start) · [p.4：流程](#guide-pipeline) · [p.5–6：几何公式](#guide-formulas) · [p.7–8：实验](#guide-experiments) · [p.9、17–19：结果与局限](#guide-evidence)。其余参考文献及附录请在[原PDF](https://arxiv.org/pdf/2611.10821v1)查看；读本没有把未展开页伪装成全文对照。

### 公式索引

[式(1)–(3)：实例与生成资产](#E001) · [式(4)–(6)：图像匹配提升为三维对应](#E002) · [式(7)：带约束的几何对齐](#E003) · [式(8)：静态跨帧聚合](#E004) · [式(9)–(11)：动态物体固定尺度传播](#E005)

<!-- teaching-guide:start -->

<a id="guide-start"></a>

## 先说清楚：这篇和你的任务有什么关系

<a id="S001"></a>

**Source:** p.1–2，摘要与引言

**English:** AmodalBox uses images to create a complete 3D asset, then aligns that asset to sparse LiDAR observations and outputs a 3D bounding box. The hidden extent helps when visible points alone do not constrain the box, but the evaluated output is a box annotation, not a verified complete surface reconstruction.

**中文：** AmodalBox先从图像生成一个完整三维资产，再把它与稀疏LiDAR观测对齐，并输出三维包围盒。隐藏范围能在可见点不足以确定包围盒时提供帮助；但论文实际评估的是包围盒标注，不是经过验证的完整表面重建。

**中文教学解释：** 它与你的研究有“结构联系”，不是“任务等价”。共同点是：真实观测只覆盖物体一部分，需要借先验推断缺失的整体范围。差别是：Am﻿odalBox用生成资产帮助放准盒子；如果你的目标是恢复椅子背面、车底或被遮挡的网格，它并没有证明那些面是真实的。因此可迁移的是“可见证据如何锚定先验、跨模态对应如何把先验放到正确位置”，不是直接把它的包围盒当成三维amodal形状答案。

<a id="S002"></a>

**Source:** p.1–3，摘要、引言与相关工作

**English:** The paper targets automated open-vocabulary 3D box annotation. Sparse or occluded LiDAR can make visible-only fitting miss objects or truncate their extent; a generated object prior supplies a candidate full extent, while camera-to-render correspondences and LiDAR provide alignment evidence.

**中文：** 论文要解决开放词汇三维包围盒的自动标注。稀疏或被遮挡的LiDAR会使仅依赖可见点的拟合漏掉物体或截短其范围；生成的物体先验提供候选完整范围，真实相机图像与渲染图像的对应关系、以及LiDAR点则提供对齐证据。

**本文的任务对应表：**

| 你的目标 | 可借鉴程度 | 边界 |
|---|---|---|
| 二维完整 mask / 隐藏外观 | 间接 | 论文没有预测隐藏像素或完整 mask；仅可借“可见证据锚定候选”的思路。 |
| 可见三维重建 | 有限 | LiDAR点被当作几何锚点来对齐先验；输出不是逐点重建精度的主张。 |
| 完整三维 amodal | 方法结构相关、结果不直接 | 生成先验可扩展外接范围；论文没有以完整表面或隐藏部位真值验证生成几何。 |

<a id="guide-problem"></a>

## 论文要修的错误，不只是“点少”

<a id="S003"></a>

**Source:** p.2–3，§1–2

**English:** Visible LiDAR points constrain only the sampled surface. When the rear or side of an object is hidden, a box fitted to those points may be too small or shifted. More temporal smoothing cannot recover extent that is never represented in the observation, and a detector trained on such boxes receives systematically truncated targets.

**中文：** 可见LiDAR点只约束被采样到的表面。物体后部或侧面被挡住时，按这些点拟合的盒子可能过小或偏移。单纯增加时间平滑，无法补回观测中从未表示出来的范围；用这类盒子训练检测器，还会让它反复接收被截短的目标标注。

**中文教学解释：** 根因分两层。第一层是可观测性：被遮挡部分不产生LiDAR返回，直接拟合只看到“点云到哪里”。第二层是训练目标：把可见点的包围范围当成物体完整范围，等于让标注系统把缺失的后半截监督成不存在。论文选择生成一个完整候选形状，再用相机-渲染对应和点云来找位置。

<a id="S004"></a>

**Source:** p.3，§2.3–§3.1

**English:** The prior-work distinction is not simply “generative versus non-generative.” Earlier methods use templates, category priors, lifted proposals, or box refinement. AmodalBox specifically turns image-to-asset correspondences into 3D–3D correspondences by sampling rendered depth only at pixels backed by real LiDAR points, then estimates the asset-to-world transform.

**中文：** 相关工作的区别不只是“生成式还是非生成式”。此前方法使用模板、类别先验、二维候选提升或包围盒细化。AmodalBox的具体做法，是只在有真实LiDAR点支撑的像素处采样渲染深度，把图像到资产的对应转换成三维到三维对应，再估计资产到世界坐标的变换。

<a id="guide-pipeline"></a>

## 先看全流程图，再看每一步为何存在

<a id="S005"></a>

**Source:** p.4，Fig. 2；p.4–6，§3

**English:** The pipeline runs from synchronized images and LiDAR to instance and motion cues, then to one canonical 3D asset per track, image-space matching, motion-aware 3D alignment, and finally a box fitted around the aligned asset. The stages separate object identity, shape prior, coordinate alignment, and box construction.

**中文：** 流程从时间同步的图像和LiDAR开始，先得到实例与运动线索，再为每条轨迹生成一个规范坐标系中的三维资产，随后做图像空间匹配、运动感知三维对齐，最后围绕对齐后的资产生成包围盒。这些阶段分别处理实例身份、形状先验、坐标对齐和包围盒构造。

<a id="F002"></a>
![论文 Fig. 2：从同步观测到 amodal 资产对齐与 3D box 的流程](assets/F002.png)

<a id="C002"></a>
**English caption paraphrase:** Fig. 2, p.4. The pipeline uses synchronized images and LiDAR to detect instances and motion, generates an amodal 3D asset, aligns it through image-level matching, and fits a 3D bounding box around the aligned asset.

**中文图注释义：** Fig. 2，p.4。流程从同步图像和LiDAR中提取实例及运动线索，生成amodal三维资产，再通过图像匹配完成对齐，最后围绕对齐后的资产拟合三维包围盒。

**Reading note:** 先看左侧“双传感器输入”，它们不是同一种证据：RGB提供纹理和轮廓，LiDAR提供有尺度的稀疏三维点。中间的生成资产只给候选形状；右侧真实点与渲染点的对应才负责定位它。图示能解释模块顺序，但不能证明中间生成的隐藏表面是真值。

### 用一辆被遮住车尾的车走完整 pipeline

<a id="S006"></a>

**Source:** p.4–6，Fig. 2–3 与式(1)–(11)；以下车辆只是教学输入，不是作者实验样例

**English:** Start with a synchronized camera frame and LiDAR scan in which another vehicle hides part of a car. A detector and tracker assign a class, mask, and instance identity; calibration associates points with the image mask. One anchor image generates a canonical asset. The asset is rendered, image matching maps LiDAR-supported pixels to asset pixels, rendered depth lifts those matches into 3D, and a robust constrained transform aligns the asset. Static tracks pool observations across frames; dynamic tracks keep the anchor scale and update pose. The final box encloses the aligned asset.

**中文：** 输入一帧相机图像和一帧同步LiDAR，其中另一辆车遮住目标车一部分。检测器和跟踪器给出类别、mask与实例身份；传感器标定把LiDAR点关联到图像mask。系统从一张锚点图像生成规范坐标资产。随后渲染该资产，用图像匹配把有LiDAR支撑的像素映射到资产像素，用渲染深度把对应关系提升到三维，再用带约束的鲁棒变换对齐资产。静态轨迹跨帧合并观测；动态轨迹固定锚点尺度、逐帧更新位姿。最后围绕对齐资产取包围盒。

**逐步追踪变量怎么变：**

1. `RGB + LiDAR → instance mask / track ID / motion state`：检测器和分割器给类别、图像框、mask、轨迹ID。它回答“哪些像素/点属于哪个实例”，不恢复隐藏几何。mask串到邻车上时，错误点云会从此被当成目标车。
2. `anchor image + mask → canonical asset`：只选mask面积最大的锚点帧，调用图像到三维模型得到3D Gaussian资产，以Gaussian中心作amodal点集。它补的是候选几何，不是新的传感器测量；锚点选错、反光或形状先验不符，会把错误写入后续匹配。
3. `real image ↔ rendered view → 2D warp`：在真实图与候选资产渲染图之间算稠密对应。但论文不会把全部图像匹配都抬到三维，只采样投影后确有LiDAR点的像素，减少无真实几何支撑的匹配。
4. `2D correspondence + rendered depth → 3D–3D pairs`：真实侧保留LiDAR三维坐标；资产侧从匹配到的渲染像素读取深度，再反投影到资产三维点。错误匹配会成为错误几何约束，所以之后用鲁棒一致估计而非无筛选最小二乘。
5. `3D–3D pairs → scale + yaw + translation`：道路物体假定近似地面直立，只估尺度、偏航角和三维平移，共5自由度。LO-RANSAC提出并筛选一致对应，限制无关自由度降低稀疏点下的歧义；若物体倾倒或可自由转动，yaw-only先验会错。
6. `motion state → temporal strategy`：静态物体用多帧对齐到同一锚点坐标并累积更多匹配；动态物体不能直接把各帧点云堆在一起，所以只在锚点估尺度，后续固定尺度、更新偏航和平移，抑制跨帧尺寸抖动。
7. `aligned asset → enclosing box`：包围盒覆盖资产范围。它的完整性继承于生成资产：盒子放得稳，不表示资产内表面正确。

<a id="F003"></a>
![论文 Fig. 3：锚点匹配、静态跨帧聚合和动态尺度传播](assets/F003.png)

<a id="C003"></a>
**English caption paraphrase:** Fig. 3, p.5. Panel A builds 3D correspondences from an anchor frame. Panel B pools aligned observations for a static instance. Panel C estimates scale at the anchor and propagates it while updating the pose of a dynamic instance.

**中文图注释义：** Fig. 3，p.5。A从锚点帧建立三维对应；B把静态实例的观测对齐后合并；C只在锚点估计动态实例的尺度，之后固定尺度并更新位姿。

**Reading note:** 先看A中的 `real image → dense matching → LiDAR-supported pixels → rendered depth`；再比较B和C：静态分支增加跨帧点数，动态分支不融合移动轨迹的空间点，而是固定尺度、只更新位姿。图显示计算流向，不能独立证明motion state分类正确。

<a id="guide-formulas"></a>

## 公式：把像素线索变成可以估计的几何关系

<a id="S007"></a>

**Source:** p.4，式(1)–(3)，§3.1–3.2

**English:** Equations (1) and (2) define the detected instance cues and the LiDAR points assigned to each mask. Equation (3) generates one canonical 3D Gaussian asset from an anchor image and mask. These are pipeline definitions, not trainable losses introduced by this paper.

**中文：** 式(1)和式(2)分别定义检测得到的实例线索，以及分配到每个mask的LiDAR点。式(3)用锚点图像和mask生成一个规范坐标系中的3D Gaussian资产。这些是流程定义，不是本文新增的可训练损失。

<a id="E001"></a>
**Source:** p.4 · Eq. (1)–(3)

$$
\begin{aligned}
\mathcal{S}_{t}^{n}&=h(f(I_{t}^{n},\mathcal{T})),\\
\mathbb{P}_{t}^{n}&=\{\mathcal{P}_{t}^{n,k}\}_{k=1}^{K_{t}^{n}},\\
\mathcal{G}^{k}&=\psi(I_{anchor,k},M_{anchor,k}).
\end{aligned}
$$

**中文说明：** $I$是第$t$帧、第$n$个相机的图像；$f,h$是开放词汇检测和实例分割/跟踪模块；$\mathcal T$是文本查询；$\mathcal{S}$含框、类别、mask与轨迹ID。$\mathcal P^{n,k}_t$是属于第$k$个实例的LiDAR点集。$\psi$把锚点图像及其mask映射为资产$\mathcal G^k$。式(1)–(3)没有给出遮挡区域的独立监督，生成出的后侧结构仍是先验猜测。

<a id="S008"></a>

**Source:** p.5，式(4)–(6)，§3.2

**English:** A dense 2D matcher maps a real pixel to a rendered-asset pixel. AmodalBox samples that map only at projected LiDAR points, reads rendered depth there, and unprojects the match to an asset-space 3D point. This makes a cross-modal correspondence pair; it does not turn every RGB match into measured 3D geometry.

**中文：** 稠密二维匹配器把真实图像像素映射到资产渲染像素。AmodalBox只在投影后的LiDAR点位置采样这张映射表，读取该处渲染深度，再把匹配结果反投影为资产坐标中的三维点。由此得到跨模态对应点对；它没有把每个RGB匹配都变成实测三维几何。

<a id="E002"></a>
**Source:** p.5 · Eq. (4)–(6)

$$
\begin{aligned}
W_t&=\Phi(I_t,I_{render}),\\
u_t^{render}&=W_t(u_t^{real}),\\
u_{t,j}^{real}&=\pi_t(\mathbf x_j),\\
u_{t,j}^{render}&=W_t(u_{t,j}^{real}),\\
d_{t,j}^{render}&=D_{render}(u_{t,j}^{render}),\\
\mathbf p_{t,j}^{amodal}
&=\Pi_{render}^{-1}(u_{t,j}^{render},d_{t,j}^{render}).
\end{aligned}
$$

**中文说明：** $\Phi$输出二维warp $W_t$；$\pi_t$把真实LiDAR点$\mathbf x_j$投影到相机像素；在warp后的渲染位置读取深度$D_{render}$；$\Pi^{-1}_{render}$用渲染相机几何反投影。一个配对由“真实点云点”和“生成资产渲染点”组成。若图像匹配跨到相似邻车，后续三维拟合会把邻车几何解释成目标车，因此对应可靠性是核心失效开关。

<!-- nearby-lesson:start -->

<a id="lesson-lifting"></a>

### 式(4)–(6)逐点算：像素对应为什么还不是三维对应

**English:** For an illustrative pinhole camera, let $f_x=f_y=100$ pixels and $(c_x,c_y)=(100,100)$ pixels. Put a real LiDAR point at $(1,0.5,5)$ metres in the real camera frame. It projects to $(120,110)$ pixels. Suppose the matcher maps that pixel to $(140,120)$ in an asset rendering whose depth is 4 canonical units. With the same intrinsics and an identity render-camera pose for this example, unprojection gives the asset point $(1.6,0.8,4)$ in canonical units. The real point is measured; the asset point and its depth come from the generated prior.

**中文：** 用一个教学针孔相机，设$f_x=f_y=100$像素，主点$(c_x,c_y)=(100,100)$像素。真实LiDAR点在真实相机坐标中为$(1,0.5,5)$米，投影到$(120,110)$像素。假设匹配器把它对应到资产渲染图的$(140,120)$，该处渲染深度是4个规范坐标单位。本例假设渲染相机内参相同、位姿为单位变换，反投影得到资产点$(1.6,0.8,4)$，单位是规范坐标单位。真实点来自测量；资产点及其深度来自生成先验。

**中文教学解释：先把坐标和单位放好。** 真实相机采用$X$向右、$Y$向下、$Z$向前的约定，深度指光轴方向的$Z$，不是到相机中心的欧氏距离。为避免一开始就混入外参，本例把LiDAR点预先转换到了真实相机坐标，并让资产局部坐标恰好等于渲染相机坐标。真实流程不能省略这两侧的外参；不同坐标中的三元组不能直接相减。这里的规范单位尚未标定为米，因此不能把下面的4与真实深度5相减，声称物体位置差1米。

1. **把真实三维点压到真实图像。** 横坐标为$100\times1/5+100=120$，纵坐标为$100\times0.5/5+100=110$，所以$u^{real}=(120,110)$。除以$Z$是透视投影：同样大小的物体越远，成像越小。这一步只在图像上查出真实点出现在哪里，原来的LiDAR三维坐标仍然保留。
2. **在这个位置查询对应，而不是复制坐标。** 教学假设$W_t(120,110)=(140,120)$。这里的20像素和10像素变化是跨图像的对应位移，既不是物体运动，也不是三维平移。两个相机/视图不同，所以同一个物体部位不必出现在相同像素。
3. **从渲染图读取深度。** 教学假设$D_{render}(140,120)=4$。渲染深度回答“这个候选资产表面沿渲染光轴有多远”，没有增加一次真实传感器观测。若读到无效深度或背景，就不能构造有效点对；论文在形成对应集合前会丢弃无效投影、warp采样和深度。
4. **把资产像素拉回资产三维。** 先去主点、再除焦距，得到射线横向比值$(140-100)/100=0.4$与$(120-100)/100=0.2$；再乘深度4，得到$X=1.6$、$Y=0.8$、$Z=4$。因此最终点对是“资产点$(1.6,0.8,4)$ ↔ 实测点$(1,0.5,5)$”，分别保留各自坐标和单位，交给式(7)估尺度、偏航及平移。

![原创教学图：从实测点到真实像素，再到资产像素和规范三维点；所有数值均为假设](assets/TEACH-lifting.png)

**English caption paraphrase:** Independent teaching illustration, based on the operations in E002 and Fig. 3A. Teal identifies measured LiDAR evidence; rust identifies the generated asset. All numbers are invented for the calculation and are not author results. Arrows show an operation or assumed correspondence, not a measured motion.

**中文图注释义：** 根据E002与Fig. 3A中的操作独立绘制的教学图。青绿色表示真实LiDAR证据，赭色表示生成资产。数字均为演算假设，不是作者实验；箭头表示运算或假设对应，不代表测得的运动。

**带着图回看：** 沿箭头依次检查三件事：第一步保留了哪个真实点；中间像素对应是否真的指向同一物体部位；最后深度来自传感器还是生成资产。资产侧深度即使数值精确，也只能精确地表示“这个候选模型”的表面。一个点对只提供局部约束，不足以唯一确定完整5自由度变换；需要足够数量、空间分布和一致性都可靠的对应。

**删项与失败诊断：** 不读渲染深度，只能得到一条资产相机射线，沿射线有无限多个三维点；不保留LiDAR，只剩图像外观相似性，米制位置与尺度缺少实测锚点。即使两者都有，若$W_t$指向相似邻车，系统仍会产生数值完整却语义错误的点对。RANSAC可排斥不一致的少量错配，但当大部分错配共同支持同一辆邻车时，它也可能稳定地得到错误答案。下面的式(7)拟合不能自动验证被遮挡背面。

<!-- nearby-lesson:end -->

### 一个可手算的对齐例子

<a id="lesson-alignment"></a>

**中文教学示意，不是论文实验：** 为只看懂式(7)，把水平地面上的位置简化为二维$(x,z)$，暂不考虑竖直坐标。规定偏航旋转为$R_{90}(x,z)=(-z,x)$。候选资产的两个地面点是$p_1=(1,0)$、$p_2=(0,1)$。假设真实LiDAR对应点是$q_1=(10,7)$、$q_2=(8,5)$。

式(7)是$q \approx sR_\theta p+t$。尝试$s=2$、$\theta=90^\circ$、$t=(10,5)$：

- 从$p_1=(1,0)$开始：旋转后为$(0,1)$，乘尺度2后为$(0,2)$，再加平移$(10,5)$，得到$q_1=(10,7)$。
- 从$p_2=(0,1)$开始：旋转后为$(-1,0)$，乘尺度2后为$(-2,0)$，再加相同平移，得到$q_2=(8,5)$。

两点误差都为0，所以这个变换能解释这组教学对应。若第三个点来自错误的邻车，LO-RANSAC应倾向选择能被更多一致点支持的假设，而不是让一个错点把整个资产拖过去。真实系统还要用三维点、渲染深度和大量匹配；这个小例子只解释尺度、旋转、平移怎样改变坐标。

<a id="S009"></a>

**Source:** p.6，式(7)，§3.2

**English:** The alignment is constrained to a positive scale, a yaw rotation, and a 3D translation. LO-RANSAC uses a yaw-constrained closed-form solver to propose transforms and reject inconsistent correspondences. The constraint reduces degrees of freedom, but it also assumes that objects are approximately upright and that the correspondences span enough geometry.

**中文：** 对齐只估正尺度、偏航旋转和三维平移。LO-RANSAC通过带偏航约束的闭式求解器提出变换，并剔除不一致对应。限制自由度能减轻稀疏观测下的歧义，但也假设物体近似直立、对应点覆盖了足够几何结构。

<a id="E003"></a>
**Source:** p.6 · Eq. (7)

$$
\begin{aligned}
\mathbf{p}^{partial}_{t,j}
&\approx sR_{yaw}(\theta)\mathbf{p}^{amodal}_{t,j}+\mathbf{t},\\
&s>0,\quad \mathbf t\in\mathbb R^3.
\end{aligned}
$$

**中文说明：** $\mathbf p^{amodal}$是资产局部坐标点，$\mathbf p^{partial}$是世界坐标中的真实LiDAR点；$s$把规范资产缩放到米制尺度，$R_{yaw}$只绕竖直轴转，$\mathbf t$把资产放到世界位置。这个式子只对齐被匹配到的部分；没有匹配到的背面不会因为矩阵乘法而变成观测。

<a id="S010"></a>

**Source:** p.6，式(8)–(11)，Fig. 3

**English:** Static objects can pool correspondences after ego-motion compensation. Dynamic objects cannot safely pool their moving points in one world position; the method estimates metric scale at one anchor and keeps it fixed while estimating later yaw and translation. This is a consistency strategy, not a new temporal shape measurement.

**中文：** 静态物体可以在补偿自车运动后合并多帧对应。动态物体的移动点不能安全地堆在同一个世界位置；方法在一帧锚点估计米制尺度，后续保持尺度不变，只估偏航角和平移。这是时间一致性策略，不是新的时序形状测量。

<a id="E004"></a>
**Source:** p.6 · Eq. (8)

$$
\mathcal C^{agg}_{a}=\bigcup_{t\in\mathcal N_a}
\{(\mathbf p^{amodal}_{t,j},E_{t\to a}\mathbf p^{partial}_{t,j})\}_{j=1}^{L_t}.
$$

**中文说明：** $E_{t\to a}$把第$t$帧真实点变换到锚点坐标。这个聚合只适用于静态实例且依赖正确的自车位姿和跨帧身份；身份切换会把别的车的点也并进来，增加的“数据量”反而会强化错误。

<a id="E005"></a>
**Source:** p.6 · Eq. (9)–(11)

![论文p.6原式(9)–(11)及相邻定义；可放大核对符号](assets/equations/E005.png)

**等价排版，先给长残差取名字：**

$$
\begin{aligned}
\mathbf r_{a,j}(s,\theta,\mathbf t)
&=\mathbf p^{partial}_{a,j}\\
&\quad-\bigl(sR_{yaw}(\theta)\mathbf p^{amodal}_{a,j}\\
&\qquad+\mathbf t\bigr).
\end{aligned}
$$

$\mathbf r_{\tau,j}$把帧号$a$换成$\tau$。这是“真实三维点减去变换后的资产点”，仍是三维向量。此处的$r$只是本读本为小屏阅读新增的缩写，原式符号与完整表达见上图。

$$
\begin{aligned}
(s^\star,\theta_a^\star,\mathbf t_a^\star)
&=\arg\min_{s>0,\theta,\mathbf t}\\
&\quad\sum_{j=1}^{L_a}\rho\!\left(\|\mathbf r_{a,j}(s,\theta,\mathbf t)\|_2\right)\\
&\quad+\lambda(s-s_0)^2.
\end{aligned}
$$

**式(10)的同一缩写排版：**

$$
\begin{aligned}
(\theta_\tau,\mathbf t_\tau)
&=\arg\min_{\theta,\mathbf t}\\
&\quad\sum_{j=1}^{L_\tau}\rho\!\left(\|\mathbf r_{\tau,j}(s^\star,\theta,\mathbf t)\|_2\right).
\end{aligned}
$$

**原式(11)，按加法项分行：**

$$
\begin{aligned}
\mathbf p^{partial}_{\tau,j}
&\approx s^\star R_{yaw}(\theta_\tau)\mathbf p^{amodal}_{\tau,j}\\
&\quad+\mathbf t_\tau.
\end{aligned}
$$

**中文说明：** 式(9)在锚点同时拟合尺度、偏航与平移，并以$(s-s_0)^2$惩罚尺度偏离类别尺度先验；$\rho$是由RANSAC内点规则诱导的鲁棒惩罚，这一定义来自p.6原文，不能自行指定成Huber或普通平方误差。式(10)后续帧把$s^\star$固定，只更新角度和平移；式(11)把所估参数代回坐标关系。这里是推理阶段的几何拟合，不是反向传播更新检测器的训练损失。

<!-- nearby-lesson:start -->

<a id="lesson-scale-propagation"></a>

### 式(9)–(11)逐帧算：固定了什么，又把什么错误带到了下一帧

**English:** Continue the earlier ground-plane example with canonical asset points $p_1=(1,0)$ and $p_2=(0,1)$. At the anchor, the measured pair is $q_{a,1}=(10,7)$ and $q_{a,2}=(8,5)$ metres. The distance ratio gives scale 2 metres per canonical unit; yaw $90^\circ$ and translation $(10,5)$ metres fit both points. Assume the scale prior is also 2 and that both correct matches are accepted. At the next frame, measurements $(13,6)$ and $(11,8)$ metres are fitted with that same scale, yaw $0^\circ$, and translation $(11,6)$ metres. The scale stays fixed; the object's position and orientation change.

**中文：** 接着前面的地面示例，资产点为$p_1=(1,0)$与$p_2=(0,1)$。锚点实测对应是$q_{a,1}=(10,7)$与$q_{a,2}=(8,5)$米。两点距离之比给出每规范单位2米的尺度；偏航$90^\circ$、平移$(10,5)$米能同时对上两点。假设类别尺度先验也为2，且这两个正确对应均被接纳。下一帧实测点$(13,6)$与$(11,8)$米，用相同尺度、偏航$0^\circ$和平移$(11,6)$米即可拟合。固定的是尺度，物体的位置和朝向仍可变化。

**中文教学解释：这是低维演示，不是作者求解器的复现。** 只取水平地面$(x,z)$，沿用前例$R_{90}(x,z)=(-z,x)$的符号约定；不把这套符号直接当作数据集坐标。假定正确匹配、刚体、非零水平跨度，竖直位置已固定。本例用点对距离和方向理解参数，未运行LO-RANSAC，也没有给$\rho$补造解析实现。资产坐标规范单位与真实米制之间的换算由$s$承担。

1. **锚点先决定尺度。** 资产两点差$p_1-p_2=(1,-1)$，长度为$\sqrt2$规范单位；实测两点差$q_{a,1}-q_{a,2}=(2,2)$，长度为$\sqrt8$米。旋转和平移都不改变两点距离，因此$s=\sqrt8/\sqrt2=2$米/规范单位。两点方向再给出本例的$90^\circ$偏航，而$t_a=q_{a,1}-2R_{90}p_1=(10,5)$米。类别先验取$s_0=2$时，尺度项为零，正确几何与先验相容。
2. **下一帧仍有真实观测，不是把盒子原地复制。** 固定$s^\star=2$，从该帧对应估$\theta_\tau=0^\circ$、$t_\tau=(11,6)$米。于是$p_1\to(2,0)+(11,6)=(13,6)$米；$p_2\to(0,2)+(11,6)=(11,8)$米。这是式(10)估参数、式(11)应用参数；尺度锁住不代表位置和姿态锁住。
3. **删掉固定尺度会怎样。** 假设再下一帧因为部分可见或对应误差，两个被关联点的距离看起来变成$\sqrt{9.68}$米。若每帧独立估尺度，就得到$\sqrt{9.68}/\sqrt2=2.2$，相对于锚点放大10%。规范资产长度若为2单位，输出长度将从4米变为4.4米。固定尺度可阻止这一类尺寸跳变，但不能让错点变对；本帧残差可能上升，应检查对应与拒绝机制，而不是把低抖动当真值验证。
4. **锚点错了会怎样。** 反过来，若初始尺度误估为1.8，并固定传播，2单位长的候选资产始终只有3.6米，真实教学长度是4米，沿轨迹持续偏小0.4米。偏航和平移保留两点距离，不能把$1.8\sqrt2$变成$2\sqrt2$。即使把质心对齐到下一帧的$(12,7)$，两个预测点也只是$(12.9,6.1)$和$(11.1,7.9)$米；相对正确实测点各差$\sqrt{0.02}\approx0.141$米。这是给定姿态/质心的残差演示，不是对原鲁棒目标最优解的宣称。

![原创教学图：尺度在锚点估一次，后续更新位姿；锚点尺度偏差会持续传播](assets/TEACH-scale-propagation.png)

**English caption paraphrase:** Independent teaching illustration for E005. The first two rows use scale 2; the counterexample fixes an erroneous scale of 1.8. Positions, units, and all numerical values are hypothetical. The diagram distinguishes temporal size stability from correct metric size; it does not report a paper experiment.

**中文图注释义：** 对应E005的独立教学图。前两行使用尺度2，反例固定错误尺度1.8；位置、单位及所有数字均为假设。图用来区分尺寸随时间稳定和米制尺寸正确，不是论文实验结果。

**这一步为什么存在、又没有解决什么：** 两层根因分别是稀疏观测改变可见点分布，以及尺度与对应误差能够互相补偿。逐帧重估尺度可能把观测变化误解释为物体变大变小；固定尺度减少这一自由度，却把“锚点尺度足够可信、目标近似刚体”变成强前提。折叠椅展开、行人姿态改变、错误track ID、锚点先验失配都可能破坏它。论文没有因此解决真实形变，也没有增加隐藏表面的新观测。

**一个可反证的目标试验（研究假设，未运行）：** 对同一批遮挡车辆轨迹，固定资产、对应、帧数与迭代预算，比较逐帧估尺度、固定锚点尺度、固定错误尺度三组。人工注入锚点尺度偏差，分别测尺寸抖动、真实尺寸误差、可见点残差和隐藏面误差。抖动变小但尺寸/隐藏面仍错，是“稳定地错”的阴性证据；抖动与真实误差都下降才支持目标迁移；若每帧都充分可见而各组无差异，则测试没有触及稀疏观测前提。该设计只借机制，不把box稳定性偷换成完整三维amodal正确性。

<!-- nearby-lesson:end -->

**手算尺度正则的作用（简化示意）：** 假设几何点只支持一个一维尺度目标$s=2.3$，并用简化残差$4(s-2.3)^2$；类别先验$s_0=2.0$、$\lambda=1$。最小化$4(s-2.3)^2+(s-2)^2$，求导得$8(s-2.3)+2(s-2)=0$，所以$s=2.24$。删掉先验项后最优为2.30。示意说明它把极端尺度拉回安全区；它不会凭空判断2.0或2.3哪个是真值。论文表4(b)也显示，$\lambda=0$的mAP略高但超大体积尾部增加；过强先验$\lambda=10$会损伤mAP，因此先验更像异常尺度保险，而非主要准确性来源。

<a id="guide-experiments"></a>

## 实验到底回答了什么

<a id="S011"></a>

**Source:** p.6–8，§4.1–4.3，Tables 1–5；结果均为论文报告，未在本机复现

**English:** For detector evaluation, the authors train on automated annotations and evaluate against human-labeled validation data. For direct annotation comparisons, they also test 50 sampled nuScenes training scenes against human labels. The two protocols answer different questions and their scores should not be pooled.

**中文：** 检测器评估中，作者用自动标注训练，再在人类标注的验证集上评估；直接标注比较则另取50个nuScenes训练场景对照人类标签。这两个协议回答不同问题，分数不能混在一起解读。

| 原文对象 | 论文报告的比较 | 可以支持什么 | 不能单独证明什么 |
|---|---|---|---|
| Table 1，nuScenes验证集 | AmodalBox：mAP 42.8、NDS 37.6；OV-SCAN†：28.7、31.4，mAP差14.1。†按图注为去掉语义对齐头的训练版本。 | 这套自动标注训练出的检测器在作者协议下优于该基线。 | 不等价于隐藏表面恢复准确率；模型、标注噪声和协议共同影响检测结果。 |
| Table 2，WOD | Vehicle在IoU 0.5：AmodalBox 82.94 AP，对OpenBox 70.49，差12.45；行人/骑行者的结果并非所有阈值都占优。 | 类别结构和稀疏程度会改变迁移收益。 | 不能概括成所有类别、所有IoU阈值都更好。 |
| Table 4(a)，50个nuScenes训练场景 | LiDAR-only 3.57/5.76 mAP/NDS；加入3D资产与匹配24.62/26.30；再加入motion-aware 31.40/31.13。 | 资产几何和匹配贡献最大；运动感知策略另有增益。 | 不是验证集检测结果，也不是完整形状指标；这是一组抽样训练场景上的直接标注对比。 |
| Table 4(b) | ICP替代dense matching：mAP 21.80；默认dense matching：31.40。$\lambda=0$时mAP 31.99但超大体积比例由0.05%升至0.72%；$\lambda=10$时mAP降至29.77。 | 图像匹配避开部分几何局部极小；尺度先验主要抑制极端盒子。 | 一项消融的变化不代表所有数据分布都如此。 |
| Table 5(a) | 删半 amodal geometry：mAP 19.3；同类资产替换：21.2；仅外观扁平：24.8；各向异性形变30%：29.0；无损坏31.4。 | 缺失几何对下游比一些外观变化更致命；几何错可能不被外观匹配筛掉。 | 这些人工损坏不是完整的真实域外分布。 |

<a id="T004-005"></a>
![论文 Table 4–5：模块增量、匹配替换与错误传播](assets/T004-005.png)

<a id="C004-005"></a>
**English caption paraphrase:** Tables 4–5, p.8. Table 4 adds modules incrementally and compares correspondence and scale-prior choices. Table 5 perturbs generated assets or motion labels to test how these errors affect annotation.

**中文图注释义：** 表4–5，p.8。表4逐步加入模块，并比较对应关系和尺度先验的选择；表5对生成资产或运动标签施加扰动，观察这些错误如何影响标注结果。

**Reading note:** Fig. 4 本身是跨数据集的定性可视化；真正支持组件归因的是旁边p.8的Table 4–5。读消融时要看清实际开关：第(1)行只有partial LiDAR；第(2)加入3D资产生成与matching；第(3)再加motion-aware。不要把“完整系统比基线好”误写成“每个组件都独立解决了隐藏形状”。

<a id="S012"></a>

**Source:** p.7–9，§4.2–4.4；附录p.16、p.18–19

**English:** The sparse-object result is uneven. The paper reports that 79% of nuScenes ground-truth pedestrians have at most 15 LiDAR points; recall is poor in that bin but rises to about 96–99% at 16 or more points. A density-conditioned fallback skips amodal alignment for very sparse pedestrians and raises pedestrian AP from 46.7 to 62.0 in the reported three-class comparison.

**中文：** 稀疏小目标上的结果并不均匀。论文报告nuScenes真值行人中79%至多只有15个LiDAR点；在这个区间召回较弱，而点数达到16个或更多时召回约为96–99%。密度条件回退会对极稀疏行人跳过amodal对齐；在论文报告的三类比较中，行人AP从46.7升到62.0。

**中文教学解释：** 这是重要反例：遇到真实点数太少时，方法承认对应证据不足，回退到较保守的可见点盒子，而不是假装生成先验总能救场。对你的研究可借“证据质量不足时拒绝写成完整恢复”，但需注意这个回退盒子又会低估完整范围，任务目标不同。

<a id="guide-evidence"></a>

## 图像证据、生成先验和标注结果不要混成一种“真值”

<a id="S013"></a>

**Source:** p.9、p.17–19，Fig. 4–6、Table 11、§5与附录

**English:** Qualitative boxes show agreement examples, while the failure analysis separates reflection-induced false detections, incorrect static/dynamic classification, and adverse-weather matching errors. The visibility-conditioned detector plot is evidence about downstream detection across image-visibility bins; it is not direct measurement of hidden-surface accuracy.

**中文：** 定性包围盒展示了若干一致样例；失败分析则分别指出玻璃反射导致的误检、静动态分类错误，以及恶劣天气下的匹配错误。按图像可见度分组的检测器曲线，只能说明下游检测在不同图像可见度区间的表现，不是隐藏表面准确率的直接测量。

![论文 Fig. 4：nuScenes与WOD上的人工/自动框可视化对照](assets/F004.png)

<a id="F004"></a>
<a id="C004"></a>
**English caption paraphrase:** Fig. 4, p.9. Red boxes are human annotations, blue boxes are automated annotations, and colored points are points from the aligned amodal asset, shown on nuScenes and WOD scenes.

**中文图注释义：** Fig. 4，p.9。红框表示人工标注，蓝框表示自动标注，彩色点表示对齐后的amodal资产点；图中展示nuScenes和WOD场景。

**Reading note:** 左侧先比较俯视点云中的红框与蓝框，再看右侧WOD局部放大框；颜色接近只能表明这些示例中的盒子位置和范围相似。它是作者选出的定性样例，没有给出随机抽样比例，也不能代替逐对象几何评测。

![论文 Fig. 5：反光、运动状态误判与恶劣天气匹配失败](assets/F005.png)

<a id="F005"></a>
<a id="C005"></a>
**English caption paraphrase:** Fig. 5, p.18. The three rows show representative failures caused by a reflected vehicle detected as an object, an incorrect object-motion estimate, and image matching under adverse weather. Red boxes are human annotations; blue boxes are AmodalBox outputs.

**中文图注释义：** Fig. 5，p.18。三行分别展示玻璃反射车辆被误检、物体运动状态估计错误、以及恶劣天气下图像匹配失败。红框是人工标注，蓝框是AmodalBox输出。

**Reading note:** 先看(A)图像中反射车像，再看右侧稀疏点和盒子仍可能让它通过对齐；(B)对应错误motion state，使移动实例被当静态聚合；(C)在天气噪声下出现跨物体对应。三类失败分别触发检测、时空身份、跨模态匹配链。图示是作者选出的代表案例，不是各失败类别频率的统计。

<a id="T011"></a>
![论文 Table 11：按距离与LiDAR点数分组的验证集检测结果](assets/T011.png)

<a id="C011"></a>
**English caption paraphrase:** Table 11, p.18. The validation boxes are divided by distance and by class-specific LiDAR-point-count percentiles. Zero-LiDAR-point boxes are excluded; the table reports mAP and NDS within each subset.

**中文图注释义：** 表11，p.18。验证集包围盒先按距离分组，再按各类别内部的LiDAR点数百分位分成Low、Mid、High；零LiDAR点的框被排除，表中分别报告各子集的mAP与NDS。

**如何读这张表：** 每个距离段下的Low/Mid/High是类别内相对点数分位，不是所有类别共用的固定点数阈值。例：0–10 m、Low这一格的mAP为7.37，OV-SCAN为2.18；但这是“有人类真值框且框内至少有一个LiDAR点”的样本子集。表中没有列出每格样本数，所以不能据此估计置信区间，也不能推断完全没有LiDAR返回的实例表现。

<a id="F006"></a>
![论文 Fig. 6：按nuScenes官方图像可见度分组的mAP](assets/F006.png)

<a id="C006"></a>
**English caption paraphrase:** Fig. 6, p.19. Detection mAP is grouped by the official nuScenes camera-visibility bins: 0–40%, 40–60%, 60–80%, and 80–100% visible object area.

**中文图注释义：** Fig. 6，p.19。检测mAP按nuScenes官方图像可见比例分组：0–40%、40–60%、60–80%和80–100%。

**Reading note:** 横轴是官方图像可见比例0–40%、40–60%、60–80%、80–100%，纵轴是mAP；红色AmodalBox各组高于蓝色OV-SCAN，低可见组差距存在但绝对分数也低。该结果支持“在这些图像可见度分组中，下游检测相对更好”，不证明每辆遮挡车都恢复了正确隐藏三维形状，也不能单独排除训练数据/类别差异。

<a id="S014"></a>

**Source:** p.17，Table 9；p.9，§4.1与附录A.6

**English:** Annotation takes about 50 hours on the nuScenes training split and 156 hours on WOD using four NVIDIA B200 GPUs. Asset generation is once per track, while matching, alignment, and box fitting are track-frame operations; asset generation is therefore amortized, but full annotation remains computationally expensive.

**中文：** 在4张NVIDIA B200 GPU上，nuScenes训练拆分的标注约需50小时，WOD约需156小时。资产生成按轨迹只运行一次，而匹配、对齐和包围盒拟合按轨迹帧运行；因此资产生成成本可摊销，但整套标注仍然昂贵。

<a id="T009"></a>
![论文 Table 9：按阶段统计的自动标注运行时间](assets/T009.png)

<a id="C009"></a>
**English caption paraphrase:** Table 9, p.17. Runtime is reported by stage and execution unit for the full nuScenes and WOD training splits using four NVIDIA B200 GPUs.

**中文图注释义：** 表9，p.17。表格按处理阶段和运行粒度统计完整nuScenes及WOD训练拆分的耗时，硬件为4张NVIDIA B200 GPU。

**边界：** 这不是单张卡、单个对象或你本地数据的成本承诺。泛读五篇不下载PDF；本精读PDF已下载。代码目前尚待作者发布，因此没有尝试复现，也没有启动GPU。

<a id="guide-causality"></a>

## 根因链和最危险的错配

<a id="S015"></a>

**Source:** p.4–9，§3–5；以下是基于论文流程的因果解释

| 模块 | 输入证据 → 中间表示 → 训练信号/约束 → 推理行为 → 目标结果 | 失效触发器 |
|---|---|---|
| 实例提取 | RGB文本查询 → box/mask/track → 预训练VFM输出，无本文新loss → 把LiDAR分到实例 → 形成实例点云 | 反射误检、mask越界、跨相机ID关联错。 |
| amodal资产 | 锚点RGB+mask → canonical Gaussian中心 → 图像到三维生成模型先验，无本文新训练监督 → 给稀疏可见点提供候选全形 → 估完整外接范围 | 先验幻觉、形状类别不符、薄/可变形物体。 |
| 图像—资产匹配 | RGB与渲染图 + LiDAR投影点 → 2D warp/深度lift/3D对应 → 图像特征相似性与真实LiDAR锚点，不是所有像素都给几何监督 → LO-RANSAC筛出变换 → 将候选资产放入米制世界坐标 | 重复纹理、遮挡边界、天气、错深度、错误相机标定。 |
| 时间处理 | 静/动态状态 + 跨帧对应 → 静态聚合或动态固定scale的状态序列 → 自车位姿/类别先验/鲁棒残差约束 → 稳定盒子尺寸与位置 → 可供检测器训练的自动标注 | scene flow误分类、轨迹ID漂移、自车位姿偏差。 |

**为什么仍有不可观测多解：** 单张RGB与一小片LiDAR可能同时符合两种背面形状；论文的目标盒子主要检验外接范围，不会区分盒子内部哪种网格正确。更进一步，图像匹配验证外观对应，却可能漏掉尺度/厚度方向上的几何变形；Table 5(a)中各向异性形变仍保留一定性能，正说明匹配通过不等于几何全真。

<a id="guide-transfer"></a>

## 迁移到你的三条主线：具体方案而非模块名

### 2D 完整 mask / 隐藏外观

可借来源：先用真实可见边界/纹理定位候选，再把候选遮挡补全投影到2D；禁止把图像生成的背面颜色写作观测。具体输入是被挡住40%的椅子RGB和可见mask；候选完整mask模块产生$K$个mask，新增输出保留“可见像素证据”“补全先验”两张图层。训练可用合成遮挡的完整mask做BCE/Dice监督，真实推理不读取隐藏真值。预算固定相同候选数$K$、骨干和分辨率，比较直接生成、证据门控后生成、删除可见锚定三组。阳性：隐藏IoU提高且可见区域错误不升；阴性：轮廓更完整但真实隐藏边界错；无信号：模型原已由先验决定且证据门控不改变输出。论文自身没有此2D结果，迁移属假设。

### 可见三维重建

可借来源：只在真实深度/LiDAR支持点处建立图像到资产对应，并用鲁棒拟合把点云锚到先验。目标输入为RGB-D或多帧点云、物体mask及相机标定；插在“可见点编码→形状拟合”间；输出要区分测得表面和先验补面。监督为可见点距离/重投影误差，先验只作正则。最危险错配是把未观测合成点当可见重建精度。若移除对应过滤仍同样好，说明收益可能只来自形状先验而非跨模态锚定。

### 完整三维 amodal

**一个具体改造 pipeline（研究假设，未运行）：** 输入遮挡车辆RGB、多帧LiDAR、同步相机内外参和track ID。①沿用用户现有实例候选，保留每个可见像素/点及其帧号；②生成$K$个完整三维候选，每个面/体素携带来源标签（实测、跨视角一致、生成先验）；③只对被真实LiDAR或可信多视角命中的区域做高权重surface loss，对可见RGB轮廓做reprojection loss；④对完全未知区只用低权重先验/类别约束，不声明真实几何；⑤用多假设或拒绝阈值输出隐藏区置信范围，并在hold-out视角检验对应。输出是完整候选形状、证据分解和不确定区域，而非一个不带来源的单mesh。成本按同等候选数、训练步数、生成调用数对齐。

必要条件是跨模态标定足够准、实例身份稳定、隐藏区有完整mesh或hold-out视角评测。最强反例是两件可见投影和稀疏点完全相同、内部结构不同的物体：若系统对其中一件也给高置信“真恢复”，说明生成先验被误当成观测。

<a id="guide-tests"></a>

## 同预算最小判别实验

<a id="S016"></a>

**English:** A fair transfer test should compare direct use of the source mechanism, a target-specific evidence-aware adaptation, and removal of the mechanism under the same data, candidate count, backbone, and inference budget. Metrics must separately measure visible geometry, hidden geometry, and uncertainty calibration.

**中文：** 公平的迁移测试，应在相同数据、候选数量、骨干和推理预算下，比较直接使用源机制、面向目标的证据感知改造、以及删除该机制三组。指标必须分别衡量可见几何、隐藏几何和不确定性校准。

**计划（未运行）：** 固定同一批带完整mesh和真实遮挡的训练/校准/测试对象，按实例拆分；按遮挡比例、点数、类别、薄结构/对称性分层。A组把AmodalBox式资产对齐直接用于amodal候选；B组加入可见证据硬锚、隐藏区低权重先验和多候选不确定性；C组移除图像—资产匹配，仅做ICP或类别先验。固定骨干、K候选、生成次数、优化迭代、显存/时长预算。主指标分开报可见点Chamfer、隐藏面Chamfer/F-score、完整形状IoU/表面距离、2D完整mask IoU、置信集合覆盖与宽度；同时报告失败率和每实例分母。

- **阳性：** B组隐藏面指标和覆盖提升，且可见误差不恶化，支持来源分离与证据门控有效。
- **阴性：** box/轮廓变好、隐藏面没有改善，说明源方法解决的是外接范围而不是形状恢复。
- **无信号：** 三组差异落在按实例bootstrap区间内，或大多数测试对象没有足够可见对应；只能报告当前预算/数据下不可辨别。

## 三个可执行 idea 与诊断卡

<a id="S017"></a>

### Idea 1：检验“图像匹配通过 = 几何可信”是否成立

**假设：** 外观对应能剔除错资产，但不足以识别尺度/厚度等几何畸变。**步骤：** 对同一对象候选分别施加各向异性缩放、薄结构删除、外观保持和遮挡纹理变化；按相同RANSAC阈值测匹配通过率，再比较完整mesh误差。**最小实验：** 只需固定候选与真实RGB-D对应，记录每个对象的匹配内点、体积比和隐藏面距离。**阳性解释：** 视觉内点仍高而隐藏面误差变大，支持匹配不等于几何验证。**阴性解释：** 误差同步被拒，说明匹配对这些扰动有更强诊断力。**无信号：** 测试扰动没有覆盖模型实际失效区。**贡献/风险：** 给跨模态门控的适用边界；合成畸变可能不代表真实生成错误。与原文关系：把Table 5(a)的资产损坏分析延伸到真实形状恢复指标。

### Idea 2：反事实检查“稀疏点低于阈值时，回退是否比补全诚实”

**假设：** 对应太少时，拒绝amodal对齐可降低高置信错误，但会牺牲召回/完整度。**步骤：** 按LiDAR点数和遮挡比例分桶，对比始终补全、密度门控回退、拒绝输出三方案。**最小实验：** 同一个检测器训练预算，报告每桶实例召回、隐藏面误差、错误置信率与漏标数。**阳性解释：** 低密度桶错误补全减少且拒绝标志校准；阴性解释：**回退**只让可见框更准却令完整范围偏小；无信号解释：阈值区间样本不足。**贡献/风险：** 明确把“拒绝”和“恢复”分开；阈值可能过拟合当前点云传感器。与原文关系：延伸附录A.5对≤15点行人的回退策略，但目标改为完整形状质量。

### Idea 3：完整三维amodal的证据分层重建

**假设：** 把真实观测与生成隐藏面分开记账，可减少先验被误写成真值，并让hold-out视角暴露伪补全。**步骤：** 每个表面元附来源标签；可见深度以强约束固定，prior只在未知区域低权重补面；输出多个候选和冲突图；用未参与拟合的真实视角评估。**最小实验：** 固定模型与候选K，比较直接prior拟合、证据分层、多候选且无来源门控三组。**阳性解释：** 隐藏面误差/校准改善而可见面不退；阴性解释：**形状更保守但覆盖不足**，或可见锚与prior冲突导致空洞；无信号解释：现有多视角已使隐藏区域可观测。**贡献/风险：** 面向真实几何的可审计输出；需要完整GT/额外视角，算力和标注成本增加。与原文关系：从完整资产帮助“box定位”转为完整资产每个局部都受来源约束。

### 深层诊断卡

| 字段 | 诊断 |
|---|---|
| 表面症状 | 遮挡后目标盒子截短、漂移或漏标。 |
| 第一层根因 | 可见LiDAR点只覆盖局部表面，不能直接给出完整外接范围。 |
| 第二层根因 | 标注流程把“未观测”折叠成“目标不存在”；图像生成资产又可能把先验猜测带进最终盒子。 |
| 方法作用点 | 以图像—渲染对应生成三维对应，再用鲁棒、运动感知对齐。 |
| 隐含前提 | VFM实例/track可靠；候选资产有近似正确轮廓；相机-LiDAR标定、姿态约束和运动状态可信。 |
| 失败触发器 | 玻璃反射、坏天气匹配、过少LiDAR点、错误motion state、细长/可变形/非典型物体。 |
| 迁移必要条件 | 对齐误差能由目标传感器观测约束；真实与生成表面分开；完整GT或hold-out视角可以核验。 |
| 反证实验 | 几何畸变但外观对应仍高；相同可见投影而隐藏几何不同；低点数时测置信与拒绝。 |
| 证据边界 | 论文支持自动3D box标注和下游检测提升；不支持把生成网格解释为逐面真实恢复。 |

<a id="guide-reproduction"></a>

## 一周可运行的最小复现范围

<a id="S018"></a>

**作者系统复现状态：未运行。** 代码/权重/标注pipeline尚待公开，故以下是可先实施的机制级验证计划，而非宣称已复现：

1. 第1天：准备一小组带相机-LiDAR标定、完整物体GT、静/动态轨迹的对象；先审计实例mask和track关联。
2. 第2天：冻结图像生成资产与候选渲染，记录输入输出、生成失败、候选形状偏差；不启动GPU训练。
3. 第3天：实现点云像素投影、匹配采样、渲染深度反投影的单元测试，用人工构造对应检查坐标变换。
4. 第4天：比较yaw约束RANSAC、ICP、仅类别尺度先验；同一对应数/迭代上限，报告内点和失败比例。
5. 第5天：静态跨帧聚合与动态固定尺度分别测试，注入ID切换和运动误分类。
6. 第6天：报告box指标之外的visible/hidden表面距离；分遮挡、点数、类别，逐对象列出样本分母。
7. 第7天：复核阳性/阴性/无信号解释和运行时间；若依赖或权重不可用，只能称“组件机制验证”，不能称复现作者系统。

<a id="guide-conclusion"></a>

## 读完后的结论：相关，但不是可直接套用的解法

<a id="S019"></a>

**论文结论（证据支持）：** 在nuScenes、WOD及作者的自动标注/检测协议下，利用图像生成的amodal 3D资产，并通过图像匹配和LiDAR几何对齐，能够改进若干类别的自动盒子标注及下游检测；motion-aware处理和尺度约束有可测作用。对极稀疏行人、细长或形变物体效果较弱。

**对你的真实联系：** 可以把它当“遮挡下完整范围先验如何由可见几何定位”的方法来源；特别是3D对应构造、静态/动态分支、证据稀少时回退、外观匹配不等于几何正确这些机制和失败诊断。不能把它当成“完整三维amodal表面已恢复”的证据，也不能用它的mAP代替隐藏表面精度。

**新颖性/代码边界：** 论文首页列出CoRL 2026；版本来源是2026-11-07提交的arXiv v1。精读PDF版本和页数已核对，正式会议论文确切上线日期未独立确认。代码主页链接的仓库说明实现、权重和标注pipeline即将发布；本次没有本地执行代码、训练或GPU实验。

<a id="guide-glossary"></a>

## 术语表

| 术语 | 直觉解释 | 在这里的作用 | 去掉或误用会怎样 |
|---|---|---|---|
| amodal asset | 物体完整形状的候选，不限当前可见部分 | 提供可见点之外的候选空间范围 | 没有它只能贴着稀疏点做可见盒；把它当真值则会把生成错误传播到标注。 |
| canonical space | 与世界/相机无关的资产局部坐标 | 先生成，再通过变换放回道路场景 | 忽略坐标系，匹配点不能正确落到真实空间。 |
| dense warp | 图像像素之间的对应映射 | 把真实图像位置连到资产渲染视图 | 所有像素都盲目lift会引入没有测量支撑的几何。 |
| LO-RANSAC | 通过一致对应子集寻找几何变换 | 抵抗局部错误匹配 | 无鲁棒筛选时少数跨实例错误可拖动整体变换。 |
| motion-aware | 按物体是否运动选不同时间融合方式 | 静态合点，动态固定尺度并逐帧更新位姿 | 把动态点云当静态融合会导致位置/尺寸抖动或拖影。 |
| mAP / NDS | 下游检测器的平均精度/ nuScenes综合分 | 衡量自动标签用于训练后的检测效果 | 不能等价为隐藏几何、mesh或完整mask准确率。 |

### 文献与来源范围

- Lee et al., *AmodalBox: Automated 3D Bounding Box Annotation under Partial Visibility*, arXiv:2611.10821v1，首发2026-11-07；正文19页。
- 作者项目页：[AmodalBox](https://oliver0922.github.io/AmodalBox/)。
- 作者代码页：[GitHub repository](https://github.com/oliver0922/AmodalBox)，当前README称代码、预训练模型和标注流程即将发布。
- 来源映射、图表页码、公式、许可及本次截图/互动核验详见同目录 `source_map.json` 与 `translation_notes.md`。
