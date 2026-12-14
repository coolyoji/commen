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
