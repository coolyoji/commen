# OmniLatent：全文中英对照

**原文：** OmniLatent: Unified Latent for 3D Part Modeling

**出处：** [arXiv:2611.09055v1](https://arxiv.org/abs/2611.09055v1)，首发2026-11-06；阅读2026-12-07；正式会议/期刊未核实。

**作者（PDF p.1）：** Yang, Yunhan; Zhao, Yunfei; Lai, Zeqiang; Lin, Qingxiang; Xu, Jiachen; Wang, Minxiu; Han, Xintong; Yue, Xiangyu; Liu, Xihui; Guo, Chunchao。

**元数据差异：** arXiv摘要页列9位作者；PDF首页列10位，在Zeqiang Lai后含Qingxiang Lin。此处以PDF署名为主，source_map同时保留两套列表；未推断差异原因。作者单位、邮箱和贡献符号未逐项翻译，正文、图表和公式不因此省略。

**许可与范围：** 原文CC BY 4.0，保留作者、出处与原文；中文为翻译，阅读注释为解释。完整16页可选中文本PDF（pdf-text），以arXiv HTML恢复语义顺序，131块含2个无编号公式、13图、8表，另保留99条书目。英文原文保留引文标记；中文采用作者术语。

**任务边界：** 本文amodal part completion输入含完整几何，不证明从真实局部观测恢复隐藏实例几何。独立[精读长文](../omnilatent.md)保留完整分析。

<!-- teaching-guide:start -->

<a id="guide-start"></a>
## 先认清两个任务：造出椅子，还是把已有椅子分完整？

**2026-12-13重写。** 用“桌沿挡住后腿与横撑的椅子”作教学例子，原图仍为作者对象。English与中文逐段对应，额外中文说明单列。后半部16页对照、13图、8表、2式与书目及[研究长文](../omnilatent.md)保留。作者结果未本地复现，代码与权重的未核验状态没有变成复现成功。

**English:** OmniLatent learns to represent geometry, appearance and part identities together, then generates such an asset from an image. Its separate amodal adapter takes holistic geometry and a partial mask for every part, and recovers complete part geometry, including internal surfaces. These conditions provide more information than an incomplete real scan.

**中文：** OmniLatent学习一起表示几何、外观和部件身份，再从图像生成这种资产。另一个非模态适配器输入整体几何和每部件局部mask，恢复完整部件几何，包括内部表面。这些条件比残缺真实扫描提供的信息更多。

**讲解：用椅子说清。** 完整整体网格给出了椅子的外形，但腿伸入座面的内部接头，可能没有出现在整体外表面上。适配器既补部件归属，也恢复完整部件的未见或内部几何，不能缩成“只给已有面上色”。它的便利条件是已有整体几何、每部件均有局部mask；不是只凭残缺扫描发现所有缺件。整体几何来自基础生成器，也可能出错，不能当实测。

本文与你相关的子问题是：**已见部件怎样保住位置，未知部分怎样留容量，不同部件怎样协调？** 迁移要保留这种结构，并撤掉“完整几何已经正确、所有部件都露过一点”的便利前提。[S009–S012](#S009)、[F004](#F004)。

<a id="guide-input"></a>
## 一张图怎样变成带颜色、部件编号的资产？

### 第一步：训练表面上的一个点，存了什么？

完整训练椅子采N个点，每点16个数：位置3、法向3、锐边标记1、RGB 3、部件ID 6。它们依次说明在哪里、朝哪边、是否边缘、什么颜色、属于哪组。**这是训练资产表示，测试照片并未提供背面16维真值。**

6-bit ID是六位二进制，最多表示64个内部编号。物体内编号随机分配，编号3不保证在每把椅子上都叫椅腿。它解决“哪些点属于同一可编辑组”，不自动解决跨物体语义或跨视角身份。直接把两个视角的编号3对应起来，可能施加错误一致性。

### 第二步：把大资产压缩，再检查能否还原

**English:** The multi-attribute VAE compresses an asset into a shared latent representation and decodes its attributes back. Sharing makes geometry, colour and labels refer to the same object and surface positions. It can still lose a thin leg or assign the wrong label.

**中文：** 多属性VAE把资产压为共享潜在表示，再解码还原属性。共享让几何、颜色、标签依托同一物体和表面位置，但仍可能压掉细腿或给错标签。

VAE可先理解为带分布约束的压缩—还原器。体素查询从采样点读取信息，得到latent tokens；token是一块特征记录，不等于一个真实部件；latent也不是点云直接复制。解码头通过它们查询几何和属性。

先查询SDF，取零水平集为表面；再在相关位置查询形变、颜色与ID。SDF定表面在哪里，形变细调位置，颜色与ID依托同一几何。独立造网格再分割时，细腿若已粘座面就难正确贴标签；共享表示试图减少这类错位。但SDF若漏掉横撑，ID头不能仅靠贴标签恢复真实横撑。

![F002，PDF p.4：左侧学习多属性表示，右侧学习从图像生成该表示](assets/F002.png)

**讲解：分两段读图2。** 左端Uniform Sampling和Sharp Edge Sampling覆盖表面与边缘；Cross Attention让体素查询读取点特征；OLAT经Self Attention，再分向Geometry、Deformation、Appearance、Part ID。底部色块是属性类别，不是置信度。右侧是另一训练阶段：图像和噪声生成Omni Latent，再用已学解码器还原。完整测试物体没有从左端进入单图生成。

![F002左侧局部，PDF p.4：采样点进入共享表示，再分向几何、形变、颜色和部件ID；保留完整图供核对](assets/F002-vae.png)

**讲解：只跟左半图的一条路径。** 从左侧点特征进入注意力，先停在共享latent，再向下找几何输出。此处的训练问题是“编码后能否把原资产还原”；它不是“测试时从照片发现真实背面”。再跟属性分支，检查颜色与ID依附哪个表面。共享一个表示方便对齐，却也会共同继承表面缺失。

### 第三步：从图像与噪声走到资产编码

训练资产的VAE编码是终点，随机噪声是起点。Rectified flow训练网络在中间位置预测朝终点移动的方向。测试只有图像与噪声，多步积分得到latent，再解码资产。

**English:** The image condition steers a path through latent space; it does not measure the hidden back of the chair. Two generated chairs can agree with the front view and disagree about a rear brace the image never reveals.

**中文：** 图像条件引导潜在空间路径，不是背面测量。两把生成椅子可以都符合正面图，却对图中从未显露的横撑给出不同答案。

![F002右侧局部，PDF p.4：图像条件与噪声用于生成Omni Latent，随后才交给固定解码器](assets/F002-generation.png)

**讲解：只跟右半图的一条路径。** 先找图像条件和噪声入口，沿生成网络走到Omni Latent，再回想左图已经学好的解码器。照片条件决定往哪类编码走，解码器负责把编码展开成资产；两者不是同一次训练。右侧图框看起来更短，也不表示其训练数据、积分成本或隐藏不确定性更少。

错误可能沿途积累：训练压缩漏薄结构 → 生成器学到不完整形态 → 解码得到协调但缺件资产 → 适配器在错几何上分部件。最后标签协调，不足以反证最初几何正确。

<a id="guide-completion"></a>
## 补全接口：哪些记录有位置，哪些留给未知？

现在使用作者适配器条件：**已经给完整椅子几何，每个部件都有局部表面mask。** 座面、椅背、各腿都有身份入口，只标了一部分表面。任务是补完整这些部件，并非确认完全没露出的新部件存在。

![F004，PDF p.7：右上图例区分两类token，中间部件分组，底部完整部件；左侧是作者机器人](assets/F004.png)

### 第一步：把看见的部件锚住

实色格是RoPE-anchored tokens。RoPE（rotary positional embedding，旋转位置编码）在注意力中加入相对位置，让已见特征与位置关联。不仅知道“这是腿”，还知道它来自前方下部。

**English:** Positional anchoring tells attention where an observed feature belongs. It helps preserve correspondence but cannot verify the supplied location or mask. Wrong evidence can be anchored as firmly as correct evidence.

**中文：** 位置锚告诉注意力已见特征属于哪里，有助保持对应，却不能核验位置或mask正确。错证据也可能被同样牢固地锚住。

删除后特征仍在，位置关联变弱；相似腿、对称结构和错位mask最危险。位置编码不能替代相机标定与点对应。

### 第二步：给未知留尚未指定位置的容量

斜纹格是no-RoPE completion tokens，不预绑已见位置。只复制可见点附近的记录，隐藏部分可能被限制在可见位置周围；自由token缓解这一限制，但仍靠完整几何与先验决定放什么，不能把自由度当新增证据。

容量按可见体素数分配，夹到平均token数的0.5–1.5倍；训练自由token20–40%、推理30%、补全token损失权重5。这是容量与训练权重，**不是隐藏区30%置信度**。巨大椅背只露小角时，可见大小就可能低估需要的隐藏容量。

### 第三步：部件内部交流，再跨部件协调

虚线框是一组部件token，不是视角。Part Attention在部件内交流，Full Attention在座面、靠背和腿之间交流；完整几何经交叉注意力提供形状条件。局部保细节，全局帮助连接。

**English:** Alternating local and global attention lets a part use its own evidence and the rest of the object. The full-shape condition supplies surface locations. If it is wrong, global agreement can make all parts consistently follow the same wrong shape.

**中文：** 交替局部与全局注意力让部件利用自身与全物体信息。完整形状条件提供表面位置；若条件错误，全局协调也可能使全部部件一致地跟随错形状。

图4自上而下是：部分归属 → 有锚与自由记录 → 两类通信 → 完整部件。左侧颜色区分归属，不是距离或置信度图。图解释计算组织，不证明隐藏部件真实。

最强反例是横撑从未露出，源接口也没有它的局部mask。这不是token稍少，而是缺身份入口。训练还过滤至少四部件各缺失超过60%的对象，不能据此推出最重真实遮挡已验证。[S012](#S012)、[C004](#C004)。

<a id="guide-math"></a>
## 两式分别教会“还原”和“生成”

### E001：压缩后哪些东西必须还原？

[E001](#E001)相加KL、SDF、形变、外观和部件目标，权重依次 $10^{-6},1,0.1,1,1$。重建信号来自完整训练资产；KL约束编码分布，帮助后续生成。这些是训练损失，不是测试时能查询的背面答案。

SDF项约束表面位置，颜色和ID不能替代它；形变项约束细化位置；外观项保颜色；部件项保内部编号；KL组织潜在分布。删KL可能更易记忆资产，却使从噪声生成困难。这里是机制解释，实际效果须同预算消融。

渐进使用900K几何、300K纹理、20K部件资产，是利用丰富监督帮助稀缺标签，不是假定20K标签足以学全部三维形态。比较时若预训练数据不同，收益不能全归于单个模块。

### E002：“速度”不是椅子在物理空间移动

**English:** Noise is the starting code and a training asset code is the endpoint. The velocity predictor sees a point between them and learns their displacement. At inference the endpoint is unknown, so numerical integration follows predicted velocity instead.

**中文：** 噪声为起点、训练资产编码为终点，速度预测器看到两者之间的点，学习端点位移。推理终点未知，只能积分跟随预测速度。

[E002](#E002)中 $z_0$ 为噪声、$z_1$ 为训练编码、$t$ 为进度、$z_t$ 为插值、$c$ 为图像及可选mask、$v_\theta$ 为更新方向。**教学例：** 简化一维编码从2到6，中点4，目标位移4。真实编码高维，数字不来自论文。

去条件仍可能生成合理椅子，却失去当前实例线索。多积分几步不揭露照片没有的横撑。测试不重训VAE，也不用测试隐藏真值作损失。

<a id="guide-results"></a>
## 74.18和0.08，回答的是不同问题

### 问题一：标签更准确了吗？

74.18是mask引导的表面部件mIoU。在相同生成表面下最强基线56.01、本方法74.18；真值表面上，无mask62.42、有mask76.53。几何来源与提示信息不同，不能混称隐藏恢复率。[T001](#T001)、[T002](#T002)。

**讲解：为什么表面来源关键？** 在同一漏横撑网格上，标签方法可以公平比谁分已有面更好，却未必因漏横撑受到完整三维惩罚。给真值表面等于先替算法解决几何；加mask又增加身份线索。数字不能省略这些条件。

表8的Part-ID-only 67.69、去CA-RoPE 69.20、完整74.18支持联合属性与条件位置的作用。但前者改了联合属性，后者改了条件位置；数据、参数、预算仍需核对，不能称每个差值为完全隔离单因素效应。[T008](#T008)。

### 问题二：锚与全局交流有用吗？

| 表5设置 | 实际拿掉什么 | 部件CD ↓ | F0.05 ↑ |
| --- | --- | --- | --- |
| 完整 | 两种机制保留 | 0.08 | 0.78 |
| 去surface RoPE | 已见token位置锚 | 0.15 | 0.64 |
| 去full-attn | 跨部件全局通信 | 0.13 | 0.68 |

作者报告，非本地复现。CD为归一化距离，不是毫米；F0.05依赖原阈值。200例测试在四个yaw取最优，减弱朝向错误惩罚，不能当相机坐标精度。[T005](#T005)。

**English:** These ablations support anchored observations and cross-part communication for completing part geometry, including internal regions, given a holistic shape and partial masks for every part. They do not test discovering a wholly unprompted part from an incomplete scan.

**中文：** 消融支持在整体形状和每部件局部mask条件下，用位置锚与跨部件通信补完整部件几何，包括内部区域；没有检验从残缺扫描中发现完全无提示的部件。

![F013：作者失败样例，先看表面和归属，再检查对称与分裂；不是置信度图](assets/F013.png)

在每个对象内检查对称部件、错误分裂，再对照mask和表面。图显示症状，不单独确定唯一根因或失败比例。单视图连通性不明确是可能解释，不能冒充作者量化结论。

<a id="guide-transfer"></a>
## 真实遮挡迁移：先撤掉“全几何、全ID已知”

**以下研究假设全部未运行。** 桌沿后的椅子输入RGB-D、相机与可见mask。改适配器入口：一条接实测点、射线、噪声；另一条接完整生成先验。实测带位置锚，未知留自由token，并增加尚未出现的部件槽，使横撑不用先在mask里点名。

训练用独立CAD渲染遮挡，完整CAD给隐藏SDF和部件监督；可见损失守表面与自由空间；ID通过置换匹配避免随机编号错配；跨视角只在可靠对应处约束。测试输出K候选及来源。成本含未知槽、通道、K次解码与渲染，需同总token、训练与调用预算。

可迁移的同构结构是“保住带位置的局部证据，并给未指定部分容量”。最危险错配是源完整几何可靠，目标生成先验有错；若不分来源，全局注意力会广播错误。

二维mask可由候选投影，但表面ID分数不证明隐藏轮廓或RGB。可见三维可借统一坐标对齐属性，生成必须服从实测。完整三维amodal最需未知槽和可撤销候选，要在撤掉正确全几何与全ID后重测。

### Idea 1：换错完整几何，输出跟谁走？高优先检验前提

同可见输入分别配正确几何、漏横撑几何和部分实测。比较源接口、分来源改造、删来源标记，同token与计算。新实测抵制错先验为阳性；总跟先验走为阴性；输入无判别信息为无信号。贡献是量出便利条件影响，风险是改造组训练不足，需同调参预算。

### Idea 2：可见大小代表隐藏容量吗？有条件失败诊断

同CAD只移遮挡物，让大靠背露小角、小部件充分可见。同总token比可见比例分配、均分和不确定容量，报隐藏召回、碎片、可见保持、时间。救回真实大部件而不增碎片为阳性；只多碎片为阴性；遮挡均匀为无信号。贡献是挑战容量代理，风险是容量收益与更难优化混淆，需重复种子。

### Idea 3：新视角让部件出生，也让假部件消失吗？连接三维amodal

先给无横撑线索视角，再给显露视角。比较未知槽、源接口、删跨视角更新，同K、参数、渲染。新增真部件且撤销假部件为阳性；只增不删为阴性；新视角仍不可辨为无信号。贡献是部件存在性的可撤销推断，风险是对应错误假装成结构变化。它是后续方向，非源结果。

### 深层诊断卡

**症状：** 彩色分解完整，背面漏件。**第一层根因：** 先验、身份入口、容量错。**第二层根因：** 结构相关缺失与全几何/全ID前提错配，单图不可辨。**作用点：** 统一坐标、位置锚、自由容量与通信。

**隐含前提：** 几何可用、各部件有提示、可见大小代理合理。**触发器：** 全隐藏部件、错mask/相机/先验。**迁移条件：** 分来源、未知入口、可靠对应、独立隐藏评价。**反证：** 换先验、移遮挡、加视角。**证据边界：** 给定几何的作者协议，目标改造未运行，合理生成不等于真实恢复。

<a id="source-reading"></a>
## 完整逐段对照：回原页核验

以下保留原有中英对照、图表、两式。Original是许可范围内原文，导读English是另写的教学释义。


<!-- teaching-guide:end -->

## 页码索引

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
- [PDF p.13](#P13)
- [PDF p.14](#P14)
- [PDF p.15](#P15)
- [PDF p.16](#P16)

## 共享原式索引

- [E001](#E001)：p.5，VAE多任务目标；原文无编号。
- [E002](#E002)：p.5，flow速度匹配；原文无编号。

<a id="P01"></a>
### PDF p.1

## OmniLatent：用于三维部件建模的统一潜在表示

<a id="S001"></a>
**Source:** p.1 S001

**Original:** OmniLatent: Unified Latent for 3D Part Modeling

**中文:** OmniLatent：用于三维部件建模的统一潜在表示

<a id="F001"></a>
### F001 单图统一生成

**Placed near:** S003；**Source:** p.1 C001

![单图统一生成](assets/F001.png)

<a id="C001"></a>
**Source:** p.1 C001

**Original:** Figure 1. OmniLatent generates geometry, deformation, appearance, and coherent surface part IDs from a single image in a unified latent space.

**中文:** 图1。OmniLatent在统一潜在空间中，根据单张图像生成几何、形变、外观以及相互协调的表面部件ID。

**阅读注释（解释）：** 统一生成展示；视觉合理性不是实例隐藏几何的真值证据。

<a id="S003"></a>
**Source:** p.1 S003

**Original:** 3D part decomposition is a central capability for editable asset creation, yet existing workflows typically segment a completed mesh as a post-processing step, making the result sensitive to geometric artifacts, texture ambiguity, and limited part-level annotations. We present OmniLatent, a unified latent modeling framework for 3D part decomposition. Instead of predicting part labels in isolation, OmniLatent learns a shared latent space that jointly encodes geometry, deformation, appearance, and binary part IDs, allowing data-rich geometric and visual priors to support data-scarce part learning. Given a single input image, the base model generates geometry, deformation, texture, and surface part IDs in one pass, producing a part-aware 3D asset without a separate segmentation stage. We further tune the pretrained model for two extensions: a point-prompt adapter that maps arbitrary 3D point prompts with binary part IDs into latent tokens for full segmentation, refinement, and part subdivision, and an amodal part completion model that completes partial surface masks into a coherent full-object decomposition through dynamic per-part token allocation, cross-attention to the given geometry latent, and alternating part-local and global attention. Extensive experiments show that OmniLatent produces semantically meaningful part segmentations with precise boundaries, supports interactive part editing, and completes partial part observations while preserving global object consistency.

**中文:** 三维部件分解是创建可编辑资产的核心能力，但现有流程通常把分割完整网格作为后处理，因而容易受几何伪影、纹理歧义和部件标注不足影响。我们提出用于三维部件分解的统一潜在建模框架OmniLatent。它不孤立预测部件标签，而在共享空间联合编码几何、形变、外观和二进制部件ID，使数据丰富的几何与视觉先验支持标注稀缺的部件学习。基础模型输入单张图像，一次生成几何、形变、纹理和表面部件ID，无需独立分割阶段即可得到具有部件结构的三维资产。我们进一步微调预训练模型，支持两种扩展：点提示适配器将附有二进制部件ID的任意三维点提示映射为潜在token，用于完整分割、细化和部件细分；非模态部件补全模型通过动态分配每个部件的token、对给定几何潜变量进行交叉注意力，以及交替执行部件内部与全局注意力，把局部表面mask补为协调的完整物体分解。广泛实验显示，OmniLatent可生成语义有意义、边界精确的部件分割，支持交互编辑，并在保持物体全局一致性的同时补全局部部件观测。

<a id="P02"></a>
### PDF p.2

## 1. 引言

<a id="S004"></a>
**Source:** p.2 S004

**Original:** 1. Introduction

**中文:** 1. 引言

<a id="S005"></a>
**Source:** p.2 S005

**Original:** The creation of structured, editable 3D assets is a cornerstone of modern visual computing, supporting applications from game production and cinematic content creation to digital twins, robotic simulation, and interactive design. Recent image-conditioned 3D generative models ( Zhao et al., 2025c ; Hunyuan3D et al., 2025 ; Lei et al., 2025 ; Zhang et al., 2024 ; Li et al., 2025a ) can synthesize increasingly detailed geometry and appearance from a single image. However, their outputs are still mostly monolithic surfaces: the object may look plausible, but its semantic components are not explicitly separated. This missing part structure limits downstream editing, material assignment, animation, physical fabrication, and analysis, all of which require an object to be decomposed into coherent, addressable parts.

**中文:** 结构化、可编辑三维资产的创建，是现代视觉计算的基础，服务于游戏与电影内容制作、数字孪生、机器人仿真及交互设计。近期图像条件三维生成模型能够根据单张图像合成越来越精细的几何与外观，但输出仍大多是整体式表面：物体看起来合理，语义组成部分却未显式分离。部件结构的缺失限制了后续编辑、材质分配、动画、实体制造和分析；这些应用都要求将物体分解为协调且可单独寻址的部件。

<a id="S006"></a>
**Source:** p.2 S006

**Original:** A common solution is to first generate or reconstruct a full 3D asset and then run a separate part segmentation model ( Ma et al., 2025a ; Yang et al., 2024 ; Liu et al., 2025b ) . This post-hoc paradigm is convenient, but it decouples part reasoning from the generative representation that produced the asset. As a result, segmentation quality depends heavily on the input mesh quality and often degrades near thin structures, sharp boundaries, or texture-defined semantic transitions. It also makes part granularity difficult to control: a post-hoc segmenter may split visually coherent components, merge distinct functional parts, or produce boundaries that do not match the generated surface. For part-aware asset creation, the central problem is therefore not only to synthesize a plausible 3D object, but to generate a surface whose semantic part layout is coherent, editable, and aligned with geometry and appearance.

**中文:** 常见办法是先生成或重建完整三维资产，再运行独立部件分割模型。这种后处理范式很方便，却把部件推理与生成资产的表示分离。分割质量因而高度依赖输入网格，在细结构、锐边或由纹理定义的语义过渡处容易下降，也难控制粒度：可能拆散视觉上完整的组件、合并功能不同的部件，或产生与表面不一致的边界。因此，具有部件结构的资产创建，不仅要合成合理三维物体，还要生成语义布局协调、可编辑且与几何和外观对齐的表面。

<a id="S007"></a>
**Source:** p.2 S007

**Original:** Part decomposition poses an additional data challenge. Holistic geometry and texture data are relatively abundant, while high-quality 3D part annotations are much scarcer. Learning part segmentation directly from part labels alone therefore underuses the strong geometric and visual priors available in larger 3D asset collections ( Li et al., 2026 ) . Practical part cues are also often incomplete: single-view masks or sparse user interactions may only cover visible surface regions, while downstream editing and animation require complete object-level parts. Although 2D foundation models ( Zhao et al., 2025a ; Le et al., 2025 ) can provide useful masks or prompts, directly transferring their predictions to 3D remains ambiguous due to occlusion, viewpoint bias, and imperfect correspondence between image regions and 3D surfaces.

**中文:** 部件分解还有数据困难：整体几何和纹理数据相对丰富，高质量三维部件标注稀少。仅从部件标签直接学习，会浪费大规模资产库中的几何与视觉先验。实际线索也常不完整：单视图mask或稀疏用户交互只覆盖可见表面，而编辑和动画需要完整物体级部件。二维基础模型可以提供mask或提示，但将其直接投射到三维，仍受遮挡、视角偏差和图像区域与三维表面不精确对应的影响。

<a id="S008"></a>
**Source:** p.2 S008

**Original:** These limitations suggest that 3D part decomposition should not be treated as an isolated labeling problem. Instead, it should be grounded in a representation that already understands the object’s geometry and appearance. This motivates our core question: Can a unified latent space provide the geometric, visual, and semantic context needed for robust 3D part decomposition? Prior unified 3D representations have mainly focused on representation formats or holistic asset generation. For example, TRELLIS ( Xiang et al., 2024 ) unifies different 3D output formats, UniLat3D ( Wu et al., 2025a ) simplifies textured mesh generation, and UniPart ( He et al., 2025a ) explores geometry-part integration. In contrast, our goal is to use unified latent modeling as the foundation for 3D part decomposition, covering surface part segmentation and amodal part completion. Geometry, deformation, and appearance are generated together with part IDs because they provide the structural and visual evidence needed for reliable part boundaries.

**中文:** 这些限制说明，三维部件分解不应被视为孤立标签任务，而应依托已经理解几何与外观的表示。核心问题是：统一潜在空间能否提供稳健部件分解所需的几何、视觉和语义上下文？以往统一表示主要关注表示格式或整体生成，例如TRELLIS统一不同三维输出格式，UniLat3D简化带纹理网格生成，UniPart探索几何与部件整合。本文则以统一潜在建模支撑表面部件分割及非模态部件补全。几何、形变、外观与部件ID一起生成，因为它们为可靠的部件边界提供结构和视觉证据。

<a id="S009"></a>
**Source:** p.2 S009

**Original:** We present OmniLatent, a unified latent modeling framework for 3D part decomposition. As illustrated in Figure 1 , OmniLatent builds upon a voxel-query-based representation ( Lai et al., 2025a ) that encodes geometry, deformation, appearance, and binary part IDs into a shared OmniLatent space . The key design principle is to let data-rich modalities, especially geometry and appearance, shape a strong latent prior that can be transferred to data-scarce part decomposition. We first train a unified VAE that compresses heterogeneous surface-aligned fields into the same latent token space with a shared encoder and attribute-specific decoders. We then train an MM-DiT latent generator with rectified flow to synthesize this latent representation from a single image.

**中文:** 我们提出OmniLatent。如图1，框架建立在体素查询表示之上，将几何、形变、外观与二进制部件ID编码到共享空间。关键原则是让数据丰富的模态，尤其几何和外观，塑造可迁移到数据稀缺部件任务的强先验。首先训练统一VAE，用共享编码器和属性专用解码头，将异构但表面对齐的场压缩到同一token空间；再用rectified flow训练MM-DiT潜在生成器，从单图合成这种表示。

<a id="S010"></a>
**Source:** p.2 S010

**Original:** The base OmniLatent model is trained progressively. Large-scale geometry data first establishes a structural latent space, textured assets then align appearance with geometry, and a smaller set of part-aware assets finally teaches the latent space to decode coherent part IDs. This curriculum allows part learning to benefit from geometric and visual priors without requiring part annotations at the same scale as geometry or texture. At inference, the base model takes a single image and generates geometry, deformation, texture, and surface part IDs in one pass. When 2D segmentation masks are available, they can optionally guide the desired part granularity; when they are absent, the same model still produces autonomous surface part segmentation from the single image.

**中文:** 基础模型分阶段训练：先用大规模几何建立结构潜在空间，再用带纹理资产对齐外观与几何，最后用较少部件标注资产学习协调的ID。部件学习由此利用几何和视觉先验，无需同等规模的部件标注。推理时，单图输入一次生成几何、形变、纹理和表面部件ID。有二维mask时可以引导粒度；没有时，同一模型仍从单图自主进行表面部件分割。

<a id="S011"></a>
**Source:** p.2 S011

**Original:** Beyond fully automatic segmentation, practical part editing requires interactive control ( Tsui et al., 2026 ) . We therefore tune the pretrained model with a point-prompted latent adaptation that represents each prompt as a 3D coordinate with a 6-bit binary part ID. A lightweight MLP maps an arbitrary number of such prompts into latent tokens, which are appended to the denoising sequence. This design avoids a positive-negative prompt formulation: different part IDs directly define distinct semantic groups, enabling full segmentation from sparse prompts, refinement of an existing segmentation, and subdivision of a coarse region into finer parts. Because the adapter is initialized from the pretrained latent generator, it reuses the same geometry, appearance, and part priors instead of learning an interactive segmentation model from scratch.

**中文:** 实际编辑还需要交互控制。因此，我们用点提示潜在适配微调预训练模型，把提示表示为三维坐标及6位二进制部件ID。轻量MLP将任意数量提示映射成token，附加到去噪序列中。该设计不用正负提示，而让不同ID直接定义不同语义组，支持从稀疏提示完成全部分割、修改已有分割和将粗区域细分。适配器从预训练生成器初始化，复用同一几何、外观和部件先验，无需重新学习独立交互分割模型。

<a id="S012"></a>
**Source:** p.2 S012

**Original:** We further extend OmniLatent to amodal part completion : given full object geometry and partial surface masks for all parts, the model completes them into a coherent full-object decomposition. The completion model allocates latent tokens dynamically according to the number of visible voxels assigned to each part, allowing larger parts to receive more representational capacity. For each part, RoPE-anchored tokens preserve observed surface evidence, while additional no-RoPE tokens flexibly represent unobserved regions. A geometry latent encoded by the VAE is injected through cross-attention, and alternating part-local and global attention layers balance fine-grained part completion with full-object consistency.

**中文:** 我们进一步将OmniLatent扩展为非模态部件补全：输入完整物体几何和所有部件的局部表面mask，补为协调的完整物体分解。模型依据每个部件的可见体素数量动态分配token，使大部件获得更多容量。各部件中，具有RoPE位置锚定的token保留已观察表面，额外不带RoPE的token灵活表示未观察区域。VAE编码的几何潜变量经交叉注意力注入，交替的部件内部与全局注意力兼顾局部细节和全物体一致性。

<a id="S013"></a>
**Source:** p.2 S013

**Original:** Our main contributions are summarized as follows:

**中文:** 主要贡献概括如下：

<a id="S014"></a>
**Source:** p.2 S014

**Original:** We propose OmniLatent, a unified latent modeling framework that generates geometry, deformation, texture, and surface part IDs from a single image in one pass, allowing geometric and visual priors to support 3D part decomposition with or without 2D segmentation mask guidance.

**中文:** 提出统一潜在框架OmniLatent，从单图一次生成几何、形变、纹理和表面部件ID，使几何与视觉先验支持有或无二维mask引导的部件分解。

<a id="P03"></a>
### PDF p.3

<a id="S015"></a>
**Source:** p.3 S015

**Original:** We tune the pretrained model for flexible part control, including point-prompted full segmentation, segmentation refinement, and part subdivision with arbitrary 3D point prompts encoded by binary part IDs.

**中文:** 通过微调支持灵活部件控制，包括将任意三维点提示编码为二进制ID，实现点提示完整分割、分割细化与部件细分。

<a id="S016"></a>
**Source:** p.3 S016

**Original:** We further adapt the pretrained latent model to amodal part completion with dynamic per-part token allocation and a RoPE/no-RoPE token design, preserving observed surface evidence while flexibly completing unobserved regions into coherent parts.

**中文:** 进一步适配预训练潜在模型，利用逐部件动态token分配及RoPE/无RoPE设计执行非模态部件补全，在保留观测表面的同时灵活补齐未观察区域。

<a id="S017"></a>
**Source:** p.3 S017

**Original:** Extensive experiments validate OmniLatent across single-image generation, controllable segmentation, prompt-based editing, and full-object part completion, demonstrating accurate part boundaries, effective user control, globally consistent completion, and competitive supporting geometry and appearance quality.

**中文:** 实验覆盖单图生成、可控分割、提示编辑和完整物体部件补全，验证精确部件边界、有效用户控制、全局协调的补全以及具有竞争力的辅助几何与外观质量。

## 2. 相关工作

<a id="S018"></a>
**Source:** p.3 S018

**Original:** 2. Related Work

**中文:** 2. 相关工作

## 2.1. 三维形状生成

<a id="S019"></a>
**Source:** p.3 S019

**Original:** 2.1. 3D Shape Generation

**中文:** 2.1. 三维形状生成

<a id="S020"></a>
**Source:** p.3 S020

**Original:** The field of 3D shape generation has evolved from lifting 2D diffusion priors to modeling native 3D distributions directly. Early influential works, such as DreamFusion ( Poole et al., 2023 ) , leverage Score Distillation Sampling (SDS) to optimize 3D representations using feedback from 2D diffusion models ( Rombach et al., 2022 ) . Zero-1-to-3 ( Liu et al., 2023 ) pioneered image-conditioned novel view synthesis, providing a critical foundation for multi-view pipelines ( Liu et al., 2024d ; Long et al., 2024 ; Shi et al., 2023 ; Liu et al., 2024c ; Zou et al., 2024 ) , which focus on generating consistent image sets to reconstruct geometry. To achieve more robust synthesis, recent research has gravitated toward native 3D latent diffusion. This paradigm utilizes Variational Autoencoders (VAEs) ( Dai et al., 2017 ; Wu et al., 2024 ; Zhao et al., 2024 ; Zhang et al., 2024 ; Li et al., 2024 ; Lan et al., 2025 ; Zhang et al., 2025a ; Hui et al., 2022 ; Koo et al., 2023 ; Chou et al., 2023 ; Shim et al., 2023 ; Li et al., 2023 ; Li et al., 2025a ; Huang et al., 2025a ) to compress complex 3D shapes into compact, geometry-aware latent spaces for effective generation. Notable examples include 3DShape2VecSet ( Zhang et al., 2023 ) for set-structured data, CLAY ( Zhang et al., 2024 ) for large-scale hierarchical modeling, TRELLIS ( Xiang et al., 2024 ) for unified representation formats, and 3DTopia-XL ( Chen et al., 2025c ) for primitive-based high-quality asset generation. Complementary to diffusion, autoregressive models like MeshGPT ( Siddiqui et al., 2024 ) and its successors ( Chen et al., 2024b ; Chen et al., 2025b ; Chen et al., 2024c ; Hao et al., 2024 ; Weng et al., 2024 ; Tang et al., 2025a ; Liu et al., 2025a ; Wang et al., 2025 ; Zhao et al., 2025b ) treat mesh generation as a sequential prediction task. While these methods have achieved high fidelity in holistic shape synthesis, they often struggle to model continuous multi-attribute details, such as precise geometric sharp edges, fine-grained textures, or parts, which remains an open challenge that we aim to address.

**中文:** 三维形状生成已从提升二维扩散先验，发展到直接建模原生三维分布。早期DreamFusion利用Score Distillation Sampling（SDS），以二维扩散反馈优化三维表示。Zero-1-to-3开拓图像条件新视图合成，为生成一致多视图并重建几何的流程奠定基础。为提高稳健性，近期研究趋向原生三维潜在扩散：用VAE把复杂形状压缩为紧凑的几何感知空间。代表包括处理集合结构的3DShape2VecSet、大规模分层建模的CLAY、统一表示格式的TRELLIS，以及基于图元生成高质量资产的3DTopia-XL。另一方向是MeshGPT及其后续自回归模型，将网格生成作为序列预测。虽然整体合成保真度已较高，这些方法仍难连续建模精确锐边、细纹理和部件等多属性细节，本文希望应对这一开放问题。

## 2.2. 三维纹理生成

<a id="S021"></a>
**Source:** p.3 S021

**Original:** 2.2. 3D Texture Generation

**中文:** 2.2. 三维纹理生成

<a id="S022"></a>
**Source:** p.3 S022

**Original:** 3D texture synthesis has evolved through three primary paradigms: optimization-based distillation, projection-based multi-view synthesis, and native 3D generation. Early influential works ( Chen et al., 2023 ; Lin et al., 2023 ; Qian et al., 2024 ; Wang et al., 2023 ) utilize Score Distillation Sampling (SDS) ( Poole et al., 2023 ) to iteratively optimize 3D appearance from 2D diffusion priors. While capable of producing detailed textures, these optimization-based methods are computationally expensive and frequently suffer from the “Janus problem”. To address efficiency, another line of research ( Huang et al., 2025b ; He et al., 2025b ; Zeng et al., 2024 ; Zhao et al., 2025c ; Zhang et al., 2024 ) employs a projection-based paradigm, where consistent multi-view images are generated and then “painted” back onto the 3D surface. Related refinement pipelines further enhance low-quality 3D inputs through coupled texture and geometry updates ( Ryu et al., 2025 ) . Although Multi-view Diffusion models ( Liu et al., 2024d ; Long et al., 2024 ) improve global consistency by conditioning on geometric maps, the inherent limitations of the painting process often lead to visible seams and misalignments with fine-grained geometric features. To overcome these artifacts, native 3D texture generation seeks to synthesize appearance directly within 3D space. While recent native 3D texture generation frameworks ( Lai et al., 2025b ; Chen et al., 2025a ; Liu et al., 2024b ; Yu et al., 2023 ; Yu et al., 2024 ; Yuan et al., 2025 ) have explored predicting colors for points or UV maps by conditioning on fixed geometry, such decoupled generation often struggles to maintain strict coherence between the synthesized texture and the underlying structure.

**中文:** 三维纹理合成主要有三类：基于优化的蒸馏、基于投影的多视图合成和原生三维生成。早期方法使用SDS从二维扩散先验迭代优化三维外观，虽有细节，但计算昂贵且常有Janus问题。为提升效率，另一类方法生成一致多视图，再将其绘制回三维表面；相关细化流程还联合更新纹理和几何以改善低质量输入。多视图扩散通过几何图条件改善全局一致性，但绘制本身的限制仍造成可见接缝和与细几何不对齐。原生三维纹理生成试图直接在三维空间合成外观。近期方法在固定几何上预测点颜色或UV图，但解耦生成往往难保持纹理与底层结构的严格协调。

## 2.3. 三维部件分解与生成

<a id="S023"></a>
**Source:** p.3 S023

**Original:** 2.3. 3D Part Decomposition and Generation

**中文:** 2.3. 三维部件分解与生成

<a id="S024"></a>
**Source:** p.3 S024

**Original:** Beyond global shape synthesis, recent research has increasingly prioritized part-aware 3D assets to achieve fine-grained control and structural editability ( Zhao et al., 2026b ; Zhu et al., 2026 ; Su et al., 2026 ) . One major direction partitions existing 3D surfaces into semantic parts ( Ma et al., 2025a ; Yang et al., 2024 ; Liu et al., 2025b ; Deng et al., 2025 ; Zhu et al., 2025 ; Paul et al., 2025 ) . These methods are effective for organizing completed meshes ( Hadgi et al., 2026 ; Jin et al., 2026 ) , but their outputs are inherently tied to the quality of the input surface and the available segmentation cues. Complex boundaries, thin structures, and texture-dependent semantic transitions remain difficult when part prediction is decoupled from the representation that models geometry and appearance.

**中文:** 除整体形状合成，研究越来越重视支持精细控制和结构编辑的部件化资产。一条主线把现有三维表面划分为语义部件。这能组织完整网格，但输出天然受输入表面质量及可用分割线索制约。当部件预测与几何外观表示分离时，复杂边界、细结构和纹理依赖的语义过渡仍困难。

<a id="S025"></a>
**Source:** p.3 S025

**Original:** Another line of research focuses on the direct synthesis of part-aware 3D assets ( Yan et al., 2025 ; Li et al., 2025b ; Yang et al., 2025c ; Lin et al., 2025 ; Tang et al., 2025b ; Dong et al., 2025 ; Ding et al., 2025 ; He et al., 2025a ; Yang et al., 2025a ; Zhang et al., 2025b ) . Early attempts in this category utilized 2D part-mask supervision to guide multi-view reconstruction ( Liu et al., 2024a ; Chen et al., 2024a ) , though they frequently inherited the view-inconsistency issues of their underlying 2D priors. More recent methods introduce structured latent frameworks or part-specific representations to improve controllability and coherence ( Jin et al., 2025 ; Zhao et al., 2026a ; Gu et al., 2026 ; Lin et al., 2026 ) . In contrast, OmniLatent focuses on surface part segmentation within a unified latent space that also models geometry, deformation, and appearance. This allows part prediction, prompt-based refinement, and amodal part completion to reuse the same aligned geometric and visual priors rather than treating parts as isolated clusters or post-hoc labels.

**中文:** 另一主线直接合成部件化资产。早期工作借二维部件mask监督多视图重建，常继承二维先验的视图不一致。更新方法引入结构化潜在框架或逐部件表示来增强控制和协调。相比之下，OmniLatent聚焦共享空间中的表面部件分割，同时建模几何、形变和外观，使预测、提示细化和非模态补全复用同一组对齐先验，而非把部件当作孤立聚类或后处理标签。

<a id="P04"></a>
### PDF p.4

<a id="F002"></a>
### F002 统一表示与分阶段训练

**Placed near:** S028；**Source:** p.4 C002

![统一表示与分阶段训练](assets/F002.png)

<a id="C002"></a>
**Source:** p.4 C002

**Original:** Figure 2. Unified Latent Modeling and Pretraining . OmniLatent performs 3D part decomposition through unified latent modeling. Geometry, deformation, appearance, and binary part IDs are encoded into a shared OmniLatent space, then generated by an MM-DiT backbone from an input image with optional 2D mask conditions. The aligned latent space allows geometric and visual priors to support surface part segmentation, and the pretrained model can further be adapted for point-prompted control and amodal part completion. The left branch shows the cascaded VAE decoder: SDF reconstruction defines the surface, whose vertices subsequently query deformation, appearance, and Part IDs from the same latent tokens.

**中文:** 图2。统一潜在建模与预训练。几何、形变、外观及二进制部件ID编码到共享OmniLatent空间，再由MM-DiT根据输入图像和可选二维mask条件生成。对齐空间让几何视觉先验支持表面分割，预训练模型还可适配点提示控制和非模态部件补全。左侧为级联VAE解码器：SDF重建先定义表面，其顶点随后从同一组token查询形变、外观与部件ID。

**阅读注释（解释）：** 几何、形变、外观、部件ID共享潜在表示；阶段数据规模不同。

## 3. 用于三维部件分解的统一潜在建模

<a id="S027"></a>
**Source:** p.4 S027

**Original:** 3. Unified Latent Modeling for 3D Part Decomposition

**中文:** 3. 用于三维部件分解的统一潜在建模

<a id="S028"></a>
**Source:** p.4 S028

**Original:** As shown in Figure 2 , OmniLatent casts 3D part decomposition as a unified latent modeling problem. Rather than learning part labels independently from geometry and appearance, we encode geometry, deformation, appearance, and part IDs into a shared OmniLatent space. This design has two goals. First, part predictions should be spatially aligned with the generated surface and appearance, so that boundaries can follow geometric and visual evidence. Second, scarce part annotations should benefit from the stronger priors learned from large-scale geometry and texture data. We first define a surface-aligned multi-attribute representation ( Section 3.1 ), then introduce the unified VAE ( Section 3.2 ), the image- and mask-conditioned latent generator ( Section 3.3 ), point-prompted segmentation and refinement ( Section 3.4 ), and amodal part completion ( Section 3.5 ). The base generator handles single-image part-aware asset generation with optional 2D mask guidance, while the point-prompted and completion models are adapted from the pretrained model and reuse the same OmniLatent representation.

**中文:** 如图2，我们将部件分解表述为统一潜在建模，而非脱离几何与外观独立学习标签。四类属性编码到共享空间，有两个目标：预测与生成表面和外观空间对齐，使边界遵循几何视觉证据；稀缺部件标注能利用大规模几何纹理先验。下文依次介绍表面对齐多属性表示（3.1）、统一VAE（3.2）、图像与mask条件生成器（3.3）、点提示分割细化（3.4）及非模态部件补全（3.5）。基础生成器支持单图和可选mask；提示和补全模型从其适配，复用相同表示。

## 3.1. 表面对齐的多属性表示

<a id="S029"></a>
**Source:** p.4 S029

**Original:** 3.1. Surface-Aligned Multi-Attribute Representation

**中文:** 3.1. 表面对齐的多属性表示

<a id="S030"></a>
**Source:** p.4 S030

**Original:** OmniLatent builds upon VoxSet ( Lai et al., 2025a ) architecture and representation, which inherits the set-structured cross-attention mechanism of 3DShape2VecSet ( Zhang et al., 2023 ) . Voxel queries provide an ordered spatial scaffold that can be evaluated at different resolutions, making them suitable for aligning surface attributes with latent tokens. Here, “ordered” refers to the spatial order induced by the voxel-query scaffold: each token corresponds to a spatial query location, while its sequence index has no independent semantic meaning. Our extension turns this scaffold into a multi-attribute representation where geometry, deformation, appearance, and part IDs are defined over the same object surface and compressed into a shared latent space.

**中文:** OmniLatent建立在VoxSet架构和表示上，继承3DShape2VecSet的集合式交叉注意力。体素查询提供可在不同分辨率求值的有序空间支架，适于将表面属性与token对齐。这里的有序指体素查询诱导的空间次序：每个token对应空间查询位置，序列索引没有独立语义。我们将其扩展为多属性表示，在同一物体表面定义并压缩几何、形变、外观和部件ID。

<a id="S031"></a>
**Source:** p.4 S031

**Original:** For a 3D object, we construct a VAE input point set $\mathbf{X}\in\mathbb{R}^{N\times 16}$ , where each point contains three aligned fields: a geometric field $\mathbf{P}\in\mathbb{R}^{N\times 7}$ , an appearance field $\mathbf{C}\in\mathbb{R}^{N\times 3}$ , and a part field $\mathbf{Q}\in\{0,1\}^{N\times 6}$ . The concatenated field is written as $\mathbf{X}=[\mathbf{P},\mathbf{C},\mathbf{Q}]$ .

**中文:** 对三维物体，构建VAE输入点集$\mathbf{X}\in\mathbb{R}^{N\times16}$；每点含三类对齐字段：几何$\mathbf{P}\in\mathbb{R}^{N\times7}$、外观$\mathbf{C}\in\mathbb{R}^{N\times3}$和部件$\mathbf{Q}\in\{0,1\}^{N\times6}$，拼接为$\mathbf{X}=[\mathbf{P},\mathbf{C},\mathbf{Q}]$。

## 几何场

<a id="S032"></a>
**Source:** p.4 S032

**Original:** Geometry field

**中文:** 几何场

<a id="S033"></a>
**Source:** p.4 S033

**Original:** The geometric foundation of the asset is represented by $\mathbf{P}$ , which contains 3D coordinates, surface normals, and a binary sharpness indicator. These samples supervise an SDF decoder used for surface extraction with Marching Cubes ( Lorensen and Cline, 1998 ) . Following recent high-quality 3D asset generation practice ( Zhao et al., 2025c ) , we combine uniform surface sampling with additional samples near sharp edges, so that the latent space observes both global shape and high-frequency structural cues.

**中文:** 几何基础由$\mathbf{P}$表示，包含三维坐标、表面法向和二值锐度指示器。这些样本监督SDF解码器，并通过Marching Cubes提取表面。沿用近期资产生成实践，把均匀表面采样与锐边附近额外采样结合，使潜在空间同时看到全局形状和高频结构线索。

## 外观场

<a id="S034"></a>
**Source:** p.4 S034

**Original:** Appearance field

**中文:** 外观场

<a id="S035"></a>
**Source:** p.4 S035

**Original:** The appearance field $\mathbf{C}$ stores RGB values sampled on the object surface. During watertight mesh processing, we preserve original face colors whenever possible; for adjusted faces, we assign colors through nearest-neighbor interpolation from the original surface. Since the processed faces are small, this strategy keeps texture supervision aligned with the reconstructed surface without introducing strong color noise.

**中文:** 外观场$\mathbf{C}$存储表面采样RGB。处理水密网格时尽量保留原面颜色；对调整后的面，从原表面最近邻插值赋色。处理后的面较小，因此能保持纹理监督与重建表面对齐，而不引入强颜色噪声。

## 部件场

<a id="S036"></a>
**Source:** p.4 S036

**Original:** Part field

**中文:** 部件场

<a id="P05"></a>
### PDF p.5

<a id="S037"></a>
**Source:** pp.4–5 S037

**Original:** The part field $\mathbf{Q}$ stores a 6-bit binary encoding of surface part IDs. This representation supports up to $2^{6}=64$ parts, which is sufficient for the fine-grained objects used in our part-aware training set. The codes are object-local rather than members of a global semantic taxonomy: during training, we randomly assign every part of each object a distinct 6-bit ID, so no cross-object correspondence between numerical IDs is required. Compared with RGB-coded part masks, binary part IDs are more stable under denoising: small continuous color deviations in RGB space can split one semantic part into multiple inconsistent IDs, while bitwise decoding preserves categorical precision.

**中文:** 部件场$\mathbf{Q}$以6位二进制存储表面部件ID，支持最多$2^6=64$个部件，足够覆盖训练集细粒度物体。编码是物体局部的，并非全局语义分类：训练时为每个物体的每个部件随机分配互异6位ID，不要求跨物体数字ID对应。相比RGB部件mask，二进制ID在去噪中更稳定；RGB的小连续颜色偏差可能把一个部件拆成多个不一致ID，而逐位解码保持类别精确性。

## 形变场

<a id="S038"></a>
**Source:** p.5 S038

**Original:** Deformation field

**中文:** 形变场

<a id="S039"></a>
**Source:** p.5 S039

**Original:** We include a lightweight deformation head as part of the geometric output. It is decoded after SDF reconstruction and Marching Cubes, and predicts small vertex offsets that sharpen local surface structures. Its supervision is derived from the same geometric field $\mathbf{P}$ , whose positions, normals, and sharpness cues identify vertex-to-surface displacements near edges and corners. This field improves geometric presentation quality, while the part capability itself is learned through the unified latent part field.

**中文:** 几何输出还包含轻量形变头，在SDF重建与Marching Cubes后解码，预测小幅顶点偏移以锐化局部结构。监督来自同一几何场$\mathbf{P}$，用位置、法向和锐度线索确定边角附近顶点到表面的位移。该场改善几何呈现，部件能力本身由统一潜在部件场学习。

## 3.2. OmniLatent自动编码

<a id="S040"></a>
**Source:** p.5 S040

**Original:** 3.2. OmniLatent Autoencoding

**中文:** 3.2. OmniLatent自动编码

<a id="S041"></a>
**Source:** p.5 S041

**Original:** Given the concatenated multi-attribute input $\mathbf{X}$ , we train a VAE that maps it into the OmniLatent space $\mathcal{Z}$ . A shared encoder $E$ compresses $\mathbf{X}$ into an ordered set of latent tokens $\mathbf{z}\in\mathbb{R}^{L\times D}$ via cross-attention. The decoder uses a shared transformer backbone followed by attribute-specific heads $\{G_{sdf},G_{def},G_{app},G_{part}\}$ for SDF, deformation, appearance, and part IDs.

**中文:** 给定多属性输入$\mathbf{X}$，训练VAE映射到空间$\mathcal{Z}$。共享编码器$E$通过交叉注意力压缩为有序token集$\mathbf{z}\in\mathbb{R}^{L\times D}$；解码器由共享Transformer和SDF、形变、外观、部件ID专用头$\{G_{sdf},G_{def},G_{app},G_{part}\}$构成。

<a id="S042"></a>
**Source:** p.5 S042

**Original:** Decoding follows a cascaded surface-query strategy, as visualized in the left branch of Figure 2 . We first reconstruct the SDF and extract the surface; the resulting surface vertices are then used to query deformation, appearance, and part ID fields from the same latent tokens. This shared query path is important for part segmentation: the part field is decoded on the same surface that defines geometry and appearance, reducing the mismatch between part boundaries and object structure. Decoded surface labels are converted to per-face masks; therefore, the Part-ID output contains no overlapping internal interfaces. Complete internal or occluded part geometry is recovered only by the subsequent amodal completion model.

**中文:** 解码按图2左侧的级联表面查询执行：先重建SDF并提取表面，再用所得顶点从相同token查询形变、外观和部件ID。部件场与定义几何外观的表面完全共用查询路径，减少边界与结构错配。解码标签转为逐面mask，因此基础Part-ID输出没有相互重叠的内部界面；完整内部或被遮挡部件几何，只有后续非模态补全模型才恢复。

<a id="S043"></a>
**Source:** p.5 S043

**Original:** The VAE is trained with a multi-task objective,

**中文:** VAE采用以下多任务目标训练：

<a id="E001"></a>
**Source:** p.5 E001（原文无编号）

$$
\begin{aligned}
\mathcal L_{vae}={}&\lambda_{kl}\mathcal L_{KL}
+\lambda_{sdf}\mathcal L_{sdf}\\
&+\lambda_{def}\mathcal L_{def}\\
&+\lambda_{app}\mathcal L_{app}
+\lambda_{part}\mathcal L_{part}.
\end{aligned}
$$

**中文说明：** VAE总损失是KL正则、SDF、形变、外观与部件监督的加权和；原文未给该显示式编号，阅读器编号E001仅用于定位。

<a id="S045"></a>
**Source:** p.5 S045

**Original:** where $\lambda_{i}$ are balancing coefficients. Specifically, $\mathcal{L}_{KL}$ regularizes the posterior latent distribution toward the unit Gaussian prior; $\mathcal{L}_{sdf}$ supervises reconstructed signed-distance values at spatial queries; $\mathcal{L}_{def}$ regresses the target offsets of extracted surface vertices; $\mathcal{L}_{app}$ reconstructs surface RGB values; and $\mathcal{L}_{part}$ supervises the six binary Part-ID channels on the object surface. We use a progressive supervision schedule: SDF training first establishes a stable geometric latent space, and deformation, appearance, and part heads are then added with surface-near supervision. This schedule encourages the part decoder to learn on top of an already aligned geometric and visual latent representation.

**中文:** $\lambda_i$为平衡系数。$\mathcal{L}_{KL}$把潜在后验正则到单位高斯先验；$\mathcal{L}_{sdf}$监督空间查询的带符号距离；$\mathcal{L}_{def}$回归表面顶点偏移；$\mathcal{L}_{app}$重建表面RGB；$\mathcal{L}_{part}$监督表面六个二进制ID通道。先用SDF建立稳定几何空间，再加入形变、外观和部件的近表面监督，使部件解码器依托已对齐的几何视觉表示。

<a id="P06"></a>
### PDF p.6

<a id="F003"></a>
### F003 图像、mask与点提示

**Placed near:** S055；**Source:** p.6 C003

![图像、mask与点提示](assets/F003.png)

<a id="C003"></a>
**Source:** p.6 C003

**Original:** Figure 3. Unified part segmentation and refinement using images, 2D masks, and point prompts. We adopt an MM-DiT architecture that integrates multiple control signals: interactive regions and geometric conditions are injected via channel concatenation with the noisy latent, while other conditions are incorporated through sequence concatenation.

**中文:** 图3。利用图像、二维mask和点提示的统一部件分割与细化。MM-DiT整合多种控制：交互区域和几何条件沿通道与带噪潜变量拼接，其余条件沿序列拼接。

**阅读注释（解释）：** 提示控制部件粒度；点提示模型仍进行全模型微调。

## 3.3. 图像和mask条件潜在生成

<a id="S047"></a>
**Source:** p.5 S047

**Original:** 3.3. Image- and Mask-Conditioned Latent Generation

**中文:** 3.3. 图像和mask条件潜在生成

<a id="S048"></a>
**Source:** p.5 S048

**Original:** We train an MM-DiT ( Esser et al., 2024 ) with rectified flow to generate latent tokens in the OmniLatent space. Let $z_{1}\in\mathcal{Z}$ denote a target latent sample and $z_{0}\sim\mathcal{N}(0,\mathbf{I})$ denote noise. The interpolation path is $z_{t}=tz_{1}+(1-t)z_{0}$ , and the model $v_{\theta}$ is trained with

**中文:** 用rectified flow训练MM-DiT生成OmniLatent token。目标潜变量为$z_1\in\mathcal{Z}$，噪声为$z_0\sim\mathcal{N}(0,\mathbf I)$，插值路径为$z_t=tz_1+(1-t)z_0$，模型$v_\theta$按下式训练：

<a id="E002"></a>
**Source:** p.5 E002（原文无编号）

$$
\begin{aligned}
\mathcal L_{flow}={}&\mathbb E_{t,z_0,z_1}\\
&\left\|v_\theta(z_t,t,\mathbf c)-(z_1-z_0)\right\|^2,
\end{aligned}
$$

**中文说明：** 流损失使条件速度场回归从噪声到目标潜变量的位移；阅读器编号E002，原文无显示编号。

<!-- worked-example:start -->

<a id="lesson-flow"></a>
### 算一遍：训练速度，为什么最后会得到网格和部件？

**例子身份：** 以下把多维latent缩成一个标量，数值均为教学假设。它解释[E002](#E002)，不是作者的真实latent、积分步长或生成结果。先把“学会往哪里走”与“走完后怎样解码”分开。

![独立教学图：上方计算flow训练速度，下方区分latent、SDF表面与属性；数值是假设](assets/TEACH-flow.png)

**讲解：不要跨过中间那条分隔线。** 上方终点是训练时已知资产的编码，训练才能写出速度监督。下方是已经生成编码后的解码路径，并非把上方某个标量直接当成物体坐标。图中三个箭头分别表示表示空间中的运动、空间查询和属性查询，不能互相替换。

**English:** During training, take a noise coordinate of −2 and the corresponding training-asset coordinate of +2. At time 0.25 their interpolation is −1, and the target velocity is +4. If the network predicts +3, the scalar squared error is 1. Training updates network weights to reduce this velocity error; it does not change the training asset into a different ground truth.

**中文：** 训练时，取噪声编码的一维为−2，对应训练资产编码的一维为+2。时间为0.25时，插值得到−1，目标速度是+4。若网络预测+3，这一维的平方误差为1。训练更新网络权重以减小速度误差，并不把训练资产改造成另一份真值。

| 这一步在算什么 | 教学计算 | 变量来自哪里 |
| --- | --- | --- |
| 起点与终点 | $z_0=-2$，$z_1=2$ | 起点采样自噪声；终点来自训练资产的编码 |
| 中间状态 | $z_t=0.25\times2+0.75\times(-2)=-1$ | 在两端之间构造训练输入 |
| 正确方向与速度 | $z_1-z_0=4$ | 已知两端，因此训练监督可直接构造 |
| 一维平方误差 | $(3-4)^2=1$ | 预测偏小，训练应让此类状态的预测接近4 |

**讲解：测试时没有那个“+2”终点。** 新椅子的完整真实编码不可得。测试只能从噪声出发，让已经学好的网络读取当前状态、时间、图像和可选mask条件，反复预测下一步方向。假设某一步预测速度3、步长0.1，那么欧拉示意更新把当前−1改为−0.7。这个一步手算不等于论文的完整积分器；真实速度还会随状态和时间改变。

**English:** Once the latent has been generated, an SDF decoder answers spatial queries. In a one-dimensional illustration, an SDF value of −0.02 at one endpoint and +0.03 at the other places a linearly interpolated zero 40% along the segment. That zero locates a surface crossing; it does not yet specify colour, part identity or an internal contact surface.

**中文：** 生成latent后，SDF解码器开始回答空间查询。用一维示意：一端SDF为−0.02，另一端为+0.03，线性插值的零点就在这条线段的40%处。这个零点定位表面穿越位置，还没有给出颜色、部件身份或内部接触面。

**讲解：40%从哪里来？** 两端数值相差0.05，从−0.02走到零需要增加0.02，因此比例为0.02/0.05。这里的数字按示意采用同一归一化单位；不是毫米，也不是完整Marching Cubes算法的实现说明。三维中需要在许多查询位置提取表面，再按论文的级联路径查询其他属性。[S042](#S042)明确了这个次序。

| 接下来查询什么 | 从同一latent得到的输出 | 它仍然没有回答什么 |
| --- | --- | --- |
| 表面位置附近的形变 | 局部顶点偏移，细化几何 | 偏移不自动验证隐藏表面真实 |
| 表面相关位置的外观 | RGB / albedo属性 | 生成的背面颜色不是已拍到的颜色 |
| 表面相关位置的部件ID | 例如二进制000011（十进制3） | 编号3不天然表示“椅腿”，也不自动跨物体对应 |
| 后续非模态部件模型 | 完整几何条件下的部件几何 | 基础表面ID本身没有补出全部内部界面 |

**English:** The shared latent keeps the attribute queries attached to a common generated asset. It can reduce disagreement between geometry and labels. However, if a rear brace is absent from the generated geometry, a clean surface label on the remaining chair does not demonstrate recovery of that brace.

**中文：** 共享latent让各属性查询依托同一个生成资产，可以减少几何与标签之间的不一致。但如果生成几何根本没有后方横撑，剩余椅子上的标签再干净，也不能说明横撑被恢复了。

**讲解：两个RoPE别混用。** [S052](#S052)的CA-RoPE区分图像、mask等条件的类型与位置；[补全图F004](#F004)里的表面位置锚则区分有空间依据的观测token与不预先绑定位置的补全容量。它们出现在不同接口，不能概括成“加一个RoPE就能补背面”。真实遮挡改造必须另外处理缺失部件入口、相机对应与实测/先验来源。

**读完应能回答：** Flow损失训练生成速度；SDF查询得到表面；属性头在共同表示上赋属性；非模态部件补全另有完整几何条件。与你任务的具体改造与反例见[三任务迁移](#guide-transfer)。

<!-- worked-example:end -->

<a id="S050"></a>
**Source:** p.5 S050

**Original:** where $\mathbf{c}$ is a sequence of condition tokens. For the base generator, $\mathbf{c}$ always includes the input RGB image and can additionally include a 2D segmentation mask that specifies the desired part granularity. The generated latent tokens are decoded into geometry, deformation, appearance, and part IDs together, so surface part segmentation is learned as part of the same conditional generation process rather than as a separate post-processing step. In the mask-free setting, the model produces autonomous surface part segmentation from the RGB image alone; in the mask-guided setting, the 2D segmentation mask provides controllable part layout cues.

**中文:** $\mathbf c$是一列条件token。基础生成器始终输入RGB，还可加入指定部件粒度的二维mask。生成的潜变量共同解码几何、形变、外观和ID，分割因此属于同一条件生成过程，而不是后处理。无mask时根据RGB自主分割；有mask时由其提供可控部件布局线索。

<a id="S051"></a>
**Source:** p.5 S051

**Original:** Data heterogeneity is a central challenge: geometry is abundant, textured assets are less abundant, and part-aware 3D objects are much scarcer. We therefore use progressive training. The model first learns large-scale geometry and deformation priors, then incorporates textured assets to align appearance with geometry, and finally fine-tunes on part-aware objects. For samples without appearance or part annotations, the missing fields are zeroed before encoding so that the latent space remains compatible across training stages. In the final stage, the model learns to decode binary part IDs from a latent space already shaped by geometry and appearance.

**中文:** 数据异构是主要难点：几何丰富，纹理资产较少，部件标注更少。因此先学习大规模几何和形变，再用纹理对齐外观，最后在部件资产上微调。没有外观或部件标注的样本，在编码前将缺少字段置零，以保持各阶段兼容。最后阶段在已由几何外观塑造的空间中学习解码二进制ID。

<a id="S052"></a>
**Source:** p.5 S052

**Original:** To handle variable conditions, we use Condition-Aware 3D Rotary Position Embedding (CA-RoPE) ( Su et al., 2024 ) . For image-like conditions, the first RoPE dimension indexes the condition type, while the remaining two dimensions encode spatial height and width. In practice, RGB images, optional 2D segmentation masks, and other image-space conditions are concatenated as condition tokens, while their condition-type indices keep them distinguishable from each other and from 3D latent tokens. During part-aware training, 2D segmentation mask conditions are randomly dropped, enabling the base model to operate both with mask-guided granularity control and in the mask-free setting where it generates geometry, deformation, appearance, and surface part IDs from the RGB image alone.

**中文:** 为处理可变条件，使用Condition-Aware 3D Rotary Position Embedding（CA-RoPE）。对图像条件，第一个RoPE维度索引条件类型，其余两个维度表示高宽。RGB、可选mask及其他图像条件拼成token序列，用类型索引彼此区分并区别于三维token。部件训练中随机丢弃mask条件，使基础模型同时支持mask粒度控制和单RGB自主生成。

<a id="S053"></a>
**Source:** p.5 S053

**Original:** We also apply mask-condition augmentation to bridge the gap between 2D cues and 3D part layouts. Since 2D segmentation masks may be incomplete, view-dependent, or inconsistent with occluded 3D structures, we augment them through random dropping, merging, splitting, component decomposition, internal noise, and erosion. These augmentations encourage the model to treat 2D masks as granularity guidance while still aligning final part boundaries with the generated 3D geometry and appearance.

**中文:** 还通过mask条件增强缩小二维线索与三维布局的差距。二维mask可能缺损、依赖视角或与遮挡结构不一致，因此随机丢弃、合并、拆分、分解连通分量、注入内部噪声及腐蚀。增强促使模型把二维mask当作粒度引导，同时让最终边界服从生成的三维几何与外观。

## 3.4. 点提示分割与细化

<a id="S054"></a>
**Source:** p.5 S054

**Original:** 3.4. Point-Prompted Segmentation and Refinement

**中文:** 3.4. 点提示分割与细化

<a id="S055"></a>
**Source:** p.5 S055

**Original:** As summarized in Figure 3 , OmniLatent supports interactive part control through point prompts. A prompt set is written as $\mathcal{P}=\{(\mathbf{x}_{i},\mathbf{b}_{i})\}_{i=1}^{n}$ , where $\mathbf{x}_{i}\in\mathbb{R}^{3}$ is a prompted 3D surface point and $\mathbf{b}_{i}\in\{0,1\}^{6}$ is the binary part ID assigned to that point. We concatenate each coordinate and part code, then map it through a lightweight MLP into the latent token dimension. The resulting $n$ prompt tokens are appended to the denoising sequence and participate in all transformer layers.

**中文:** 如图3，提示集为$\mathcal P=\{(\mathbf x_i,\mathbf b_i)\}_{i=1}^n$，其中$\mathbf x_i\in\mathbb R^3$为表面点，$\mathbf b_i\in\{0,1\}^6$为指定ID。拼接坐标和编码，用轻量MLP映射到潜在维度；所得$n$个token附加到去噪序列，参与所有Transformer层。

<a id="S056"></a>
**Source:** p.6 S056

**Original:** This formulation supports any number of prompts and avoids a positive-negative prompt design. Whereas positive-negative clicks specify foreground and background for a single target, our multi-ID prompts distinguish several parts within one prompt set and support full segmentation, refinement, and subdivision in one pass. Different part IDs directly define different groups, so the model can infer a full surface segmentation by propagating these sparse semantic anchors through the geometry-aware latent space. The point-prompted model is fine-tuned from the fully trained single-image generator by sampling point-ID pairs from ground-truth part segmentations, allowing the prompt behavior to reuse the pretrained geometry, appearance, and part priors. During tuning, full-segmentation examples sample 1–10 prompt points per part; for refinement, we randomly merge 2–4 parts and again sample 1–10 points on each original part inside the merged region, training the model to recover finer part boundaries from coarse initial regions.

**中文:** 该方式接受任意数量提示，无需正负点击。正负点击只指定单一目标前景背景，多ID提示则在同一组中区分多个部件，一次支持分割、细化与细分。不同ID定义不同组，经几何感知空间传播稀疏语义锚点。模型从完整单图生成器微调，从真值部件采样点-ID对，复用先验。完整分割训练每部件采1–10点；细化训练随机合并2–4部件，再从合并区域中各原部件采1–10点，学习从粗区域恢复细边界。

<a id="S057"></a>
**Source:** p.6 S057

**Original:** The same point-prompted model is trained to refine existing segmentations. In this setting, an initial full segmentation is encoded together with geometry by the unified VAE, and the encoded feature is concatenated with the noisy latent tokens as a geometry-aware condition. We additionally provide a binary region indicator: the part selected for refinement or subdivision is marked white, and the remaining context is marked black. This indicator is a soft condition rather than a hard constraint. The model is therefore allowed to adjust boundaries and nearby assignments when the prompts and geometry suggest a more coherent assignment.

**中文:** 同一模型还用于细化已有分割：先把初始完整分割与几何一起经统一VAE编码，再沿通道与带噪token拼接，作为几何感知条件。另外输入二值区域指示器，待细化或细分部件标白，其余上下文标黑。这是软条件而非硬约束；若提示和几何支持更协调的分配，模型可调整边界及附近标签。

<a id="P07"></a>
### PDF p.7

<a id="F004"></a>
### F004 给定完整几何的部件补全

**Placed near:** S060；**Source:** p.7 C004

![给定完整几何的部件补全](assets/F004.png)

<a id="C004"></a>
**Source:** p.7 C004

**Original:** Figure 4. Amodal part completion. Given full geometry and partial surface masks for all parts, OmniLatent allocates tokens dynamically according to visible part size. RoPE-anchored tokens preserve observed surface evidence, while no-RoPE completion tokens represent unobserved regions. A geometry latent enters through cross-attention, and alternating part-local and global attention layers complete all parts into a consistent full-object part layout.

**中文:** 图4。非模态部件补全。输入完整几何和所有部件的局部表面mask，按可见部件大小动态分配token。RoPE锚定token保留可见证据，无RoPE补全token表示未观察区域。几何潜变量通过交叉注意力输入；部件内部与全局注意力交替，使完整部件布局保持一致。

**阅读注释（解释）：** 输入含完整几何和所有部件的局部mask；不能改写成真实部分点云恢复。

## 3.5. 非模态部件补全

<a id="S059"></a>
**Source:** p.6 S059

**Original:** 3.5. Amodal Part Completion

**中文:** 3.5. 非模态部件补全

<a id="S060"></a>
**Source:** p.6 S060

**Original:** As shown in Figure 4 , we define amodal part completion as completing full object-level parts from partial surface masks on a given geometry. Following the task terminology of HoloPart ( Yang et al., 2025b ) , the goal is to recover complete part structures, including unobserved or internal regions, from a holistic mesh and partial surface masks. We adapt the pretrained unified latent model to this task. The input consists of the complete object geometry and partial surface masks for all parts. This geometry is generated by the base OmniLatent model rather than taken from ground truth. The output is a complete part layout over the entire object surface, including both visible and unobserved regions of every part.

**中文:** 如图4，任务是在给定几何上从局部表面mask补全物体级部件。沿用HoloPart术语，从整体网格和局部mask恢复包括未观察或内部区域在内的完整部件结构。我们为此适配预训练统一模型。输入为完整物体几何及所有部件的局部表面mask；几何由基础OmniLatent生成，不取自真值。输出覆盖整个物体表面的完整布局，包含各部件可见与未观察区域。

<a id="S061"></a>
**Source:** p.6 S061

**Original:** The main difficulty is that different parts occupy very different amounts of surface area. Using a fixed number of tokens per part either wastes capacity on small parts or under-represents large parts. We therefore select surface voxels on the given geometry and allocate tokens to each part according to its visible voxel count, with a bounded range around the average per-part token budget to avoid extreme allocations. Specifically, each part token count is clamped to $[0.5,1.5]$ times the average per-part token budget. Larger visible parts receive more tokens, while small parts keep a compact representation. This dynamic token allocation makes the completion model scale with part size without requiring a fixed part count or fixed per-part length.

**中文:** 部件表面积差异很大。固定token数会浪费小部件容量或不足以表达大部件。因此在给定几何上选择表面体素，按可见体素数量分配，并限制在平均逐部件预算的$[0.5,1.5]$倍，避免极端分配。可见大部件获更多token，小部件维持紧凑表示，无需固定部件数或逐部件长度。

<a id="S062"></a>
**Source:** pp.6–7 S062

**Original:** For each part, we split its tokens into two groups. The first group is anchored to observed surface regions with RoPE, preserving the spatial identity of the visible mask. The second group contains no-RoPE completion tokens. Since these tokens are not tied to fixed observed positions, they add flexible completion capacity without overwriting the observed evidence, allowing the model to infer the complete extent of the part. To expose the model to all available part identity embeddings, we randomly remap each training part to an ID in $[0,63]$ and inject the corresponding learned part embedding into all tokens of that part. The no-RoPE completion-token ratio is randomly sampled from 20% to 40% during training and fixed to 30% during inference. During training, we know which tokens correspond to observed surface regions and which tokens correspond to regions that must be completed. We therefore upweight the loss on completion tokens by 5, because these unobserved-region tokens are fewer and converge more slowly than visible surface tokens. We also filter training objects in which four or more parts require more than 60% completion, which avoids highly ambiguous supervision and improves optimization stability.

**中文:** 每部件token分两组：第一组通过RoPE锚定观测表面，保留可见mask的空间身份；第二组无RoPE，不绑定固定可见位置，提供不覆盖可见证据的灵活补全容量。训练时将每部件随机重映射为0–63的ID，并将对应可学习ID嵌入注入其全部token。无RoPE补全比例训练时随机20%–40%，推理时30%。已知哪些token属于观测或待补区域，故将补全token损失放大5倍，弥补其数量少、收敛慢。还过滤至少四个部件均需补全超过60%的训练物体，以减少高度歧义监督并稳定优化。

<a id="S063"></a>
**Source:** p.7 S063

**Original:** To keep completion consistent with the entire object, we encode the full geometry with the unified VAE and inject the geometry latent through cross-attention. We also alternate two attention patterns in the completion transformer: part-local attention, where tokens interact within the same part to recover fine-grained structure, and global full attention, where all part tokens interact to maintain full-object consistency. This combination allows each part to be completed independently enough to preserve local detail, while still coordinating with neighboring parts and the overall object shape.

**中文:** 为保持与整个物体一致，用统一VAE编码完整几何，通过交叉注意力注入。补全Transformer交替执行部件局部注意力和全局全注意力：前者只在同部件内交互以恢复细节，后者让所有部件token交互，协调邻接部件及整体形状。在保留局部细节的同时形成一致物体。

<!-- nearby-lesson:start -->

<a id="lesson-internal-parts"></a>
### 图4难点：整体已经完整，为什么还要补部件几何？

**出处与身份：** PDF pp.6–7，[F004](#F004)、[S060](#S060)–[S063](#S063)；实验协议与结果见p.11，[T004](#T004)、[T005](#T005)。椅子接头是独立教学场景，token数字只用于解释比例，不是作者对象或模型输出。

**English:** A complete holistic mesh describes the object's outer shape. It need not expose the internal boundary between two assembled parts. A chair leg can extend into a seat socket: the assembly surface hides the joining surfaces, but a complete standalone leg still needs them. The adapter therefore completes part geometry as well as part identity; it is more than surface recoloring.

**中文：** 完整整体网格描述物体外形，却不一定显露装在一起的两个部件之间的内部边界。椅腿可以伸入座面插口：整体外表面遮住连接面，独立完整的腿仍需要这些面。因此适配器既补部件身份，也补部件几何，超出了给外表面重新着色。

**讲解：两层为什么。** 第一层，单纯分割只能把已有外表面切成几块，不能自动造出座面内的腿端。第二层，整体表面采样根本没有记录相互接触的内部面，这是表示与可观测性的缺口，不只是分类器不够强。基础统一表面表示先服务整体资产；部件补全适配器再恢复完整部件。内部形状仍可能有多个合理解，不能因拼起来外形相同就断言内部真实。

先看图4顶部的 **Geometry with Surface Mask**：它包含整体几何和每个部件的一部分标签；颜色用于区分部件，不是隐藏程度或置信度。中间每列Part 1/2/3是一组部件token，实色与斜纹格的区别要按右上图例读。底部 **Complete Parts** 才是希望输出的完整部件，不能把顶部条件和底部答案当成同一个分割操作。

**English:** For the chair leg, observed-mask tokens retain position through RoPE. Completion tokens omit that observed-position anchor, leaving capacity to represent missing extent and internal surfaces. Both groups carry the same local part identity. Full geometry enters through cross-attention; local attention coordinates the leg internally, while global attention coordinates it with the seat and other parts.

**中文：** 对椅腿，可见mask token通过RoPE保留位置；补全token不绑定该可见位置，留出表示缺失范围与内部表面的容量。两组都携带同一物体内的部件身份。整体几何通过交叉注意力进入；局部注意力协调腿内部，全局注意力使它与座面及其他部件协调。

**讲解：RoPE是什么、删了会怎样？** RoPE把位置关系编码进注意力，让一条“腿”的记录还记得它来自哪个空间位置；删掉它，相似椅腿更容易混淆。补全token不用同一可见位置锚，是为了不把全部容量锁在已露出的小片表面上。无RoPE不表示没有部件身份、没有形状条件，更不表示模型凭空观测到了内部。

| 教学步骤 | 当前输入和输出 | 这一操作解决什么 | 错误怎样继续传递 |
| --- | --- | --- | --- |
| 读条件 | 整体椅子网格、腿的局部mask → 几何latent与腿身份 | 指定形状背景和被补部件 | 错腿mask可把另一条腿当目标 |
| 分容量 | 可见体素数 → 每部件token预算 | 避免大小部件容量极端失衡 | 大部件露得少，可被低估 |
| 补潜在记录 | 有锚与自由token → 完整部件latent | 兼顾已有位置和未见区域 | 错几何可经全局通信扩散 |
| 解码与评价 | 完整部件 → 各自网格及其并集 | 检查内部几何与整体外形 | 只评并集可能漏掉错误内界面 |

**English:** With an illustrative budget of 100 tokens for one part, the inference ratio gives 30 completion tokens and 70 observed tokens. This is a capacity split, not 30 percent confidence or 30 percent missing area. Training upweights completion-token loss by five and filters objects with at least four parts each needing over 60 percent completion.

**中文：** 示意某部件预算为100 token，推理比例对应30个补全、70个观测token。这是容量划分，不是30%置信度，也不是缺失面积30%。训练将补全token损失放大5倍，并过滤至少四部件各需补全超过60%的对象。

**讲解：监督从哪里来？** 来自完整训练部件及已知的观测/待补划分，适配器接受微调；不是测试时能看到真实内部面。权重5用于加强更少、更慢收敛的补全记录。原文在这里说明了权重与训练方式，没有给出逐token完整损失实现，不能擅自补写一个精确实现。过滤最歧义对象有利于优化，也限制了对极端遮挡的证据范围。

**实验究竟回答什么？** 表4把完成部件合并后评价，回答“整体外形怎样”；表5逐部件与真值几何比较，回答“分开后是否完整且正确”。完整模型整体CD为0.03，逐部件CD为0.08，不能当同一指标的前后变化。去surface RoPE逐部件CD为0.15、F0.05为0.64；完整为0.08、0.78，支持位置锚在源协议下的作用。200个测试物体归一化到[−1,1]，四个yaw方向取最优；距离没有毫米单位，也没有检验相机坐标姿态恢复。

**迁移到你的三条主线：** 二维完整mask可以投影这些候选部件，但内部补全不直接提供隐藏RGB；可见三维重建可借位置锚保住实测表面，却需另接相机与射线约束；完整三维amodal可借“可见锚＋自由部件容量”，但要分开生成整体先验与实测证据，并允许完全没露出的新部件存在。最强反例是照片从未显示横撑、任何mask也没给横撑身份；源接口不能直接证明此时可发现横撑。把完整形状换成错误候选、再加能看见横撑的新视角，是优先应做而尚未运行的反证实验。

<!-- nearby-lesson:end -->

## 4. 实验

<a id="S064"></a>
**Source:** p.7 S064

**Original:** 4. Experiments

**中文:** 4. 实验

<a id="P08"></a>
### PDF p.8

<a id="S065"></a>
**Source:** pp.7–8 S065

**Original:** We evaluate OmniLatent as a unified latent framework for 3D part decomposition. Our experiments focus on four part-centered capabilities: single-image joint generation of geometry, deformation, appearance, and surface part IDs; mask-guided controllable segmentation; point-prompted segmentation, refinement, and subdivision after tuning; and amodal part completion after tuning. We additionally report geometry and appearance generation results as supporting evidence that the shared OmniLatent space preserves the quality of the auxiliary modalities used to guide part learning. Figures 5 and 10 show representative single-image generation and mask-guided segmentation results where the same generated latent sample decodes geometry, appearance, and surface part segmentation.

**中文:** 实验考察四种部件能力：单图联合生成几何、形变、外观和表面ID；mask可控分割；微调后的点提示分割、细化和细分；微调后的非模态补全。另报告几何外观生成，以支持共享空间保持辅助模态质量的结论。图5与图10展示同一潜在样本解码几何、外观及表面分割的单图和mask引导结果。

<a id="F005"></a>
### F005 表面分割与部件补全示例

**Placed near:** S065；**Source:** p.8 C005

![表面分割与部件补全示例](assets/F005.png)

<a id="C005"></a>
**Source:** p.8 C005

**Original:** Figure 5. Surface part segmentation and amodal completion results. For each example, OmniLatent produces complete surface part segmentation and further completes partial surface masks into complete object-level parts, preserving global structure while recovering missing components.

**中文:** 图5。表面分割与非模态补全结果。每个例子先生成完整表面分割，再把局部表面mask补为完整物体级部件，在恢复缺失组件时保留全局结构。

**阅读注释（解释）：** 图中缺失的是部件观测，不等于完整几何未知。

<a id="P09"></a>
### PDF p.9

<a id="F006"></a>
### F006 表面部件分割比较

**Placed near:** S083；**Source:** p.9 C006

![表面部件分割比较](assets/F006.png)

<a id="C006"></a>
**Source:** p.9 C006

**Original:** Figure 6. Qualitative comparison of surface part segmentation on PartObjaverse-Tiny-wt. OmniLatent produces semantically coherent regions and cleaner boundaries by decoding part IDs from a latent space aligned with geometry and appearance.

**中文:** 图6。在PartObjaverse-Tiny-wt上的表面分割定性比较。OmniLatent从与几何外观对齐的空间解码ID，产生语义协调区域与更清楚的边界。

**阅读注释（解释）：** 注意几何质量、输入mask和评估表面的差异。

## 4.1. 实现细节

<a id="S068"></a>
**Source:** p.7 S068

**Original:** 4.1. Implementation Details

**中文:** 4.1. 实现细节

## 数据准备

<a id="S069"></a>
**Source:** p.7 S069

**Original:** Data preparation

**中文:** 数据准备

<a id="S070"></a>
**Source:** p.7 S070

**Original:** For geometry and deformation, we curate 900K high-quality meshes primarily sourced from Objaverse ( Deitke et al., 2023a ) . For appearance modeling, we use 300K assets that contain both geometry and texture information, targeting albedo to encourage the model to learn lighting-robust appearance. We render conditioning images under diverse illumination by randomly selecting point lights, area lights, and HDRI maps. For part-level modeling, we use 20K part-aware 3D objects. These objects are selected from Objaverse, filtered for meaningful part decomposition, and manually annotated with semantic Part IDs. These assets are processed to ensure consistent geometry and appearance, and the number of semantic parts per object typically ranges from 5 to 30 with an emphasis on semantic rationality and symmetry. We render both RGB conditioning images and corresponding 2D segmentation masks in Blender.

**中文:** 几何和形变训练采用主要来自Objaverse的90万高质量网格。外观训练用30万同时有几何纹理的资产，以反照率为目标学习对光照稳健的外观。条件图像随机使用点光源、面光源和HDRI渲染。部件训练用2万三维物体，从Objaverse筛选具有合理分解的物体，人工标注语义部件ID，并处理以确保几何外观一致。每物体通常5–30个部件，强调语义合理性和对称性。RGB条件图与对应二维分割mask均在Blender渲染。

## 训练与推理

<a id="S071"></a>
**Source:** p.7 S071

**Original:** Training and inference

**中文:** 训练与推理

<a id="S072"></a>
**Source:** p.7 S072

**Original:** During unified VAE training, we first optimize the SDF field with a learning rate of $10^{-4}$ . We initially train with a token length of 2048 before transitioning to 6144, which improves stability and allows extrapolation to longer sequences during inference. We use random token sampling during VAE training to improve robustness across voxel densities. Once the SDF space is stabilized, we introduce joint supervision for deformation, appearance, and part fields. The loss weights are $\lambda_{kl}=10^{-6}$ , $\lambda_{sdf}=1$ , $\lambda_{app}=1$ , $\lambda_{part}=1$ , and $\lambda_{def}=0.1$ ; the smaller deformation weight prevents structural offsets from dominating the multi-task objective.

**中文:** 统一VAE先以学习率$10^{-4}$优化SDF，token长度从2048升到6144以稳定训练并支持更长推理序列。随机token采样提高对体素密度变化的稳健性。SDF稳定后联合监督其他属性；权重为$\lambda_{kl}=10^{-6}$、$\lambda_{sdf}=1$、$\lambda_{app}=1$、$\lambda_{part}=1$、$\lambda_{def}=0.1$。较小形变权重避免顶点偏移主导多任务目标。

<a id="S073"></a>
**Source:** p.7 S073

**Original:** Our generative backbone is a 1.9B-parameter MM-DiT trained with a constant learning rate of $5\times 10^{-5}$ and a linear warm-up phase. The DiT is trained with a sequence length of 12,248 tokens. To support classifier-free guidance for RGB image and 2D segmentation mask conditions, we randomly replace conditioning embeddings with zero embeddings at a 10% probability during training, and use a unified CFG scale of 5 at inference. Both the point-prompt and amodal-completion adapters are fully fine-tuned from the pretrained base model on the same 20K part-aware objects for 30K steps with a learning rate of $5\times 10^{-5}$ . VAE training takes approximately 3 days, while the main DiT training takes approximately 7 days. At inference time, the base OmniLatent model generates geometry, deformation, appearance, and part IDs from a single image in approximately 30 seconds with 8192 latent tokens.

**中文:** 生成骨干为19亿参数MM-DiT，固定学习率$5\times10^{-5}$并线性预热，训练序列12248 token。为支持RGB和mask的classifier-free guidance，训练时以10%概率用零嵌入替换条件，推理统一CFG尺度5。点提示及补全适配模型均从基础模型全量微调，在同一2万部件物体上训练3万步，学习率$5\times10^{-5}$。VAE约训练3天，DiT约7天。基础模型推理使用8192 token时，单图联合生成约30秒。

## 4.2. 表面部件分割

<a id="S074"></a>
**Source:** p.8 S074

**Original:** 4.2. Surface Part Segmentation

**中文:** 4.2. 表面部件分割

## 设置与指标

<a id="S075"></a>
**Source:** p.8 S075

**Original:** Settings and metrics

**中文:** 设置与指标

<a id="S076"></a>
**Source:** p.8 S076

**Original:** We evaluate surface part segmentation on PartObjaverse-Tiny ( Yang et al., 2024 ) , a curated subset of Objaverse ( Deitke et al., 2023b ) with over 3,000 fine-grained part annotations across 200 shapes. Following the evaluation protocol of $\text{P}^{3}$ -SAM ( Ma et al., 2025a ) , we use the watertight version of the benchmark and report mean Intersection over Union (mIoU). Because OmniLatent decodes part IDs on the generated watertight surface, we assign ground-truth part IDs to the predicted surface by nearest-neighbor transfer. For each ground-truth part, we match the closest predicted part region and compute IoU; the mIoU is averaged over ground-truth parts for each shape and then over all test shapes. Thus, the evaluated part count is determined by the ground-truth annotation rather than by extra predicted fragments.

**中文:** 在PartObjaverse-Tiny上评价：该Objaverse子集有200个形状、3000多份细粒度部件标注。沿用$\text{P}^3$-SAM协议，使用水密版本并报告mIoU。OmniLatent在生成水密表面解码ID，因此先将真值ID最近邻转移到预测表面。对每个真值部件匹配最近预测区域计算IoU，再在部件、形状上平均。评价部件数由真值标注决定，额外预测碎片不决定分母。

<a id="S077"></a>
**Source:** p.8 S077

**Original:** We consider two segmentation modes. In the autonomous setting, the base model receives only the input image and directly generates geometry, deformation, appearance, and surface part IDs without a 2D segmentation mask. In the controllable setting, a 2D segmentation mask condition is additionally provided to indicate the desired part granularity. The same base model supports both settings because 2D segmentation mask conditions are randomly dropped during training. Unless explicitly stated otherwise, the OmniLatent result of 74.18 mIoU in Table 1 uses mask guidance.

**中文:** 设置有两种：自主模式仅输入图像，直接联合生成，无二维mask；可控模式再输入指定粒度的mask。训练中随机丢mask，使同一基础模型支持两者。除特别说明外，表1的74.18 mIoU使用mask引导。

## 基线

<a id="S078"></a>
**Source:** p.8 S078

**Original:** Baselines

**中文:** 基线

<a id="S079"></a>
**Source:** p.8 S079

**Original:** We compare with representative surface segmentation methods, including Find3D ( Ma et al., 2025b ) , SAMPart3D ( Yang et al., 2024 ) , PartField ( Liu et al., 2025b ) , and $\text{P}^{3}$ -SAM ( Ma et al., 2025a ) . These methods operate on existing 3D surfaces and differ in how they control segmentation granularity. Find3D uses predefined label sets to regulate segmentation scale through semantic prompts, while SAMPart3D and PartField provide multi-granularity segmentations through learned features. Following their official configurations, we evaluate SAMPart3D and PartField across multiple granularities and report the best IoU.

**中文:** 比较Find3D、SAMPart3D、PartField及$\text{P}^3$-SAM。这些方法在现有表面运行，粒度控制不同：Find3D用预定义标签集和语义提示，SAMPart3D与PartField用学习特征提供多粒度分割。依照官方配置，对后二者尝试多种粒度并报告最佳IoU。

<a id="T001"></a>
### T001 表面分割mIoU

**Placed near:** S083；**Source:** p.9 C007

![表面分割mIoU](assets/T001.png)

<a id="C007"></a>
**Source:** p.9 C007

**Original:** Table 1. Surface part segmentation on PartObjaverse-Tiny-wt, reported in mIoU (%). OmniLatent is evaluated in the mask-guided setting.

**中文:** 表1。PartObjaverse-Tiny-wt表面分割mIoU（%）；OmniLatent采用mask引导。

**阅读注释（解释）：** mask-guided为74.18；不能把不同输入模式的差距全归因共享潜在空间。

<a id="P10"></a>
### PDF p.10

<a id="T002"></a>
### T002 同表面与GT表面对照

**Placed near:** S083；**Source:** p.10 C008

![同表面与GT表面对照](assets/T002.png)

<a id="C008"></a>
**Source:** p.10 C008

**Original:** Table 2. Additional surface part segmentation comparisons in mIoU (%). The same-surface setting evaluates every method on meshes generated by OmniLatent. We also evaluate OmniLatent on the ground-truth watertight surface with and without 2D mask guidance.

**中文:** 表2。额外表面分割比较，mIoU（%）。同表面设置使所有方法使用OmniLatent生成网格；另在真值水密表面评价OmniLatent的有mask和无mask模式。

**阅读注释（解释）：** 同表面最佳比较方法56.01；GT表面无/有mask为62.42/76.53。

## 结果

<a id="S082"></a>
**Source:** p.8 S082

**Original:** Results

**中文:** 结果

<a id="S083"></a>
**Source:** pp.8–9 S083

**Original:** As shown in Table 1 , OmniLatent achieves higher part segmentation accuracy than the compared baselines. Because the standard comparison evaluates baselines on the ground-truth watertight mesh but OmniLatent on its generated mesh, we additionally evaluate every method on the same OmniLatent-generated surfaces in Table 2 . OmniLatent remains best at 74.18 mIoU, compared with 56.01 for the strongest baseline. On the ground-truth watertight surface, OmniLatent reaches 62.42 mIoU without mask guidance and 76.53 with mask guidance. Ground-truth masks are transferred to generated surfaces by nearest-neighbor assignment, so geometric deviations can lower our generated-surface score. Qualitatively, the unified latent formulation produces coherent part regions with clean boundaries, especially on objects where part transitions are supported by both geometry and appearance. Figure 6 compares OmniLatent with surface segmentation baselines on PartObjaverse-Tiny-wt, while Figure 5 shows complete surface part segmentation results produced by OmniLatent on diverse assets. Unlike post-hoc segmentation pipelines, OmniLatent predicts part IDs from the same latent representation that also decodes the surface and appearance, allowing the segmentation to remain aligned with generated geometry.

**中文:** 表1中OmniLatent优于比较基线。标准比较的基线输入真值网格，而本方法使用生成网格，因此表2额外统一到OmniLatent生成表面，仍得74.18，最强基线56.01。真值水密表面上，无mask为62.42，有mask为76.53。真值mask通过最近邻转到生成表面，因此几何偏差可能降低本方法得分。定性上统一表示产生协调区域和清晰边界，尤其当几何与外观共同支持部件过渡时。图6比较基线，图5展示多样资产的完整分割。部件ID与几何外观共用潜变量，因此与生成几何保持对齐。

## 4.3. 点提示分割、细化与细分

<a id="S084"></a>
**Source:** p.9 S084

**Original:** 4.3. Point-Prompted Segmentation, Refinement, and Subdivision

**中文:** 4.3. 点提示分割、细化与细分

<a id="F007"></a>
### F007 点提示控制

**Placed near:** S086；**Source:** p.10 C009

![点提示控制](assets/F007.png)

<a id="C009"></a>
**Source:** p.10 C009

**Original:** Figure 7. Point-prompted part control. OmniLatent supports three prompt-driven editing modes: (a) Full segmentation from sparse point prompts, (b) Part refine for correcting an initialized segmentation, and (c) Part subdivision for splitting a coarse part into finer components.

**中文:** 图7。点提示部件控制。（a）稀疏点提示生成完整分割；（b）修正初始分割；（c）将粗部件细分。

**阅读注释（解释）：** 完整分割、修改和细分为不同交互任务。

<a id="S086"></a>
**Source:** p.9 S086

**Original:** We evaluate the prompt-adapted model through sparse-prompt control and refinement. For prompt-driven segmentation from scratch, we provide sparse 3D point prompts with binary part IDs and ask the model to infer the full object segmentation. The model accepts any number of prompts, and different part IDs serve as semantic anchors for different regions. For refinement and subdivision, we provide an initialized full segmentation together with point prompts and a binary region indicator that marks the part selected for editing. The indicator is used as conditioning rather than a hard mask, so the model can adjust boundaries when the local geometry or prompt evidence suggests a better assignment. The prompt-adapted model is trained on both sampled full-segmentation prompts and synthetic coarse-to-fine refinement cases, so the same interface covers part creation and correction. For quantitative comparison, we follow the $\text{P}^{3}$ -SAM protocol and use 10 prompts for every method. As reported in Table 3 , OmniLatent achieves 67.32 mIoU for full segmentation and 55.75 mIoU for interactive segmentation, outperforming Point-SAM and $\text{P}^{3}$ -SAM.

**中文:** 从头分割时，输入带二进制ID的稀疏三维点，要求推断全物体分割；任意数量的提示及不同ID分别锚定区域。细化和细分时，另输入初始完整分割及待编辑区域的二值指示器。该指示器作为条件而非硬mask，允许按局部几何或提示调整边界。训练同时含完整分割提示及合成粗到细案例。定量比较沿用$\text{P}^3$-SAM协议，每法10点。表3中OmniLatent完整分割67.32、交互分割55.75 mIoU，优于Point-SAM及$\text{P}^3$-SAM。

<a id="T003"></a>
### T003 十点提示

**Placed near:** S086；**Source:** p.10 C010

![十点提示](assets/T003.png)

<a id="C010"></a>
**Source:** p.10 C010

**Original:** Table 3. Point-prompted surface part segmentation using 10 prompts, reported in mIoU (%). “Full Seg.” evaluates complete segmentation from prompts, while “Interactive Seg.” evaluates prompt-guided editing.

**中文:** 表3。10点提示的表面分割mIoU（%）。“Full Seg.”评价由提示生成完整分割，“Interactive Seg.”评价提示引导编辑。

**阅读注释（解释）：** Full67.32/Interactive55.75；不是隐藏几何恢复分数。

<a id="S088"></a>
**Source:** pp.9–10 S088

**Original:** As shown in Figure 7 , this prompt interface supports three practical behaviors: (a) Full segmentation from sparse prompts, (b) Part refine for correcting an existing segmentation, and (c) Part subdivision for splitting a coarse region into finer parts. These results demonstrate that the point-prompt adapter turns the pretrained generator into an interactive part editor without changing the underlying OmniLatent space. Since the prompt tokens are appended directly to the denoising sequence, the model can reuse the pretrained geometry, appearance, and part priors while responding to sparse user input.

**中文:** 图7显示同一接口可完成稀疏点完整分割、已有分割细化和粗部件细分。点提示适配器无需更换底层空间即可把预训练生成器变为交互部件编辑器。提示token直接附加到去噪序列，模型响应稀疏输入并复用先验。

## 4.4. 非模态部件补全

<a id="S089"></a>
**Source:** p.10 S089

**Original:** 4.4. Amodal Part Completion

**中文:** 4.4. 非模态部件补全

<a id="P11"></a>
### PDF p.11

<a id="F008"></a>
### F008 完整几何条件的补全比较

**Placed near:** S091；**Source:** p.11 C011

![完整几何条件的补全比较](assets/F008.png)

<a id="C011"></a>
**Source:** p.11 C011

**Original:** Figure 8. Qualitative comparison on amodal part completion. Given full geometry and partial surface masks, OmniLatent preserves visible part evidence and completes coherent full-object parts, producing cleaner part geometry and more consistent object structure than X-Part, HoloPart, PartPacker, and OmniPart.

**中文:** 图8。非模态部件补全定性比较。给定完整几何与局部表面mask，OmniLatent保留可见部件证据并补出协调完整部件，相比X-Part、HoloPart、PartPacker、OmniPart具有更清楚的部件几何及更一致结构。

**阅读注释（解释）：** 需连同表4/5及四个yaw取最优的评估协议阅读。

<a id="S091"></a>
**Source:** p.10 S091

**Original:** We evaluate amodal part completion from partial surface masks. Given the full object geometry and incomplete masks for all parts, OmniLatent predicts a complete full-object decomposition. The full geometry supplied to the completion adapter is generated by the base OmniLatent model rather than taken from ground truth. This setting is different from visible-surface segmentation: the model must preserve observed part evidence while inferring missing surface regions in a globally consistent way.

**中文:** 评价从局部表面mask执行非模态部件补全。给定完整物体几何和所有部件的不完整mask，预测完整分解。补全适配器使用的完整几何由基础模型生成，不是真值。不同于可见表面分割，模型须保留观测部件证据，并全局一致地推断缺失表面区域。

## 评价协议

<a id="S092"></a>
**Source:** p.11 S092

**Original:** Evaluation protocol

**中文:** 评价协议

<a id="S093"></a>
**Source:** p.11 S093

**Original:** Following X-Part ( Yan et al., 2025 ) , we evaluate on 200 samples from ObjaversePart-Tiny, each containing rendered images and ground-truth part geometries. All methods start from the full object geometry and partial surface masks, and produce completed full-object parts. Before metric computation, each object is normalized to $[-1,1]$ . To make the evaluation robust to pose ambiguity, we rotate each prediction by $0^{\circ}$ , $90^{\circ}$ , $180^{\circ}$ , and $270^{\circ}$ , and report the best score among these orientations. We report Chamfer Distance (CD) and F-scores at distance thresholds 0.1 and 0.05. The scores are averaged over all test shapes.

**中文:** 沿用X-Part，在ObjaversePart-Tiny的200例上评价，每例有渲染图及真值部件几何。所有方法从完整物体几何与局部表面mask出发，生成完整部件。物体先归一化到$[-1,1]$；为稳健处理姿态歧义，将每个预测绕偏航分别旋转$0^\circ$、$90^\circ$、$180^\circ$、$270^\circ$，取最好分数。报告CD及距离阈值0.1、0.05的F-score，再在测试形状上平均。

<a id="S094"></a>
**Source:** p.11 S094

**Original:** We use two complementary views of the same outputs. The holistic metric evaluates the union of all completed parts and measures overall object-level geometric quality. The part-level metric evaluates each completed part against its corresponding ground-truth part geometry, then averages over parts and shapes. This separation is important because some baselines do not provide the same part-control interface as our input surface masks; for those methods, holistic quality remains comparable, while part-level evaluation is reported for controllable part-generation or part-decomposition methods whose outputs can be aligned with the provided 2D or 3D mask controls.

**中文:** 以两种互补方式评价同一输出：整体指标比较所有补全部件的并集，衡量物体几何；部件指标比较各补全部件与对应真值，再在部件、形状上平均。有些基线没有相同部件控制接口，因此整体质量仍可比，而部件级仅报告能与给定二维或三维mask控制对齐的可控生成或分解方法。

## 基线

<a id="S095"></a>
**Source:** p.11 S095

**Original:** Baselines

**中文:** 基线

<a id="S096"></a>
**Source:** p.11 S096

**Original:** For holistic evaluation, we include Part123 ( Liu et al., 2024a ) , HoloPart ( Yang et al., 2025b ) , PartCrafter ( Lin et al., 2025 ) , PartPacker ( Tang et al., 2025b ) , OmniPart ( Yang et al., 2025c ) , and X-Part ( Yan et al., 2025 ) . The part-level comparison uses controllable methods: SAMPart3D ( Yang et al., 2024 ) , PartField ( Liu et al., 2025b ) , HoloPart, OmniPart, and X-Part. SAMPart3D and PartField assign part labels on existing surfaces, while HoloPart, OmniPart, X-Part, and OmniLatent recover complete part structures. This comparison tests whether the method can both respect the provided surface evidence and complete missing part geometry.

**中文:** 整体比较Part123、HoloPart、PartCrafter、PartPacker、OmniPart和X-Part；部件级比较SAMPart3D、PartField、HoloPart、OmniPart和X-Part。前两者在已有表面赋标签，后四者及OmniLatent恢复完整部件结构。这一比较检验方法能否同时遵守表面证据并补全缺失部件几何。

<a id="T004"></a>
### T004 整体几何补全指标

**Placed near:** S100；**Source:** p.11 C012

![整体几何补全指标](assets/T004.png)

<a id="C012"></a>
**Source:** p.11 C012

**Original:** Table 4. Holistic geometric evaluation for amodal part completion. Given full geometry and partial surface masks, we evaluate the union of completed parts with Chamfer Distance (CD) and F-scores following X-Part.

**中文:** 表4。非模态部件补全整体几何评价：给定完整几何与局部表面mask，按X-Part协议用CD和F-score评价部件并集。

**阅读注释（解释）：** 所有方法使用论文给定条件；完整几何输入限制恢复主张。

<a id="T005"></a>
### T005 逐部件指标与消融

**Placed near:** S100；**Source:** p.11 C013

![逐部件指标与消融](assets/T005.png)

<a id="C013"></a>
**Source:** p.11 C013

**Original:** Table 5. Part-level evaluation for amodal part completion. Given full geometry and partial surface masks, we evaluate completed parts against ground-truth part geometries with Chamfer Distance (CD) and F-scores following X-Part.

**中文:** 表5。非模态部件补全部件级评价：给定完整几何与局部表面mask，按X-Part协议对照真值部件，用CD和F-score评价补全部件。

**阅读注释（解释）：** OmniLatent CD0.08/F-score-0.05为0.78；去RoPE和全注意力均下降。

<a id="P12"></a>
### PDF p.12

## 结果

<a id="S099"></a>
**Source:** p.12 S099

**Original:** Results

**中文:** 结果

<a id="S100"></a>
**Source:** p.12 S100

**Original:** Table 4 shows that OmniLatent achieves the best holistic geometric quality, reducing CD to 0.03 and improving F-score at both thresholds. Table 5 further shows that OmniLatent achieves the best part-level completion quality. Compared with X-Part, OmniLatent reduces CD from 0.11 to 0.08 and improves F-score-0.05 from 0.71 to 0.78. The two ablations confirm the importance of the completion-specific design. Removing surface RoPE weakens the anchoring of visible mask evidence, increasing CD from 0.08 to 0.15 and reducing F-score-0.05 from 0.78 to 0.64. Removing full attention limits cross-part communication, increasing CD to 0.13 and reducing F-score-0.05 to 0.68. Qualitatively, Figure 8 shows that OmniLatent preserves visible part evidence while completing missing regions into coherent full-object parts.

**中文:** 表4中OmniLatent整体CD为0.03，两种阈值F-score均改善。表5部件质量也最佳，相比X-Part，CD从0.11降到0.08，F-score-0.05从0.71升到0.78。去掉表面RoPE，CD升到0.15，F-score降到0.64；去掉全注意力，CD升到0.13，F-score降到0.68。前者削弱可见mask锚定，后者限制跨部件沟通。图8定性显示保持可见证据并补成协调完整部件。

<a id="S101"></a>
**Source:** p.12 S101

**Original:** The completion model benefits from three design choices. Dynamic token allocation gives larger visible parts more capacity. No-RoPE completion tokens allow the model to infer unobserved part regions without forcing them to occupy preassigned visible positions. Alternating part-local and global attention lets the model complete fine details within each part while maintaining consistency across neighboring parts and the overall shape.

**中文:** 补全受益于三项设计：动态token分配使可见大部件获得更多容量；无RoPE补全token不强制占据预定可见位置，便于推断未观察区域；交替局部与全局注意力在补全细节时协调邻接部件与整体形状。

## 4.5. 辅助生成质量

<a id="S102"></a>
**Source:** p.12 S102

**Original:** 4.5. Supporting Generation Quality

**中文:** 4.5. 辅助生成质量

<a id="F009"></a>
### F009 几何生成

**Placed near:** S107；**Source:** p.12 C014

![几何生成](assets/F009.png)

<a id="C014"></a>
**Source:** p.12 C014

**Original:** Figure 9. Visual comparison of geometry generation . Despite its unified design, our method still produces high-quality generations, providing strong geometric understanding that benefits part decomposition.

**中文:** 图9。几何生成视觉比较。尽管统一多属性，方法仍能生成高质量几何，为部件分解提供结构理解。

**阅读注释（解释）：** 只作为支撑生成质量，不能替代重建误差或真实隐藏面验证。

<a id="P13"></a>
### PDF p.13

<a id="F010"></a>
### F010 统一生成和mask粒度

**Placed near:** S105；**Source:** p.13 C015

![统一生成和mask粒度](assets/F010.png)

<a id="C015"></a>
**Source:** p.13 C015

**Original:** Figure 10. Unified generation and mask-guided surface part segmentation. OmniLatent jointly generates geometry, deformation, appearance, and surface part IDs from a single image, and can use 2D segmentation masks as controllable guidance for part granularity.

**中文:** 图10。统一生成及mask引导表面分割。从单图联合生成几何、形变、外观和表面ID，并可使用二维mask控制粒度。

**阅读注释（解释）：** 保留上方输入小图；生成质量与部件指标应分开评价。

<a id="S105"></a>
**Source:** p.12 S105

**Original:** Although the main goal of OmniLatent is part decomposition, geometry and appearance quality remain important because they provide the structural and visual context used by the part decoder. As shown in Figures 9 and 10 , the same generated OmniLatent sample provides geometry, appearance, and surface part IDs, while optional 2D masks can control the desired part granularity. We therefore report supporting evaluations for geometry and appearance generation, and analyze test-time token scaling inherited from the voxel-query representation.

**中文:** 主目标虽是部件分解，几何与外观仍为解码提供结构视觉上下文。图9、10中同一潜在样本提供几何、外观和部件ID，可选mask控制粒度。因此报告几何外观辅助评价，并分析体素查询表示继承的测试token扩展性。

## 几何

<a id="S106"></a>
**Source:** p.12 S106

**Original:** Geometry

**中文:** 几何

<a id="S107"></a>
**Source:** p.12 S107

**Original:** We compare against Michelangelo ( Zhao et al., 2024 ) , Craftman 1.5 ( Li et al., 2024 ) , TRELLIS ( Xiang et al., 2024 ) , TRELLIS-2 ( Xiang et al., 2025 ) , Hunyuan3D-2 ( Zhao et al., 2025c ) , Hi3DGen ( Ye et al., 2025 ) , and Direct3D-s2 ( Wu et al., 2025b ) . These baselines cover representative vecset-based, voxel-based, and image-conditioned 3D generation paradigms. Following the evaluation protocol in Hunyuan3D-2, we construct a benchmark of 450 challenging and highly detailed assets and use ULIP ( Xue et al., 2023 ) and Uni3D ( Zhou et al., 2023 ) to measure text-mesh and image-mesh similarities. The results in Table 6 show that OmniLatent maintains competitive geometry generation while jointly modeling part IDs. As shown in Figure 9 , the generated surfaces preserve coherent global structure and local details.

**中文:** 比较Michelangelo、Craftman 1.5、TRELLIS、TRELLIS-2、Hunyuan3D-2、Hi3DGen和Direct3D-s2，涵盖vecset、体素与图像条件生成。沿Hunyuan3D-2协议，构建450个复杂精细资产的基准，以ULIP和Uni3D衡量文本-网格及图像-网格相似度。表6显示联合建模ID时几何仍具竞争力；图9显示协调全局结构与局部细节。

## 外观

<a id="S108"></a>
**Source:** p.12 S108

**Original:** Appearance

**中文:** 外观

<a id="S109"></a>
**Source:** p.12 S109

**Original:** We evaluate image-conditioned appearance generation on the MaterialMVP test set, which contains 268 images with ground-truth geometries. We compare with Paint3D ( Zeng et al., 2024 ) , TexGen ( Yu et al., 2024 ) , Hunyuan3D-2 ( Zhao et al., 2025c ) , RomanTex ( Feng et al., 2025 ) , and MaterialMVP ( He et al., 2025b ) . Since these baselines perform texturing on provided geometries, we use the existing geometries as the source for our voxel queries to maintain a consistent evaluation setting. We report c-FID, LPIPS, CMMD, and CLIP-I in Table 7 . The results indicate that the OmniLatent space preserves appearance fidelity while providing aligned visual cues for part decomposition.

**中文:** 在MaterialMVP测试集评价图像条件外观，共268张图及真值几何。比较Paint3D、TexGen、Hunyuan3D-2、RomanTex和MaterialMVP。基线在给定几何上贴纹理，因此本方法也用已有几何生成体素查询，以统一设置。表7报告c-FID、LPIPS、CMMD和CLIP-I，结果表明共享空间保持外观保真并提供对齐的视觉线索。

<a id="T006"></a>
### T006 几何生成对比

**Placed near:** S107；**Source:** p.12 C016

![几何生成对比](assets/T006.png)

<a id="C016"></a>
**Source:** p.12 C016

**Original:** Table 6. Quantitative comparison of geometry generation.

**中文:** 表6。几何生成定量比较。

**阅读注释（解释）：** ULIP与Uni3D相似度不直接测量不可见面真实性。

<a id="T007"></a>
### T007 外观生成对比

**Placed near:** S109；**Source:** p.12 C017

![外观生成对比](assets/T007.png)

<a id="C017"></a>
**Source:** p.12 C017

**Original:** Table 7. Quantitative comparison of appearance generation.

**中文:** 表7。外观生成定量比较。

**阅读注释（解释）：** cFID/CMMD/CLIP/LPIPS在给定几何条件评价；不能外推真实重建。

## 测试时token扩展

<a id="S112"></a>
**Source:** p.12 S112

**Original:** Test-time token scaling

**中文:** 测试时token扩展

<a id="S113"></a>
**Source:** pp.12–13 S113

**Original:** We evaluate the behavior of OmniLatent across different inference token counts. The generated geometry becomes progressively more detailed as the number of inference tokens increases from 3,072 to 20,480, even though the VAE and DiT are trained with maximum sequence lengths of 6,144 and 12,248 tokens, respectively. This extrapolation behavior comes from the ordered voxel-query representation and random token sampling during training, which allow the model to learn both global structure and local details under varying token densities.

**中文:** 推理token从3072增加到20480时，生成几何逐渐精细，虽然VAE与DiT最大训练长度分别只有6144和12248。外推来自有序体素查询表示与训练时随机token采样，使模型在不同密度下学习全局结构和局部细节。

## 4.6. 消融分析

<a id="S114"></a>
**Source:** p.13 S114

**Original:** 4.6. Ablation Analysis

**中文:** 4.6. 消融分析

## 二进制部件ID

<a id="S115"></a>
**Source:** p.13 S115

**Original:** Binary part ID

**中文:** 二进制部件ID

<a id="S116"></a>
**Source:** p.13 S116

**Original:** We adopt a 6-bit binary representation for part IDs. As illustrated in Figure 11 , binary IDs produce cleaner and more stable part assignments than RGB-coded masks. RGB encodings can introduce small color deviations during denoising, causing a single part to fragment into multiple inconsistent IDs.

**中文:** 采用6位二进制ID。图11显示其分配比RGB编码mask更干净稳定。RGB在去噪中细微颜色漂移，会把单个部件拆成多个不一致ID。

<a id="F011"></a>
### F011 ID与预训练消融

**Placed near:** S116；**Source:** p.13 C018

![ID与预训练消融](assets/F011.png)

<a id="C018"></a>
**Source:** p.13 C018

**Original:** Figure 11. Ablation study on Part ID representation and pretraining.

**中文:** 图11。部件ID表示与预训练消融。

**阅读注释（解释）：** 二进制ID提升稳定性，不提供跨物体统一部件语义。

<a id="P14"></a>
### PDF p.14

<a id="F012"></a>
### F012 条件感知RoPE消融

**Placed near:** S122；**Source:** p.14 C019

![条件感知RoPE消融](assets/F012.png)

<a id="C019"></a>
**Source:** p.14 C019

**Original:** Figure 12. Ablation study on Condition-Aware 3D Rotary Position Embedding.

**中文:** 图12。条件感知三维旋转位置嵌入消融。

**阅读注释（解释）：** CA-RoPE区分条件类型及位置，并非物体对称性保证。

## 几何与外观预训练

<a id="S119"></a>
**Source:** p.13 S119

**Original:** Geometry and appearance pretraining

**中文:** 几何与外观预训练

<a id="S120"></a>
**Source:** p.13 S120

**Original:** We evaluate the importance of the progressive training strategy by comparing the full model with variants trained without geometry and appearance pretraining. As shown in Figure 11 , removing these priors leads to noisier part regions and less stable boundaries. This supports our central design: geometry and appearance are not separate headline tasks, but provide the latent context that makes part decomposition more reliable.

**中文:** 将完整模型与不做几何外观预训练的变体比较。图11中去掉这些先验会使部件区域更嘈杂、边界不稳，支持几何外观潜在上下文可改善分解的核心设计，而非将它们作为独立主要任务。

## 条件感知RoPE

<a id="S121"></a>
**Source:** p.13 S121

**Original:** Condition-Aware RoPE

**中文:** 条件感知RoPE

<a id="S122"></a>
**Source:** p.13 S122

**Original:** We ablate CA-RoPE in Table 8 and Figure 12 . Without condition-aware positional indexing, image and segmentation mask conditions are less consistently aligned with the 3D latent tokens, which weakens the transfer of spatial cues to generated geometry and part boundaries. Removing CA-RoPE reduces the average mIoU from 74.18 to 69.20, confirming its importance for both mask-guided segmentation and mask-free single-image generation.

**中文:** 表8与图12消融CA-RoPE。不用条件感知位置索引，图像与mask条件同三维token对齐较差，弱化空间线索向几何和边界的传递；平均mIoU从74.18降至69.20，作者据此认为该设计对有mask分割及无mask单图生成都有作用。

## 统一潜在建模

<a id="S123"></a>
**Source:** p.13 S123

**Original:** Unified latent modeling

**中文:** 统一潜在建模

<a id="S124"></a>
**Source:** pp.13–14 S124

**Original:** To isolate the benefit of the shared latent space, we compare OmniLatent with a Part ID-only Latent baseline that learns part IDs without the unified geometry and appearance latent priors. Table 8 shows a clear improvement from 67.69 to 74.18 average mIoU, indicating that the data-rich geometry and appearance modalities provide useful structural and visual priors for data-scarce part decomposition. Figure 12 also visualizes how joint geometry-appearance latent modeling improves the coherence between synthesized texture and generated structure.

**中文:** 为隔离共享空间收益，与不含统一几何外观先验的Part ID-only Latent比较。表8的平均mIoU从67.69提高到74.18，表明数据丰富模态提供有用结构视觉先验。图12还可视化联合建模对纹理与结构协调的改善。

<a id="T008"></a>
### T008 统一潜在与CA-RoPE

**Placed near:** S124；**Source:** p.14 C020

![统一潜在与CA-RoPE](assets/T008.png)

<a id="C020"></a>
**Source:** p.14 C020

**Original:** Table 8. Ablation study on unified latent modeling and CA-RoPE for surface part segmentation on PartObjaverse-Tiny-wt, reported in mIoU (%).

**中文:** 表8。PartObjaverse-Tiny-wt上统一潜在建模与CA-RoPE消融，单位mIoU（%）。

**阅读注释（解释）：** Part ID-only67.69/无CA-RoPE69.20/完整74.18。

## 4.7. 计算复杂度

<a id="S126"></a>
**Source:** p.14 S126

**Original:** 4.7. Computational Complexity

**中文:** 4.7. 计算复杂度

<a id="S127"></a>
**Source:** p.14 S127

**Original:** OmniLatent generates geometry, deformation, appearance, and part IDs from a single image in approximately 30 seconds with 8192 latent tokens. For comparison, a representative separate pipeline requires approximately 30 seconds for geometry generation, 30 seconds for texture generation, and 20 seconds for Part-ID segmentation, totaling about 80 seconds. This is substantially more efficient than running separate geometry, texture, and post-hoc part segmentation stages, and it avoids cross-stage error accumulation by decoding all attributes from the same latent sample.

**中文:** 8192 token时，单图生成几何、形变、外观和ID约30秒。比较的一种分离流程，几何约30秒、纹理30秒、ID分割20秒，共约80秒。作者认为统一解码显著提高效率，并避免分阶段误差积累。

## 5. 结论与局限

<a id="S128"></a>
**Source:** p.14 S128

**Original:** 5. Conclusion and Limitations

**中文:** 5. 结论与局限

<a id="S129"></a>
**Source:** p.14 S129

**Original:** We introduced OmniLatent, a unified latent modeling framework for 3D part decomposition. By encoding geometry, deformation, appearance, and binary part IDs into the same OmniLatent space, OmniLatent transfers geometric and visual priors from data-rich modalities to data-scarce part learning. The resulting base model generates geometry, deformation, texture, and surface part IDs from a single image in one pass, supports optional mask guidance, and can be tuned for point-prompted full segmentation, segmentation refinement, part subdivision, and amodal part completion.

**中文:** OmniLatent在同一空间编码几何、形变、外观和二进制ID，将数据丰富模态先验迁移到数据稀缺部件学习。基础模型从单图一次生成各属性，支持可选mask引导，并可微调用于点提示完整分割、细化、细分和非模态部件补全。

<a id="F013"></a>
### F013 局限示例

**Placed near:** S131；**Source:** p.14 C021

![局限示例](assets/F013.png)

<a id="C021"></a>
**Source:** p.14 C021

**Original:** Figure 13. Limitations. OmniLatent can still produce asymmetric part layouts on symmetric structures and may mistakenly merge semantically distinct regions into a single part.

**中文:** 图13。局限：对称结构仍可能出现不对称部件布局，也可能把语义不同区域误合并为一个部件。

**阅读注释（解释）：** 对称结构标签不对称、部件合并及背面过分割均是作者报告的失败。

<a id="S131"></a>
**Source:** p.14 S131

**Original:** OmniLatent also exposes several directions for future work. The quality of autonomous segmentation still depends on the diversity and semantic consistency of available part-level 3D data. As shown in Figure 13 , one limitation is symmetry consistency: for objects with repeated or bilateral structures, the model may occasionally assign different part layouts to geometrically corresponding regions. Another limitation is erroneous merging, where two components that share similar geometry, appearance, or spatial context may be grouped into the same part even though they should remain separate for editing. A third limitation arises from view-dependent mask guidance: a 2D mask can induce back-side errors by splitting surface regions that should remain connected in 3D. These cases suggest that future work could incorporate stronger symmetry-aware priors, connectivity constraints, or interactive correction mechanisms. Extending the same unified latent formulation to additional production attributes, such as materials, UVs, or articulation, is another promising direction for building more editable 3D assets.

**中文:** 自主分割质量仍依赖三维部件数据的多样性与语义一致性。图13的一类错误是对称不一致：重复或双侧结构的几何对应区域可能得到不同布局；另一类是误合并：几何、外观或空间上下文相似但编辑时需分开的组件被归为同一部件；第三类来自视角相关mask：二维mask可能让背面本应连通的区域错误拆分。未来可加入更强对称先验、连通约束或交互修正。将统一表示扩展到材质、UV或关节等生产属性，也有助于构造更可编辑资产。

## References / 参考文献

99条保留原文作者、题名、年份和引用位置。原文个别作者年份与预印本编号可能不一致，未擅自改写，未逐条核实书目；不占每日六篇名额。

<a id="R001"></a>
**Source:** p.14 R001

Chen et al. (2025a) C. Chen, Z. Zou, Y. Cao, Z. Yuan, G. Luo, X. Qi, D. Liang, S. Zhang, and Y. Guo LaFiTe: a generative latent field for 3d native texturing . arXiv preprint arXiv:2512.04786 . Cited by: §2.2 .

<a id="R002"></a>
**Source:** p.14 R002

Chen et al. (2024a) M. Chen, R. Shapovalov, I. Laina, T. Monnier, J. Wang, D. Novotny, and A. Vedaldi PartGen: part-level 3d generation and reconstruction with multi-view diffusion models . arXiv preprint arXiv:2412.18608 . Cited by: §2.3 .

<a id="R003"></a>
**Source:** p.14 R003

Chen et al. (2023) R. Chen, Y. Chen, N. Jiao, and K. Jia Fantasia3d: disentangling geometry and appearance for high-quality text-to-3d content creation . In ICCV , Cited by: §2.2 .

<a id="R004"></a>
**Source:** p.14 R004

Chen et al. (2024b) S. Chen, X. Chen, A. Pang, X. Zeng, W. Cheng, Y. Fu, F. Yin, B. Wang, J. Yu, G. Yu, et al. Meshxl: neural coordinate field for generative 3d foundation models . In NeurIPS , Cited by: §2.1 .

<a id="R005"></a>
**Source:** p.14 R005

Chen et al. (2025b) Y. Chen, T. He, D. Huang, W. Ye, S. Chen, J. Tang, X. Chen, Z. Cai, L. Yang, G. Yu, et al. Meshanything: artist-created mesh generation with autoregressive transformers . In ICLR , Cited by: §2.1 .

<a id="R006"></a>
**Source:** p.14 R006

Chen et al. (2024c) Y. Chen, Y. Wang, Y. Luo, Z. Wang, Z. Chen, J. Zhu, C. Zhang, and G. Lin Meshanything v2: artist-created mesh generation with adjacent mesh tokenization . arXiv preprint arXiv:2408.02555 . Cited by: §2.1 .

<a id="R007"></a>
**Source:** p.14 R007

Chen et al. (2025c) Z. Chen, J. Tang, Y. Dong, Z. Cao, F. Hong, Y. Lan, T. Wang, H. Xie, T. Wu, S. Saito, et al. 3dtopia-xl: scaling high-quality 3d asset generation via primitive diffusion . In CVPR , Cited by: §2.1 .

<a id="R008"></a>
**Source:** p.14 R008

Chou et al. (2023) G. Chou, Y. Bahat, and F. Heide Diffusion-sdf: conditional generative modeling of signed distance functions . In ICCV , Cited by: §2.1 .

<a id="P15"></a>
### PDF p.15

<a id="R009"></a>
**Source:** p.15 R009

Dai et al. (2017) A. Dai, C. Ruizhongtai Qi, and M. Nießner Shape completion using 3d-encoder-predictor cnns and shape synthesis . In CVPR , Cited by: §2.1 .

<a id="R010"></a>
**Source:** p.15 R010（页码低置信度，请查PDF pp14–16）

Deitke et al. (2023a) M. Deitke, D. Schwenk, J. Salvador, L. Weihs, O. Michel, E. VanderBilt, L. Schmidt, K. Ehsani, A. Kembhavi, and A. Farhadi Objaverse: a universe of annotated 3d objects . In CVPR , Cited by: §4.1 .

<a id="R011"></a>
**Source:** p.15 R011（页码低置信度，请查PDF pp14–16）

Deitke et al. (2023b) M. Deitke, D. Schwenk, J. Salvador, L. Weihs, O. Michel, E. VanderBilt, L. Schmidt, K. Ehsani, A. Kembhavi, and A. Farhadi Objaverse: a universe of annotated 3d objects . In CVPR , Cited by: §4.2 .

<a id="R012"></a>
**Source:** p.15 R012

Deng et al. (2025) K. Deng, Y. Yang, J. Sun, X. Liu, Y. Liu, D. Liang, and Y. Cao GeoSAM2: unleashing the power of sam2 for 3d part segmentation . arXiv preprint arXiv:2508.14036 . Cited by: §2.3 .

<a id="R013"></a>
**Source:** p.15 R013

Ding et al. (2025) L. Ding, S. Dong, Y. Li, C. Gao, X. Chen, R. Han, Y. Kuang, H. Zhang, B. Huang, Z. Huang, et al. FullPart: generating each 3d part at full resolution . arXiv preprint arXiv:2510.26140 . Cited by: §2.3 .

<a id="R014"></a>
**Source:** p.15 R014

Dong et al. (2025) S. Dong, L. Ding, X. Chen, Y. Li, Y. Wang, Y. Wang, Q. Wang, J. Kim, C. Gao, Z. Huang, et al. From one to more: contextual part latents for 3d generation . In ICCV , Cited by: §2.3 .

<a id="R015"></a>
**Source:** p.15 R015

Esser et al. (2024) P. Esser, S. Kulal, A. Blattmann, R. Entezari, J. Müller, H. Saini, Y. Levi, D. Lorenz, A. Sauer, F. Boesel, et al. Scaling rectified flow transformers for high-resolution image synthesis . In Forty-first international conference on machine learning , Cited by: §3.3 .

<a id="R016"></a>
**Source:** p.15 R016

Feng et al. (2025) Y. Feng, M. Yang, S. Yang, S. Zhang, J. Yu, Z. Zhao, Y. Liu, J. Jiang, and C. Guo Romantex: decoupling 3d-aware rotary positional embedded multi-attention network for texture synthesis . In ICCV , Cited by: §4.5 , Table 7 .

<a id="R017"></a>
**Source:** p.15 R017

Gu et al. (2026) Q. Gu, X. Zhou, X. Chen, Z. Zhu, Z. Zhang, and J. Zhao A unified framework for image-to-3d part generation via variable granularity . arXiv preprint arXiv:2610.31671 . Cited by: §2.3 .

<a id="R018"></a>
**Source:** p.15 R018

Hadgi et al. (2026) S. Hadgi, B. Gong, R. Sundararaman, E. Pierson, L. Li, P. Wonka, and M. Ovsjanikov Patchalign3d: local feature alignment for dense 3d shape understanding . arXiv preprint arXiv:2601.02457 . Cited by: §2.3 .

<a id="R019"></a>
**Source:** p.15 R019

Hao et al. (2024) Z. Hao, D. W. Romero, T. Lin, and M. Liu Meshtron: high-fidelity, artist-like 3d mesh generation at scale . arXiv preprint arXiv:2412.09548 . Cited by: §2.1 .

<a id="R020"></a>
**Source:** p.15 R020

He et al. (2025a) X. He, Y. Wu, X. Guo, C. Ye, J. Zhou, T. Hu, X. Han, and D. Du UniPart: part-level 3d generation with unified 3d geom-seg latents . arXiv preprint arXiv:2512.09435 . Cited by: §1 , §2.3 .

<a id="R021"></a>
**Source:** p.15 R021

He et al. (2025b) Z. He, M. Yang, S. Yang, Y. Tang, T. Wang, K. Zhang, G. Chen, Y. Liu, J. Jiang, C. Guo, et al. MaterialMVP: illumination-invariant material generation via multi-view pbr diffusion . arXiv preprint arXiv:2503.10289 . Cited by: §2.2 , §4.5 , Table 7 .

<a id="R022"></a>
**Source:** p.15 R022

Huang et al. (2025a) Z. Huang, Y. Guo, X. An, Y. Yang, Y. Li, Z. Zou, D. Liang, X. Liu, Y. Cao, and L. Sheng Midi: multi-instance diffusion for single image to 3d scene generation . In CVPR , Cited by: §2.1 .

<a id="R023"></a>
**Source:** p.15 R023

Huang et al. (2025b) Z. Huang, Y. Guo, H. Wang, R. Yi, L. Ma, Y. Cao, and L. Sheng Mv-adapter: multi-view consistent image generation made easy . In ICCV , Cited by: §2.2 .

<a id="R024"></a>
**Source:** p.15 R024

Hui et al. (2022) K. Hui, R. Li, J. Hu, and C. Fu Neural wavelet-domain diffusion for 3d shape generation . In SIGGRAPH Asia , Cited by: §2.1 .

<a id="R025"></a>
**Source:** p.15 R025

Hunyuan3D et al. (2025) T. Hunyuan3D, S. Yang, M. Yang, Y. Feng, X. Huang, S. Zhang, Z. He, D. Luo, H. Liu, Y. Zhao, et al. Hunyuan3D 2.1: from images to high-fidelity 3d assets with production-ready pbr material . arXiv preprint arXiv:2506.15442 . Cited by: §1 .

<a id="R026"></a>
**Source:** p.15 R026

Jin et al. (2025) B. Jin, W. Li, S. Gu, Y. Zheng, Y. Zheng, Z. Zhou, and Y. Yao UniArt: unified 3d representation for generating 3d articulated objects with open-set articulation . arXiv preprint arXiv:2511.21887 . Cited by: §2.3 .

<a id="R027"></a>
**Source:** p.15 R027

Jin et al. (2026) L. Jin, W. Chen, Y. Wang, Y. Yin, Z. Hu, R. Zhang, K. Luo, S. Qian, X. Wang, and X. Qin CoSMo3D: open-world promptable 3d semantic part segmentation through llm-guided canonical spatial modeling . arXiv preprint arXiv:2603.01205 . Cited by: §2.3 .

<a id="R028"></a>
**Source:** p.15 R028

Koo et al. (2023) J. Koo, S. Yoo, M. H. Nguyen, and M. Sung Salad: part-level latent diffusion for 3d shape generation and manipulation . In ICCV , Cited by: §2.1 .

<a id="R029"></a>
**Source:** p.15 R029

Lai et al. (2025a) Z. Lai, Y. Zhao, Z. Zhao, H. Liu, Q. Lin, J. Huang, C. Guo, and X. Yue LATTICE: democratize high-fidelity 3d generation at scale . arXiv preprint arXiv:2512.03052 . Cited by: §1 , §3.1 .

<a id="R030"></a>
**Source:** p.15 R030

Lai et al. (2025b) Z. Lai, Y. Zhao, Z. Zhao, X. Yang, X. Huang, J. Huang, X. Yue, and C. Guo NaTex: seamless texture generation as latent color diffusion . arXiv preprint arXiv:2511.16317 . Cited by: §2.2 .

<a id="R031"></a>
**Source:** p.15 R031

Lan et al. (2025) Y. Lan, F. Hong, S. Yang, S. Zhou, X. Meng, B. Dai, X. Pan, and C. C. Loy Ln3diff: scalable latent neural fields diffusion for speedy 3d generation . In ECCV , Cited by: §2.1 .

<a id="R032"></a>
**Source:** p.15 R032（页码低置信度，请查PDF pp14–16）

Le et al. (2025) D. H. Le, T. Pham, S. Lee, C. Clark, A. Kembhavi, S. Mandt, R. Krishna, and J. Lu One diffusion to generate them all . In CVPR , Cited by: §1 .

<a id="R033"></a>
**Source:** p.15 R033

Lei et al. (2025) B. Lei, Y. Li, X. Liu, S. Yang, L. Xu, J. Huang, R. Tang, H. Weng, J. Liu, J. Xu, et al. Hunyuan3d studio: end-to-end ai pipeline for game-ready 3d asset generation . arXiv preprint arXiv:2509.12815 . Cited by: §1 .

<a id="R034"></a>
**Source:** p.15 R034

Li et al. (2026) L. Li, H. Feng, Z. Huang, H. Chen, W. Nie, S. Hou, K. Fan, P. Hu, S. Wang, B. Li, et al. SegviGen: repurposing 3d generative model for part segmentation . ACM Transactions on Graphics (TOG) 45 ( 4 ), pp. 1–12 . Cited by: §1 .

<a id="R035"></a>
**Source:** p.15 R035（页码低置信度，请查PDF pp14–16）

Li et al. (2023) M. Li, Y. Duan, J. Zhou, and J. Lu Diffusion-sdf: text-to-shape via voxelized diffusion . In CVPR , Cited by: §2.1 .

<a id="R036"></a>
**Source:** p.15 R036

Li et al. (2024) W. Li, J. Liu, R. Chen, Y. Liang, X. Chen, P. Tan, and X. Long CraftsMan: high-fidelity mesh generation with 3d native generation and interactive geometry refiner . arXiv preprint arXiv:2405.14979 . Cited by: §2.1 , §4.5 , Table 6 .

<a id="R037"></a>
**Source:** p.15 R037

Li et al. (2025a) Y. Li, Z. Zou, Z. Liu, D. Wang, Y. Liang, Z. Yu, X. Liu, Y. Guo, D. Liang, W. Ouyang, et al. TripoSG: high-fidelity 3d shape synthesis using large-scale rectified flow models . arXiv preprint arXiv:2502.06608 . Cited by: §1 , §2.1 .

<a id="R038"></a>
**Source:** p.15 R038

Li et al. (2025b) Z. Li, W. Li, T. Wang, Z. Wang, J. Wu, H. Wang, Y. Yang, Z. Huang, Y. Li, P. Liu, et al. MoCA: mixture-of-components attention for scalable compositional 3d generation . arXiv preprint arXiv:2512.07628 . Cited by: §2.3 .

<a id="R039"></a>
**Source:** p.15 R039（页码低置信度，请查PDF pp14–16）

Lin et al. (2023) C. Lin, J. Gao, L. Tang, T. Takikawa, X. Zeng, X. Huang, K. Kreis, S. Fidler, M. Liu, and T. Lin Magic3d: high-resolution text-to-3d content creation . In CVPR , Cited by: §2.2 .

<a id="R040"></a>
**Source:** p.15 R040

Lin et al. (2026) J. Lin, M. Chen, Y. Xu, C. Fu, L. Wu, H. Chen, Y. Li, and Y. Chen Seg3DParts: segmentation-grounded controllable part-level 3d generation . arXiv preprint arXiv:2609.36918 . Cited by: §2.3 .

<a id="R041"></a>
**Source:** p.15 R041

Lin et al. (2025) Y. Lin, C. Lin, P. Pan, H. Yan, Y. Feng, Y. Mu, and K. Fragkiadaki PartCrafter: structured 3d mesh generation via compositional latent diffusion transformers . arXiv preprint arXiv:2506.05573 . Cited by: §2.3 , §4.4 , Table 4 .

<a id="R042"></a>
**Source:** p.15 R042

Liu et al. (2024a) A. Liu, C. Lin, Y. Liu, X. Long, Z. Dou, H. Guo, P. Luo, and W. Wang Part123: part-aware 3d reconstruction from a single-view image . In ACM SIGGRAPH , Cited by: §2.3 , §4.4 , Table 4 .

<a id="R043"></a>
**Source:** p.15 R043（页码低置信度，请查PDF pp14–16）

Liu et al. (2024b) J. Liu, C. Wu, X. Liu, X. Liu, J. Wu, H. Peng, C. Zhao, H. Feng, J. Liu, and E. Ding Texoct: generating textures of 3d models with octree-based diffusion . In CVPR , Cited by: §2.2 .

<a id="R044"></a>
**Source:** p.15 R044

Liu et al. (2025a) J. Liu, H. Weng, B. Lei, X. Yang, Z. Zhao, Z. Chen, S. Guo, T. Han, and C. Guo FreeMesh: boosting mesh generation with coordinates merging . arXiv preprint arXiv:2505.13573 . Cited by: §2.1 .

<a id="R045"></a>
**Source:** p.15 R045

Liu et al. (2024c) M. Liu, R. Shi, L. Chen, Z. Zhang, C. Xu, X. Wei, H. Chen, C. Zeng, J. Gu, and H. Su One-2-3-45++: fast single image to 3d objects with consistent multi-view generation and 3d diffusion . In CVPR , Cited by: §2.1 .

<a id="R046"></a>
**Source:** p.15 R046

Liu et al. (2025b) M. Liu, M. A. Uy, D. Xiang, H. Su, S. Fidler, N. Sharp, and J. Gao PARTFIELD: learning 3d feature fields for part segmentation and beyond . arXiv preprint arXiv:2504.11451 . Cited by: §1 , §2.3 , §4.2 , §4.4 , Table 1 , Table 2 , Table 5 .

<a id="R047"></a>
**Source:** p.15 R047（页码低置信度，请查PDF pp14–16）

Liu et al. (2023) R. Liu, R. Wu, B. Van Hoorick, P. Tokmakov, S. Zakharov, and C. Vondrick Zero-1-to-3: zero-shot one image to 3d object . In ICCV , Cited by: §2.1 .

<a id="R048"></a>
**Source:** p.15 R048

Liu et al. (2024d) Y. Liu, C. Lin, Z. Zeng, X. Long, L. Liu, T. Komura, and W. Wang SyncDreamer: learning to generate multiview-consistent images from a single-view image . In ICLR , Cited by: §2.1 , §2.2 .

<a id="R049"></a>
**Source:** p.15 R049（页码低置信度，请查PDF pp14–16）

Long et al. (2024) X. Long, Y. Guo, C. Lin, Y. Liu, Z. Dou, L. Liu, Y. Ma, S. Zhang, M. Habermann, C. Theobalt, et al. Wonder3d: single image to 3d using cross-domain diffusion . In CVPR , Cited by: §2.1 , §2.2 .

<a id="R050"></a>
**Source:** p.15 R050

Lorensen and Cline (1998) W. E. Lorensen and H. E. Cline Marching cubes: a high resolution 3d surface construction algorithm . In Seminal graphics: pioneering efforts that shaped the field , Cited by: §3.1 .

<a id="R051"></a>
**Source:** p.15 R051

Ma et al. (2025a) C. Ma, Y. Li, X. Yan, J. Xu, Y. Yang, C. Wang, Z. Zhao, Y. Guo, Z. Chen, and C. Guo P3-sam: native 3d part segmentation . arXiv preprint arXiv:2509.06784 . Cited by: §1 , §2.3 , §4.2 , §4.2 , Table 1 , Table 2 , Table 3 .

<a id="R052"></a>
**Source:** p.14 R052（页码低置信度，请查PDF pp14–16）

Ma et al. (2025b) Z. Ma, Y. Yue, and G. Gkioxari Find any part in 3d . In ICCV , Cited by: §4.2 , Table 1 , Table 2 .

<a id="R053"></a>
**Source:** p.15 R053

Paul et al. (2025) S. Paul, P. Kaushik, A. Vaidya, A. Bhattad, and A. Yuille Name that part: 3d part segmentation and naming . arXiv preprint arXiv:2512.18003 . Cited by: §2.3 .

<a id="R054"></a>
**Source:** p.15 R054（页码低置信度，请查PDF pp14–16）

Poole et al. (2023) B. Poole, A. Jain, J. T. Barron, and B. Mildenhall DreamFusion: text-to-3d using 2d diffusion . In ICLR , Cited by: §2.1 , §2.2 .

<a id="R055"></a>
**Source:** p.15 R055

Qian et al. (2024) G. Qian, J. Mai, A. Hamdi, J. Ren, A. Siarohin, B. Li, H. Lee, I. Skorokhodov, P. Wonka, S. Tulyakov, et al. Magic123: one image to high-quality 3d object generation using both 2d and 3d diffusion priors . In ICLR , Cited by: §2.2 .

<a id="R056"></a>
**Source:** p.15 R056

Rombach et al. (2022) R. Rombach, A. Blattmann, D. Lorenz, P. Esser, and B. Ommer High-resolution image synthesis with latent diffusion models . In CVPR , Cited by: §2.1 .

<a id="R057"></a>
**Source:** p.15 R057

Ryu et al. (2025) N. Ryu, J. Won, J. Son, M. Gong, J. Lee, and S. Cho Elevating 3d models: high-quality texture and geometry refinement from a low-quality model . In Proceedings of the Special Interest Group on Computer Graphics and Interactive Techniques Conference Conference Papers , Cited by: §2.2 .

<a id="R058"></a>
**Source:** p.15 R058

Shi et al. (2023) R. Shi, H. Chen, Z. Zhang, M. Liu, C. Xu, X. Wei, L. Chen, C. Zeng, and H. Su Zero123++: a single image to consistent multi-view diffusion base model . arXiv preprint arXiv:2310.15110 . Cited by: §2.1 .

<a id="P16"></a>
### PDF p.16

<a id="R059"></a>
**Source:** p.16 R059（页码低置信度，请查PDF pp14–16）

Shim et al. (2023) J. Shim, C. Kang, and K. Joo Diffusion-based signed distance fields for 3d shape generation . In CVPR , Cited by: §2.1 .

<a id="R060"></a>
**Source:** p.16 R060（页码低置信度，请查PDF pp14–16）

Siddiqui et al. (2024) Y. Siddiqui, A. Alliegro, A. Artemov, T. Tommasi, D. Sirigatti, V. Rosov, A. Dai, and M. Nießner Meshgpt: generating triangle meshes with decoder-only transformers . In CVPR , Cited by: §2.1 .

<a id="R061"></a>
**Source:** p.16 R061

Su et al. (2026) H. Su, T. Huang, Z. Wan, X. Wu, and W. Zuo S ${}^{2}$ AM3D: scale-controllable part segmentation of 3d point clouds . In CVPR , Cited by: §2.3 .

<a id="R062"></a>
**Source:** p.16 R062（页码低置信度，请查PDF pp14–16）

Su et al. (2024) J. Su, M. Ahmed, Y. Lu, S. Pan, W. Bo, and Y. Liu Roformer: enhanced transformer with rotary position embedding . Neurocomputing 568 , pp. 127063 . Cited by: §3.3 .

<a id="R063"></a>
**Source:** p.16 R063

Tang et al. (2025a) J. Tang, Z. Li, Z. Hao, X. Liu, G. Zeng, M. Liu, and Q. Zhang Edgerunner: auto-regressive auto-encoder for artistic mesh generation . In ICLR , Cited by: §2.1 .

<a id="R064"></a>
**Source:** p.16 R064

Tang et al. (2025b) J. Tang, R. Lu, Z. Li, Z. Hao, X. Li, F. Wei, S. Song, G. Zeng, M. Liu, and T. Lin Efficient part-level 3d object generation via dual volume packing . arXiv preprint arXiv:2506.09980 . Cited by: §2.3 , §4.4 , Table 4 .

<a id="R065"></a>
**Source:** p.16 R065

Tsui et al. (2026) H. Tsui, Y. Tuan, X. Ma, N. Ugrinovic, T. Shiratori, and K. Kitani Point2Part: unified 3d partitioning from point prompts . arXiv preprint arXiv:2609.38180 . Cited by: §1 .

<a id="R066"></a>
**Source:** p.16 R066

Wang et al. (2025) Y. Wang, X. Yi, H. Weng, Q. Xu, X. Wei, X. Yang, C. Guo, L. Chen, and H. Zhang Nautilus: locality-aware autoencoder for scalable mesh generation . arXiv preprint arXiv:2501.14317 . Cited by: §2.1 .

<a id="R067"></a>
**Source:** p.16 R067

Wang et al. (2023) Z. Wang, C. Lu, Y. Wang, F. Bao, C. Li, H. Su, and J. Zhu Prolificdreamer: high-fidelity and diverse text-to-3d generation with variational score distillation . In NeurIPS , Cited by: §2.2 .

<a id="R068"></a>
**Source:** p.16 R068

Weng et al. (2024) H. Weng, Z. Zhao, B. Lei, X. Yang, J. Liu, Z. Lai, Z. Chen, Y. Liu, J. Jiang, C. Guo, et al. Scaling mesh generation via compressive tokenization . arXiv preprint arXiv:2411.07025 . Cited by: §2.1 .

<a id="R069"></a>
**Source:** p.16 R069

Wu et al. (2025a) G. Wu, J. Fang, C. Yang, S. Li, T. Yi, J. Lu, Z. Zhou, J. Cen, L. Xie, X. Zhang, et al. Unilat3d: geometry-appearance unified latents for single-stage 3d generation . arXiv preprint arXiv:2509.25079 . Cited by: §1 .

<a id="R070"></a>
**Source:** p.16 R070

Wu et al. (2024) S. Wu, Y. Lin, F. Zhang, Y. Zeng, J. Xu, P. Torr, X. Cao, and Y. Yao Direct3D: scalable image-to-3d generation via 3d latent diffusion transformer . In NeurIPS , Cited by: §2.1 .

<a id="R071"></a>
**Source:** p.16 R071

Wu et al. (2025b) S. Wu, Y. Lin, F. Zhang, Y. Zeng, Y. Yang, Y. Bao, J. Qian, S. Zhu, X. Cao, P. Torr, et al. Direct3d-s2: gigascale 3d generation made easy with spatial sparse attention . arXiv preprint arXiv:2505.17412 . Cited by: §4.5 , Table 6 .

<a id="R072"></a>
**Source:** p.16 R072

Xiang et al. (2025) J. Xiang, X. Chen, S. Xu, R. Wang, Z. Lv, Y. Deng, H. Zhu, Y. Dong, H. Zhao, N. J. Yuan, et al. Native and compact structured latents for 3d generation . arXiv preprint arXiv:2512.14692 . Cited by: §4.5 .

<a id="R073"></a>
**Source:** p.16 R073

Xiang et al. (2024) J. Xiang, Z. Lv, S. Xu, Y. Deng, R. Wang, B. Zhang, D. Chen, X. Tong, and J. Yang Structured 3d latents for scalable and versatile 3d generation . arXiv preprint arXiv:2412.01506 . Cited by: §1 , §2.1 , §4.5 , Table 6 .

<a id="R074"></a>
**Source:** p.16 R074

Xue et al. (2023) L. Xue, M. Gao, C. Xing, R. Martín-Martín, J. Wu, C. Xiong, R. Xu, J. C. Niebles, and S. Savarese Ulip: learning a unified representation of language, images, and point clouds for 3d understanding . In CVPR , Cited by: §4.5 .

<a id="R075"></a>
**Source:** p.16 R075

Yan et al. (2025) X. Yan, J. Xu, Y. Li, C. Ma, Y. Yang, C. Wang, Z. Zhao, Z. Lai, Y. Zhao, Z. Chen, et al. X-part: high fidelity and structure coherent shape decomposition . arXiv preprint arXiv:2509.08643 . Cited by: §2.3 , §4.4 , §4.4 , Table 4 , Table 5 .

<a id="R076"></a>
**Source:** p.16 R076

Yang et al. (2025a) Y. Yang, H. Li, H. Zhu, L. Yang, G. Lei, S. Xu, and B. Zhang PartDiffuser: part-wise 3d mesh generation via discrete diffusion . arXiv preprint arXiv:2511.18801 . Cited by: §2.3 .

<a id="R077"></a>
**Source:** p.16 R077

Yang et al. (2025b) Y. Yang, Y. Guo, Y. Huang, Z. Zou, Z. Yu, Y. Li, Y. Cao, and X. Liu HoloPart: generative 3d part amodal segmentation . arXiv preprint arXiv:2504.07943 . Cited by: §3.5 , §4.4 , Table 4 , Table 5 .

<a id="R078"></a>
**Source:** p.16 R078（页码低置信度，请查PDF pp14–16）

Yang et al. (2024) Y. Yang, Y. Huang, Y. Guo, L. Lu, X. Wu, E. Y. Lam, Y. Cao, and X. Liu Sampart3d: segment any part in 3d objects . arXiv preprint arXiv:2411.07184 . Cited by: §1 , §2.3 , §4.2 , §4.2 , §4.4 , Table 1 , Table 2 , Table 5 .

<a id="R079"></a>
**Source:** p.16 R079

Yang et al. (2025c) Y. Yang, Y. Zhou, Y. Guo, Z. Zou, Y. Huang, Y. Liu, H. Xu, D. Liang, Y. Cao, and X. Liu Omnipart: part-aware 3d generation with semantic decoupling and structural cohesion . In Proceedings of the SIGGRAPH Asia 2025 Conference Papers , pp. 1–12 . Cited by: §2.3 , §4.4 , Table 4 , Table 5 .

<a id="R080"></a>
**Source:** p.16 R080

Ye et al. (2025) C. Ye, Y. Wu, Z. Lu, J. Chang, X. Guo, J. Zhou, H. Zhao, and X. Han Hi3dgen: high-fidelity 3d geometry generation from images via normal bridging . arXiv preprint arXiv:2503.22236 . Cited by: §4.5 , Table 6 .

<a id="R081"></a>
**Source:** p.16 R081（页码低置信度，请查PDF pp14–16）

Yu et al. (2023) X. Yu, P. Dai, W. Li, L. Ma, Z. Liu, and X. Qi Texture generation on 3d meshes with point-uv diffusion . In ICCV , Cited by: §2.2 .

<a id="R082"></a>
**Source:** p.16 R082

Yu et al. (2024) X. Yu, Z. Yuan, Y. Guo, Y. Liu, J. Liu, Y. Li, Y. Cao, D. Liang, and X. Qi Texgen: a generative diffusion model for mesh textures . ACM Transactions on Graphics (TOG) 43 ( 6 ), pp. 1–14 . Cited by: §2.2 , §4.5 , Table 7 .

<a id="R083"></a>
**Source:** p.16 R083

Yuan et al. (2025) Z. Yuan, X. Yu, Y. Sun, Y. Guo, Y. Cao, D. Liang, and X. Qi SeqTex: generate mesh textures in video sequence . In Proceedings of the SIGGRAPH Asia 2025 Conference Papers , pp. 1–12 . Cited by: §2.2 .

<a id="R084"></a>
**Source:** p.16 R084

Zeng et al. (2024) X. Zeng, X. Chen, Z. Qi, W. Liu, Z. Zhao, Z. Wang, B. Fu, Y. Liu, and G. Yu Paint3d: paint anything 3d with lighting-less texture diffusion models . In CVPR , Cited by: §2.2 , §4.5 , Table 7 .

<a id="R085"></a>
**Source:** p.16 R085

Zhang et al. (2023) B. Zhang, J. Tang, M. Niessner, and P. Wonka 3dshape2vecset: a 3d shape representation for neural fields and generative diffusion models . ACM Transactions On Graphics (TOG) 42 ( 4 ), pp. 1–16 . Cited by: §2.1 , §3.1 .

<a id="R086"></a>
**Source:** p.16 R086

Zhang et al. (2025a) B. Zhang, T. Yang, Y. Li, L. Zhang, and X. Zhao Compress3D: a compressed latent space for 3d generation from a single image . In ECCV , Cited by: §2.1 .

<a id="R087"></a>
**Source:** p.16 R087

Zhang et al. (2024) L. Zhang, Z. Wang, Q. Zhang, Q. Qiu, A. Pang, H. Jiang, W. Yang, L. Xu, and J. Yu CLAY: a controllable large-scale generative model for creating high-quality 3d assets . ACM Transactions on Graphics (TOG) 43 ( 4 ), pp. 1–20 . Cited by: §1 , §2.1 , §2.2 .

<a id="R088"></a>
**Source:** p.16 R088

Zhang et al. (2025b) L. Zhang, Q. Zhang, H. Jiang, Y. Bai, W. Yang, L. Xu, and J. Yu BANG: dividing 3d assets via generative exploded dynamics . ACM Trans. Graph. 44 ( 4 ). External Links: ISSN 0730-0301 , Link , Document Cited by: §2.3 .

<a id="R089"></a>
**Source:** p.16 R089

Zhao et al. (2025a) C. Zhao, Y. Sun, M. Liu, H. Zheng, M. Zhu, Z. Zhao, H. Chen, T. He, and C. Shen Diception: a generalist diffusion model for visual perceptual tasks . arXiv preprint arXiv:2502.17157 . Cited by: §1 .

<a id="R090"></a>
**Source:** p.16 R090

Zhao et al. (2025b) R. Zhao, J. Ye, Z. Wang, G. Liu, Y. Chen, Y. Wang, and J. Zhu DeepMesh: auto-regressive artist-mesh creation with reinforcement learning . arXiv preprint arXiv:2503.15265 . Cited by: §2.1 .

<a id="R091"></a>
**Source:** p.16 R091

Zhao et al. (2026a) Y. Zhao, B. Huang, H. Duan, Z. Zhao, and S. Gao Seeing both the forest and the trees: reusing holistic 3d priors for part-decomposed generation . arXiv preprint arXiv:2610.21850 . Cited by: §2.3 .

<a id="R092"></a>
**Source:** p.16 R092

Zhao et al. (2026b) Y. Zhao, J. Xu, Y. Zhi, Y. Zhao, Z. Zhao, X. Han, C. Guo, and S. Gao FlexPart: text-controlled semantics-aware 3d part segmentation at flexible granularity . arXiv preprint arXiv:2610.23659 . Cited by: §2.3 .

<a id="R093"></a>
**Source:** p.16 R093

Zhao et al. (2025c) Z. Zhao, Z. Lai, Q. Lin, Y. Zhao, H. Liu, S. Yang, Y. Feng, M. Yang, S. Zhang, X. Yang, et al. Hunyuan3d 2.0: scaling diffusion models for high resolution textured 3d assets generation . arXiv preprint arXiv:2501.12202 . Cited by: §1 , §2.2 , §3.1 , §4.5 , §4.5 , Table 6 , Table 7 .

<a id="R094"></a>
**Source:** p.16 R094

Zhao et al. (2024) Z. Zhao, W. Liu, X. Chen, X. Zeng, R. Wang, P. Cheng, B. Fu, T. Chen, G. Yu, and S. Gao Michelangelo: conditional 3d shape generation based on shape-image-text aligned latent representation . In NeurIPS , Cited by: §2.1 , §4.5 , Table 6 .

<a id="R095"></a>
**Source:** p.16 R095

Zhou et al. (2023) J. Zhou, J. Wang, B. Ma, Y. Liu, T. Huang, and X. Wang Uni3d: exploring unified 3d representation at scale . arXiv preprint arXiv:2310.06773 . Cited by: §4.5 .

<a id="R096"></a>
**Source:** p.16 R096

Zhou et al. (2024) Y. Zhou, J. Gu, T. Y. Chiang, F. Xiang, and H. Su Point-sam: promptable 3d segmentation model for point clouds . arXiv preprint arXiv:2406.17741 . Cited by: Table 3 .

<a id="R097"></a>
**Source:** p.16 R097

Zhu et al. (2025) Z. Zhu, L. Wan, R. Xu, Y. Zhang, H. Chen, Z. Dou, C. Lin, Y. Liu, and M. Wei PartSAM: a scalable promptable part segmentation model trained on native 3d data . arXiv preprint arXiv:2509.21965 . Cited by: §2.3 .

<a id="R098"></a>
**Source:** p.16 R098

Zhu et al. (2026) Z. Zhu, Y. Zhang, P. Li, Z. Zhao, H. Chen, Y. Zhang, L. Wan, Z. Dou, C. Lin, Y. Liu, et al. PartLLM: a unified multimodal foundation for 3d part segmentation . arXiv preprint arXiv:2609.25832 . Cited by: §2.3 .

<a id="R099"></a>
**Source:** p.16 R099

Zou et al. (2024) Z. Zou, Z. Yu, Y. Guo, Y. Li, D. Liang, Y. Cao, and S. Zhang Triplane meets gaussian splatting: fast and generalizable single-view 3d reconstruction with transformers . In CVPR , Cited by: §2.1 .

## 术语表

| Canonical term | 中文 | 直觉、作用、删除与失效 |
|---|---|---|
| OmniLatent | 统一潜在表示 | 几何、形变、RGB与部件ID共同编码。解决孤立标签缺少结构上下文；删去共享训练退为仅ID模型；薄结构与稀缺标注仍易失败。 |
| surface-query cascade | 表面查询级联 | 先SDF提表面，再在相同表面查询属性。减少边界错位；几何漏部件时后续属性头无法补救。 |
| binary part ID | 二进制部件ID | 6位、最多64组；ID在物体内随机化。避免RGB微扰改变类别，删去后颜色漂移；不是跨实例语义词表。 |
| SDF | 带符号距离场 | 零水平集定义表面；损失约束查询处几何，无法消除未观测拓扑多解。 |
| VAE | 变分自动编码器 | 压缩多属性场并以KL正则组织潜在空间；重建损失保留细节。低容量可能把决定隐藏结构的细线索丢掉。 |
| rectified flow | 整流流 | 学习噪声到目标潜在表示的速度；监督为两端差值。去掉生成训练仅有编码解码；输出合理不等于实例真值。 |
| CA-RoPE | 条件感知三维旋转位置编码 | 条件类型索引加位置索引，防止图像/mask条件混淆；删除有消融下降，不能保证跨视角对应正确。 |
| completion tokens | 补全token | 不带预设位置的token允许补出未知区域；解决复制可见坐标的限制。无证据时可能输出常见先验。 |
| part-local/global attention | 部件局部与全局注意力 | 局部保细节、全局协调邻接；去全局会出现冲突。错误完整几何会使协调后的结果仍整体错误。 |
| mIoU | 平均交并比 | 衡量分割重叠；最近邻标签和真值部件平均可能遮蔽碎片、额外部件与几何错误。 |
| Chamfer distance | 倒角距离 | 双向最近点距离；细小额外结构或拓扑可能被平均稀释。与观测/隐藏区分开报告。 |

## 阅读提示、讨论与证据边界

【论文事实】统一潜在模型联合生成几何、形变、外观与物体内随机ID；给定完整几何的部件补全使用RoPE观测token、无RoPE补全token及交替注意力。表1的74.18是mask-guided表面分割mIoU；表5为给定完整几何条件下的逐部件指标。

【基于证据的解释】表8支持共享表示与CA-RoPE作用，不能单独证明由隐藏几何推理带来提升。四个yaw取最优会弱化相机坐标误差的惩罚；真值部件平均及最近邻标签传播可能掩盖额外碎片。遮挡筛选排除部分高缺失多部件物体，限制严重遮挡外推。

【我们的迁移推断】把完整几何条件替换成可见表面、已证自由空间、未知区域及多候选，再检验真实遮挡与跨视角对应，是尚未运行的研究假设。二维完整mask、隐藏外观和三维完整形状须分开监督和评估。

【未解决问题】完全无可见部件如何提出新ID、隐藏拓扑多解如何表达、错误几何先验怎样被新观测推翻、对称性与不对称真实结构怎样区分、全模型微调成本及传感器误差，本文未充分回答。公开代码入口与权重未核实；未本地训练或复现实验。
