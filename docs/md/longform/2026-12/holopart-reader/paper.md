# HoloPart｜图文双语精读

原文：Yunhan Yang等，*HoloPart: Generative 3D Part Amodal Segmentation*。首发2025-04-10；所读arXiv v1；阅读归档2026-12-14，执行2026-12-15。正式会议/期刊日期未核实。

**来源与许可**：[论文原文](https://arxiv.org/html/2504.07943v1)按[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)开放。下文重排原文并提供中文翻译，作者署名和出处保留；教学注释及版式为本读本新增，未获得作者审阅。代码MIT与论文许可分别核查。参考文献不重复排印，原PDF第9—11页可查；原文所有实质正文、补充材料段落、7式、15图和4表均有入口。

**核验与边界**：18页PDF有可选文本；全文HTML与PDF比对，公式p3—4人工看图核查。图表保留原PDF裁剪并提供就近带读；原文t范围、DiT/UNet名称、scale7/7.5、表2/3数值及表2/4缺成功率保留为未解决项。作者实验未复现，迁移全部未运行；原文强断言与我们的证据判断分开。


<a id="guide-start"></a>
## 先弄清楚：它和你的研究到底有什么关系

HoloPart直接相关的是**完整三维amodal中的“部件缺面恢复”**。把椅子外表面涂成腿、座面和靠背，只得到颜色不同的表面片；把腿从椅子里抽出来时，它与座面接合的端面可能不存在。本文试图生成那部分几何，让腿成为可独立编辑的完整部件。它的输入已经是一整个三维资产，额外给了部件表面mask，因此不能把它的成绩说成“从一张遮挡照片恢复了真实椅子”。

原文正文、七式、四表和补充材料逐段中英对照在下文。英文是CC BY 4.0论文原文，中文是对应翻译；**橙色教学说明是我们的解释，所有目标迁移都是未运行假设**。作者强断言保留在翻译里，证据限制紧接其后，不替作者补造证明。

<a id="guide-pipeline"></a>
### 用同一根椅腿走到底

【贯穿例，假设输入】一张完整三维椅子资产，左前腿部分插进座面。我们已有整体外表面网格和左前腿外露表面的mask，但没有看到腿的内部连接端。先假设mask正确，再逐步放开这个假设。

| 步骤 | 送进去什么 | 变成什么 | 这一步为什么存在 | 错误怎样往下传 |
| --- | --- | --- | --- | --- |
| 分割入口 | 整椅外表面 | 一根腿的表面片、身份 | 决定此次补的是谁；不是新几何 | 把横撑并入腿，后续会补错对象 |
| 整体分支 | 整椅点坐标、目标mask、残片query | 上下文条件$c_o$ | 同一圆弧在椅子、杯子里含义不同 | 整体资产失真或mask错，提供自洽但错误的角色 |
| 局部分支 | 归一化腿残片 | 局部条件$c_l$ | 放大细截面，减少整物体尺度造成的细节损失 | 脚尖没采到、归一化丢变换，细节或位置都错 |
| 生成 | 两个条件、随机噪声 | 完整部件潜码 | 条件不能凭空创建端面，先验学习怎样生成几何 | 先验选常见接头，可能与真实实例不同 |
| 解码 | 潜码、空间查询点 | 每点的occupancy | 潜码不是网格，需问每处在内还是在外 | 薄壁落在采样点之间会漏掉 |
| 提取 | 占据场、局部包围盒 | 三角网格 | 把连续表示变成可编辑对象 | 真面在提取盒外，潜场预测对也提不出来 |

训练时，另有完整腿真值$K$教网络“应该生成什么”；测试时没有这个真值。**整体/局部条件都是已有输入的重表示，生成先验是训练学来的猜测，两者都不是新增观测。** 若要判断接头是否真有横孔，需要后来显露的视角、断层或其他独立测量。

<a id="guide-three-tasks"></a>
### 三条研究主线分别能借什么

| 你的方向 | 可以借的机制 | 还缺什么 |
| --- | --- | --- |
| 二维完整mask / 隐藏外观 | 将多个完整三维部件候选投影，约束完整轮廓 | 要有相机、身份及几何候选；本文不生成真实隐藏颜色，不能直接称外观恢复 |
| 可见三维重建 | 同时保留局部细节和整体布局的双尺度条件 | 必须锁住已测表面，另解相机、匹配与尺度；本文资产输入不等于真实部分扫描 |
| 完整三维amodal | 表面片→完整部件，再组合 | 无可见种子的全隐藏部件如何发现、未知区多解、真拓扑和证据校准尚未解决 |

<a id="guide-evidence"></a>
### 读实验前先留住三个限制

作者的CD/IoU/F只在成功出网格的样本上算。一个方法如果最难样本全部失败，剩下均值可能很好；所以不能丢掉success，也不能将不同成功子集的均值当严格配对比较。表2和表4图注虽写success rate，实际表格没有该行。

主要补全实验和接SAMPart3D后的完整系统实验协议不同，表2的IoU .688与表4的.455不能直接相减成“分割贡献”。表3在scale3.5给.618而表2完整给.688，正文未解释协议/随机性差别；保留差异，不编造统一复现配置。

合理的封闭腿适合编辑；真实内部榫头恢复是更强结论。若两种内部榫头有完全相同外表面，当前输入没有辨别它们的信息。这种不可辨识性不是再加一层attention就能消除。


<a id="source-start"></a>
## 原文逐段与中文对应

定位：[p1](#page-1) · [p2](#page-2) · [p3](#page-3) · [p4](#page-4) · [p5](#page-5) · [p6](#page-6) · [p7](#page-7) · [p8](#page-8) · [p9](#page-9) · [p10](#page-10) · [p11](#page-11) · [p12](#page-12) · [p13](#page-13) · [p14](#page-14) · [p15](#page-15) · [p16](#page-16) · [p17](#page-17) · [p18](#page-18)

### 公式索引

[E001 · 式1](#E001) · [E002 · 式2](#E002) · [E003 · 式3](#E003) · [E004 · 式4](#E004) · [E005 · 式5](#E005) · [E006 · 式6](#E006) · [E007 · 式7](#E007)

<a id="page-1"></a>

### 原PDF p1

<a id="B001"></a>

## HoloPart：生成式三维部件非模态分割

**Original:** HoloPart: Generative 3D Part Amodal Segmentation

**中文:** HoloPart：生成式三维部件非模态分割

<a id="B002"></a>

**Source:** p.1，B002，HTML abstract1.1

**Original:** 3D part amodal segmentation—decomposing a 3D shape into complete, semantically meaningful parts, even when occluded—is a challenging but crucial task for 3D content creation and understanding. Existing 3D part segmentation methods only identify visible surface patches, limiting their utility. Inspired by 2D amodal segmentation, we introduce this novel task to the 3D domain and propose a practical, two-stage approach, addressing the key challenges of inferring occluded 3D geometry, maintaining global shape consistency, and handling diverse shapes with limited training data. First, we leverage existing 3D part segmentation to obtain initial, incomplete part segments. Second, we introduce HoloPart, a novel diffusion-based model, to complete these segments into full 3D parts. HoloPart utilizes a specialized architecture with local attention to capture fine-grained part geometry and global shape context attention to ensure overall shape consistency. We introduce new benchmarks based on the ABO and PartObjaverse-Tiny datasets and demonstrate that HoloPart significantly outperforms state-of-the-art shape completion methods. By incorporating HoloPart with existing segmentation techniques, we achieve promising results on 3D part amodal segmentation, opening new avenues for applications in geometry editing, animation, and material assignment.

**中文:** 三维部件非模态分割，即将三维形状分解为完整、语义上有意义的部件，即使部件受到遮挡，是三维内容创作与理解中一项困难而重要的任务。现有三维部件分割方法只能识别可见表面片，因此用途受限。受二维非模态分割启发，我们把这一新任务引入三维领域，并提出实用的两阶段方案，处理推断被遮挡三维几何、保持整体形状一致性，以及在训练数据有限时处理多样形状这几个关键挑战。首先，利用已有三维部件分割方法得到不完整的初始部件片段。其次，引入新的扩散模型HoloPart，将片段补成完整三维部件。HoloPart的专门架构利用局部注意力捕捉精细部件几何，利用整体形状上下文注意力保持整体一致性。我们基于ABO和PartObjaverse-Tiny建立新基准，并证明HoloPart显著优于当前先进形状补全方法。与已有分割技术结合后，我们在完整三维部件非模态分割任务上取得了有希望的结果，为几何编辑、动画和材质赋予等应用打开新方向。

<a id="F001"></a>

### 图1｜原PDF p1

![Figure 1](assets/F001.png)

<a id="B003"></a>

**Source:** p.1，B003，HTML S0.F1

**Original:** Figure 1 : Demonstration of the difference between (a) 3D part segmentation and (b) 3D part amodal segmentation. 3D part amodal segmentation decomposes the 3D shape into complete semantic parts rather than broken surface patches, facilitating various downstream applications. In this paper, we propose a solution by performing 3D part shape completion on incomplete part segments.

**中文:** 图1：(a)三维部件分割与(b)三维部件非模态分割的区别。后者把三维形状分解成完整语义部件，而不是破碎表面片，从而支持多种下游应用。本文通过对不完整分割部件进行三维部件形状补全来解决这一任务。

**教学读图（我们的解释）：** 先看(a)沿整体表面切出的彩色片，再看(b)分离后仍有体积与封闭面的部件；颜色只区分部件身份。它说明输出定义不同，不是全数据重建准确率。汽车编辑/材质应用展示可操作性，也不等于隐藏实例唯一真实。

<a id="B004"></a>

## 1 引言

**Original:** 1 Introduction

**中文:** 1 引言

<a id="B005"></a>

**Source:** p.1，B005，HTML S1.p1.1

**Original:** 3D part segmentation [ 56 , 69 , 23 , 35 , 70 , 1 , 61 ] is an active research area. Given a 3D shape represented as a polygonal mesh or point cloud, 3D part segmentation groups its elements (vertices or points) into semantic parts. This is particularly valuable for shapes produced by photogrammetry or 3D generative models [ 66 , 37 , 18 , 38 , 63 , 46 ] , which are often one-piece and difficult to deal with for downstream applications. However, part segmentation has limitations. It produces surface patches rather than “complete parts” of the 3D shape like is shown in Figure 1 (a), where the segmented parts are broken. This may suffice for perception tasks but falls short for content creation scenarios where complete part geometry is required for geometry editing, animation, and material assignment. A similar challenge has been learned in 2D for many years, through the research area of 2D amodal segmentation. Numerous previous works [ 13 , 20 , 22 , 32 , 44 , 49 , 53 , 62 , 71 ] have explored the 2D amodal segmentation task, yet there remains a lack of related research for 3D shapes.

**中文:** 三维部件分割[56,69,23,35,70,1,61]是活跃研究方向。给定多边形网格或点云表示的三维形状，它把顶点或点归入语义部件。摄影测量或三维生成模型[66,37,18,38,63,46]产生的形状通常连成一体，下游处理困难，因此分割尤其有价值。但部件分割也有局限：它产生表面片，而不是形状的“完整部件”，如图1(a)中破损的部件所示。对感知任务这可能足够，对几何编辑、动画与材质赋予等需要完整部件几何的内容制作场景却不够。二维领域已经通过非模态分割研究这一类似问题多年。许多已有工作[13,20,22,32,44,49,53,62,71]研究了二维非模态分割，但三维形状中仍缺少相关研究。

<a id="page-2"></a>

### 原PDF p2

<a id="B006"></a>

**Source:** p.1,2，B006，HTML S1.p2.1

**Original:** To address this, we introduce the task of 3D part amodal segmentation . This task aims to separate a 3D shape into its complete semantic parts, emulating how human artists model complex 3D assets. Figure 1 (b) shows the expected output of 3D part amodal segmentation, where segmented parts are complete. However, extending the concept of amodal segmentation to 3D shapes introduces significant, non-trivial complexities that cannot be directly addressed by existing 2D or 3D techniques. 3D part amodal segmentation requires: (1) Inferring Occluded Geometry : Accurately reconstructing the 3D geometry of parts that are partially or completely hidden. (2) Maintaining Global Shape Consistency : Ensuring the completed parts are geometrically and semantically consistent with the entire 3D shape. (3) Handling Diverse Shapes and Parts : Generalizing to a wide variety of object categories and part types, while leveraging a limited amount of part-specific training data.

**中文:** 为此，我们提出三维部件非模态分割任务，目标是模仿人类艺术家建模复杂三维资产的方式，把形状分离成完整语义部件。图1(b)展示其预期输出：分出的部件是完整的。但把非模态概念扩展到三维会引入现有二维或三维技术无法直接解决的、显著且非平凡的复杂性：(1)推断遮挡几何，准确重建部分或完全隐藏的部件几何；(2)保持整体形状一致性，使补全部件在几何与语义上都与整形状一致；(3)处理多样形状和部件，在部件专用训练数据有限时推广到多种物体类别和部件类型。

<a id="B007"></a>

**Source:** p.2，B007，HTML S1.p3.1

**Original:** Recognizing the inherent difficulty of end-to-end learning for this task, we propose a practical and effective two-stage approach. The first stage, part segmentation , has been widely studied, and we leverage an existing state-of-the-art method [ 61 ] to obtain initial, incomplete part segmentations (surface patches). The second stage, and the core of our contribution, is 3D part shape completion given segmentation masks . This is the most challenging aspect, requiring us to address the complexities outlined above. Previous 3D shape completion methods [ 52 , 8 , 6 ] focus on completing entire objects, often struggling with large missing regions or complex part structures. They also do not address the specific problem of completing individual parts within a larger shape while ensuring consistency with the overall structure.

**中文:** 考虑到直接端到端学习的固有困难，我们提出实用有效的两阶段方案。第一阶段部件分割已有大量研究，我们利用现有先进方法[61]得到初始不完整分割，即表面片。第二阶段，也是核心贡献，是给定分割mask进行三维部件形状补全。这是最困难的部分，需要解决上述复杂性。已有三维形状补全[52,8,6]主要补整个物体，面对大缺失区域或复杂部件常有困难；它们也不专门处理在较大形状内部补全部件、同时与整体结构保持一致的问题。

<a id="B008"></a>

**Source:** p.2，B008，HTML S1.p4.1

**Original:** We introduce HoloPart , a novel diffusion-based model specifically designed for 3D part shape completion. Given an incomplete part segment, HoloPart doesn’t just “fill in the hole”. It leverages a learned understanding of 3D shape priors to generate a complete and plausible 3D geometry, even for complex parts with significant occlusions. To achieve this, we first utilize the strong 3D generative prior learned from a large-scale dataset of general 3D shapes. We then adapt this prior to the part completion task using a curated, albeit limited, dataset of part-whole pairs, enabling effective learning despite data scarcity. Motivated by the need to balance local details and global context, HoloPart incorporates two key components: (1) a local attention design that focuses on capturing the fine-grained geometric details of the input part, and (2) a shape context-aware attention mechanism that effectively injects both local and global information to the diffusion model.

**中文:** 我们提出专门用于三维部件形状补全的新扩散模型HoloPart。给定不完整部件，它不只是“填洞”，而是利用学习到的三维形状先验，生成完整合理的几何，即使部件复杂且存在大面积遮挡。为此，我们先利用大规模一般三维形状数据学到的强生成先验，再用经过筛选、但规模有限的部件—整体配对数据把先验适配到部件补全，从而在数据稀缺时仍能学习。为兼顾局部细节和整体上下文，模型包含两个关键组件：(1)聚焦输入部件精细几何的局部注意力；(2)向扩散模型有效注入局部和整体信息的形状上下文感知注意力。

<a id="B009"></a>

**Source:** p.2，B009，HTML S1.p5.1

**Original:** To facilitate future research, we propose evaluation benchmarks on the ABO [ 9 ] and PartObjaverse-Tiny [ 61 ] datasets. Extensive experiments demonstrate that HoloPart significantly outperforms existing shape completion approaches. Furthermore, by chaining HoloPart with off-the-shelf 3D part segmentation, we achieve superior results on the full 3D part amodal segmentation task.

**中文:** 为支持后续研究，我们在ABO[9]和PartObjaverse-Tiny[61]上提出评测基准。大量实验表明HoloPart显著优于已有形状补全方案。把它接在现成三维部件分割器后，还能在完整三维部件非模态分割任务上取得更好结果。

<a id="B010"></a>

**Source:** p.2，B010，HTML S1.p6.1

**Original:** In summary, we make the following contributions:

**中文:** 总之，本文有以下贡献：

<a id="B011"></a>

**Source:** p.2，B011，HTML S1.I1.i1.p1.1

**Original:** We formally introduce the task of 3D part amodal segmentation, which separates a 3D shape into multiple semantic parts with complete geometry. This is a critical yet unexplored problem in 3D shape understanding, and provide two new benchmarks (based on ABO and PartObjaverse-Tiny) to facilitate research in this area.

**中文:** 正式提出三维部件非模态分割，把三维形状分离为具有完整几何的多个语义部件。这是三维形状理解中重要但尚未充分探索的问题。我们基于ABO与PartObjaverse-Tiny提供两个新基准，以促进研究。

<a id="B012"></a>

**Source:** p.2，B012，HTML S1.I1.i2.p1.1

**Original:** We propose HoloPart, a novel diffusion-based model for 3D part shape completion. HoloPart features a dual attention mechanism (local attention for fine-grained details and context-aware attention for overall consistency) and leverages a learned 3D generative prior to overcome limitations imposed by scarce training data.

**中文:** 提出三维部件形状补全扩散模型HoloPart，具有双注意力机制：局部注意力捕捉精细细节，上下文注意力保持整体一致；并利用已学习的三维生成先验克服训练数据稀缺。

<a id="B013"></a>

**Source:** p.2，B013，HTML S1.I1.i3.p1.1

**Original:** We demonstrate that HoloPart significantly outperforms existing shape completion methods on the challenging part completion subtask and achieves superior results when integrated with existing segmentation techniques for the full 3D part amodal segmentation task, showcasing its practical applicability and potential for various downstream applications.

**中文:** 证明HoloPart在困难的部件补全子任务上显著优于已有补全方法；与已有分割技术结合时，在完整三维部件非模态分割任务上也有更好结果，展示其实用性与多种下游潜力。

<a id="B014"></a>

## 2 相关工作

**Original:** 2 Related Work

**中文:** 2 相关工作

<a id="B015"></a>

**Source:** p.2,3，B015，HTML S2.p1.1

**Original:** 3D Part Segmentation. 3D Part Segmentation seeks to decompose 3D objects into meaningful, semantic parts, a long-standing challenge in 3D computer vision. Earlier studies [ 47 , 48 , 31 , 67 , 50 ] largely focused on developing network architectures optimized to learn rich 3D representations. These methods generally rely on fully supervised training, which requires extensive, labor-intensive 3D part annotations. Constrained by the limited scale and diversity of available 3D part datasets [ 41 , 3 ] , these approaches often face challenges in open-world scenarios. To enable open-world 3D part segmentation, recent methods [ 35 , 58 , 23 , 69 , 1 , 56 , 57 , 60 , 61 , 34 ] leverage 2D foundation models such as SAM [ 25 ] , GLIP [ 28 ] and CLIP [ 51 ] . These approaches first segment 2D renderings of 3D objects and then develop methods to project these 2D masks onto 3D surfaces. However, due to occlusions, these methods can only segment the visible surface areas of 3D objects, resulting in incomplete segmentations that are challenging to directly apply in downstream tasks. In this work, we advance 3D part segmentation by introducing 3D part amodal segmentation, enabling the completion of segmented parts beyond visible surfaces.

**中文:** 三维部件分割。它旨在把三维物体分解为有意义的语义部件，是三维视觉中的长期挑战。早期研究[47,48,31,67,50]主要设计学习丰富三维表示的网络架构，通常依赖充分监督，需要劳动密集的部件标注。已有三维部件数据集[41,3]规模与多样性有限，使方法在开放世界常遇困难。近期方法[35,58,23,69,1,56,57,60,61,34]利用SAM[25]、GLIP[28]、CLIP[51]等二维基础模型：先分割三维物体的二维渲染，再将二维mask投回三维表面。但遮挡使它们只能分割可见表面，得到的分割不完整，难以直接用于下游。本文提出三维部件非模态分割，使分割部件能超越可见表面得到补全。

<a id="page-3"></a>

### 原PDF p3

<a id="B016"></a>

**Source:** p.3，B016，HTML S2.p2.1

**Original:** 3D Shape Completion. 3D shape completion is a post-processing step that restores missing regions, primarily focusing on whole shape reconstruction. Traditional methods like Laplacian hole filling [ 42 ] and Poisson surface reconstruction [ 21 ] address small gaps and geometric primitives. With the growth of 3D data, retrieval-based methods [ 55 ] have been developed to find and retrieve shapes that best match incomplete inputs from a predefined dataset. Alongside these, learning-based methods [ 43 , 14 ] predict complete shapes from partial inputs, aiming to minimize the difference to ground-truth shapes. Notable works include 3D-EPN [ 11 ] and Scan2Mesh [ 10 ] , which use encoder-decoder architectures. PatchComplete [ 52 ] further enhances completion performance by incorporating multi-resolution patch priors, especially for unseen categories. The rise of generative models such as GANs [ 16 ] , Autoencoders [ 24 ] , and Diffusion models [ 17 ] has led to methods like DiffComplete [ 8 ] and SC-Diff [ 15 ] , which generate diverse and plausible 3D shapes from partial inputs. These models offer flexibility and creative freedom in shape generation. Furthermore, methods like DiffComplete [ 8 ] , SC-Diff [ 15 ] , and others [ 65 , 5 , 40 ] leverage these advances for more robust shape completion. Additionally, PartGen [ 4 ] investigates part completion through the use of a multi-view diffusion model.

**中文:** 三维形状补全。它作为后处理恢复缺失区域，主要关注整个形状重建。拉普拉斯补洞[42]、泊松表面重建[21]等传统方法处理小缺口和几何基本形。三维数据增长后，检索方法[55]从预定义数据集中寻找与不完整输入最匹配的形状；学习方法[43,14]从部分输入预测完整形状，最小化与真值之差。3D-EPN[11]、Scan2Mesh[10]采用编码器—解码器，PatchComplete[52]利用多分辨率patch先验，尤其改善未见类别。GAN[16]、自编码器[24]和扩散模型[17]的发展带来DiffComplete[8]、SC-Diff[15]等从部分输入生成多样合理形状的方法，为形状生成提供灵活性和创作自由。DiffComplete、SC-Diff及其他方法[65,5,40]利用这些进展提高补全鲁棒性。PartGen[4]还通过多视图扩散模型研究部件补全。

<a id="B018"></a>

**Source:** p.3，B018，HTML S2.p3.1

**Original:** 3D Shape Diffusion. Various strategies have been proposed to address the challenges associated with directly training a 3D diffusion model for shape generation, primarily due to the lack of a straightforward 3D representation suitable for diffusion. Several studies [ 11 , 59 , 68 , 66 , 30 , 27 , 64 , 19 , 26 , 7 , 54 , 29 ] leverage Variational Autoencoders (VAEs) to encode 3D shapes into a latent space, enabling a diffusion model to operate on this latent representation for 3D shape generation. For instance, Shap-E [ 11 ] encodes a point cloud and an image of a 3D shape into an implicit latent space using a transformer-based VAE, enabling subsequent reconstruction as a Neural Radiance Field (NeRF). 3DShape2VecSet [ 63 ] employs cross-attention mechanisms to encode 3D shapes into latent representations that can be decoded through neural networks. Michelangelo [ 68 ] further aligns the 3D shape latent space with the CLIP [ 51 ] feature space, enhancing the correspondence between shapes, text, and images. CLAY [ 66 ] trains a large-scale 3D diffusion model on an extensive dataset, implementing a hierarchical training approach that achieves remarkable results.

**中文:** 三维形状扩散。直接训练三维扩散生成模型存在困难，主要因为缺少直接适合扩散的三维表示，因此出现多种策略。若干研究[11,59,68,66,30,27,64,19,26,7,54,29]利用VAE把三维形状编码到潜空间，在该表示上进行扩散。Shap-E[11]用Transformer VAE将点云与形状图像编码为隐式潜空间，再重建为NeRF。3DShape2VecSet[63]用交叉注意力编码形状，并用网络解码。Michelangelo[68]进一步将形状潜空间与CLIP[51]特征空间对齐，加强形状、文本和图像对应。CLAY[66]在大规模三维数据上分层训练扩散模型，获得出色结果。

<a id="B019"></a>

## 3 三维部件非模态分割

**Original:** 3 3D Part Amodal Segmentation

**中文:** 3 三维部件非模态分割

<a id="B020"></a>

**Source:** p.3，B020，HTML S3.p1.1

**Original:** We formally introduce the task of 3D part amodal segmentation . Given a 3D shape $m$ , the goal is to decompose $m$ into a set of complete semantic parts, denoted as $\{p_{1},p_{2},\dots,p_{n}\}$ , where each $p_{i}$ represents a geometrically and semantically meaningful region of the shape, including any occluded portions . This is in contrast to standard 3D part segmentation, which only identifies visible surface patches. The completed parts should adhere to the following constraints:

**中文:** 我们正式定义任务：给定三维形状$m$，将其分解为完整语义部件集合$\{p_1,p_2,\dots,p_n\}$。每个$p_i$是几何和语义上有意义的区域，包括被遮挡部分。普通三维部件分割只识别可见表面片，两者不同。补全部件应满足以下约束：

<a id="B021"></a>

**Source:** p.3，B021，HTML S3.I1.i1.p1.1

**Original:** Completeness: Each $p_{i}$ should represent the entire geometry of the part, even if portions are occluded in the input shape $m$ .

**中文:** 完整性：每个$p_i$应表示该部件的全部几何，即使其中一部分在输入形状$m$中被遮挡。

<a id="B022"></a>

**Source:** p.3，B022，HTML S3.I1.i2.p1.1

**Original:** Geometric Consistency: The geometry of each $p_{i}$ should be plausible and consistent with the visible portions of the part and the overall shape $m$ .

**中文:** 几何一致性：每个$p_i$的几何应合理，并与部件可见部分及整体形状$m$一致。

<a id="B023"></a>

**Source:** p.3，B023，HTML S3.I1.i3.p1.1

**Original:** Semantic Consistency: Each $p_{i}$ should correspond to a semantically meaningful part (e.g., a wheel, a handle).

**中文:** 语义一致性：每个$p_i$应对应有意义的语义部件，例如车轮、把手。

<a id="B024"></a>

**Source:** p.3，B024，HTML S3.p1.2

**Original:** As discussed in the Introduction, this task presents significant challenges, including inferring occluded geometry, maintaining global shape consistency, and generalizing across diverse shapes and parts, all with limited training data. To address these challenges, we propose a two-stage approach:

**中文:** 如引言所述，任务需要在部件训练数据有限时推断遮挡几何、保持整体一致，并推广到多样形状。为此，我们提出两阶段方案：

<a id="B025"></a>

**Source:** p.3，B025，HTML S3.I2.i1.p1.1

**Original:** Part Segmentation: We first obtain an initial part segmentation of the input shape $m$ . This provides us with a set of surface patches, each corresponding to a (potentially occluded) semantic segments $\{s_{1},s_{2},\dots,s_{n}\}$ . For this stage, we leverage SAMPart3D [ 61 ] , although our framework is compatible with other 3D part segmentation techniques.

**中文:** 部件分割：先对输入$m$进行初始分割，得到表面片$\{s_1,s_2,\dots,s_n\}$，各对应可能受遮挡的语义片段。这里使用SAMPart3D[61]，框架也兼容其他三维部件分割技术。

<a id="B026"></a>

**Source:** p.3，B026，HTML S3.I2.i2.p1.1

**Original:** Part Completion: This is the core technical contribution of our work. Given an incomplete part segment $s_{i}$ , our goal is to generate the corresponding complete part $p_{i}$ . This requires inferring the missing geometry of the occluded regions while maintaining geometric and semantic consistency. We address this challenge with our HoloPart model, described in the following sections.

**中文:** 部件补全：这是核心技术贡献。给定不完整片段$s_i$，生成相应完整部件$p_i$，在保持几何、语义一致时推断遮挡区的缺失几何。后文用HoloPart解决它。

<a id="B027"></a>

**Source:** p.3，B027，HTML S3.p1.3

**Original:** The remainder of this section details our approach, beginning with the object-level pretraining used to establish a strong 3D generative prior (Section 3.1 ), followed by the key designs of the HoloPart model (Section 3.2 ), and finally the data curation process (Section 3.3 ). The overall pipeline of HoloPart is shown in Figure 2 .

**中文:** 本节先介绍建立强三维先验的物体级预训练（3.1），再讲HoloPart关键设计（3.2），最后介绍数据筛选（3.3）。整体流程见图2。

<a id="page-4"></a>

### 原PDF p4

<a id="F002"></a>

### 图2｜原PDF p4

![Figure 2](assets/F002.png)

<a id="B017"></a>

**Source:** p.4，B017，HTML S2.F2

**Original:** Figure 2 : An overview of the HoloPart model design. Given a whole 3D shape and a corresponding surface segmentation mask, HoloPart encodes these inputs into latent tokens, using context-aware attention to capture global shape context and local attention to capture local part detailed features and position mapping. These tokens are used as conditions and injected into the part diffusion model via cross-attention respectively. During training, noise is added to complete 3D parts, and the model learns to denoise them and recover the original complete part.

**中文:** 图2：HoloPart模型设计概览。给定完整三维形状及相应表面分割mask，模型把输入编码成潜在token：上下文注意力捕捉整体形状上下文，局部注意力捕捉部件局部细节与位置映射。两组token分别通过交叉注意力作为条件注入部件扩散模型。训练时向完整三维部件加噪，模型学习去噪并恢复原完整部件。

**教学读图（我们的解释）：** 沿左侧整体+mask到context、残片到local两条路径，再跟到部件生成和解码；训练完整K与推理条件分开。重点读下方紧邻的教学说明，图不能证明真实扫描输入已被验证。

<section class="nearby-lesson" markdown="1">


<a id="lesson-context"></a>
### 带读图2：先找证据从哪里进，再看监督从哪里来

先看左边输入：整体物体与颜色mask共同进入context路径；颜色表示**哪一片是当前部件**，不是深度、不确定度或碰撞热图。沿上方箭头，目标残片的query从整体点中取信息，于是左前腿知道自己在座面哪个角。再看局部路径：同一残片被放大到标准范围，目的是让细截面可被表示。两路信息最后作为条件进入生成器，不能把它们误读为两个独立传感器。

再看右侧黑框，它从Noise Latents展示生成器；**完整真值部件的编码与加噪没有单独画成训练支路**，需结合图注和式7补上：完整部件先编码并加噪，网络预测去噪/流速度。这里完整部件是监督端点，不是测试输入。若让真值K在测试也进入模型，就把最难的隐藏几何泄漏给了生成器。最后潜码经解码成为占据场，再抽取网格；流程图没有证明所有候选都与实测面严格一致。

【教学手算】把query对两个位置的注意力权重设为0.8与0.2，两处value设为2与10，输出是0.8×2+0.2×10=3.6。这是特征加权，不是几何长度，也不是“80%概率这里是真腿”。如果mask把隔壁横撑标成目标，权重会围绕错身份汇聚；算得再准确，仍是错误条件。删context后局部分支仍可生成腿，但无法靠这些局部特征区别同一残片位于椅子还是其他物体。


</section>

<a id="B028"></a>

## 3.1 物体级预训练

**Original:** 3.1 Object-level Pretraining

**中文:** 3.1 物体级预训练

<a id="B029"></a>

**Source:** p.3，B029，HTML S3.SS1.p1.1

**Original:** Due to the scarcity of 3D data with complete part annotations, we first pretrain a 3D generative model on a large-scale dataset of whole 3D shapes. This pretraining allows us to learn a generalizable representation of the 3D shape and capture semantic correspondences between different parts, which is crucial for the subsequent part completion stage.

**中文:** 由于带完整部件标注的三维数据稀缺，我们先在大规模完整形状数据上预训练三维生成模型，学习可推广的形状表示，并捕捉部件之间的语义对应，为后续补全提供基础。

<a id="B030"></a>

**Source:** p.3，B030，HTML S3.SS1.p2.1

**Original:** Variational Autoencoder (VAE). We adopt the VAE module design as described in 3DShape2VecSet [ 63 ] and CLAY [ 66 ] . This design embeds the input point cloud $\mathbf{X}\in\mathbb{R}^{N\times 3}$ sampled from a complete mesh, into a set of latent vectors using a learnable embedding function combined with a cross-attention encoding module:

**中文:** 变分自编码器（VAE）。采用3DShape2VecSet[63]和CLAY[66]的VAE设计。将完整网格采样得到的点云$\mathbf X\in\mathbb R^{N\times3}$通过可学习嵌入与交叉注意力编码成一组潜向量：

<a id="E001"></a>

**Source:** p.3，原式(1)，B031

$$
\begin{aligned}&z=\mathcal E(\mathbf X)\\
&=\text{CrossAttn}\big(\\
&\quad \text{PosEmb}(\mathbf X_0),\\
&\quad \text{PosEmb}(\mathbf X)\big)\end{aligned}
$$

<details markdown="1"><summary>原式(1)，完整未重排</summary>

$z=\mathcal{E}(\mathbf{X})=\text{CrossAttn}(\text{PosEmb}(\mathbf{X}_{0}),\text{PosEmb}(\mathbf{X})),$

</details>

显示版只按注意力的函数名、query与key/value参数分行，含义未变。

<a id="B032"></a>

**Source:** p.3，B032，HTML S3.SS1.p2.2

**Original:** where $\mathbf{X}_{0}$ represents subsampled point cloud from $\mathbf{X}$ via furthest point sampling, i.e. $\mathbf{X}_{0}=\text{FPS}(\mathbf{X})\in\mathbb{R}^{M\times 3}$ . The VAE’s decoder, composed of several self-attention layers and a cross-attention layer, processes these latent codes along with a list of query points $q$ in 3D space, to produce the occupancy logits of these positions:

**中文:** 其中$\mathbf X_0$通过最远点采样从$\mathbf X$中取子集，即$\mathbf X_0=\mathrm{FPS}(\mathbf X)\in\mathbb R^{M\times3}$。VAE解码器包含若干自注意力层和一个交叉注意力层，把潜码与三维空间查询点$q$一起处理，输出查询位置的占据logit：

<a id="E002"></a>

**Source:** p.3，原式(2)，B033

$$
\begin{aligned}&\mathcal D(z,q)\\
&=\text{CrossAttn}\big(\\
&\quad \text{PosEmb}(q),\\
&\quad \text{SelfAttn}(z)\big)\end{aligned}
$$

<details markdown="1"><summary>原式(2)，完整未重排</summary>

$\mathcal{D}(z,q)=\text{CrossAttn}(\text{PosEmb}(q),\text{SelfAttn}(z)).$

</details>

显示版只按注意力的函数名、query与key/value参数分行，含义未变。

<section class="nearby-lesson" markdown="1">


<a id="lesson-representation"></a>
### 式1—2为什么先压缩再查询

点云顶点数量会变，直接让生成器输出固定长三角网格很难；VAE先把完整形状压成固定数量token。式1中FPS选分散query位置，全点云提供key/value。query不是新增点的真值，只是组织信息的位置。式2反过来拿任意空间位置q询问潜码：那里更像在实体内还是外。位置编码让网络区分不同查询点，否则同一潜码对所有位置会给相同答案。

【教学例，非作者数据】设三个查询位置的logit为−2、0、2；若用sigmoid解释成占据概率，分别约.119、.500、.881。以.5为示意阈值，等值面落在中间附近。这里阈值只是读出规则，原文并未给出这三个数字；logit也不是毫米。若网格间距为h，而壁厚小于h，采样点可能全在壁外，marching cubes就看不到那面墙。这是解码采样瓶颈，不能都归咎于扩散生成失败。

训练完整部件的潜码与编码残片不同：前者提供监督目标，后者不足以代表缺失的内部端面。微调VAE基线直接重建残片时，容易“忠实保留缺口”；生成先验则能提出闭合假设。提出假设的能力仍不等于有独立真值证据。


</section>

<a id="B034"></a>

**Source:** p.4，B034，HTML S3.SS1.p3.1

**Original:** 3D Shape Diffusion. Our diffusion denoising network $v_{\theta}$ is built upon a series of diffusion transformer (DiT) blocks [ 45 , 68 , 59 , 66 , 30 ] . In line with the approach of Rectified Flows (RFs) [ 36 , 33 , 2 ] , our diffusion model is trained in a compressed latent space to map samples from the gaussian distribution $\epsilon\sim\mathcal{N}(0,I)$ to the distribution of 3D shapes. The forward process is defined using a linear interpolation between the original shape and noise, represented as:

**中文:** 三维形状扩散。去噪网络$v_\theta$由一系列DiT模块[45,68,59,66,30]构成。遵循Rectified Flows[36,33,2]，模型在压缩潜空间中训练，将高斯分布$\epsilon\sim\mathcal N(0,I)$映射到三维形状分布。前向过程在原形状和噪声之间线性插值：

<a id="E003"></a>

**Source:** p.4，原式(3)，B035

$$
z_{t}=(1-t)z_{0}+t\epsilon,
$$

<a id="B036"></a>

**Source:** p.4，B036，HTML S3.SS1.p3.2

**Original:** where $0\leq t<1000$ is the diffusion timestep, $z_{0}$ represents the original 3D shape, and $z_{t}$ is progressively noised version of the 3D shape at time $t$ . Our goal is to solve the following flow matching objective:

**中文:** 其中$0\leq t<1000$为扩散时间步，$z_0$代表原始三维形状，$z_t$是时间$t$逐渐加噪后的形状。目标是求解下面的flow matching目标：

<a id="E004"></a>

**Source:** p.4，原式(4)，B037

$$
\begin{gathered}\mathbb{E}_{z\in\mathcal{E}(X),\,t,\,\epsilon\sim\mathcal N(0,I)}\left[\|\Delta v\|_2^2\right],\\
\Delta v=v_\theta(z_t,t,g)-(\epsilon-z_0)\end{gathered}
$$

<details markdown="1"><summary>原式(4)，完整未重排</summary>

$\mathbb{E}_{z\in\mathcal{E}(X),t,\epsilon\sim\mathcal{N}(0,I)}\left[\left\|v_{\theta}(z_{t},t,g)-(\epsilon-z_{0})\right\|_{2}^{2}\right],$

</details>

显示版只令Δv表示原式括号中的速度残差，展开后与原式相同；没有新增loss。

<section class="nearby-lesson" markdown="1">


<a id="lesson-flow"></a>
### 就着式3—4手算：网络预测的是速度，不是最终网格

直线路径从干净潜码z0到噪声ε，求时间导数就得到ε−z0，因此训练目标不需要凭空发明。**先按归一化时间演示**：一个潜坐标z0=2、ε=−1、t=.4，则zt=.6×2+.4×(−1)=.8；真速度−1−2=−3。若模型预测−2，单坐标平方误差为(−2−(−3))²=1。训练推动预测向−3靠近，不是在直接最小化毫米距离。

测试从噪声端朝干净端走，时间步为负。若当前位置.8、Δt=−.1，用理想速度−3做一次Euler示意更新，得到.8+(−.1)×(−3)=1.1，更靠近2；用错误速度−2只到1.0。一次更新不是完整采样，数值也非论文实验。**删条件后，速度监督还在，但模型只能按总体先验决定往哪种形状走。** 它可能得到一根合理却并非当前实例的腿。

原式3写插值权重t，紧接原文又写0≤t<1000；若直接代t=400显然不是上述凸插值。本文未在此交代换算，我们保留原文冲突，手算明确使用归一化t。复现需查具体时间调度，不可替作者假定已确认。


</section>

<a id="B038"></a>

**Source:** p.4，B038，HTML S3.SS1.p3.3

**Original:** where $g$ is the image conditioning feature [ 59 ] derived from the rendering of 3D shape during the pretraining stage.

**中文:** 其中$g$是预训练时由三维形状渲染图提取的图像条件特征[59]。

<a id="B039"></a>

## 3.2 上下文感知的部件补全

**Original:** 3.2 Context-aware Part Completion

**中文:** 3.2 上下文感知的部件补全

<a id="B040"></a>

**Source:** p.4，B040，HTML S3.SS2.p1.1

**Original:** Given a pair consisting of a whole mesh $x$ and a part segment mask $s_{i}$ on the surface from 3D segmentation models as a prompt, we aim to leverage the learned understanding of 3D shape priors to generate a complete and plausible 3D geometry $p_{i}$ . To preserve local details and capture global context, we incorporate two key mechanisms into our pretrained model: local attention and shape context-aware attention . The incomplete part first performs cross-attention with the global shape to learn the contextual shape for completion. Next, the incomplete part is normalized to $[-1,1]$ and undergoes cross-attention with subsampled points, enabling the model to learn both local details and the new position. Specifically, the context-aware attention and local attention can be expressed as follows:

**中文:** 给定整体网格$x$和三维分割模型产生的表面部件mask $s_i$作为提示，我们利用形状先验生成完整合理部件$p_i$。为保留局部细节并捕捉整体上下文，在预训练模型中加入局部注意力和形状上下文注意力。首先让不完整部件与整体形状进行交叉注意力，学习补全所需上下文；接着把不完整部件归一化到$[-1,1]$，与子采样点交叉注意，以学习局部细节和新位置。两种注意力具体如下：

<a id="E005"></a>

**Source:** p.4，原式(5)，B041

$$
\begin{aligned}&c_o=\mathcal C(\mathbf S_0,\mathbf X)\\
&=\text{CrossAttn}\big(\\
&\quad \text{PosEmb}(\mathbf S_0),\\
&\quad \text{PosEmb}(\mathbf X\text{\#\#}\mathbf M)\big)\end{aligned}
$$

<details markdown="1"><summary>原式(5)，完整未重排</summary>

$\begin{split}c_{o}&=\mathcal{C}(\mathbf{S_{0}},\mathbf{X})\\
&=\text{CrossAttn}(\text{PosEmb}(\mathbf{S_{0}}),\text{PosEmb}(\mathbf{X}\text{\#\#}\mathbf{M})),\end{split}$

</details>

显示版只按注意力的函数名、query与key/value参数分行，含义未变。

<a id="E006"></a>

**Source:** p.4，原式(6)，B042

$$
\begin{aligned}&c_l=\mathcal C(\mathbf S_0,\mathbf S)\\
&=\text{CrossAttn}\big(\\
&\quad \text{PosEmb}(\mathbf S_0),\\
&\quad \text{PosEmb}(\mathbf S)\big)\end{aligned}
$$

<details markdown="1"><summary>原式(6)，完整未重排</summary>

$c_{l}=\mathcal{C}(\mathbf{S_{0}},\mathbf{S})=\text{CrossAttn}(\text{PosEmb}(\mathbf{S_{0}}),\text{PosEmb}(\mathbf{S})),$

</details>

显示版只按注意力的函数名、query与key/value参数分行，含义未变。

<a id="B043"></a>

**Source:** p.4，B043，HTML S3.SS2.p1.2

**Original:** where $\mathbf{S}$ represents the sampled point cloud on the surface of the incomplete part mesh, and $\mathbf{S}_{0}$ denotes the subsampled point cloud from $\mathbf{S}$ via furthest point sampling. $\mathbf{X}$ represents the sampled point cloud on the overall shape. Here, $\mathbf{M}$ is a binary mask used to highlight the segmented area on the entire mesh, and ## represents concatenation.

**中文:** 其中$\mathbf S$是不完整部件网格表面的采样点云，$\mathbf S_0$是对$\mathbf S$最远点采样的子集；$\mathbf X$是整体形状点云；二值mask $\mathbf M$突出整体网格中的分割区域；##表示拼接。

<a id="B044"></a>

**Source:** p.4，B044，HTML S3.SS2.p2.1

**Original:** We further finetune the shape diffusion model into a part diffusion model by incorporating our designed local and context-aware attention. The part diffusion model is trained in a compressed latent space to transform noise $\epsilon\sim\mathcal{N}(0,I)$ into the distribution of 3D part shapes. The objective function for part latent diffusion is defined as follows:

**中文:** 再把两种注意力加入形状扩散模型并微调为部件扩散模型。它在压缩潜空间中把噪声$\epsilon\sim\mathcal N(0,I)$变为三维部件形状分布，训练目标如下：

<a id="E007"></a>

**Source:** p.4，原式(7)，B045

$$
\begin{gathered}\mathbb{E}_{z\in\mathcal{E}(K),\,t,\,\epsilon\sim\mathcal N(0,I)}\left[\|\Delta v\|_2^2\right],\\
\Delta v=v_\theta(z_t,t,c_o,c_l)-(\epsilon-z_0)\end{gathered}
$$

<details markdown="1"><summary>原式(7)，完整未重排</summary>

$\mathbb{E}_{z\in\mathcal{E}(K),t,\epsilon\sim\mathcal{N}(0,I)}\left[\left\|v_{\theta}(z_{t},t,c_{o},c_{l})-(\epsilon-z_{0})\right\|_{2}^{2}\right],$

</details>

显示版只令Δv表示原式括号中的速度残差，展开后与原式相同；没有新增loss。

<section class="nearby-lesson" markdown="1">


<a id="lesson-conditioning"></a>
### 式5—7：两路条件改变哪一部分，没改变哪一部分

式5中M与整体点X拼接：让网络不仅知道“有一张椅子”，还知道“现在补左前腿”。query来自目标残片S0，避免把整体所有点无区别压到一个向量。式6让相同目标在局部尺度取信息。式7仍回归同一种速度，只是条件从预训练图像g改为co和cl，干净端点换成完整部件K。这里没有额外推理拟合loss，也没有逐次从隐藏GT纠错。

【反事实例】给两张椅子同一截面残片，一张有横撑、一张无横撑。局部输入相同，只有context可能帮助区别连接结构；若整体表面也相同、区别只藏在内部，两路条件都无法辨别。删local的对照则更可能丢截面细节和位置映射，不能将全部变化解释为“语义变差”。

CFG随机置零条件以学有条件/无条件路径，采样时放大两者差异。它强调已有条件，**不创造新证据**。过强时可离开可解码的潜分布，表3中的成功率接近不变也不说明几何一定更好。本文未在这几式给出精确实现的全部调度参数，复现应检查代码，而非把通用CFG写法冒充作者明示公式。


</section>

<a id="B046"></a>

**Source:** p.4，B046，HTML S3.SS2.p2.2

**Original:** where $K$ represents the sampled point cloud from the complete part meshes. Following [ 68 ] , we apply classifier-free guidance (CFG) by randomly setting the conditional information to a zero vector randomly. Once the denoising network $v_{\theta}$ is trained, the function $f$ can generate $\hat{m}_{p}$ by iterative denoising. The resulting latent embedding is then decoded into 3D space occupancy and the mesh is extracted from the part region using the marching cubes [ 39 ] .

**中文:** 其中$K$是完整部件网格采样的点云。遵循[68]，训练时随机把条件置为零向量以应用classifier-free guidance（CFG）。训练好$v_\theta$后，函数$f$通过迭代去噪生成$\hat m_p$；所得潜码可解码为隐式场，再用marching cubes[39]提取三维部件网格。

<a id="B047"></a>

## 3.3 数据筛选

**Original:** 3.3 Data Curation

**中文:** 3.3 数据筛选

<a id="B048"></a>

**Source:** p.4,5，B048，HTML S3.SS3.p1.1

**Original:** We process data from two 3D datasets: ABO [ 9 ] and Objaverse [ 12 ] . For the ABO dataset, which contains part ground truths, we directly use this information to generate whole-part pair data. In contrast, filtering valid part data from Objaverse is challenging due to the absence of part annotations, and the abundance of scanned objects and low-quality models. To address this, we first filter out all scanned objects and select 180k high-quality 3D shapes from the original 800,000 available models. We then develop a set of filtering rules to extract 3D objects with a reasonable part-wise semantic distribution from 3D asset datasets, including Mesh Count Restriction, Connected Component Analysis and Volume Distribution Optimization. Further details are provided in the supplementary.

**中文:** 我们处理ABO[9]与Objaverse[12]两个数据集。ABO有部件真值，可直接产生整体—部件配对。Objaverse缺部件标注且有大量扫描物和低质量模型，筛有效部件更困难。先滤掉所有扫描物，从原800,000模型选出180k高质量形状，再用网格数量限制、连通分量分析和体积分布优化等规则筛选部件语义分布合理的物体。细节见补充材料。

<a id="page-5"></a>

### 原PDF p5

<a id="B049"></a>

**Source:** p.5，B049，HTML S3.SS3.p2.1

**Original:** To train the conditional part diffusion model $f$ , we develop a data creation pipeline to generate whole-part pair datasets. First, all component parts are merged to form the complete 3D mesh. Next, several rays are sampled from different angles to determine the visibility of each face, and any invisible faces are removed. To handle non-watertight meshes, we compute the Unsigned Distance Field (UDF) of the 3D mesh and then obtain the processed whole 3D mesh using the marching cubes algorithm. We apply a similar process to each individual 3D part to generate the corresponding complete 3D part mesh. Finally, we assign part labels to each face of the whole mesh by finding the nearest part face, which provides surface segment masks $\{s_{i}\}$ .

**中文:** 为训练条件部件扩散模型$f$，我们设计整体—部件配对流程。先把所有组件合成整个网格；从不同角度采射线确定每个面的可见性并移除不可见面。为处理非封闭网格，计算无符号距离场（UDF），再用marching cubes得到处理后的整体网格。对每个部件也做类似处理，得到完整部件网格。最后为整体每个面寻找最近的部件面并赋标签，得到表面分割mask $\{s_i\}$。

<section class="nearby-lesson" markdown="1">


<a id="lesson-data"></a>
### 监督来自哪里：把“内部不可见”制造成训练对

训练原资产有组件几何，合并后的整体只保留外表面。射线移除不可见面、UDF重网格，再通过最近部件面赋mask，就得到“整体外表面+部件mask→完整部件”配对。隐藏端面在输入中不见了，却还在完整部件标签K中，所以流匹配有监督。它学会的是该资产分布里缺面怎样闭合，测试时没有重新测量隐藏面。

两个风险有不同根因。最近邻赋标在接触处可能分错身份，这是**标注/对应错误**；滤掉扫描物、碎片和极端部件后，真实深度孔洞没有被覆盖，这是**结构性域错配**。前者应审计配对和最近邻距离，后者应使用真实部分观测评估，不能都用“多加训练数据”一句带过。图9的过滤例正是在解释哪些难例被移出了训练分布。


</section>

<a id="page-7"></a>

### 原PDF p7

<a id="B057"></a>

## 4 实验

**Original:** 4 Experiments

**中文:** 4 实验

<a id="B058"></a>

## 4.1 实验设置

**Original:** 4.1 Experimental Setup

**中文:** 4.1 实验设置

<a id="B059"></a>

**Source:** p.5，B059，HTML S4.SS1.p1.1

**Original:** Datasets and Benchmarks. We propose two benchmarks based on two 3D shape datasets: ABO [ 9 ] and PartObjaverse-Tiny [ 61 ] , to evaluate the 3D amodal completion task. The ABO dataset contains high-quality 3D models of real-world household objects, covering four categories: bed, table, lamp, and chair, all with detailed part annotations. For training, we use 20,000 parts, and for evaluation, we use 60 shapes containing a total of 1,000 parts. Objaverse [ 12 ] is a large-scale 3D dataset comprising over 800,000 3D shapes. PartObjaverse-Tiny is a curated subset of Objaverse, consisting of 200 objects (with 3,000 parts in total) with fine-grained part annotations. These 200 objects are distributed across eight categories: Human-Shape (29), Animals (23), Daily-Use (25), Buildings && Outdoor (25), Transportation (38), Plants (18), Food (8), and Electronics (34). We process 160,000 parts from Objaverse to create our training set, while PartObjaverse-Tiny serves as our evaluation set. We use our data-processing method to prepare two evaluation datasets, selecting only valid parts for our benchmarks. We further incorporate SAMPart3D to evaluate the 3D amodal segmentation task, with the details provided in the supplementary material.

**中文:** 数据集和基准。基于ABO[9]与PartObjaverse-Tiny[61]建立两个基准。ABO包含真实家居物体的高质量三维模型，覆盖床、桌、灯、椅四类，均有细部件标注。训练用20,000部件，评估用60形状、总计1,000部件。Objaverse[12]含超过800,000形状；PartObjaverse-Tiny是其经筛选的200物体、3,000部件子集，具有细粒度标注。200物体分为Human-Shape 29、Animals 23、Daily-Use 25、Buildings & Outdoor 25、Transportation 38、Plants 18、Food 8、Electronics 34。我们处理Objaverse的160,000部件用于训练，以PartObjaverse-Tiny评估。用本文数据流程准备评测集，只选择有效部件。还结合SAMPart3D评估完整非模态分割，细节见补充材料。

<a id="B062"></a>

**Source:** p.5，B062，HTML S4.SS1.p2.1

**Original:** Baselines. We compare our methods against state-of-the-art shape completion models, PatchComplete [ 52 ] , DiffComplete [ 8 ] and SDFusion [ 6 ] using our proposed benchmarks. We train all baselines on our processed ABO and Objaverse datasets using the official implementations. To adapt to the data requirements of these models, we generated voxel grids with SDF values from our processed meshes. Additionally, our VAE model also uses 3D encoder-decoder architectures for 3D shape compression and reconstruction. Thus, we directly fine-tune the VAE on our parts dataset for part completion, serving as a baseline method.

**中文:** 基线。比较PatchComplete[52]、DiffComplete[8]、SDFusion[6]等先进补全模型；用官方实现在处理后的ABO和Objaverse上训练所有基线。为适配输入，依据处理网格生成带SDF值的体素网格。本文VAE也是三维压缩/重建编码器—解码器，因此直接在部件数据上微调它作为补全基线。

<a id="B063"></a>

**Source:** p.5，B063，HTML S4.SS1.p3.1

**Original:** Metrics. To evaluate the quality of predicted part shape geometry, we use three metrics: $\mathcal{L}_{1}$ Chamfer Distance (CD) Intersection over Union (IoU), and F-Score, comparing the predicted and ground truth part shapes. We sample 500k points on both the predicted and the group truth part meshes to capture detailed geometry information, used for the CD calculation. To compute IoU and F-Score, we generate voxel grids of size $64^{3}$ with occupancy values based on the sampled points. Since the baseline methods are sometimes unable to reconstruct effective meshes, we calculate CD, IoU, and F-Score only for the successfully reconstructed meshes. Additionally, we report the reconstruction success ratio to quantify the reliability of each method.

**中文:** 指标。用$\mathcal L_1$ Chamfer Distance（CD）、Intersection over Union（IoU）和F-Score比较预测部件与真值。预测和真值网格各采500k表面点计算CD；根据采样点生成$64^3$占据体素计算IoU与F-Score。部分基线不能重建有效网格，因此CD、IoU与F-Score只在成功出网格的样本上计算；另报告重建成功比例以量化可靠性。

<section class="nearby-lesson" markdown="1">


<a id="lesson-results"></a>
### 指标手算：好看的成功样本均值可能隐藏什么

【教学数字】方法A处理10例，只成功2例，成功样本平均CD=.01；B成功10例，平均CD=.03。只看CD会说A更好，但它对八例根本没有结果。原文另报success就是为补这个缺口；仍需明确各方法几何均值的样本是否相同、失败如何计入主指标。ABO名义1000部件和PartObjaverse名义3000部件又经过有效性筛选，不能自行认定这些就是最终分母。

表1实例均值可直接摘读：微调VAE CD .037、IoU .565、F .689、success .976；完整方法.026/.764/.843/.994。表2完整.034/.688/.801，无local .057/.618/.741，无context .055/.553/.691。**无context实际以local-condition block替换context block**，它不是“无任何条件”；若参数/预算同时变化，消融归因还需限制。

图表里的更完整外形支持作者资产协议中补全更好，不能证明没有见过的实例内部孔道是真的。CD以表面平均距离为主，内部小但关键的拓扑差异可能被大量易点稀释；要另做隐藏区域、细部件、候选覆盖及失败率审计。


</section>

<a id="B064"></a>

## 4.2 主要结果

**Original:** 4.2 Main Results

**中文:** 4.2 主要结果

<a id="B065"></a>

**Source:** p.5，B065，HTML S4.SS2.p1.1

**Original:** ABO. We compare our method with PatchComplete [ 52 ] , DiffComplete [ 8 ] and our fintuned VAE on the ABO dataset. Quantitative results are presented in Table 1 , with qualitative comparisons illustrated in Figure 3 . When dealing with parts containing large missing areas, PartComplete struggles to generate a plausible shape. PatchComplete and DiffComplete often fail to reconstruct small or thin structures, such as the bed sheets or the connections of the lamp in Figure 3 . Although the finetuned VAE can reconstruct parts that have substantial visible areas, it performs poorly when completing regions with little visibility, such as the bedstead or the interior of the chair, as shown in Figure 3 . In contrast, our method consistently generates high-quality, coherent parts and significantly outperforms the other approaches in both quantitative and qualitative evaluations.

**中文:** ABO。与PatchComplete[52]、DiffComplete[8]、微调VAE比较，定量见表1，定性见图3。面对大缺失区域，原文此处称PartComplete难以生成合理形状。PatchComplete和DiffComplete常不能重建小型、薄结构，如图3床单与灯连接件。微调VAE可重建可见面积较大的部件，但对可见度低的床架、椅子内部较差。相比之下，本文方法生成高质量、连贯部件，在定量和定性上均明显更好。

<a id="T001"></a>

### 表1｜原PDF p5

![Table 1](assets/T001.png)

<a id="B051"></a>

**Source:** p.5，B051，HTML S3.T1

**Original:** Table 1 : 3D part amodal completion results of PatchComplete (P/C), DiffComplete (D/C), Finetune-VAE (F/V), Ours (w/o Context-attention), Ours (with Context-attention), on ABO, reported in Chamfer Distance, IoU, F-Score and Success Rate.

**中文:** 表1：ABO上的三维部件非模态补全。比较PatchComplete（P/C）、DiffComplete（D/C）、微调VAE（F/V）、无上下文注意力的本文方法、带上下文注意力的本文方法。报告Chamfer Distance、IoU、F-Score与成功率。

**教学读表（我们的解释）：** 先确认行是指标/方法，列是Overall或类别；CD越低越好，IoU/F越高越好。每项是作者报告而非本地复现。表2/4图注声称成功率但实际缺该行；不自行补数字。宽表可独立滚动或点图放大，核心数值摘录见下方。

仅摘录以上指定行与总体列；原图保留类别列、方法行和指标方向。未确认的有效样本分母不补造。

| ABO实例均值 | CD↓ | IoU↑ | F↑ | Success↑ |
| --- | --- | --- | --- | --- |
| Finetune-VAE | .037 | .565 | .689 | .976 |
| 无context | .036 | .733 | .816 | .987 |
| 完整 | .026 | .764 | .843 | .994 |

<a id="page-6"></a>

### 原PDF p6

<a id="F003"></a>

### 图3｜原PDF p6

![Figure 3](assets/F003.png)

<a id="B054"></a>

**Source:** p.6，B054，HTML S3.F3

**Original:** Figure 3 : Qualitative comparison with PatchComplete, DiffComplete and Finetune-VAE on the ABO dataset.

**中文:** 图3：在ABO上与PatchComplete、DiffComplete和微调VAE进行定性比较。

**教学读图（我们的解释）：** 先按列确认Overall Mesh & Segmented Parts、各基线、Ours与GT，再横向比较同一床/灯/椅部件的薄面和连接。彩色是部件，不是误差。选例不能替代表1，也不能从看着相似断言内部真实。

<a id="B066"></a>

**Source:** p.5,7，B066，HTML S4.SS2.p2.1

**Original:** PartObjaverse-Tiny. We also compare our method with PatchComplete, DiffComplete, and our finetuned VAE on the PartObjaverse-Tiny dataset. The shapes in the PartObjaverse-Tiny dataset are more complex and diverse, making part completion more challenging. We calculate the Chamfer Distance, IoU, F-Score, and Reconstruction Success rate for each method, with the quantitative comparison shown in Table 2 . Our method consistently outperforms the others, even on this challenging dataset. As shown in Figure 4 , our approach effectively completes intricate details, such as the eyeball, strawberry, and features on the house, which the other methods fail to achieve.

**中文:** PartObjaverse-Tiny。也与PatchComplete、DiffComplete和微调VAE比较。该数据形状更复杂、多样，补全更难。我们计算CD、IoU、F-Score和重建成功率，定量见表2。本文方法在这个困难数据集上仍优于其他方法。图4显示它能补出眼球、草莓和房屋特征等其他方法难以得到的精细结构。

<a id="T002"></a>

### 表2｜原PDF p7

![Table 2](assets/T002.png)

<a id="B053"></a>

**Source:** p.7，B053，HTML S3.T2

**Original:** Table 2 : 3D part amodal completion results on PartObjaverse-Tiny, reported in Chamfer Distance, IoU, F-Score and Success Rate.

**中文:** 表2：PartObjaverse-Tiny上的三维部件非模态补全，图注称报告Chamfer Distance、IoU、F-Score和成功率。

**教学读表（我们的解释）：** 先确认行是指标/方法，列是Overall或类别；CD越低越好，IoU/F越高越好。每项是作者报告而非本地复现。表2/4图注声称成功率但实际缺该行；不自行补数字。宽表可独立滚动或点图放大，核心数值摘录见下方。

仅摘录以上指定行与总体列；原图保留类别列、方法行和指标方向。未确认的有效样本分母不补造。

| PartObjaverse部件补全 | CD↓ | IoU↑ | F↑ |
| --- | --- | --- | --- |
| VAE | .064 | .502 | .638 |
| 无local | .057 | .618 | .741 |
| 无context | .055 | .553 | .691 |
| 完整 | .034 | .688 | .801 |

<a id="F004"></a>

### 图4｜原PDF p6

![Figure 4](assets/F004.png)

<a id="B055"></a>

**Source:** p.6，B055，HTML S3.F4

**Original:** Figure 4 : Qualitative comparison with PatchComplete, DiffComplete and Finetune-VAE on the PartObjaverse-Tiny dataset.

**中文:** 图4：在PartObjaverse-Tiny上与PatchComplete、DiffComplete和微调VAE进行定性比较。

**教学读图（我们的解释）：** 先看同一对象被突出显示的目标部件，再逐列比较眼球/草莓/房屋等细结构是否闭合；末列GT提供作者标签。只对同一行比较，不能用不同对象的大小作尺度误差依据。

<a id="B067"></a>

**Source:** p.7，B067，HTML S4.SS2.p3.1

**Original:** Zero-shot Generalization. By leveraging pretraining on the large-scale Objaverse dataset and finetuning on processed parts data, our model is capable of zero-shot amodal segmentation. To demonstrate the generalization capabilities of our model in a challenging zero-shot setting, we present 3D part amodal sementation results on generated meshes. As shown in Figure 5 , we first apply SAMPart3D [ 61 ] to segment the surfaces of 3D shapes, and then use our model to generate complete and consistent parts.

**中文:** 零样本泛化。大规模Objaverse预训练和处理后部件微调使模型可做零样本非模态分割。为展示困难零样本情形，图5给出生成网格上的结果：先用SAMPart3D[61]分割表面，再用本文模型生成完整、一致部件。

<a id="F005"></a>

### 图5｜原PDF p7

![Figure 5](assets/F005.png)

<a id="B056"></a>

**Source:** p.7，B056，HTML S3.F5

**Original:** Figure 5 : Our method seamlessly integrates with existing zero-shot 3D part segmentation models, enabling effective zero-shot 3D part amodal segmentation.

**中文:** 图5：本文方法可直接结合现有零样本三维部件分割模型，实现有效的零样本三维部件非模态分割。

**教学读图（我们的解释）：** 每组从Generated Mesh到Surface Segments再到Complete Parts。颜色追踪部件身份；先确认分割已有入口，再看它被补成什么。完全没有表面种子的隐藏部件没有在此得到独立发现证明。

<a id="B070"></a>

## 4.3 消融分析

**Original:** 4.3 Ablation Analysis

**中文:** 4.3 消融分析

<a id="B071"></a>

**Source:** p.7，B071，HTML S4.SS3.p1.1

**Original:** Necessity of Context-Aware Attention. The context-aware attention is crucial for completing invisible areas of parts and ensuring the consistency of generated components. To demonstrate this, we replace the context-aware attention block with a local-condition block and train the model. The quantitative comparison shown in Table 1 and Table 2 demonstrates the significance of context-aware attention. The qualitative analysis is provided in the supplementary material.

**中文:** 上下文注意力的必要性。它对于补全部件不可见区域、保持部件一致性很重要。为验证，把上下文注意力模块替换为局部条件模块并训练。表1、2的定量比较展示其重要性，补充材料提供定性分析。

<a id="page-8"></a>

### 原PDF p8

<a id="B072"></a>

**Source:** p.7,8，B072，HTML S4.SS3.p2.1

**Original:** Necessity of Local Attention. Local attention is crucial for maintaining details and mapping positions. We perform an ablation study on the local attention module and present the quantitative comparison in Table 2 , highlighting the necessity of our local attention design.

**中文:** 局部注意力的必要性。它对于保持细节、映射位置很重要。表2给出局部注意力消融的定量比较，显示该设计的必要性。

<a id="B073"></a>

**Source:** p.8，B073，HTML S4.SS3.p3.1

**Original:** Effect of Guidance Scale. We find that the guidance scale significantly impacts the quality of our generated shapes. We evaluate four different guidance scales (1.5, 3.5, 5, and 7) on the PartObjaverse-Tiny dataset, with the results presented in Table 3 . A small guidance scale leads to insufficient control, while an excessively large guidance scale results in the failure of shape reconstruction from latent fields. We find a scale of 3.5 provides the optimal balance.

**中文:** 引导强度的影响。guidance scale显著影响生成质量。我们在PartObjaverse-Tiny测试1.5、3.5、5、7四种强度，见表3。太小则控制不足，太大则不能从潜场重建形状。3.5取得最佳平衡。

<section class="nearby-lesson" markdown="1">


<a id="lesson-guidance"></a>
### 表3先读行，再读列，不要只看加粗的3.5

从左到右是scale1.5/3.5/5/7.5。CD为.059/.057/.058/.089，IoU为.590/.618/.614/.514，F为.718/.741/.738/.641，success为.995/.997/.996/.997。3.5在这张表几何指标最佳，但大scale7.5仍有.997成功率，**可出网格不等于几何对**。

正文将最后一档写7，表是7.5；表3在3.5时IoU .618，表2完整是.688。没有交代协议/种子差别时，不把两值拼成一条确定性能曲线。图11可看不同scale对同例几何的影响，但只是选例，不能用它填平数值冲突。


</section>

<a id="T003"></a>

### 表3｜原PDF p7

![Table 3](assets/T003.png)

<a id="B069"></a>

**Source:** p.7，B069，HTML S4.T3

**Original:** Table 3 : Ablation study of different guidance scale for diffusion sampling on the PartObjaverse-Tiny dataset.

**中文:** 表3：PartObjaverse-Tiny上扩散采样不同guidance scale的消融。

**教学读表（我们的解释）：** 先确认行是指标/方法，列是Overall或类别；CD越低越好，IoU/F越高越好。每项是作者报告而非本地复现。表2/4图注声称成功率但实际缺该行；不自行补数字。宽表可独立滚动或点图放大，核心数值摘录见下方。

仅摘录以上指定行与总体列；原图保留类别列、方法行和指标方向。未确认的有效样本分母不补造。

| Scale | CD↓ | IoU↑ | F↑ | Success↑ |
| --- | --- | --- | --- | --- |
| 1.5 | .059 | .590 | .718 | .995 |
| 3.5 | .057 | .618 | .741 | .997 |
| 5 | .058 | .614 | .738 | .996 |
| 7.5 | .089 | .514 | .641 | .997 |

<a id="B074"></a>

## 4.4 应用

**Original:** 4.4 Application

**中文:** 4.4 应用

<a id="B075"></a>

**Source:** p.8，B075，HTML S4.SS4.p1.1

**Original:** Our model is capable of completing high-quality parts across a variety of 3D shapes, thereby enabling numerous downstream applications such as geometry editing , material assignment and animation . We demonstrate the application of geometry editing in Figures 1 and 6 (a), and material assignment in Figures 1 and 6 (c). For example, in the case of the car model, we perform 3D part amodal segmentation, then modify the sizes of the front and rear wheels, increase the number of jars, and expand the car’s width in Blender. Afterward, we assign unique textures to each part and enable the wheels and steering wheel to move. The video demo is included in the supplementary material. These operations would be difficult to achieve with traditional 3D part segmentation techniques. Additionally, we showcase an example of a geometry processing application in Figure 6 (b). With our completed parts, we achieve more reasonable remeshing results. Additionally, by integrating with existing 3D part segmentation methods, our model can serve as a powerful data creation tool for training part-aware generative models or part editing models.

**中文:** 模型能补全多样三维形状的高质量部件，支持几何编辑、材质赋予与动画。图1及图6(a)展示几何编辑，图1及图6(c)展示材质赋予。例如先分割并补全汽车，再在Blender中修改前后轮大小、增加罐子数量、拓宽车身，然后给各部件不同纹理，使车轮和方向盘运动。补充材料有视频。传统表面分割很难支持这些操作。图6(b)展示几何处理：完整部件可得到更合理的重网格化结果。与已有分割结合后，还能生成部件感知数据，用于训练部件生成或编辑模型。

<a id="F006"></a>

### 图6｜原PDF p8

![Figure 6](assets/F006.png)

<a id="B060"></a>

**Source:** p.8，B060，HTML S4.F6

**Original:** Figure 6 : 3D part amodal segmentation is capable of numerous downstream applications, such as Geometry Editing, Geometry Processing, Material Editing and Animation.

**中文:** 图6：三维部件非模态分割可支持几何编辑、几何处理、材质编辑与动画等多种下游应用。

**教学读图（我们的解释）：** 先看左上(a)部件几何编辑，再看右上(b)有/无部件感知的网格处理，最后看下方(c)材质分配前后。图中没有单列(d)；原文提到的动画另见配套视频，本读本未核验运动效果。部件能独立编辑是下游可用性的证据，不是大规模真实遮挡的恢复率或接触物理正确性证明。

<a id="B076"></a>

**Source:** p.8，B076，HTML S4.SS4.p2.1

**Original:** Our model also has the potential for Geometric Super-resolution . By representing a part with the same number of tokens as the overall object, we can fully preserve and generate the details of the part. A comparison with the overall shape, reconstructed using the same number of tokens by VAE, is shown in Figure 7 .

**中文:** 模型还有几何超分辨率潜力。给一个部件与整个物体相同的token数，可以充分保留并生成部件细节。图7与使用相同token数的整物体VAE重建作比较。

<section class="nearby-lesson" markdown="1">


<a id="lesson-budget"></a>
### 图7的“细节更多”用了多少表示资源

先比较左侧整物体重建与右侧拆成部件后的细节：一个部件得到与整个物体相同的512个token，细结构有更高局部容量。若一个对象有8个部件，每个512，总计4096个token，是整物体512的8倍。这个手算只说明预算关系，并非论文实测内存。

因此图7说明部件化分配容量有潜力，不能单凭它证明固定总token时更省、或真实细节全恢复。迁移时要比较总token固定、总查询固定的版本，再看细杆和隐藏结构；否则“分部件更好”可能只是用了更多资源。


</section>

<a id="F007"></a>

### 图7｜原PDF p8

![Figure 7](assets/F007.png)

<a id="B061"></a>

**Source:** p.8，B061，HTML S4.F7

**Original:** Figure 7 : Geometry Super-resolution. By representing a part with the same number of tokens as the overall object, we can achieve geometry super-resolution.

**中文:** 图7：几何超分辨率。用与整个物体相同数量的token表示一个部件，可实现几何超分辨率。

**教学读图（我们的解释）：** 比较整物体重建和部件重建的小细节；每个部件得到整物体级token预算。见紧邻预算手算；图片支持容量重分配潜力，不支持同总预算更优。

<a id="B077"></a>

## 5 结论

**Original:** 5 Conclusion

**中文:** 5 结论

<a id="B078"></a>

**Source:** p.8，B078，HTML S5.p1.1

**Original:** This paper introduces 3D part amodal segmentation, a novel task that addresses a key limitation in 3D content generation. We decompose the problem into subtasks, focusing on 3D part shape completion, and propose a diffusion-based approach with local and context-aware attention mechanisms to ensure coherent part completion. We establish evaluation benchmarks on the ABO and PartObjaverse-Tiny datasets, demonstrating that our method significantly outperforms prior shape completion approaches. Our comprehensive evaluations and application demonstrations validate the effectiveness of our approach and establish a foundation for future research in this emerging field.

**中文:** 本文提出三维部件非模态分割，解决三维内容生成的一项关键局限。将问题分为子任务，聚焦部件形状补全，提出结合局部与上下文注意力的扩散方法来保持补全连贯。在ABO和PartObjaverse-Tiny建立基准，表明优于已有补全方法。全面评测与应用展示验证了方法有效性，为这一新方向奠定基础。

<a id="page-9"></a>

### 原PDF p9

<a id="B079"></a>

## 参考文献（书目请见原PDF第9—11页，不把引用存在当作独立核验）

**Original:** References

**中文:** 参考文献（书目请见原PDF第9—11页，不把引用存在当作独立核验）

<a id="page-12"></a>

### 原PDF p12

<a id="B080"></a>

**Source:** p.12，B080，HTML p4.1

**Original:** Supplementary Material

**中文:** 补充材料

<a id="B081"></a>

## 6 补充材料

**Original:** 6 Supplementary Material

**中文:** 6 补充材料

<a id="B082"></a>

## 6.1 实现细节

**Original:** 6.1 Implementation Details

**中文:** 6.1 实现细节

<a id="B083"></a>

**Source:** p.12，B083，HTML S6.SS1.p1.1

**Original:** The VAE consists of 24 transformer blocks, with 8 blocks functioning as the encoder and the remaining 16 as the decoder. The part diffusion model consists of 10 DiT layers with a hidden size of 2048, and the context-aware attention block consists of 8 self-attention blocks. To balance effectiveness with training efficiency, we set the token number for our part diffusion to 512. The latent tokens, encoded by the context-aware attention block, have a dimension of (512, 512), which are integrated into the part diffusion model via cross-attention. We fine-tune the part diffusion model using the ABO [ 9 ] dataset with 4 RTX 4090 GPUs for approximately two days, using the Objaverse [ 12 ] dataset with 8 A100 GPUs for around four days.

**中文:** VAE含24个Transformer模块，8个编码、16个解码。部件扩散模型含10个DiT层，隐藏维度2048；上下文注意力含8个自注意力模块。兼顾效果与效率，部件扩散使用512个token；上下文编码的潜token维度为(512,512)，经交叉注意力注入扩散。ABO用4张RTX4090微调约2天，Objaverse用8张A100约4天。

<a id="B084"></a>

**Source:** p.12，B084，HTML S6.SS1.p2.1

**Original:** We set the learning rate to 1e-4 for both the pretraining and finetuning stages, using the AdamW optimizer. During training, as illustrated in Figure 2 , we sample 20,480 points from the overall shape, which serve as the keys and values, while 512 points are sampled from each segmented part to serve as the query. This results in the context latent dimensions being (512, 512). For each point, we use the position embedding concatenated with a normal value as the input feature. After passing through the denoising UNet, we obtain shape latents of dimensions (512, 2048), representing the complete part’s shape. Subsequently, we use the 3D spatial points to query these shape latents and employ a local marching cubes algorithm to reconstruct the complete part mesh. The local bounding box is set to be 1.3 times the size of the segmented part’s bounding box to ensure complete mesh extraction.

**中文:** 预训练和微调都用AdamW，学习率$10^{-4}$。如图2，训练时从整体采20,480点作key/value，每个分割部件采512点作query，得到(512,512)上下文潜表示。每个点使用位置嵌入与法向量拼接作为输入特征。经过去噪UNet后得到(512,2048)完整部件形状潜码，再用三维空间位置查询，通过局部marching cubes重建完整部件网格。局部包围盒设为分割部件包围盒的1.3倍，以确保完整提取。

<section class="nearby-lesson" markdown="1">


<a id="lesson-bbox"></a>
### 包围盒1.3倍为什么可能把正确潜场截坏

设残片沿x只观测到[0,1]，中心.5，长度1；1.3倍居中扩张得到[−.15,1.15]。如果隐藏端延伸到1.4，查询域没有覆盖它，marching cubes永远不会生成1.15之外的面。原文说此设置“确保完整提取”，对这种例子并非普适保证。

【最小诊断，未运行】固定同一个潜码、相同占据阈值和采样密度，只将提取域扩到覆盖1.4。新面出现且隐藏误差下降，支持提取裁断；扩大域仍无面，才继续查先验或条件。扩域增加查询成本，若把网格点数固定而扩大盒，分辨率会变粗，必须保持间距才能隔离原因。主文称DiT、附录称UNet的命名冲突也保留，不能当已确认架构细节。


</section>

<a id="B085"></a>

## 6.2 数据筛选细节

**Original:** 6.2 Data Curation Details

**中文:** 6.2 数据筛选细节

<a id="B086"></a>

**Source:** p.12，B086，HTML S6.SS2.p1.1

**Original:** We develop a set of filtering rules to extract 3D objects with a reasonable part-wise semantic distribution from 3D asset datasets. The specific rules are as follows:

**中文:** 为从三维资产中提取部件语义分布合理的物体，制定以下过滤规则：

<a id="B087"></a>

**Source:** p.12，B087，HTML S6.I1.i1.p1.1

**Original:** Mesh Count Restriction : We select only 3D objects with a mesh count within a specific range (2 to 15) to avoid objects that are either too simple or too complex (such as scenes or architectural models). The example data filtered out by this rule is shown in Figure 9 (a).

**中文:** 网格数量限制：只选择网格数在2—15的物体，避免过于简单或复杂的物体，例如场景、建筑模型。图9(a)展示滤除例。

<a id="B088"></a>

**Source:** p.12，B088，HTML S6.I1.i2.p1.1

**Original:** Connected Component Analysis : For each object, we render both frontal and side views of all parts and calculate the number of connected components in the 2D images. We then compute the average number of connected components per object, as well as the top three average values. An empirical threshold (85% of the connected component distribution) is used to filter out objects with severe fragmentation or excessive floating parts (floaters). The example data filtered out by this rule is shown in Figure 9 (b).

**中文:** 连通分量分析：对每个物体所有部件渲染正面和侧面，计算二维图像连通分量数，再计算每物体平均数及前三大平均值。以连通分量分布85%的经验阈值滤掉严重碎裂、漂浮部件过多的物体。图9(b)展示滤除例。

<a id="B089"></a>

**Source:** p.12，B089，HTML S6.I1.i3.p1.1

**Original:** Volume Distribution Optimization : We analyze the volume distribution among different parts and ensure a balanced composition by removing or merging small floating parts and filtering out objects where a single part dominates excessively (e.g., cases where the alpha channel of the rendered image overlaps with the model rendering by up to 90%). The example data filtered out by this rule is shown in Figure 9 (c).

**中文:** 体积分布优化：分析各部件体积分布，移除或合并小漂浮部件，滤掉单部件过度占主导的物体，以保持组成均衡；例如渲染图alpha通道与模型渲染重叠达到90%的情形。图9(c)展示滤除例。

<a id="page-14"></a>

### 原PDF p14

<a id="F009"></a>

### 图9｜原PDF p14

![Figure 9](assets/F009.png)

<a id="B106"></a>

**Source:** p.14，B106，HTML S6.F9

**Original:** Figure 9 : Examples of data filtered out by rules.

**中文:** 图9：被不同规则滤除的数据示例。

**教学读图（我们的解释）：** 依(a)网格数、(b)连通碎片、(c)归一化部件体积等筛选条件看被滤掉样本；这里是样例网格，不是统计分布图，也不是模型失败输出。过滤提高监督质量，也让真实扫描/碎片化目标离训练分布更远。

<a id="B090"></a>

## 6.3 非模态分割结果

**Original:** 6.3 Amodal Segmentation Results

**中文:** 6.3 非模态分割结果

<a id="B091"></a>

**Source:** p.12，B091，HTML S6.SS3.p1.1

**Original:** To evaluate the amodal segmentation task, we further incorporate SAMPart3D and completion methods to perform amodal segmentation on the PartObjaverse-Tiny dataset. The quantitative comparison is presented in Table 4 .

**中文:** 进一步结合SAMPart3D和补全方法，在PartObjaverse-Tiny上评估完整非模态分割任务。定量见表4。

<a id="page-13"></a>

### 原PDF p13

<a id="T004"></a>

### 表4｜原PDF p13

![Table 4](assets/T004.png)

<a id="B097"></a>

**Source:** p.13，B097，HTML S6.T4

**Original:** Table 4 : 3D part amodal segmentation results on PartObjaverse-Tiny, reported in Chamfer Distance, IoU, F-Score and Success Rate.

**中文:** 表4：PartObjaverse-Tiny上的三维部件非模态分割，图注称报告CD、IoU、F-Score与成功率。

**教学读表（我们的解释）：** 先确认行是指标/方法，列是Overall或类别；CD越低越好，IoU/F越高越好。每项是作者报告而非本地复现。表2/4图注声称成功率但实际缺该行；不自行补数字。宽表可独立滚动或点图放大，核心数值摘录见下方。

仅摘录以上指定行与总体列；原图保留类别列、方法行和指标方向。未确认的有效样本分母不补造。

| 接SAMPart3D完整分割 | CD↓ | IoU↑ | F↑ |
| --- | --- | --- | --- |
| VAE | .178 | .347 | .473 |
| 完整 | .134 | .455 | .570 |

<a id="B092"></a>

## 6.4 更多消融

**Original:** 6.4 More Ablation Analysis

**中文:** 6.4 更多消融

<a id="B093"></a>

**Source:** p.12,13，B093，HTML S6.SS4.p1.1

**Original:** Semantic and Instance Part Completion. Traditionally, segmentation definitions fall into two categories: semantic segmentation and instance segmentation. Similarly, we process our 3D parts from the ABO dataset according to these two settings. For example, in the semantic part completion setting, we consider all four chair legs as a single part, whereas in the instance part completion setting, they are treated as four separate parts. Our model is capable of handling both settings effectively. We train on the mixed dataset and present the completion results for a single bed using the same model weight, as shown in Figure 8 .

**中文:** 语义与实例部件补全。通常分割有语义分割、实例分割两类，我们也按两种设置处理ABO。例如语义部件补全把四条椅腿视为一个部件，实例部件补全则视为四个部件。模型能处理两者。在混合数据上训练，用相同权重展示一张床的结果，见图8。

<a id="F008"></a>

### 图8｜原PDF p13

![Figure 8](assets/F008.png)

<a id="B099"></a>

**Source:** p.13，B099，HTML S6.F8

**Original:** Figure 8 : Ablation study of semantic and instance part completion.

**中文:** 图8：语义和实例部件补全消融。

**教学读图（我们的解释）：** 区分semantic把同类床/椅部件合并为一个、instance逐个分开。颜色对应分组而非置信度；同权重能处理两种提示，不代表自动判断语义粒度。

<a id="B094"></a>

**Source:** p.12，B094，HTML S6.SS4.p2.1

**Original:** Necessity of Context-Aware Attention. To emphasize the importance of our proposed context-aware attention block, we provide both quantitative analysis (refer to Section 4.3 ) and qualitative comparisons. As shown in Figure 10 , the absence of context-aware attention results in a lack of guidance for completing individual parts, leading to inconsistent and lower-quality completion outcomes.

**中文:** 上下文注意力的必要性。除4.3节的定量分析，还给定性比较。图10中缺上下文注意力导致单部件补全缺少引导，结果不一致且质量较低。

<a id="page-15"></a>

### 原PDF p15

<a id="F010"></a>

### 图10｜原PDF p15

![Figure 10](assets/F010.png)

<a id="B107"></a>

**Source:** p.15，B107，HTML S6.F10

**Original:** Figure 10 : The absence of context-aware attention leads to a lack of guidance for completing individual components, resulting in inconsistent and lower-quality outcomes.

**中文:** 图10：缺少上下文注意力会使各部件缺少补全引导，结果不一致且质量较低。

**教学读图（我们的解释）：** 对齐同一输入，比较无context与完整方法的部件延伸/整体接合，再核右侧GT。去掉的是整体上下文功能，局部条件仍在；选择性个例不能给出平均收益。

<a id="B095"></a>

**Source:** p.12，B095，HTML S6.SS4.p3.1

**Original:** Qualitative Comparison of Different Guidance Scales. In Section 4.3 , we provide a quantitative analysis of various guidance scales. Additionally, We illustrate the qualitative comparison of different guidance scales in Figure 11 . Our findings indicate that excessively large or small guidance scales can adversely impact the final completion results. Through experimentation, we identify 3.5 as an optimal value for achieving balanced outcomes.

**中文:** 不同引导强度的定性比较。4.3节给出定量分析，图11进一步展示不同guidance scale。太大或太小均损害最终结果，实验选择3.5作为平衡值。

<a id="F011"></a>

### 图11｜原PDF p15

![Figure 11](assets/F011.png)

<a id="B108"></a>

**Source:** p.15，B108，HTML S6.F11

**Original:** Figure 11 : Visualization of generated parts across different guidance scales.

**中文:** 图11：不同guidance scale生成部件的可视化。

**教学读图（我们的解释）：** 按scale列比较同一残片的生成结果，先看强引导是否出现不合理形状，再结合表3。强度改变条件组合，不增加观测；图不能解释表2/3数值冲突。

<a id="B098"></a>

**Source:** p.13，B098，HTML S6.SS4.p4.1

**Original:** Learning Rate Setting. During the fine-tuning stage, we experiment with a weighted learning rate approach, where the parameters of the denoising U-Net are set to 0.1 times that of the context-aware attention block. However, we observe that this approach results in unstable training and negatively impacts the final outcomes. We present the comparison of generated parts with different learning rate training setting in Figure 11 .

**中文:** 学习率设置。微调时试过加权学习率：去噪U-Net参数学习率为上下文注意力的0.1倍。但观察到训练不稳定、最终结果下降。原文说比较见图11。

<a id="F012"></a>

### 图12｜原PDF p15

![Figure 12](assets/F012.png)

<a id="B109"></a>

**Source:** p.15，B109，HTML S6.F12

**Original:** Figure 12 : Qualitative comparison of different learning rate settings.

**中文:** 图12：不同学习率设置的定性比较。

**教学读图（我们的解释）：** 比较相同部件在不同学习率策略下的细节和整体性；作者称去噪网络学习率为context的0.1倍会不稳定。正文误指图11，此处实际是图12；可视化不是多种子训练稳定性统计。

<a id="B100"></a>

## 6.5 更多三维部件非模态分割结果

**Original:** 6.5 More Results of 3D Part Amodal Segmentation

**中文:** 6.5 更多三维部件非模态分割结果

<a id="B101"></a>

**Source:** p.13，B101，HTML S6.SS5.p1.1

**Original:** In Figure 13 , we showcase additional examples of 3D part amodal segmentation applied to generated meshes from 3D generation models. Initially, we employ SAMPart3D [ 61 ] to segment the generated meshes, resulting in several surface masks. Subsequently, our model completes each segmented part, enabling the reconstruction of a consistent overall mesh by merging the completed parts. For instance, as demonstrated in Figure 13 , our model effectively completes intricate components such as glasses, hats, and headsets from the generated meshes. This capability supports a variety of downstream tasks, including geometry editing, geometry processing, and material editing.

**中文:** 图13展示更多生成模型所产网格的部件非模态分割。先用SAMPart3D得到若干表面mask，再逐个补全，通过合并补全部件得到一致的整体网格。模型能补出眼镜、帽子、耳机等精细组件，支持几何编辑、几何处理和材质编辑。

<a id="page-16"></a>

### 原PDF p16

<a id="F013"></a>

### 图13｜原PDF p16

![Figure 13](assets/F013.png)

<a id="B110"></a>

**Source:** p.16，B110，HTML S6.F13

**Original:** Figure 13 : More Results of 3D Part Amodal Segmentation.

**中文:** 图13：更多三维部件非模态分割结果。

**教学读图（我们的解释）：** 每组由生成网格、表面分割到完整部件，跟踪眼镜/帽子/耳机等小结构。颜色代表身份；可编辑的生成资产不等于在未知真实物体上恢复了准确内部。

<a id="B102"></a>

## 6.6 更多PartObjaverse-Tiny结果

**Original:** 6.6 More Results on PartObjaverse-Tiny

**中文:** 6.6 更多PartObjaverse-Tiny结果

<a id="B103"></a>

**Source:** p.13，B103，HTML S6.SS6.p1.1

**Original:** We present more qualitative results on the PartObjaverse-Tiny dataset in Figures 14 and 15 . Our method can effectively complete the details of parts and maintain overall consistency, which other methods cannot achieve.

**中文:** 图14、15展示该数据集更多定性结果。本文方法能补全部件细节、保持整体一致，而其他方法不能达到相同效果。

<a id="page-17"></a>

### 原PDF p17

<a id="F014"></a>

### 图14｜原PDF p17

![Figure 14](assets/F014.png)

<a id="B111"></a>

**Source:** p.17，B111，HTML S6.F14

**Original:** Figure 14 : More qualitative results on the PartObjaverse-Tiny dataset.

**中文:** 图14：更多PartObjaverse-Tiny定性结果。

**教学读图（我们的解释）：** 沿每一行只比较同一部件输入、基线、完整方法与GT，特别看薄壁和连通性；所有结果是作者选例。大图可点开放大，不用缩略图颜色相似替代几何指标。

<a id="page-18"></a>

### 原PDF p18

<a id="F015"></a>

### 图15｜原PDF p18

![Figure 15](assets/F015.png)

<a id="B112"></a>

**Source:** p.18，B112，HTML S6.F15

**Original:** Figure 15 : More qualitative results on the PartObjaverse-Tiny dataset.

**中文:** 图15：更多PartObjaverse-Tiny定性结果。

**教学读图（我们的解释）：** 按图14相同顺序阅读额外选例；检查生成是否贴合已观测面、隐藏延伸是否与GT一致。未给每例尺度和误差，不能凭视觉估毫米精度或总体成功率。

<a id="B104"></a>

## 6.7 局限和未来工作

**Original:** 6.7 Limitations and Future Works

**中文:** 6.7 局限和未来工作

<a id="B105"></a>

**Source:** p.13，B105，HTML S6.SS7.p1.1

**Original:** The outcome of HoloPart is influenced by the quality of input surface masks. Unreasonable or low-quality masks may lead to incomplete results. Therefore, a better approach moving forward would be to use our method to generate a large number of 3D part-aware shapes, which can then be used to train part-aware generation models.

**中文:** HoloPart结果受输入表面mask质量影响，不合理或低质量mask可能导致不完整结果。未来更好的方向是用本方法生成大量部件感知形状，再训练部件感知生成模型。

<section class="nearby-lesson" markdown="1">


<a id="lesson-transfer"></a>
### 给你的具体改造：两帧RGB-D下的部分椅子

【研究假设，未运行】输入为两帧已标定RGB-D、同一椅子身份及左前腿残片。先融合实测面，用射线区分surface、已知free-space与unknown，保留相机和局部归一化变换；再在HoloPart两路条件前插入这三态通道。context读已测椅架和身份置信度，local读腿残片；固定生成4个完整腿候选。占据达到提取盒边界时扩域，输出候选几何、证据覆盖和权重，而非只给一个“真形状”。

训练沿用完整部件速度监督，另拟加实测面保持与自由空间占据惩罚；未知区不能当空，也不能让生成结果自证真值。监督需完整部件GT、多视角可见性及独立物体划分。推理没有新权重训练；成本至少4候选采样、多帧投影和更大查询域。二维完整mask由候选投影，隐藏纹理仍需要另一个外观模型。

【同预算试验，未运行】固定100个GT资产、相同2视角和4候选：A原方法直接接残片，B三态条件和观测保持，C与B同参数/通道预算但合并unknown为空。报告全部样本失败、可见CD、隐藏IoU、候选覆盖、自由空间违规，并用后来显露视角独立淘汰候选。B减少可见破坏并增加隐藏覆盖是阳性；只减少自由空间违规而隐藏不增，说明约束没有决定未知；三组无差先查通道是否被用和遮挡是否足够。最强反例仍是相同观测、不同内部GT，没有新观测就不能识别真项。


</section>

<a id="page-10"></a>

## p10｜参考文献导航

此页为书目，不重复排印。原始PDF保留全部引用；引用编号随正文译文保留，但不代表每篇被引用论文都已独立审计。

<a id="page-11"></a>

## p11｜参考文献导航

此页为书目，不重复排印。原始PDF保留全部引用；引用编号随正文译文保留，但不代表每篇被引用论文都已独立审计。

## 术语：直觉、根因、作用与失败

| Term | 解释 |
| --- | --- |
| Amodal part / 完整部件 | 直觉是把拼在一起时看不见的接合面也补成可单独操作的部件；解决表面分类无法生面的问题。作用在生成输出而非mask标签；删去生成只剩表面片；无可见种子/内部多解最易失败。 |
| Cross-attention / 交叉注意力 | query带着残片位置向另一组点的key/value取信息；解决局部残片不知道整体角色。作用在条件表示；删除context仍能生成但失去整体约束；mask错会检索出自洽的错误角色。注意权重不是物理观测置信度。 |
| Latent flow matching / 潜空间流匹配 | 在压缩坐标中学习从噪声到形状的速度，避开直接生成高密度网格。作用是训练速度回归/测试积分；删条件会退成先验采样；训练未含的拓扑与多模态平均是失败源。潜码不是米。 |
| Occupancy / 占据场 | 查询任意3D位置在实体内还是外，解决网格顶点数可变的问题；解码后等值面成网格；删decoder潜码不能直接编辑；薄壁采样不足、局部盒裁断会漏面。未知占据不等于已知空域。 |
| CFG / Classifier-free guidance | 把有条件与无条件预测差放大，强调已有条件而不新增测量；作用在采样速度组合；零引导靠先验，过强可能离开可解码分布；高scale破面是原文表3/图11的现象。 |
| UDF / Unsigned Distance Field | 点到表面的非负距离，用来处理非封闭输入而不依赖可靠内外符号；用于作者数据重网格。删去可能无法统一坏网格；相近薄片/接触面在重网格中合并时会改变GT。 |
| Local marching cubes | 只在局部盒采样占据等值面并连接三角面；节省全空间查询，但并非补全知识本身。扩大盒可消除裁断却增加成本；盒外真面无论潜码如何都不会出现。 |

## 深层诊断卡

| 字段 | 诊断 |
| --- | --- |
| 表面症状 | 输出部件好看却缺接合面、细杆断裂、几何越界或真实隐藏拓扑错误。 |
| 第一层根因 | mask漏/并身份、残片采样缺细节、局部提取盒截断、条件生成偏常见模板。 |
| 第二层根因 | 分类表示不能创建隐藏几何；真实遮挡与资产过滤的结构性域错配；不可观测多解；成功样本指标和单GT目标盲区。 |
| 方法作用点 | 双尺度条件缓解角色/细节信息损失，完整部件先验提供缺面；未增加推理时真实观测。 |
| 隐含前提 | 部件已被发现且mask可信，整体坐标可靠，训练先验及提取域覆盖真实隐藏形状。 |
| 失败触发器 | 完全隐藏无种子、细面漏采、错身份跨帧融合、真实扫描分布偏移、盒外隐藏长结构。 |
| 迁移必要条件 | 区分实测面/射线自由空间/未知；保存相机尺度及部件对应；多候选和独立显露GT。 |
| 反证实验 | 输入完全同形而内部GT不同；新增判别视角前后比较；固定潜码只改提取bbox；同预算三态对照。 |
| 证据边界 | 18页PDF及正文HTML核验，代码固定修订选定文件检查；作者实验未复现。表2/4缺success、t范围/网络名/CFG及表间协议冲突未解决；迁移和18个ideas均未运行，新颖性未确认。 |
