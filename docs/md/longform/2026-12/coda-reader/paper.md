# CODA：从一张 RGB-D 图像完成场景，再分解物体

> **读本类型：** 中文教学伴读 + 英文段落释义（不是全文逐字翻译）。只重述理解方法所需的论证、公式、图表和实验结果；保留关键术语与来源位置。原论文为 9 页双栏 PDF，阅读版本为 arXiv v1（2026-09-22）。页面锚点指向原 PDF 页码及本读本块 ID。
>
> **先给结论：** CODA 和你的任务有直接联系，但不是“任意 amodal 真值恢复器”。它针对单视角 RGB-D 下的完整三维场景生成、对象/环境分解和观测深度对齐；其生成式隐藏几何是候选，不是对该实例背面做过测量。对你的工作最值得学的是：不先赌 2D 实例分割正确，而先联合补完整场景，再切分；同时把可见实测点和未知区生成点分开处理。

## 如何使用本读本

- [输入、问题与证据边界](#s001)
- [先跟一个像素走完整定位](#s025)
- [作者为何改成先补场景再分物体](#s006)
- [完整流水线与图 2](#s010)
- [核心概率分解与教学计算](#e002)
- [训练信号、分解码本与误差传递](#s020)
- [图 1：三类失败](#f001)
- [实验协议与表 I](#t001)
- [图 5：实例分割错了会怎样](#f005)
- [表 II：真正的消融](#t002)
- [图 6：重力测试与证据范围](#f006)
- [八种子结果、表 III 与图 7](#t003)
- [迁移到二维 amodal、可见三维、完整三维 amodal](#s031)
- [一周内最小判别实验与后续方向](#s039)
- [术语表](#s044)

## 1. 输入、问题与证据边界

<a id="S001"></a>
**Source:** p.1 S001 · Abstract and Introduction

**English paraphrase (not original wording):** Robots need complete scene geometry to manipulate objects in clutter, but one RGB-D view exposes only part of the scene. CODA completes a scene from an unsegmented RGB-D observation and then separates the reconstructed surface into the environment and movable objects. It adds two depth-grounding mechanisms to reduce drift from measured surfaces. The paper reports comparisons on HomebrewedDB and a newly collected cluttered-scene dataset.

**中文释义：** 机器人在杂乱环境里操作物体，需要的不只是当前看见的表面。单帧 RGB-D 只测到部分几何。CODA 从未分割的 RGB-D 观测生成完整场景，再把生成表面分解为环境和可移动物体。它增加两种深度锚定机制，减少生成几何偏离传感器测量表面的情况。论文在 HomebrewedDB 与新采集的拥挤场景数据集上进行比较。

**中文教学说明：** 这里的“完整”是模型输出范围，不等于隐藏面全被真实传感器看见。把前景、背景和被挡区域分清之后，才可以问：哪些表面由 RGB-D 证实？哪些是生成先验提出的？后文将“完成的网格”“与当前实测对齐”“真实实例隐藏形状”作为三种不同证据，不混为一谈。

**输入与输出：** 输入是一张 RGB 图像 $I$、深度图 $D$、相机内参 $K$、相机到世界变换 $T_{wc}$ 和待重建区域 $\mathcal{B}$。输出包括环境和各移动物体的网格。论文假定相机姿态已知；若未知，则用观测点云质心与一个假定水平的支撑平面估近似重力坐标。这一兜底假设在斜坡、悬空相机或倾斜支撑面上可能错，之后的重力方向、支撑关系和位姿评测也会跟着偏。

**阅读路线：** 先用下面的一个深度像素把“输入怎样定位到三维”跟算一遍；随后回到作者的任务和相关工作，再读图 2 的三阶段设计。这样遇到体素、支持集和身份码时，先前算出的点坐标可以继续作为贯穿例子。

### 同一像素怎样变成三维锚点

<a id="S025"></a>
**Source:** p.4 S025 · Observed-surface initialization and direct image-to-3D feature matching

**English paraphrase (not original wording):** Using depth and camera calibration, CODA maps each valid image pixel to a point in world coordinates. It assigns the projected image feature to the voxel containing that point, averages features within each voxel, and adds learned projections to the corresponding 3D tokens before the transformer blocks.

**中文释义：** CODA 用深度和相机标定，把每个有效图像像素映到世界坐标中的三维点。它将投影后的图像特征放入包含该点的体素，在每个体素内取平均，再把学习到的投影特征加到相应三维 token 上，位置在 Transformer block 之前。

**来源与假设先分开：** 论文描述了“深度与标定得到三维点，再按点所在体素匹配图像特征”的操作；下面的针孔相机式子和数字是帮助跟算的常见教学推导，不是作者印出的公式、训练样本或报告结果。假设深度图给的是相机坐标系的轴向深度；如果设备给的是沿射线的距离，需先换算。

**跟算一个真正可见的像素：** 假设椅子可见表面有有效像素 $u=(350,240)$，深度 $z=0.70\,\mathrm{m}$；内参取 $f_x=f_y=600$ 像素、主点 $(c_x,c_y)=(320,240)$。在标准针孔约定下，读者可算：

<a id="E001"></a>
**Reader derivation:** p.4 S025 supplies the depth-and-calibration operation; this pinhole expression is a teaching derivation, not a displayed paper equation.

$$
X_c=(u-c_x)z/f_x=0.035\,\mathrm{m},\qquad
Y_c=(v-c_y)z/f_y=0,\qquad Z_c=z=0.70\,\mathrm{m}.
$$

再假设 $T_{wc}$ 只把相机平移 $(0.505,0.500,0)\,\mathrm{m}$，旋转为单位阵，则世界点是 $P(u)=(0.540,0.500,0.700)\,\mathrm{m}$。为了手算网格编号，再假设本教学例的场景框 $\mathcal{B}$ 是单位立方体 $[0,1]^3$；不声称这是论文每个场景的具体原点。论文报告粗占据格为 $64^3$，所以该点的粗体素索引按 $\lfloor64P\rfloor$ 得到 $(34,32,44)$，体素中心约为 $(0.539,0.508,0.695)\,\mathrm{m}$。量化会产生亚格级定位误差，体素中心不等于原始传感器精度。

**顺着图 2 继续追：** 同一像素对应的 DINO 特征先经过学习投影，再被归到 $(34,32,44)$ 对应的观测体素；同一体素里的特征取平均，随后加给匹配的三维 token。与此同时，编码后的观测表面特征写进初始化状态的观测位置。这里新增的是“图像语义与被深度定位的三维位置有明确对应”，不是新的相机视角，也不是测出了椅子背面。若该像素实际落在玩具上，它锚定的是玩具；椅子背面被玩具挡住时，返回的深度只对应玩具前表面，不能给背后椅面增加实测锚。错误外参或遮挡边缘混合深度会把特征送到错误体素。

**从粗格到细面：** Stage 1 在 $64^3$ 粗占据格上预测 $\Omega$；Stage 2 仅在 $\Omega$ 选出的稀疏坐标处生成 $Z$，解码器再得到论文所述有效 $512^3$ 细几何分辨率。这是支持集瓶颈：若粗阶段没有为某段椅腿留下对应活动坐标，细阶段便没有同一坐标的 latent 可去细化它。不能因此断言每条细杆都会漏掉；准确地说，粗占据的遗漏会限制细节阶段可直接表示的支持位置。

**误差怎样传下去：** `有效深度像素 → 反投影世界点 → 场景框中的体素 → 观测 latent/匹配图像特征 → 粗占据与细形状流 → 网格 → 身份标签`。标定误差可先使点落错格，再让图像特征绑定错位 token；粗格漏掉的细长结构可能无法由第二阶段恢复；第三阶段即使把面分给正确身份，也不能移动或重造缺失网格面。

**证据标签约定：** “论文事实”表示原文可定位内容；“解释”是对模块作用的因果解读；“迁移假设”是本文没有做过、尚未运行的研究建议。

<a id="S002"></a>
**Source:** p.1 S002 · Introduction

**English paraphrase (not original wording):** The task is not merely to reconstruct the target object. A collision-aware scene model needs the target, nearby movable objects, and the support structure in a shared frame and scale. Occlusion makes both hidden shape and object count ambiguous.

**中文释义：** 任务不只是重建目标物体。若要判断抓取碰撞，目标、附近可移动物体和支撑结构必须处于同一坐标系、同一尺度。遮挡会让隐藏形状甚至物体数量都变得模糊。

**中文教学说明：** 这就是 CODA 与你的三维 amodal 目标相接的地方：背景/支撑平面不是可有可无的装饰；它能约束物体位置、接触面和可行形状。可迁移的是联合建模场景关系，不是单靠支撑平面就能推断被遮住的真实结构。

## 2. 作者为何改成先补场景再分物体

<a id="S006"></a>
**Source:** p.1–2 S006 · Introduction and Related Work

**English paraphrase (not original wording):** Object-first pipelines depend on their initial masks: a missed object remains missing, and a mask merging two objects can cause a fused reconstruction. Independently generated meshes can also be misaligned or intersect. Scene-first systems can use neighboring and supporting geometry jointly, but some do not return separate object meshes, and some voxel-based outputs lack fine surface detail.

**中文释义：** “先分物体再重建”的流程受初始 mask 限制：漏掉的物体不会被重建；把两个物体合成一个 mask 时，重建也可能粘成一个。各物体独立生成的网格还可能坐标错位或互相穿插。“先补场景”的方法可以联合利用邻物和支撑面，但有的不给独立物体网格，有的体素输出细节不足。

**中文教学说明：** 两层根因：第一层是二维 mask 错误会直接截断后续对象候选；第二层是独立重建没有共同约束坐标、接触和相对布局。CODA 重新安排顺序：先生成能彼此对齐的整场景，后预测每个表面属于谁。它并没有免除所有识别错误：第三阶段若分错所有权，物体网格仍会错；场景先验若把两个对象生成成一个连续块，之后也未必能拆开。

**决策链：** `实例 mask → 独立局部形状` 会继承漏检/合并；`全局 RGB-D → 联合场景几何 → 表面身份代码` 则让邻接和支撑共享一个坐标框架。代价是对象分解变成另一个生成问题，必须有对象身份监督，且细节质量取决于底层预训练三维生成器。

## 3. 完整流水线与图 2

<a id="S010"></a>
**Source:** p.3 S010 and Fig. 2

**English paraphrase (not original wording):** CODA has three stages. An occupancy flow predicts coarse occupied regions. A shape flow generates a detailed scene mesh on that sparse support. A texture flow, conditioned on the shape, repurposes material attributes as object-identity codes and partitions the mesh with nearest-code assignment. RGB-D features condition all stages, while observed-surface initialization and depth-guided feature matching explicitly connect measured geometry to 3D tokens.

**中文释义：** CODA 分三阶段。占据流预测粗略的占据区域；形状流在这些稀疏支撑位置生成细节场景网格；纹理流以形状为条件，把材质属性重新用作对象身份代码，再用最近代码把网格切分。RGB-D 特征贯穿三阶段；观测表面初始化和深度引导特征匹配把测量几何显式连到三维 token。

**中文逐步带图：**

1. 先读左侧输入：RGB、深度和相机参数决定像素落到三维的哪里；深度不是普通颜色通道，而是可反投影的空间证据。
2. 上方蓝色框把已观测空间位置初始化成编码后的实测几何 $x_{obs}$，其余位置从随机噪声 $\epsilon$ 开始。这个做法不是把未知区当空，而是把“已有测量”和“待生成位置”设成不同起点。
3. 蓝色 Occupancy flow 先形成稀疏粗网格 $\Omega$；它决定下一阶段在哪些位置生成细节。若粗占据漏掉细杆或窄缝，后面的高分辨率形状流没有支撑位置可以把它补回来。
4. 青色 Shape flow 生成形状 latent $Z$ 和场景网格。DINO 图像特征通过深度反投影匹配到实测三维体素，再投影后加进对应 token；这条路径给可见位置明确坐标对应，不要求 cross-attention 自己猜“哪块图像属于哪个 3D 点”。
5. 橙色 Texture flow 生成属性 latent $A$，但属性并非主要拿来渲染真实外观：论文把六通道材质空间重新编码为环境/物体身份标签。
6. 最右侧固定码本把每个三角面分到最近的身份代码，输出环境网格和物体网格。它只切分第二阶段已经生成的几何，不能修复形状阶段把两个对象融合或漏表面的所有情况。

<a id="C002"></a>
<a id="F002"></a>
![论文图 2：三阶段 CODA 流水线原图裁剪](assets/fig2-pipeline.png)

**English paraphrase of caption:** Fig. 2 starts with unsegmented RGB-D, camera intrinsics $K$, and the camera-to-world transform $T_{wc}$. The occupancy stage generates $\Omega$, whose occupied cells supply sparse support for the shape stage. The shape flow generates latent $Z$ and a decoded scene mesh. Conditioned on $Z$, the pretrained texture flow produces latent $A$, repurposing material attributes as identity codes; nearest-code assignment under the fixed codebook $\mathcal{C}$ separates environment and object surfaces. For the first two stages, observed-surface initialization uses encoded geometry $x_{obs}$ at measured latent locations selected by mask $m$, and Gaussian noise $\epsilon$ elsewhere; the third stage starts from noise. RGB-D conditioning includes DINO and point-map features. Depth-guided matching back-projects image features into observed voxels and adds them to corresponding voxel tokens before every DiT block in all three flows.

**中文图注：** 图 2。给定未分割 RGB-D、内参 $K$ 和相机到世界变换 $T_{wc}$，第一阶段生成粗占据 $\Omega$，其占据单元决定第二阶段的稀疏支撑。形状流生成 latent $Z$ 并解码为场景网格。第三阶段以 $Z$ 为条件，让预训练纹理流生成 latent $A$，将纹理属性改作对象身份代码。通过固定码本 $\mathcal{C}$ 最近邻分配，把场景网格切成环境与物体表面。观测表面初始化让第一、二阶段在 mask $m$ 标出的实测 latent 位置使用编码几何 $x_{obs}$，其余位置用高斯噪声 $\epsilon$；第三阶段仍从噪声开始。RGB-D 条件包含 DINO 和点图特征；深度引导匹配将图像特征反投影到观测体素，在三种 flow 的每个 DiT block 前加至对应体素 token。

**读图说明：** 图例里的蓝/青/橙分别表示粗场景补全、细表面重建、对象分解；发亮的小火焰标记可训练 adapter/LoRA，雪花标记是冻结权重。颜色不是误差或置信度。青色点表示实测深度锚定的位置，不是所有蓝/绿/紫色生成表面都经过深度验证。图展示处理流程，不单独证明每个物体身份都对或隐藏几何为实例真值。

## 4. 核心概率分解与教学计算

<a id="E002"></a>
**Source:** p.3 E002 · Eq. (1) · high confidence, checked against PDF and arXiv HTML

$$
p(\Omega,Z,A\mid\mathcal{O})
=p_{\theta}(\Omega\mid\mathcal{O})\,
p_{\phi}(Z\mid\Omega,\mathcal{O})\,
p_{\psi}(A\mid Z,\mathcal{O}).
$$

**English paraphrase (not original wording):** Given observation $\mathcal{O}$, the factorization above describes occupancy $\Omega$, shape latent $Z$, and material/identity latent $A$ in sequence. Parameter groups $\theta,\phi,\psi$ belong to the occupancy flow, shape flow, and shape-conditioned texture flow, respectively.

**中文释义：** 给定观测 $\mathcal{O}$ 后，模型按上式依次描述占据 $\Omega$、形状 latent $Z$ 和材质/身份 latent $A$。参数组 $\theta,\phi,\psi$ 分别对应占据流、形状流和以形状为条件的纹理流。

**中文公式讲解：** 这是条件生成分解，不是三个独立监督损失的简单相加。第一个分布决定“哪里可能有场景”；第二个在该支撑上决定几何长什么样；第三个再基于几何决定每片面属于环境还是物体。第二阶段受第一阶段约束，所以若 $\Omega$ 漏掉小支撑，$Z$ 不能靠纹理身份码找回缺掉的位置。第三阶段不会因身份预测反向改变既有网格。

**教学数值走读（假设数字，不是论文实验）：** 假设某网格位置处于两种粗占据假设：$\Omega_1$ 的占据概率为 $0.8$、空概率为 $0.2$。在 $\Omega_1$ 下，形状流给“有横撑”候选概率 $0.7$；身份流再给该区域“对象”而非“书架”的概率 $0.9$。此条联合路径权重为 $0.8\times0.7\times0.9=0.504$。另一条“空区域”路径权重至少在占据因子就只剩 $0.2$，但这并不表示整图对象概率恰好是 $0.504$：还要对各形状/身份状态求和，而且这些数字只是说明链式条件依赖。删去 $p_{\psi}$ 会得到完整场景却失去对象/环境切分；删去 $p_{\phi}$ 会只剩粗占据，无法形成高细节表面；删去第一阶段约束则要在固定稀疏网格之外另定义形状支撑。

**训练与推理别混：** 原文在训练时用完整标注网格编码出的 latent 做 conditional flow matching 速度回归；式 (1) 表示推理/生成时的联合条件分解。重力稳定是之后的评估，不是式 (1) 的一项，也不是作者声称训练了物理稳定 loss。

## 5. 训练信号、分解码本与误差传递

<a id="S020"></a>
**Source:** p.3–4 S020 · Method

**English paraphrase (not original wording):** For observed-surface initialization, depth and camera calibration back-project valid pixels into world coordinates. Encoded observed geometry initializes latent sites that coincide with measured locations; other sites receive independent Gaussian noise. For feature matching, projected image features are assigned to voxels containing the back-projected points, averaged per voxel, and added to matching voxel tokens before each transformer block.

**中文释义：** 观测表面初始化先用深度和相机标定把有效像素反投影到世界坐标。编码后的观测几何初始化与测量位置相符的 latent 位置，其他位置使用独立高斯噪声。特征匹配则把投影后的图像特征分配给包含反投影点的体素，在每个体素内平均，再于每个 transformer block 前加到匹配的体素 token。

**中文教学说明：** 两层根因：纯 cross-attention 虽可能学到图像块与三维点的关联，但没有显式保证坐标一致；随机初始化还会让已经测得的表面与未知处一起从噪声长出，给可见点留下漂移自由度。观测初始化直接把实测几何放入起点，特征匹配给同一三维位置加图像语义。二者都只是改善条件与生成起点，不是优化中的硬等式约束；错误深度、外参、体素量化或对象配准会把错测量锚定得更牢。

**逐步误差链：** `深度像素 + K,T_wc → 世界点 P(u) → 归一化区域 B 中的体素 → x_obs / DINO特征聚合 → DiT token初值及条件 → 生成 occupancy/mesh → 表面切分`。若深度在遮挡边界混入前景和背景，错误世界点会错误初始化 token；后续即便颜色特征正确，也可能难纠正空间锚点。若粗占据漏掉支撑或细杆，第二阶段没有对应稀疏 token；第三阶段只会给现有面分身份。

<a id="S021"></a>
**Source:** p.4 S021 · observed-surface initialization

**English paraphrase (not original wording):** Initialization uses $x_{init}=m_{obs}\odot x_{obs}+(1-m_{obs})\odot\epsilon$. Here $m_{obs}$ is a binary mask for observed locations, $x_{obs}$ contains their encoded measured geometry, and $\epsilon$ is independent standard-normal noise. The symbol $\odot$ denotes elementwise multiplication, with the mask broadcast across feature channels.

**中文释义：** 初始化使用上式；$m_{obs}$ 是观测位置的二值 mask，$x_{obs}$ 是这些位置编码的观测几何，$\epsilon$ 是独立标准正态噪声，$\odot$ 表示逐元素乘法，mask 沿特征维广播。

**教学计算（假设的一维 latent 示例）：** 设 $m_{obs}=[1,0,1]$、$x_{obs}=[2,0,5]$、采到的噪声 $\epsilon=[-1,0.3,0.8]$。$x_{obs}$ 的中间零只是有限占位数，不是“测到了零”，会被 mask 消掉；实际实现不能拿 NaN 占位后指望乘零自动消除。逐元素计算得到 $x_{init}=[2,0.3,5]$：第一和第三个观测值不会因该初始化被替换，中间仍是待生成噪声。若把 mask 误设成 $[1,1,1]$，就会把占位零当观测硬塞入；若 $m=[0,0,0]$，则退化为全噪声生成。这里的数是教学玩具，不是论文特征数值；模型后续仍会更新 latent，故“初始化保留”不等于训练时绝对锁死测量表面。

**训练损失：** 前两阶段在采样 flow 时间上，用网络预测速度与目标速度的均方误差训练 conditional flow matching。第三阶段用真值网格身份码经冻结材质编码器形成 $A_{gt}$，再从噪声流向身份 latent。冻结预训练编码器/解码器，只训练 LoRA 与额外 adapter。论文没有报告新的推理拟合能量；不能把深度引导特征加法说成“显式最小化深度重投影损失”。

<a id="S022"></a>
**Source:** p.4 S022 · object decomposition

**English paraphrase (not original wording):** A fixed six-channel codebook represents environment and movable-object identities. Ground-truth surface cells are assigned codes under a fixed object ordering. At inference, decoded vertex attributes are averaged per triangle, and the triangle is assigned to its nearest code in Euclidean distance. The split changes ownership labels, not the underlying geometry.

**中文释义：** 固定的六通道码本表示环境和可移动物体身份。按固定对象顺序为真值表面单元分配代码。推理时把解码出的顶点属性按三角面平均，再按欧氏距离分给最近代码。这个切分改变面片归属标签，不改变底层几何。

**切分动作教学算例（假设数字，二维版便于手算）：** 设某三角面平均属性 $a=(0.75,0.20)$，三个玩具身份码为 $c_0=(0,0)$、$c_1=(1,0)$、$c_2=(0,1)$。欧氏距离约为 $0.776,0.320,1.097$，因此分给 $c_1$。论文实际用六通道属性和固定码本；二维坐标与距离不是作者参数或实验。最近码只改该面的身份，不移动三角形；它不能靠重标身份修复上游融合或遗漏的几何。

**中文教学说明：** “texture flow”是预训练模块名和表示复用，不代表 CODA 在这里恢复了隐藏纹理的真实颜色。身份类别必须能压进固定六通道代码并由 decoder 重建。即使码本有足够的物体身份代码，两个近邻表面若得到相同身份属性，最近码仍会误分；若预测属性跨越两个代码中点，小量噪声即可翻转整片三角归属。

## 6. 图 1：三类失败到底是哪一环

<a id="C001"></a>
<a id="F001"></a>
### Fig. 1. 三条问题路线与 CODA 的目标流程

**Placed near:** p.1 S002
**Source:** p.1 Fig. 1

![论文图 1：重建挑战与 CODA](assets/fig1-reconstruction-challenges.png)

**English paraphrase of caption:** Fig. 1 compares missing or fused objects, pose/support inconsistencies, missing instance separation or detail, and drift from observed depth. Its final panel shows generated object meshes and cyan depth-grounded points; the selected example retains 13 evaluated objects over a two-second simulation.

**中文图注：** 图 1。重建挑战与 CODA。(a–c) 展示对象漏检/融合、位姿或支撑不一致、实例切分或细节缺失，以及几何偏离实测深度。(d) 显示 CODA 从局部点云生成完整对象网格；青色点表示深度锚定位置。图中的 13 个对象在预测书架上经过 2 秒模拟后仍稳定。

**按区域读图：** 顶部是一张单帧 RGB-D 输入和局部点云；中间三栏分别是 object-first 的漏检/融合问题、prior scene-first 的细节或对象网格问题、生成网格漂离实测点的问题；底部是 CODA 的完整场景再分解并做 2 秒重力模拟。青色点仅表示输入深度落点。右侧 13/13 是该图示例中被评物体数，不等于主实验总体稳定率，也不是任意机器人抓取任务成功率。

## 7. 实验协议与表 I：三种“好”不能互换

<a id="C003"></a>
<a id="T001"></a>
### Table I. 重建、位姿保留与运行时间（关键行转录）

**Source:** p.5 Table I · 单位和分母按原文保留

| Dataset / method | Pose retention ↑ | Complete F@5 ↑ | Input-view F@5 ↑ |
|---|---:|---:|---:|
| HomebrewedDB / CODA scene | 0.7852 | 0.6789 | 0.9214 |
| HomebrewedDB / RecGen | 0.4714 | 0.5929 | 0.8369 |
| Custom / CODA scene | 0.7661 | 0.6879 | 0.9331 |
| Custom / RecGen | 0.2584 | 0.6007 | 0.8336 |
| Custom / ZeroGrasp | 0.0713 | 0.5746 | 0.9188 |

**English paraphrase of table caption:** Table I reports reconstruction, pose retention, and runtime. Object-first methods use SAM 3.1 masks unless marked GT; bold/underline indicate the best and second-best within each group.

**中文表注：** 表 I。重建、位姿保留和运行时间。object-first 方法除标 GT 外使用 SAM 3.1 mask。每组中的粗体/下划线分别表示第一/第二名。

**问题 → 对照 → 回答：**

- **问题：** 联合场景生成与对象分解，是否比对象优先和 scene-first voxel baseline 更准、更稳？
- **设计：** HomebrewedDB 评估 39 个视图、202 个 object-view targets；自采集测试集 50 个 RGB-D 视图、27 个场景、449 个 object-view targets。匹配用投影 mask IoU；零交集配对拒绝，未匹配目标的 F@5 记零。Complete F@5 对完整参考表面按目标可见像素加权；Input-view F@5 对观测点数加权。Pose retention 是质心平移不超过 10 mm 且旋转不超过 10° 的对象比例，采用 2 秒重力模拟。
- **回答：** CODA 在表中两数据集有较好的 complete-surface F@5 与 pose retention；它在 input-view F@5 也比若干基线高。但这三个量分别回答表面匹配、当前观测区几何、物体在重力模拟中的位姿保持，不能相互替代。
- **剩余限制：** CODA 和 ChatGPT Astra 的表格行使用 raw predicted poses；其他外部基线经 ICP 对齐到测量深度。方法间后处理不一致会影响绝对排名解释。作者报告每场运行时间：CODA 5.59 s、RecGen 100.15 s、SAM3D 85.08 s，基准是在 RTX 4090 的 6 个自采视图上，不是所有表中方法统一硬件/完整成本的保证。PaSCo 和 ZeroGrasp 更快，但完整面指标与稳定率较低。

## 8. 图 5：分割错了，后续会继承什么

<a id="C004"></a>
<a id="F005"></a>
### Fig. 5. SAM 提案漏掉或合并对象

**Placed near:** p.5 S024
**Source:** p.5 Fig. 5

![论文图 5：对象实例提案失败](assets/fig5-instance-projection-failures.png)

**English paraphrase of caption:** Fig. 5 shows selected SAM 3.1 proposal failures on HomebrewedDB: a heavily occluded target has no positive-overlap proposal, while another proposal covers two annotated objects. In these examples RecGen cannot associate or separate the targets, whereas CODA projects distinct instances.

**中文图注：** 图 5。HomebrewedDB 上 SAM 3.1 实例提案的代表性投影失败。上排目标严重遮挡且没有与其正向重叠的提案，因此 RecGen 无法关联重建；CODA scene 投影出一个独立实例。下排单个提案覆盖了两个标注对象，RecGen 仍把它们融合，CODA scene 则投影出两个分离实例。

**读图：** 横向比较 Input RGB、Reference、SAM 3.1、RecGen+ICP、CODA。上排不是说 CODA 观测到了被挡对象全部表面，而是分解结果在投影上给出了独立实例；下排说明对象优先流程会把一个错误 mask 传到后续。Reference 颜色区分实例，不是类别概率。两个示例可以解释失败机制，不能代替统计总体或保证在任意遮挡下都能正确数物体。

## 9. 表 II：消融实际删掉什么

<a id="C005"></a>
<a id="T002"></a>
### Table II. 深度 grounding 与分解方式消融

**Source:** p.6 Table II · HomebrewedDB

| Variant | Stage 1 init. | Stage 1 match | Stage 2 init. | Stage 2 match | Texture prior | Complete F@5 | Input-view F@5 |
|---|:---:|:---:|:---:|:---:|:---:|---:|---:|
| Full model | yes | yes | yes | yes | yes | 0.6789 | 0.9214 |
| No matching | yes | no | yes | no | yes | 0.6325 | 0.9085 |
| GenRecon-style | no | yes | no | yes | yes | 0.4501 | 0.6489 |
| Points-to-3D-style | yes | no | no | no | yes | 0.3993 | 0.5704 |
| TRELLIS.2 fine-tuned | no | no | no | no | yes | 0.1396 | 0.1411 |
| Learned-query masks | yes | yes | yes | yes | no | 0.3748 | 0.6526 |

**English paraphrase of table caption:** Table II reports HomebrewedDB ablations; I denotes initialization and M denotes matching.

**中文表注：** 表 II。HomebrewedDB 消融。I 表示初始化，M 表示图像到三维特征匹配。

**具体回答：** Full → No matching 主要删去所有阶段的直接图像到三维匹配，完整面 F@5 从 0.6789 降至 0.6325；Full → GenRecon-style 同时把 Stage 1/2 的实测面初始化移除、保留匹配，完整 F@5 为 0.4501；Points-to-3D-style 仅保留 Stage 1 初始化，Stage 2 不做初始化/匹配，得 0.3993；基础 TRELLIS.2 fine-tuned 两种 grounding 都没有，得 0.1396。它们支持两种 grounding 组合有用，但不是所有因素完美正交的因果估计：不同行改变多个模块组合，而且训练实现可能联动。

**对象分解对照：** Learned-query masks 复用同一 CODA 几何，删掉预训练 texture-flow prior，换成学习查询解码器；不是删去一个单独的最后分类层。Complete F@5 降到 0.3748、pose retention 0.2010，作者指出多数失败源于对象与环境分离错误。该对照说明预训练属性流对分解有帮助，但也混合了训练方式和表示能力差异。

## 10. 图 6：物理可用性评测，不是物理训练目标

<a id="C006"></a>
<a id="F006"></a>
### Fig. 6. 两个被选场景的 2 秒重力稳定示例

**Placed near:** p.6 S027
**Source:** p.6 Fig. 6

![论文图 6：模拟重力下的物体稳定性](assets/fig6-gravity-stability.png)

**English paraphrase of caption:** Fig. 6 shows object stability under simulated gravity. Green checks and red crosses mark retention or failure after two seconds; CODA retains all objects shown in these selected scenes.

**中文图注：** 图 6。模拟重力下的物体稳定性。绿勾与红叉分别表示物体在 2 秒后保持或未保持初始位置。在这两个选中示例中，CODA 保留了所有被评对象。

**读图：** 两行分别是一组 HomebrewedDB 场景与自采集场景；方法列下方是各对象重力模拟后的检查。红色注释标出支撑面重叠、无接触或偏心支撑等失效原因。图只显示两个案例，不能据此读成完整 benchmark 全部稳定；总体比例应看表 I。重力模拟是评测协议，不是物理监督，也不是抓取、搬运、碰撞规划在真实机器人上的成功率。

## 11. 八种子结果：表 III 与图 7

<a id="C007"></a>
<a id="T003"></a>
### Table III. YCB 对象重建与多样性（每个目标八次生成）

**Source:** p.7 Table III · 274 object instances

| Occlusion group | Method | Best F@10 ↑ | Visible F@10 ↑ | $D_{vis}$ ↓ | $D_{hid}$ ↑ |
|---|---|---:|---:|---:|---:|
| Easy | RecGen | 0.8337 | 0.9040 | 0.3564 | 0.5258 |
| Easy | CODA scene | 0.9667 | 0.9769 | 0.0681 | 0.3469 |
| Mid | RecGen | 0.6843 | 0.8140 | 0.4902 | 0.6693 |
| Mid | CODA scene | 0.8899 | 0.9452 | 0.1326 | 0.5073 |
| Hard | RecGen | 0.5172 | 0.7062 | 0.5890 | 0.7461 |
| Hard | CODA scene | 0.7263 | 0.8744 | 0.1724 | 0.6192 |

**English paraphrase of table caption:** Table III compares object-wise YCB reconstruction and diversity over eight random seeds.

**中文表注：** 表 III。YCB 对象级重建与多样性（八个随机种子/生成样本）。按与无遮挡轮廓的可见比例分 easy 75–100%、mid 40–<75%、hard 10–<40%。每组分别有 91、90、93 个对象实例，总计 274。

**解释计算：** $F^*$ 是八个样本中与完整真值表面匹配最好的一次；它用 oracle GT-best 选择，不能代表模型部署时知道哪一个样本最好。$F_v$ 是八样本对实测 RGB-D 点的平均 F-score。$D_{vis}$ 与 $D_{hid}$ 是 voxel disagreement（1−IoU），前者越低表示生成之间在可见区越一致，后者越高表示隐藏区候选变化更多。多样性不是单调越高越好：若隐藏样本质量差，$D_{hid}$ 高只是多种错法。

**答案边界：** hard 组 CODA 的 best F@10 为 0.7263，RecGen 为 0.5172；可见 F@10 为 0.8744 对 0.7062；$D_{vis}$ 更低而 $D_{hid}$ 也不如 RecGen 高。可解释为 CODA 的可见表面更一致、选中最佳隐藏候选时更准；不能解释为每个对象都被真实完整恢复，因为 best-of-eight 使用真值挑样，且隐藏区指标是网格/体素比较而非逐实例额外传感器观测。

<a id="C008"></a>
<a id="F007"></a>
### Fig. 7. 两个 hard occlusion 案例中的候选差异

**Placed near:** p.7 S030
**Source:** p.7 Fig. 7

![论文图 7：两个重遮挡对象的八次随机补全](assets/fig7-stochastic-completion.png)

**English paraphrase of caption:** Fig. 7 shows stochastic completions for two heavily occluded YCB objects. Colored contours are eight fixed-seed predictions over observed surface points; the paired view shows the oracle GT-best sample against the ground-truth silhouette.

**中文图注：** 图 7。两个重遮挡 YCB 对象的随机补全。彩色轮廓是在实测表面点上方显示的八个固定随机种子预测；配对视图将由真值选出的最佳样本与真值轮廓比较。

**读图：** 第一行是 Mustard bottle，可见率 39.3%；第二行是 Shelf cup，可见率 20.4%。每组左侧 RecGen、右侧 CODA；彩色线是八个输出轮廓，黑点是实测表面点，最右网格是 oracle GT-best。图下方 $F_v,D_{vis},F^*,D_{hid}$ 与表 III 定义相同。瓶子的 CODA 可见一致性 $D_{vis}=0.014$、最佳样本 $F^*=0.740$；杯子 $D_{vis}=0.238,F^*=0.581$。这些可视化讲的是候选质量与方差，不展示隐藏真值由独立相机实测。图本身不能证明所选 GT-best 是部署系统能自动识别的样本。

## 12. 与你的三条任务线有什么关系

<a id="S031"></a>
**Source:** p.1–7 · Transfer analysis by reader

**中文解释（非原文结论）：**

| 任务 | 可直接借鉴的结构 | 必须改造/最危险错配 | 证据强度 |
|---|---|---|---|
| 二维完整 amodal mask | 先联合解释遮挡场景和物体身份，再投影生成完整对象候选；支撑/邻物可提供上下文 | 论文输出 3D 网格，不是 2D amodal mask benchmark；生成隐藏外观不等于实测纹理；遮挡后的对象数仍可能多解 | 结构联系较强，论文未测完整 mask 指标 |
| 可见三维重建 | RGB-D 点、深度反投影、观测初始化、直接 3D 对应特征 | 深度/相机误差会被锚住；单帧无法提供跨视角真正新增证据 | 论文直接评估输入视图 F@5 与实测点一致性 |
| 完整三维 amodal | 在整场景中做几何补全并生成多个隐藏形状候选；统一支撑、邻接和对象身份 | 隐藏真值受生成先验与训练对象分布约束；8 次采样/GT-best 不是概率校准；未见物体不保证实例级背面正确 | 直接任务连接，但真实隐藏面真实性证据有限 |

**具体迁移 pipeline（研究假设，未运行）：** 输入“书架上被前方玩具遮挡的椅子”RGB-D、已知相机参数和初始可见实例区域。把现有可见三维编码接到 CODA 式场景级 occupancy/shape 生成；保留实测点来源标签，未知区不置空。之后输出 K 个完整场景候选及环境/物体切分。完整 mesh 训练真值用于几何监督，实测深度只保护可见区域，遮挡物自由空间用射线约束；如果引入跨视角新观测，仅在相机位姿与对象 ID 对齐后更新证据层。训练项应明确区分 occupancy flow、shape flow、identity flow 及可见面一致性约束；新加的遮挡/自由空间项是目标改造，不是 CODA 原有 loss。报告可见误差、隐藏面误差、mask/部件拓扑、多候选覆盖、推理时间和内存。最大风险是候选 shape prior 未含真值拓扑，或跨帧误配把另一个对象的点锁在当前网格上。

**同预算最小判别实验（提案）：** 在同一批有完整网格的椅子/书架对象上，固定训练对象、遮挡渲染、512^3 形状解码支撑、训练步、flow 参数量、K=8 推理随机种子和总前向次数。比较 A) 直接 CODA；B) 加“measured / free-space / occluded-unknown / generated-prior”证据分层的目标改造；C) B 的相同接口和通道但移除证据分层，作为关键机制消融。若 B 在相同预算提高隐藏部件拓扑召回、保住 input-view 深度且对新视角真值更一致，支持迁移假设；若只提升可见重投影或审美偏好而隐藏网格不变，不支持真实 amodal 恢复；若所有候选都不含真值或可达视角永远看不到隐藏差异，则记录不可辨识/支持集缺口，不把无信号算模型成功或失败。所有三组相同 data split、参数/候选数/监督量；额外证据标记模型和存储成本要计入。

## 13. 一周内最小复现与更强后续问题

<a id="S039"></a>
**最小复现实验（计划，未运行）：** 先获取作者代码、预训练 TRELLIS.2 权重与数据许可。一天核对输入/输出协议和单场景运行；一天复现 64^3 occupancy → 512^3 形状支撑的单场景推理；两天在 HomebrewedDB 固定子集复现完整面/Input-view F@5 及表 II 的 Full、No matching、No initialization；一天复核三个随机种子、深度阈值与配准协议；最后用相同输入扰动深度和相机外参，分析实测锚定是否把偏差锁得更牢。计划不启动 GPU，也不虚构复现结果。论文在阅读时项目页仍将代码和数据标作 coming soon，因此原方法完整一周复现的前提未满足；前期只能把数据协议、消融脚本设计与图表数字手工审计做完，不能冒充运行了模型。

**最强反例：** 两把椅子正面 RGB-D、可见深度、对象轮廓和场景支撑完全相同，但一把背后有横撑、另一把没有。单视角下所有可观测量相同；CODA 可生成不同候选也不能知道当前实例是哪一把。若 prior 训练数据只含有横撑椅子，模型可能稳定输出横撑并在可见区拟合极好。只有新增视角或其他真实测量看见该结构，才提供区分证据；否则正确结论是多个完整形状解释仍未辨识。

**非增量后续方向（研究设想）：** 将静态完整网格候选与主动获取视角合成“证据驱动场景完成”：对每个三维面片记录 `measured / free-space-constrained / generated-prior / unknown` 来源；策略选择可达的新视角，专门显露候选间差异；新深度只能更新对应、可追溯的实测面；对象身份对不上则拒绝融合。关键研究问题是如何构造经过校准的隐藏候选后验、何时能把不同候选当实例真值区分、何时必须输出未辨识状态。它拓展 CODA 的生成顺序，但加入的不确定性和主动观察并非源文已有实验结果。

<a id="S044"></a>
## 14. 术语表与深层诊断

| Term | 直觉与作用 | 删掉后/最易失败处 |
|---|---|---|
| Scene-first reconstruction | 先在共同场景坐标里联合补邻物、支撑和目标，再切分身份；缓解独立网格错位与 mask 漏检传递 | 缺少身份解码会只剩整体场景；对象先验融合错误时无法自动分离 |
| Observed-surface initialization | 把真实测得几何编码放到 flow 的已知位置，降低可见表面从噪声漂走的自由度 | 全噪声起点对测量依赖弱；错误深度/外参会被锚定 |
| Depth-guided feature matching | 由深度和相机参数把图像特征映射至其三维体素，显式提供图像—几何对应 | 只靠 cross-attention 时对应要从数据隐式学；深度边缘/坐标错配会把特征加给错体素 |
| Conditional flow matching | 学习由噪声/初始化状态到目标 latent 的条件速度场，使连续迭代采样生成 occupancy、shape 或 identity latent | 不训练对应 stage 就不能学目标 latent；它不保证隐藏形状有真实测量支持 |
| SLat / sparse latent | 在稀疏 3D 坐标处保存多通道 latent，允许对占据区域细化几何 | 过粗 occupancy 漏窄结构时，后续 decoder 没有位置恢复细节 |
| Nearest-code split | 将六维顶点/三角属性靠近固定 codebook 中某个身份向量，再分配面片 | 不训练身份 prior 可能切分失败；边界附近 code 距离微小变化造成错分 |
| F@5 / F@10 | 设定 5 mm 或 10 mm 容差的表面 F-score，衡量预测和参考面点是否接近 | 全局分数可掩盖隐藏拓扑、实例身份或测量坐标误差；阈值过宽会容忍细节错位 |
| Pose retention | 在指定 2 秒重力模拟中满足平移/旋转阈值的对象比例 | 不是实际抓取成功率，也不是显式物理约束的训练效果 |
| Visible/hidden diversity | 八个预测之间在可见/不可见区域的体素不一致程度 | 去掉多样性可只出单候选；只追高隐藏多样性会生成一堆错形状 |

**深层诊断卡**

- **表面症状：** 物体漏检/融合、对象网格漂离观测点、摆放后穿插或失去支撑。
- **第一层根因：** 2D mask 造成候选遗漏/粘连；对象独立重建没有共享关系；生成器的图像到 3D 对应不足显式位置监督。
- **第二层根因：** 部分观测造成不可观测多解；stage 1 稀疏支持会限制 stage 2；姿态/深度域误差与生成先验可能互相补偿；身份分解可能有类别代码/表面 ownership 表示错配。
- **方法作用点：** 联合场景几何、观测 latent 初始化、深度对应 token、身份代码化属性流。
- **隐含前提：** RGB-D 与内参/外参可靠；训练场景对象和支撑关系覆盖目标域；完整 mesh 参考是有效评测真值；身份标签顺序与代码本可对齐。
- **失败触发器：** 深度飞点或外参偏；粗占据漏薄结构；极端未知区域；候选集没有真拓扑；身份流把邻接面片混切；真实对象/材质超出训练支持。
- **迁移必要条件：** 目标也需要在共享场景框架中完成并分解；有可复核可见深度和完整形状监督；遮挡未知区与自由空间及实测表面分离；新视角或扫描能提供反证。
- **反证实验：** 对可见输入完全相同但隐藏横撑不同的对象对，固定先验候选和预算，看 CODA 单视角是否会错误地给唯一高信心结论；再引入能看见横撑的新视角，检查是否由实测而非先验更新。
- **证据边界：** 论文支持其数据集、输入和评测协议中 CODA 指标优于所比基线；没有证明任意真实遮挡下隐藏几何为实例真值，未报告实机物体操作任务，也未独立复现。

## 15. 来源与提取说明

- arXiv 摘要与元数据：[`2609.25654`](https://arxiv.org/abs/2609.25654)，v1 首发 2026-09-22。
- 全文：[`arXiv HTML v1`](https://arxiv.org/html/2609.25654v1) 与同版本 PDF；本读本逐页核对 9 页，关键公式对照 HTML LaTeX 与 PDF 显示。
- 项目页：[`CODA project`](https://dongwon-son.github.io/coda-project-page/)；截至本次核对，项目入口可访问，但 code/data 按钮仍显示 coming soon，故不宣称公开实现已核验可运行。
- 图 1、2、5、6、7 均为原 PDF 局部裁剪，图注在本读本独立释义；表 I–III 转录决定解释所需字段并保留单位/分母。
- 未复制论文段落全文；英文部分均为必要论证的独立英文释义，不是逐字原文或完整英文全文。PDF 文本层可读，9 页均有可抽取文本；所有关键图表裁剪目视检查。读本方程 E002 对应论文式 (1)，与官方 HTML 的 LaTeX 来源核验为高置信度；读本 E001 仅为教学反投影。无缺页。
