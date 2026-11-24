# BundleSDF: Neural 6-DoF Tracking and 3D Reconstruction of Unknown Objects｜Nature Reader

**Source format:** PDF text layer (`BundleSDF.pdf`, 30 pages)
**Reader scope:** source-grounded compact bilingual reader covering abstract, introduction, method, results, discussion, key figures/tables and equations. PDF text was extracted across all 30 pages; aligned bilingual blocks below retain the source passages needed for the daily deep read. See `translation_notes.md` for the explicit scope boundary.

[原文 PDF](https://arxiv.org/pdf/2303.14158) · [精读长文](../bundlesdf.md) · [证据索引](source_map.json) · [提取边界](translation_notes.md)

## 公式索引

- p.1–2：摘要、问题与贡献
- p.3–6：memory pool、pose graph、Neural Object Field、hybrid SDF
- p.7–8：HO3D/YCBInEOAT/BEHAVE 与消融
- [E001 · Eq. (1)](#E001)：pose-graph objective
- [E002 · Eq. (2)](#E002)：feature correspondence
- [E003 · Eq. (3)](#E003)：reprojection point-to-plane
- [E004 · Eq. (4)](#E004)：SDF unary
- [E005 · Eq. (8)](#E005)：uncertain-free-space constraint
- [E006 · Eq. (9)](#E006)：confirmed-empty-space constraint
- [E007 · Eq. (10)](#E007)：near-surface SDF approximation
- [E008 · Eq. (11)](#E008)：field training objective

## 摘要与引言

<a id="S001"></a>
**Source:** p.1 S001

**Original:** “We present a near real-time (10Hz) method for 6-DoF tracking of an unknown object from a monocular RGBD video sequence, while simultaneously performing neural 3D reconstruction of the object... Key to our method is a Neural Object Field that is learned concurrently with a pose graph optimization process... A dynamic pool of posed memory frames is automatically maintained...”

**中文:** 作者提出近实时（10 Hz）的单目 RGB-D 未知刚体 6-DoF 跟踪与神经三维重建方法。核心不是预先拥有物体 CAD，而是并行学习 Neural Object Field 与 pose graph optimization，并以动态 posed-memory-frame 池让两条过程通信。原文声称可处理大 pose 变化、部分/完全遮挡、低纹理与高光；这描述源任务的 tracking/reconstruction，不等价于已证明从未见背面真实恢复。

<a id="S002"></a>
**Source:** p.1–2 S002

**Original:** “Prior efforts often consider these two problems separately... [neural scene representations] assume known camera poses and/or ground-truth object masks... object pose estimation and tracking methods often require a textured 3D model... To overcome these limitations, ... we propose to solve these two problems jointly.”

**中文:** 相关工作常把 pose 与 reconstruction 分开：field 方法常假设已知 pose 或真值 mask；instance tracking 常预先要求带纹理的三维模型。本文在首帧 mask 与刚体假设下联合求解。这里的因果链是：pose 错会污染 fusion，污染后的 fusion 又会使后续 pose 更错；联合更新试图打断该环，而不是新增隐藏背面的观测。

<a id="S003"></a>
**Source:** p.2 S003

**Original:** “We introduce a hybrid SDF representation to deal with uncertain free space caused by ... noisy segmentation and external occlusions from interaction.”

**中文:** hybrid SDF 专门面对分割噪声与外部遮挡造成的 **uncertain free space**。对 amodal 最重要的迁移不是 SDF 名称，而是：遮挡者后的背景预测不能自动变成“已证 object exterior”。

## 方法

<a id="F001"></a>
### Fig. 2. 并行 tracking/reconstruction 闭环

**Placed near:** p.3 S004
**Source:** p.3 C001

![Fig. 2](assets/fig2-framework.png)

**Original caption:** “First, features are matched between consecutive segmented images, to obtain a coarse pose estimate... A pose graph is dynamically created from a subset of the memory pool... all the posed frames in the memory pool are used to learn a Neural Object Field... while adjusting their previously estimated poses.”

**中文图注:** 相邻分割帧先经 feature matching 得到粗 pose；从 memory pool 选子集建立 pose graph 共同更新当前/历史 pose；全部 posed memory frames 在独立 thread 拟合 Neural Object Field，field 再回写先前 pose。图并未画出 multi-modal complete-shape posterior；那是后续迁移需要另加的状态。

<a id="S004"></a>
**Source:** p.3 S004

**Original:** “Instead, we introduce a keyframe memory pool P that stores the most informative historical observations... [a new] frame is only added to P when its viewpoint ... sufficiently enrich[es] the multi-view diversity in the pool while keeping the pool compact.”

**中文:** memory pool 不是时间缓存，而是保留能增加多视角多样性的历史 observation。它针对 catastrophic forgetting 和 long-term drift；其可迁移条件是历史帧确属同一刚体。若对象身份混淆，更多 memory 只会更稳定地传播错误。

<a id="S005"></a>
**Source:** p.4 S005

**Original:** “The optimized pose corresponding to the new frame becomes its updated pose... [selected] memory frames ... are also updated ... to rectify possible errors computed earlier in the video...”

**中文:** online pose graph 会更新当前帧，也会修正部分 earlier memory poses。它将历史 state 视为可撤销 estimate；这适合被改造成 amodal candidate 的 posterior update，但只在新帧对候选有可区分测量时才应改变候选权重。

<a id="E001"></a>
**Source:** p.4 E001 · Eq. (1)

$$
L_{\mathrm{pg}}=w_sL_s(t)+\sum_{i\in V,j\in V,i\ne j}\left[w_fL_f(i,j)+w_pL_p(i,j)\right].
$$

**中文说明：** $L_f$ 与 $L_p$ 是 pairwise edges，$L_s$ 是由 field 给出的 current-frame unary term。它把“历史帧相互一致”和“当前帧靠近 object field”联合优化。

<a id="E002"></a>
**Source:** p.4 E002 · Eq. (2)

$$
L_f(i,j)=\sum_{(p_m,p_n)\in C_{i,j}}\rho\left(\left\|\xi_i^{-1}p_m-\xi_j^{-1}p_n\right\|_2\right).
$$

**中文说明：** 用 Huber loss $ho$ 惩罚 two-frame RGB-D feature correspondences 在 object coordinates 的距离。高 feature similarity 仍不保证同一实例或同一隐藏部件。

<a id="E003"></a>
**Source:** p.4 E003 · Eq. (3)

$$
L_p(i,j)=\sum_{p\in I_i}\rho\left(\left|n_i(p)\cdot\left(T_{ij}^{-1}\pi^{-1}_{D_j}(\pi_j(T_{ij}p))-p\right)\right|\right).
$$

**中文说明：** 这是 reprojective point-to-plane association。它给已观测表面多帧一致性，不能约束所有从未露出的背面。

<a id="E004"></a>
**Source:** p.4 E004 · Eq. (4)

$$
L_s(t)=\sum_{p\in I_t}\rho\left(\left|\Omega\left(\xi_t^{-1}(\pi_D^{-1}(p))\right)\right|\right).
$$

**中文说明：** 当前深度点被拉向冻结 object field 的 zero level set；初始 NOF 收敛后才使用。它使 reconstruction 帮助 tracking，但会依赖 field 不已被早期错误污染。

<a id="S006"></a>
**Source:** p.5 S006

**Original:** “We represent the object by two functions. First, the geometry function Ω: x ↦ s ... outputs a signed distance value... Second, the appearance function Φ ... outputs the color... The implicit object surface is obtained by taking the zero level set...”

**中文:** 几何函数 $Omega:xmapsto s$ 输出 SDF，appearance 函数 $Phi$ 读 geometry feature、normal 和 view direction 输出颜色，零水平集构成 surface。连续 field 可把 mesh resolution 与查询位置分开，但并没有天然表达 multiple unseen geometries。

<a id="S007"></a>
**Source:** p.5–6 S007

**Original:** “Due to the imperfect segmentation and external occlusions, we propose a hybrid signed distance model... [for] uncertain free space ... instead of fully trusting or ignoring [it], we assign a small positive value ε ... so that it can quickly adapt when a more reliable observation is available later.”

**中文:** 因为 segmentation 不完美且 interaction 带来 external occlusion，作者将 space 分区。uncertain free space 既不被完全信任也不被完全忽略，而被赋予可在以后可靠观测到来时快速调整的弱外部约束。这是论文最直接支持的 amodal 迁移点。

<a id="E005"></a>
**Source:** p.6 E005 · Eq. (8)

$$
L_u=\frac{1}{|X_u|}\sum_{x\in X_u}(\Omega(x)-\epsilon)^2.
$$

**中文说明：** $X_u$ 是 uncertain free samples。$epsilon$ 是小正 SDF 值，刻意避免将不可靠背景设为强空空间。

<a id="E006"></a>
**Source:** p.6 E006 · Eq. (9)

$$
L_e=\frac{1}{|X_e|}\sum_{x\in X_e}\left|\Omega(x)-\lambda\right|.
$$

**中文说明：** $X_e$ 是 depth reading 前的可靠 empty space。它与遮挡物后的 unknown 语义不同。

<a id="E007"></a>
**Source:** p.6 E007 · Eq. (10)

$$
L_{\mathrm{surf}}=\frac{1}{|X_{\mathrm{surf}}|}\sum_{x\in X_{\mathrm{surf}}}\left(\Omega(x)+d_x-d_D\right)^2.
$$

**中文说明：** $d_x$ 为 ray origin 到 sample 的距离，$d_D$ 为到 observed depth point 的距离。该项在 near-surface 学习 SDF sign flip 和 zero level set。

<a id="E008"></a>
**Source:** p.6 E008 · Eq. (11)

$$
L=w_uL_u+w_eL_e+w_{\mathrm{surf}}L_{\mathrm{surf}}+w_cL_c+w_{\mathrm{eik}}L_{\mathrm{eik}}.
$$

**中文说明：** overall field loss 组合 uncertainty/empty/surface/color/Eikonal。Eikonal 正则化限制 SDF gradient；它改善连续 surface，但不为 unseen part 增加 information。

## 结果、讨论与边界

<a id="F002"></a>
### Fig. 4. HO3D 定性 tracking 与 mesh 对比

**Placed near:** p.7 S008
**Source:** p.7 C002

![Fig. 4](assets/fig4-qualitative.png)

**Original caption:** “Qualitative comparison ... Due to hand occlusions, some parts of the object are never visible in the video.”

**中文图注:** 图中 hand occlusions 使一部分 object 从未可见。BundleSDF 相较 DROID-SLAM/BundleTrack 的 mesh 更完整与稳定，但视觉上更规则的背面仍不是 instance-level hidden truth 的独立证据。

<a id="T001"></a>
### Table 1. HO3D 数量结果

**Placed near:** p.7 S008
**Source:** p.7 T001

![Table 1](assets/table1-ho3d.png)

**Original caption:** “ADD and ADD-S are AUC percentage (0 to 0.1 m). Reconstruction is measured by chamfer distance.”

**中文图注:** Ours 为 ADD-S 96.52、ADD 92.62、CD 0.57 cm；BundleTrack 为 92.39、66.01、52.05 cm。指标支持该 benchmark 下 pose 与 final reconstruction 的优势，CD 不单独测 hidden posterior coverage。

<a id="S008"></a>
**Source:** p.7–8 S008

**Original:** “Our method outperforms the comparison methods by a large margin on both 6-DoF pose tracking and 3D reconstruction... [on YCBInEOAT] sets a new benchmark record on ADD-S metric and chamfer distance...”

**中文:** HO3D、YCBInEOAT 和 BEHAVE 的表 1–3 支持该论文的 tracking/reconstruction 主张；YCBInEOAT 上 BundleTrack 的 pose 接近但 reconstruction CD 较差，作者以此归因于 tracking–reconstruction co-design。此归因仍是源任务协议下的设计证据，不是对三维 amodal 的结论。

<a id="S009"></a>
**Source:** p.8 S009

**Original:** “Ours w/o memory achieves dramatically worse performance as there is no mechanism to alleviate tracking drift... Ours w/o hybrid SDF ignores the contour information and can be biased by false positive segmentation...”

**中文:** 表 4 消融表明 memory、NOF 与 hybrid SDF 都有作用。对 amodal 的可检验推断是：将 uncertain background 当 hard empty 会导致 measurement accounting 错配；但需要目标任务中按遮挡机制分层验证，不能从总 CD 直接推出。

<a id="S010"></a>
**Source:** p.8 S010 · Conclusion

**Original:** “Future work will be aimed at leveraging shape priors to reconstruct unseen parts.”

**中文:** 作者明确将 unseen parts reconstruction 留为 future work。这是关键证据边界：BundleSDF 已展示 online neural reconstruction and tracking，但没有解决 complete 3D amodal 的多解 posterior。

## 术语表

| Term | 中文 | 作用与删除后行为 |
|---|---|---|
| 6-DoF pose | 六自由度位姿 | 物体的旋转和平移；错 pose 会把所有历史测量投到错误位置。 |
| Memory pool | 关键帧记忆池 | 保留多视角历史证据；删除后 frame-to-frame drift 更难纠正。 |
| Pose graph | 位姿图优化 | 联合修正 current/historical poses；若跨实例对应错，图会稳定地错。 |
| Neural Object Field | 神经对象场 | object-centric SDF+appearance；不是完整 shape posterior。 |
| Hybrid SDF | 混合 SDF | 区分 uncertain/empty/near-surface；删掉后遮挡背景容易被写成硬空空间。 |
| Eikonal regularization | Eikonal 正则 | 约束 SDF gradient；改善 field 质量，不能提供不可见几何证据。 |

## 阅读提示：事实、解释与迁移

- **论文原文事实：** 采用 memory pool、online pose graph、NOF 与 hybrid SDF；在三套 RGB-D benchmark 上报告 pose/CD 与消融。
- **基于证据的解释：** 最可靠的机制是“历史 pose/field 可被更新”和“uncertain free space 不等于 hard empty”。
- **我们的迁移推断：** 保留 K 个完整 geometry candidates、只由有区分力的新观测重评分、对从未露出的体积输出 unknown/coverage。该推断未运行，不构成结果。
