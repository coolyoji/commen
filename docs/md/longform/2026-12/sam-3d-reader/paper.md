# SAM 3D：一张照片里的完整三维物体，哪些是证据，哪些是推断？

**论文：** *SAM 3D: 3Dfy Anything in Images* · SAM 3D Team<br>
**阅读版本：** arXiv:2511.16624v2，版本日期 2026-06-02；**最早公开：** 2025-11-20；正式会议/期刊日期未核实<br>
**本次阅读：** 2026-12-21 · **研究长文：** [SAM 3D 原文精读](../sam-3d.md)<br>
**来源：** [原论文 PDF](https://arxiv.org/pdf/2511.16624v2) · [官方 arXiv 摘要](https://arxiv.org/abs/2511.16624) · [作者代码仓库](https://github.com/facebookresearch/sam-3d-objects)

## 来源与读本范围

本读本是基于论文第 1–13、31–42 页的独立中英伴读，不是逐字翻译，也没有重印论文全文。每段英文都是有出处的独立释义，并与中文逐段对应；带“教学解释”的中文段落是额外讲解，不冒充论文原话。图表和公式按论文 PDF 的印刷页码、编号引用。arXiv 登记的是作者授予平台的非独占分发许可，本读本不把它当作整篇再版或全文翻译授权。

本地 PDF 有 44 页可选文本层，逐页提取没有发现缺失文本页；SHA-256 为 `e0b8cf4668efa243227d28ebcf3e02adcce3a84d3d20eb42951e66cc084b82c4`。本次补核了架构、训练阶段、数据/标注附录、主要几何表、DPO 与 shortcut 公式及限制页；PDF 图2/4/6和公式2–4均配了可追溯裁剪。最早公开日期是 2025-11-20；阅读版本为 v2（2026-06-02），正式会议/期刊日期未核实。代码仓库固定到提交 `f91db411c50efee93d8db7aeb323885650f6f722`；代码入口已核，依赖、权重和运行结果未核。本次没有下载权重、执行推理或重训。所有 amodal 迁移与拟定实验均是研究假设，不是论文结果。

**建议顺序：** 先读“跟一把桌下椅子走完整流程”，再看图 2、公式和实验；图 6 可用于理解真实场景效果，但不要把艺术家补出的背面当传感器测量。

## 一句话结论：与非模态补全有什么关系？

**Source:** PDF pp. 1–3, 35–37, 42；摘要、§1–2、附录 D 与 §F。

<a id="S001"></a>
**English paraphrase:** SAM 3D is directly relevant to single-image 3D reconstruction and to the *mechanics* of amodal completion: it uses a visible-object mask, context, learned shape priors, and staged supervision to produce a whole 3D candidate. It is not evidence that the hidden surfaces of an individual object have been measured correctly. Its benchmark’s unseen geometry is completed by artists, who also use recognition, symmetry, and physical plausibility.

**中文：** SAM 3D 与单图三维重建直接相关，也与非模态补全的“方法机制”有关：它用可见物体的 mask、场景上下文、学习到的形状先验和分阶段监督，生成一个完整三维候选。但它没有证明某个实例的不可见表面已被真实测量。基准里的隐藏几何由艺术家补齐；艺术家同样会使用物体识别、对称性和物理合理性等先验。

**教学解释：** 联系是实质性的，但边界很重要。若你的任务是“从被桌沿挡住的椅子图像猜一个完整椅子”，SAM 3D 正在处理相近输入、输出和遮挡难点；若任务是“恢复这把椅子背后究竟有无横撑”，单张照片本身通常无法区分两种背面完全不同、但正面投影相同的椅子。SAM 3D 可以给出看起来连贯的一种解释，不能单凭这个输出证明实例真值。

| 你的目标 | 与本文关系 | 仍缺的证据 |
|---|---|---|
| 二维完整 mask / 隐藏外观 | 可把输出 3D 形状重新投影为完整轮廓，作为 mask 候选；机制上可参考遮挡、全图上下文和 mask 条件 | 论文重点不是 2D amodal mask；生成 mesh 不提供被遮挡像素的真实纹理或外观 |
| 可见三维重建 | 直接任务联系：从单张图像与目标 mask 预测形状及其相机布局；可见的深度/点图可作为额外约束 | 单目深度也可能是模型估计，不是独立传感器证据；单视图输出不等于被测量出来的完整几何 |
| 完整三维 amodal | 目标相似：模型生成全形状，而不仅可见表面；可研究它如何使用形状先验补不可见区 | 论文没有逐实例的、独立获取的隐藏表面真值；测试评价允许艺术家用同类先验补形，且全形状候选可能合理但不真实 |

## 先固定一个输入例子

后面始终使用同一教学场景：一张室内 RGB 照片中，一把椅子的下半部被桌子挡住；椅子可见区域有一个二值 mask，照片里还能看到墙、桌子和邻近物体。模型要输出椅子的几何、纹理和相对相机的布局。此椅子、遮挡关系和下文的数字全是**讲解用假设**，不是论文的训练或测试样本。

这个例子能把最重要的事实分开：椅子 mask 只标出“照片中哪些像素属于它”，不是完整椅子的隐藏像素标注；桌子提供背景上下文，却不会自动提供椅腿背面的测量；一个常见椅子先验会帮助生成，但若目标椅子结构罕见，先验也可能自信地补错。

## 从照片到网格：整条 pipeline 怎样传递信息

**Source:** PDF pp. 3–6, Fig. 2 and §2.1–2.2; PDF pp. 31–32, Appendix C.1–C.2.

<a id="S002"></a>
**English paraphrase:** The input is an image `I` and a target mask `M`. SAM 3D encodes both a masked object crop and the full image with its mask, yielding four groups of conditioning tokens. A Geometry model predicts coarse 3D occupancy and camera-relative layout. A second Texture & Refinement model conditions on that coarse shape to predict higher-resolution geometry and appearance, which a decoder turns into a mesh or Gaussian splats. An optional point map can provide scene-depth context.

**中文：** 输入是一张图像 `I` 和目标 mask `M`。SAM 3D 分别编码被 mask 截取的物体区域，以及带 mask 的完整图像，形成四组条件 token。Geometry 模型预测粗三维占据形状和相机相对布局。第二个 Texture & Refinement 模型以该粗形状为条件，生成更高分辨率几何与外观，最后由解码器输出网格或 Gaussian splats。可选点图还能提供场景深度上下文。

<a id="F002"></a>
### 图 2：先做粗形状和布局，再补细节

**Source:** PDF p. 3, Fig. 2.<br>
![论文图 2：Geometry 模型接收图像、mask 与可选点图，输出粗体素及布局；Texture & Refinement 再生成细节和纹理](assets/F002-architecture.png)

<a id="C001"></a>
**English caption paraphrase:** The upper branch fuses object-image and mask cues, optionally with a point map, to predict coarse shape and layout. The lower branch uses the coarse-shape tokens with image and mask cues to refine shape and appearance. Separate decoders produce a mesh or a Gaussian representation.

**中文图注释义：** 上方分支融合物体图像和 mask 线索，并可选接入点图，预测粗形状和布局。下方分支以粗形状 token 为条件，结合图像与 mask 线索细化形状及外观。不同解码器把结果变成 mesh 或 Gaussian 表示。

**读图教学：** 先看左上输入：全图与物体 crop 同时出现，意图是分别保留局部细节和场景语义；点图是可选输入。再向右看 Geometry 输出的 voxel 与 `rotation / translation / scale`，这表示形状和摆放位置共同预测。最后看下方 refinement：它不是从零再看一遍并独立重建，而是接着粗形状继续生成。这个结构能解释错误为什么可能逐级传下去：若粗占据格漏掉椅背横撑，后级是在这个粗表示条件下添细节；图本身不能证明模型能修复任何粗几何错误，更不能证明隐藏横撑真实存在。

### 每一步具体改了什么，为什么改

1. **图像和 mask → 四组条件 token。** DINOv2 特征来自“裁剪物体图像、裁剪后二值 mask、完整图像、全图 mask”。crop 减少背景干扰、保留小纹理；full image 留下“椅子位于桌边”“常见椅子结构”等上下文。第一层失效是 mask 串入桌腿或切掉椅背：模型会把遮挡物的视觉线索误认成目标的一部分。第二层失效是上下文本身可能产生强先验偏向：模型可能按典型椅子类别补形，而非按这一个实例补形。
2. **四组 token + 可选点图 → Geometry 形状和布局。** 论文称主 Geometry 模型约 1.2B 参数。形状用粗 `64×64×64` 占据网格 `O`，布局用旋转参数 `R∈R⁶`、平移 `t∈R³`、尺度 `s∈R³`。输出是条件生成分布，不是对唯一解的确定性测量。可见部分过小或目标类别不常见时，合理先验可能盖过细弱证据。
3. **粗占据形状 → 细节和纹理。** 约 600M 参数的 Texture & Refinement 读取粗形状中的 active voxels，再预测精细几何与外观；输出可解码为 mesh 或 3D Gaussian splats。几何先验在这里形成“初始骨架”，纹理阶段可补足表面细节，却不能把照片中不存在的背面纹理变成真实观测。
4. **布局与场景点图 → 相机坐标关系。** 点图可以来自传感器，也可来自单目深度预测。前者是独立测量的候选，后者是另一个模型的推断；两者不能混称 ground truth。若点图给错了深度尺度，shape/layout 的联合输出可能以错误尺度、平移或物体形状来补偿。
5. **mesh / splats → 重新渲染的完整候选。** 渲染能检查输出是否解释输入视图、能否从别的视角观看，却不等于补出的不可见面通过了实物扫描验证。视角一致性是必要检验，不是隐藏实例几何充分证据。

## 公式：flow matching 如何从噪声学出形状分布

**Source:** PDF p. 31, Appendix C.2, Eq. (1). 这是预训练和 SFT 的主要生成训练目标；不是推理时把网格拟合到像素的优化式。

<a id="E001"></a>
$$
\begin{aligned}
\mathcal L_{\mathrm{CFM}}
&=\sum_{m\in\mathcal M}\lambda_m\;\mathbb E_{\tau,x_0^m}\\
&\quad \left\|v_m-v_\theta^m(x_\tau^m,c,\tau)\right\|_2^2,\\
\mathcal M&=\{S,R,t,s\},\qquad c=(I,M).\\
x_\tau^m&=\tau x_1^m+(1-\tau)x_0^m,\\
x_0^m&\sim\mathcal N(0,I),\\
v_m&=\frac{d x_\tau^m}{d\tau}=x_1^m-x_0^m,\qquad \tau\in[0,1].
\end{aligned}
$$

`m` 是形状、旋转、平移、尺度等模态；`x₁` 是训练集中对应的干净目标，`x₀` 是随机噪声，`τ` 从噪声端走向数据端；`vθ` 是模型预测的速度场；`λm` 平衡不同输出。作者报告主模型只用 flow-matching 目标学习重建，未在这条主目标里再加一项专门的网格碰撞、对称或接触损失。论文也提到小数据/小算力时显式几何先验可能有用，不应把“未见其必要”误读为“几何约束永远没用”。

### 手算一次：数值是教学示意，不是论文实验

只看形状 latent 中的一个标量坐标，假设噪声端 `x₀=1.2`、目标端 `x₁=0.2`，取 `τ=0.25`。则 `xτ=0.25×0.2+0.75×1.2=0.95`，目标速度 `v=0.2−1.2=−1.0`。速度方向为负，说明沿 τ 增大时该坐标往干净目标减小。用一步 Euler 示意，从 `τ=.25` 到 `.75`：`0.95 + (.75−.25)×(−1)=0.45`；再到 `τ=1` 得 `0.2`。实际模型是高维、多模态并通过网络估速度；此一维算式只解释“学方向”，不是作者的推理步数或真实网格坐标。

**删掉条件 `c=(I,M)` 会怎样？** 速度模型只看到当前噪声态和时间，失去区分“这张照片里是椅子还是凳子”的条件，学到更接近总体形状先验。**降低 `λS` 或姿态项权重会怎样？** 联合目标可偏向更好拟合某一模态，其他输出未必同步变好；式子展示权衡而非免费共享监督。**最容易失败的地方：** 可见图像无法分辨的两个后侧结构对应两个可能 `x₁`。训练数据中的频率和标注者选择会影响模型更常输出哪一种；模型生成一个模式，不等于该实例真实属于这个模式。

## 监督从哪里来：数据引擎是方法的一部分

**Source:** PDF pp. 5–9, Figs. 4–5, Table 1; pp. 29–30, Appendix B.2; pp. 35–36, Appendix D.1.

<a id="S003"></a>
**English paraphrase:** The authors stage supervision from isolated synthetic assets, through render-pasted natural images, to model-in-the-loop annotations and artist-created examples. The later data supply real-image alignment and human preference, but the human annotations themselves are reconstructions from partial evidence rather than physical scans of every hidden surface.

**中文：** 作者把监督安排为多个阶段：先用孤立合成资产，再用贴入自然图像的半合成数据，最后使用模型辅助标注与艺术家创作样本。后期数据提供真实图像对齐和人类偏好信号；但标注本身仍是依据不完整视觉证据进行的重建，不是每个隐藏面的实物扫描。

<a id="F004"></a>
### 图 4：为什么不直接只用合成物体训练

**Source:** PDF p. 5, Fig. 4.<br>
![论文图 4：合成预训练、render-paste 中期训练、真实图像 SFT、偏好对齐和数据引擎迭代](assets/F004-stages.png)

<a id="C002"></a>
**English caption paraphrase:** Training begins on rendered 3D assets, adds semi-synthetic scenes, then uses real-image annotations for supervised fine-tuning and preference alignment. The current model is also reused in the annotation loop.

**中文图注释义：** 训练先从渲染的三维资产开始，加入半合成场景，之后用真实图像标注开展监督微调和偏好对齐。当前模型还会再次进入数据标注循环。

**读图教学：** 按箭头从左向右看：合成预训练教模型基本的形状词汇；render-paste 让它接触遮挡和复杂背景；真实图像 SFT 拉近域差异；偏好优化告诉它人更喜欢哪个候选；回流箭头让改进后的模型继续参与生成标签。核心贡献不只是一张网络结构图，而是数据工程。代价是“模型生成—人工挑选—再训练”存在自强化风险：如果候选里没有少见真结构，标注者只能从不充分候选中挑“最像”的，回流数据可能反复增加同一种偏差。图示不能单独说明被挑选的形状都是真实例真值。

| 阶段 | 论文报告的数据/监督 | 它缓解什么 | 留下什么偏差风险 |
|---|---|---|---|
| 预训练 | 约 270 万 mesh，约 24 个渲染视角；Iso-3DO 约 2.5 万亿 tokens | 学基础形状与纹理分布 | 合成渲染与自然图像/真实遮挡仍有域差 |
| 中期训练 | RP-3DO 约 6100 万 render-paste 样本、约 280 万独立 mesh；含 Flying Occlusions / Object Swap 等 | 练 mask-following、遮挡、布局与上下文 | 人造遮挡的形状相关性不等于真实场景全部遮挡机制 |
| MITL 标注 | 非专家从候选中挑选和评分；8 个候选 best-of-N；困难尾部转艺术家 | 规模化连接自然图像与三维候选 | 标签是“被挑选/评分”的对象，未必物理正确；候选支持集缺失真值时无法挑中真值 |
| SFT + Art-3DO | 真实图像的对齐 mesh；专业艺术家直接处理难例 | 域适配、偏好式外形与闭合改善 | 艺术家也依赖对称、类别知识、物理合理性；预算和专家时间昂贵 |
| DPO / 数据回流 | 选择样本与被拒候选的偏好对 | 惩罚常见不良输出，推动更受人偏好的形状 | 偏好不是隐藏表面测量；自我生成候选可能导致模式收窄 |

关于规模：论文称后训练采集接近 100 万张图像，约 314 万未纹理 mesh、约 10 万纹理 mesh；这些是标注池总体量，不意味着 SA-3DAO 测试集每个物体都有独立扫描。SA-3DAO 是 1,000 个艺术家创建的未纹理对象，与真实自然图像配对。论文明确指出艺术家会利用常识、物理合理性和适用时的对称假设。这个事实是解释评估边界的关键，而不是对人工标注质量的否定。

### DPO 具体能教什么，不能教什么

**Source:** PDF pp. 9, 31–32, §3.2.2 and Appendix C.3.

<a id="S004"></a>
**English paraphrase:** Preference alignment compares a human-preferred candidate with a less-preferred one relative to a frozen reference model. It can reduce outputs that people reject, such as open or visibly defective meshes. The supervision is preference ordering; it does not add a measurement of the hidden back side.

**中文：** 偏好对齐会把人更喜欢的候选与不太喜欢的候选，放在冻结参考模型的比较下进行学习。它能减少人会否决的输出，例如开口或存在明显缺陷的网格。监督信号是偏好次序；它不会新增对物体背面的测量。

**教学解释：** 若桌子挡住椅子横撑，评审看到的两个候选也都补了横撑，但一个网格更闭合、质感更自然，评审可以稳定地选后者。DPO 会学会产生更偏好、更少破洞的输出，却未必知道真实椅子到底有没有该横撑。隐藏结构想得到几何真值，需要扫描、额外视角、CAD 身份等独立证据；人类偏好可以校准外观合理性，不能替代观测。

<a id="E002"></a>
<a id="E003"></a>
**Source:** PDF p. 32, Appendix C.3, Eqs. (2)–(3). 版式中的采样下标较密，下面保留源页局部图；不确定符号不重抄成猜测公式。

![原论文公式2与公式3：DPO比较人偏好/不偏好的同条件输出及其流匹配误差差值](assets/E002-003-dpo.png)

<a id="S005"></a>
**English paraphrase:** The preferred and less-preferred outputs are compared under the same image-mask condition. Their difference, Δ, contrasts the learned and frozen-reference flow-matching errors; the logistic preference objective then changes their relative likelihood. This trains a preference ordering, not a hidden-surface measurement.

**中文：** 人类更偏好和较不偏好的输出在同一图像与 mask 条件下比较。Δ 对照训练模型与冻结参考模型在两种输出上的 flow-matching 误差差；随后 logistic 偏好目标调整二者的相对倾向。它训练的是偏好排序，不是隐藏表面的测量。

**教学解释：** 公式看起来像“几何误差”，但这里的 `v` 是生成路径上的速度目标，不是椅子背面的点云误差。若两种候选在照片中都看不到背面，偏好梯度仍会把更顺眼的候选排前，却没有新增信息来判断哪种背板属于此实例。故不能把偏好提升写成隐藏真值恢复。

<a id="F006"></a>
## 代表图：真实遮挡上生成得像，不等于背面已测准

**Source:** PDF p. 8, Fig. 6; benchmark setup PDF pp. 35–37.

![论文图 6：自然场景中的目标与不同单图到三维方法比较；最右列为艺术家创建的参照形状](assets/F006-comparison.png)

<a id="C003"></a>
**English caption paraphrase:** Figure 6 compares object reconstructions for natural images against several image-to-3D systems and an artist-created reference on SA-3DAO. Rows illustrate different objects and occlusion conditions.

**中文图注释义：** 图 6 在 SA-3DAO 上，把自然图像中多个不同物体的重建，与几种图像到三维方法及艺术家创建的参照形状并列。各行包含不同物体和遮挡条件。

**读图教学：** 先看最左的原图与紧邻的放大区域，判断目标在原始照片里哪些部分真的可见；中间各列是方法输出；最右“3D Artist”是人工创建的参照。比较同一行时可以看轮廓完整度、椅腿/桌架是否连成结构，以及散点/浮块等明显形状问题。图支持“模型在代表性真实图像上输出的整体形状，比所列基线更接近该基准的艺术家参照”这一有限判断；它不支持“每一个隐藏面和现实物体逐点相同”。参照本身由艺术家从同一有限图像完成，背面也可能来自类别先验。不要把渲染网格的视觉完整度当成未观测结构的实测精度。

## 实验到底回答了什么

**Source:** PDF pp. 9–12, Table 2–4 and Fig. 8; pp. 37–39, Appendix D–E.

<a id="S006"></a>
**English paraphrase:** The evaluation asks whether the full system improves shape, layout, texture preference, and perceived scene quality against selected baselines. It supports better benchmark agreement and human preference in the reported settings. It does not isolate every stage, establish a physical-truth measure for hidden surfaces, or show cross-view identity consistency.

**中文：** 评测检验完整系统相对所选基线，能否改善形状、布局、纹理偏好和场景观感。报告结果支持其在这些设置下提升基准几何一致性与人类偏好。它没有隔离每一个训练阶段，也没有建立隐藏表面的物理真值测量，更没有证明跨视角同一实例几何始终一致。

<a id="T002"></a>
### 表 2：SA-3DAO 几何结果值得看，但先读指标定义

**Source:** PDF p. 10, Table 2; metric protocol PDF pp. 36–37.

| 模型 | SA-3DAO F1@.01 ↑ | vIoU ↑ | Chamfer ↓ | EMD ↓ |
|---|---:|---:|---:|---:|
| 最强列出基线 Hi3DGen | .1629 | .1531 | .0937 | .2134 |
| SAM 3D | **.2344** | **.2311** | **.0400** | **.1211** |

分数抄自 Table 2；为便于比较，只摘录 SA-3DAO 的几何列。F1 的 .01 阈值是在作者的标准化评测坐标里使用，**不是现实中的 1 厘米**。评测先把预测 mesh 与人工参照 mesh 分别归一化到 `[-1,1]`，再做 ICP 对齐，最后对各自网格均匀采样 100 万点计算指标。这样能比较归一化形状结构，却会移除绝对尺寸/对齐差异；因此不要把这组 shape 分数当场景米制尺度精度。

**指标的根本含义：** F1@.01 看预测/参照点云在阈值内的精确率和召回率折中；vIoU 将点云体素化为 `64³` 占据格后比较体积重叠；Chamfer 衡量双向最近邻几何差异；EMD 更严格地比较点分布的整体搬运代价。它们互补，但都受艺术家参照和独立归一化的定义约束。图像语义相似度 ULIP/Uni3D 是另一种证据，不等于几何真值；论文也指出 TripoSG 更高 mesh 分辨率会获益于感知指标。

**结果能支持：** SAM 3D 在 SA-3DAO 上相对表中基线有更高 F1/vIoU、更低 CD/EMD。这是一项有信息量的 benchmark 进步。**仍不能支持：** 该几何一定等于每个真实物体的隐藏面；绝对尺寸与位置无偏；所有类别、遮挡模式和部署传感器上都成立；或在不可见区不存在多解。

<a id="T004"></a>
### 表 4：累积阶段不是单因素消融，且指标不必逐项单调

**Source:** PDF p. 12, Table 4; additional knockouts PDF p. 38, Table 7.

| 累积训练设置 | F1@.01 ↑ | vIoU ↑ | Chamfer ↓ | EMD ↓ |
|---|---:|---:|---:|---:|
| 仅预训练 Iso-3DO | .1349 | .1202 | .1036 | .2396 |
| 加中期 RP-3DO | .1705 | .1683 | .0760 | .1821 |
| 加 MITL SFT | .2027 | .2025 | .0578 | .1510 |
| 再加 MITL DPO | .2156 | .2156 | .0498 | .1367 |
| 加 Art-3DO SFT | .2331 | **.2337** | .0445 | .1257 |
| 再加 Art-3DO DPO | **.2344** | .2311 | **.0400** | **.1211** |

读法：从第一行往下，每一行是在前阶段基础上加新阶段，所以整体链条显示持续改善；它不是独立随机化的完整 factorial ablation，不能把每个相邻差值都归因为唯一某模块。独立 knock-out 表 7 比较 Full 去除 MITL、Art-3DO 或 DPO，能补充一层因果证据，但数据来源和阶段交互仍然存在。最后加入 DPO 后 F1、CD、EMD更好，vIoU却从 .2337 降至 .2311；原文并未声称每项指标都单调改进。若只挑好看的指标会掩盖不同几何准则的变化。

### preference 5:1 / 6:1 与布局提升该怎样说

- 论文报告真实图像物体偏好约 **5:1**，场景重建偏好约 **6:1**（PDF pp. 9–10, Fig. 8）。这是比较的人工偏好比例，不是物理表面准确率或成功概率。
- 布局联合生成在 SA-3DAO 的 `ADD-S @ 0.1` 从部分两阶段 pipeline 的范围提升到 SAM 3D .7232；ADT 表中 Joint SAM 3D 为 .7673。方法与基线类别不同、场景评测数据也不同，解释时按列和场景分别比较。
- ADT 的 render-and-compare 后处理接受 **554/1027** 个实例。表 9 的提升是被自动筛选接受子集上的数字；不能把接受样本结果当成完整 1,027 个实例的无条件提升。它优化 layout 并以 mask IoU 筛选，不是隐藏形状真值验证。
- Geometry 的 shortcut 蒸馏报告 1-step / 4-step 相比 25-step 的约 38× / 10× 速度提升（PDF p. 41）；这是 **Geometry** 推理步数与速度的比较。最终释放的 Texture & Refinement 模型没有采用该蒸馏，不能把这个倍率写成整个生成管线的整体加速。

<a id="E004"></a>
**Source:** PDF p. 32, Appendix C.4, Eq. (4).

![原论文公式4：Shortcut蒸馏把flow-matching项与跨步一致性项相加](assets/E004-shortcut.png)

<a id="S007"></a>
**English paraphrase:** Equation (4) combines the ordinary flow-matching velocity loss at a zero shortcut interval with a consistency loss for a larger interval. It trains a Geometry shortcut model; it is not an additional geometric reconstruction loss and does not describe the Texture & Refinement model's reported end-to-end speed.

**中文：** 公式 (4) 把零 shortcut 间隔下的普通 flow-matching 速度损失，与较大间隔下的一致性损失相加。它训练的是 Geometry shortcut 模型，不是额外的几何重建损失，也不代表 Texture & Refinement 的端到端速度。

**教学解释：** 可以把它理解成“平常走小步学会方向，再学着一次跨更大步也落到相近结果”。删去一致性项，就主要剩下逐步速度监督，长步输出不再被这一项约束。这个式子改变推理步数，不会让模型多看见背面；38×/10×只能按论文比较的 Geometry 分支和 NFE 口径引用。

## 公式之外的几何监督边界

训练中的 `x₁` 来自 Iso-3DO / RP-3DO / MITL / Art-3DO 对应标签。对半合成样本，完整 mesh 是先验生成后再贴入自然图像，所以遮挡和完整形状都可由程序记录；对真实图像标注，MITL 从候选选形，Art-3DO 由专业建模者补形。监督精度随数据源而变：后者覆盖真实域与长尾，却仍是由人对不可见部分作的判断。

本文常规生成不是“图像像素 → 直接深度误差 → 自动校正隐藏背面”的一个纯几何逆解器。主流训练目标是 flow matching；可见图像与形状的对应通过数据与条件学习；layout 的可选测试时优化额外渲染和比较，但只用于布局提案调整。把测试时的像素/ mask 对齐误说成全形状都接受图像监督，会混淆训练和推理路径。

## 与三条研究主线分别怎么接

### 1. 二维 amodal mask / 隐藏外观

**源机制：** 给可见 mask 条件，生成完整形状，换视角渲染可获得投影 silhouette 候选。<br>
**同构结构：** 输入只是目标在当前图里的可见区域；目标输出却要求在遮挡区补成一个完整区域。<br>
**必要条件：** mask 实例必须对应正确物体；必须有完整二维/三维标签覆盖该类遮挡；评估时保留被遮挡区 GT。<br>
**最大错配：** 三维 plausible mesh 的 silhouette 可以补轮廓，但不会证明隐藏纹理、文字或局部外观正确。<br>
**具体改造假设：** 将 SAM 3D 生成的 mesh 对齐到可见 mask 后栅格化，得到完整 2D mask 候选；在原 amodal 系统中放于“可见区域分割后、隐藏区域预测前”作为形状候选。可见像素用真实 mask 的 silhouette loss；遮挡区用人工完整 mask / CAD 投影监督；若仅有可见图则隐藏区域不能直接用负标签。成本至少是一轮 3D 生成与渲染，且依赖 mask/mesh 解码。

### 2. 可见三维重建

**源机制：** 形状和布局联合预测，裁剪图提供局部细节、全图提供上下文；可选点图提供深度/场景坐标。<br>
**同构结构：** 单图到 3D 的观测反演，尤其自然场景中遮挡、尺度与深度混杂。<br>
**必要条件：** 必须单独校验可见表面准确度，区分真实 RGB-D/LiDAR 与单目深度模型的估计；跨相机时需正确标定与实例对应。<br>
**最危险错配：** 直接将 mono-depth pointmap 当真值，会把一个模型的系统性偏差传给另一个模型。<br>
**具体改造假设：** 对椅子前腿上真实 LiDAR/深度点，在生成 mesh 后按可见性渲染对应，施加可见面深度/法线一致损失；保留原 flow 模型的形状先验，测量点只约束其有证据的表面。报告这部分的误差、绝对尺度、旋转/平移和帧间对应。新增监督为传感器点；成本包括渲染、相机坐标变换与额外拟合时间。

### 3. 完整三维 amodal

**源机制：** 用流形/生成先验从单视图条件生成完整网格，遮挡训练诱导模型填未见部分。<br>
**同构结构：** 观测只约束可见面，目标需要完整表面与隐藏部件。<br>
**必要条件：** 为同实例获得额外视角、CAD/扫描或可信合成完整真值；显式追踪每个面来自测量、遮挡约束还是先验；按未见区分层评估。<br>
**最危险错配：** 模型产生“一个常见完整形状”不等同于恢复“这个实例的真形状”；结构相关遮挡会让罕见背面细节几乎无训练信号。<br>
**具体改造假设：** 输入 RGB、可见 mask、遮挡物深度与多帧相机姿态；保留 SAM 3D 的完整几何候选生成器，把真实可见深度/自由空间射线用作带身份的观测 likelihood；遮挡后的面标记为 unknown 而不是空。训练时对可见面做深度/表面损失，对已扫描的隐藏面做 mesh/SDF/部件损失，未有 GT 的隐藏面不加伪标签。输出“观测支持表面 + 先验补全表面 + 不确定候选集”三种状态。代价为多视角同步、实例关联、额外真值标注、K 个候选的内存/渲染和推理时间；不能只报告首帧模型速度。

### 同预算最小判别实验（研究计划，未运行）

用 100 把有完整 CAD 的椅子，按完整对象划分训练/验证/测试；从多相机渲染出可见 RGB-mask-depth，并控制真实结构遮挡与随机 cutout 两组。固定生成候选数 `K`、权重总参数、总 flow step、渲染次数和数据量，比较：

1. **直接使用源机制：** 单图+可见 mask 输入，默认完整 mesh 输出；
2. **目标改造：** 加 visibility-aware 真实深度/遮挡 mask 条件，输出多候选并保留 unknown；
3. **删关键机制：** 与目标改造相同预算，去掉可见性区分，把不可见区当普通背景/空，作为错误语义反事实。

分层报告 visible surface CD、hidden surface CD、部件拓扑、未见新视角重投影、候选多样性、实例配准错误及整条管线时间/显存。每个样本同时报告可观测性层级：当前图可见、同一测试对象有独立其他视角可见、所有给定视角都未见。**阳性：** 目标改造仅在被真实新增观测到的隐藏区域改善，且删除可见性机制后退化；支持“观测条件更新有帮助”。**阴性：** 仅视觉偏好变高、隐藏几何无改善，说明学到更好看的 prior 但未改善实例恢复。**无信号：** 测试设置中的隐藏表面都无法从任何给定视角看到，无法从照片判定真值；这不证明方法差，也不允许把猜测算成成功。

## 最脆弱的隐含前提与可证伪 ideas

1. **检验标注者偏好是不是实例几何证据。** 构造可见正面几乎相同的成对椅子，一个有横撑、一个没有；相同 mask 下把真值 mesh 分别渲染成盲评样本，记录人类能否只凭输入图像区分。再以额外背面照片/扫描作独立证据。假设：无新增观测时，人类偏好主要选择先验合理性，不足以识别隐藏部件。最小实验：固定同一组正面图，对比盲评偏好、额外视角后的偏好、隐藏面 CD 与拓扑准确率。若不看背面也稳定判断真值并与扫描吻合，反驳“偏好不足”；若只选更闭合的模型但区分不了结构，说明审美信号与实例证据分离。风险：评审训练/熟悉度、样本过易。
2. **反事实诊断候选自强化。** 对完整 CAD 生成一批初始候选，其中故意剔除真值拓扑但保留相近可见轮廓；模拟 MITL 的 best-of-N 和 DPO 数据循环，比较“仅选择再训练”“允许人工拒绝全部并路由专家”“加入额外传感器/第二视角”的版本。固定总候选与人工审核预算。若经过若干轮偏好后同一错误拓扑更加集中、置信变高而新视角仍错，支持候选支持集偏差；若模型仅凭可见 cue 提议新拓扑或错误显著降低，则削弱该诊断。无信号情况是候选本身已含真值且评审可看见关键结构。与原文关系：检验数据飞轮隐含的“被选候选足以逐步扩展能力”，不宣称数据引擎一定坍缩。
3. **把完整形状生成改为可审计的可见性条件补全。** 以图像+可见 mask+RGB-D 点云为输入，在 mesh prior 输出后建立三值表面状态：`observed`、`occluded-but-constrained`、`unobserved`。点云只对观测面拟合；遮挡边界后的射线建立前景遮挡约束但不把整条未知射线当作空；其余隐藏面由形状 prior 给 K 个候选。训练使用真实可见深度与有 CAD/扫描的完整网格监督，未标注隐藏区不做伪标签。阳性信号必须是有独立后续视角或扫描时，隐藏误差/部件拓扑改善且可见面不退化；若只改善单图视觉偏好则只说明先验质量变好。风险：实例关联、相机外参错位、动态物体造成错误跨帧融合、K 候选共同缺少真值。

**一周内可运行的最小复现建议：** 不尝试复现 1.2B/600M 全训练或下载 512 A100 的论文级训练；可在 1 周内用一个小型公开 CAD 椅子子集、固定相机渲染、模拟桌面遮挡和现成 mesh/SDF 表示，完成“可见 surface fitting + unknown 区 prior candidates + 第二视角验证”的流程。首周应先验证标注、遮挡、相机和 mesh 坐标映射，而不是宣称复现了 SAM 3D。若作者 released weights 的许可、硬件兼容或运行尚未实际验证，就不能承诺单机推理成本。

## 研究诊断卡

| 诊断点 | 结论 |
|---|---|
| 表面症状 | 可见正面拟合好，但隐藏椅背/横撑/底面可能不符合此实例 |
| 第一层根因 | 单视图摄影投影丢失背面观测；mask 只标当前可见像素 |
| 第二层根因 | 多种 3D 结构可产生近似同一 2D 投影；训练标签和偏好先验决定模型常输出哪种，而非照片唯一指定哪种 |
| 方法作用点 | crop+full-context 条件、粗 Geometry、Texture & Refinement，以及由真实域标注驱动的数据引擎 |
| 隐含前提 | 类别先验、可用候选、人的偏好/修形与目标应用所需的实例真值足够一致 |
| 失败触发器 | 罕见拓扑、强结构相关遮挡、错误 mask/pointmap、视角错配、候选池没有真值、低分辨率细部 |
| 迁移必要条件 | 独立可见性表示；隐藏未知保持 unknown；多视图/扫描/CAD真值验证；将观测、遮挡约束、先验候选分开记录 |
| 反证实验 | 可见输入完全相同的双拓扑物体；对比仅先验生成与新视角/点云条件更新，在隐藏区直接测拓扑和表面误差 |
| 证据边界 | 作者结果支持自然图像上的生成质量与艺术家参照一致性；不证明单实例隐藏面的真实测量，也不证明无外部数据的唯一恢复 |

## 术语表：别把这些词当同一件事

- **Amodal（非模态/完整可见性外推）：** 在视觉中讨论被遮挡对象仍有一个完整形状或轮廓。解决“当前只看到一部分”的表示缺失；在模型里可作用于形状先验或目标 mask。删掉 amodal 假设会只保留可见片段；过度使用则可能在不可辨识处把猜测当真。最易错是将遮挡当背景无物。
- **Pictorial cues（图像线索）：** 轮廓、纹理、阴影、语义上下文等，从二维像素间接推三维结构。它们补足单视图信息但不是新的相机测量；删掉语义先验会更依赖局部几何，过度相信则罕见物体被“拉回典型样子”。
- **Conditional Flow Matching：** 在噪声与真实训练样本之间构造时间路径，让网络学习把当前状态推向目标的速度。作用于生成模型训练，不是对单个测试网格做几何 ICP；不提供新观测，删掉图像条件就失去输入特定性。隐藏结构多峰时常见单个样本不能代表真值。
- **MITL / model-in-the-loop：** 模型先给候选，人选/评估、困难样本再找专家，回流训练。根因是全手工3D标注昂贵；作为训练标签提供人工筛选而非物理真值。候选偏窄、人工只可选不可编辑时最易自我强化。
- **DPO / Direct Preference Optimization：** 直接用“哪个候选更受偏好”的正负对来调整生成模型。它在偏好目标下改变输出排序；删掉它可能保留更多视觉缺陷，但加上它不自动增加真实几何监督。审美最易与隐藏实例准确率错配。
- **Point map（点图）：** 每个图像像素关联一个三维坐标/深度的场景表示。传感器点图可提供几何证据；由单目估深生成的点图是另一个推断。将二者混同会把模型输出当传感器真值。
- **ICP alignment：** 迭代找两组点云/网格间的刚体近似对齐，用于减少坐标错位对几何度量的影响。评测中先独立归一化再 ICP，会弱化绝对尺度/位姿误差；不能把这种对齐后形状指标解释成场景坐标定位。

## 证据分层与未解决问题

**论文原文事实：** 输入是图像与 mask；几何输出为粗 `64³` shape 与 layout；纹理细化再解码 mesh/3DGS；训练使用合成、render-paste、MITL、Art-3DO 与 DPO；SA-3DAO 包含艺术家创建的 1,000 个对象；论文报告相应表格结果和用户偏好。

**基于证据的解释：** 数据引擎是应对真实配对三维标签昂贵的关键方法贡献；人工排序能规模化偏好监督，但其语义是“更像/更合适”，不必然是隐藏真值。评测先归一化形状并使用艺术家参照，因此分数主要表示相对于该协议的几何吻合。

**我们的迁移推断：** 该模型很适合作为非模态系统中的生成先验/候选生成器；目标系统需要外部可见性证据、未知区域状态和多假设输出，才能把先验与实例观测分开。具体结构、loss、标注和实验尚未运行。

尚未解决的高价值问题：真实遮挡下的可见区域与隐藏区域能否统一表示而不把遮挡物混进目标；多帧来自不同姿态时怎样保持实例身份和坐标对应；纹理、语义偏好与隐藏几何真值如何分开测量；不同合理补形如何作为多峰结果返回，而不是单一看似完整 mesh；输出分辨率/稀有小部件限制如何影响三维 amodal 任务。

## 附录补读：数据飞轮的增益依赖候选覆盖

**Source:** PDF pp. 22–30, Appendices A–B; PDF pp. 38–41, Appendix E.

<a id="S008"></a>
**English paraphrase:** The appendices describe image and object sourcing, a model-assisted proposal suite, expert routing for difficult meshes, pose alignment, render-and-paste occlusion variants, reward-model search, self-training relations, and training-stage knockouts. These details show where the supervision comes from and which costs or selection effects a high-level pipeline diagram can hide.

**中文：** 附录说明图像/物体来源、模型辅助候选方案、困难网格的专家路由、姿态对齐、render-and-paste 遮挡变体、奖励模型搜索、自训练关系和阶段消融。这些细节能追到监督从哪里来，也能看见总览图容易隐藏的成本和选择效应。

**教学解释：** 例如 best-of-N 只能从候选池里挑：如果真背板不在候选里，增加候选数不保证找到真值；奖励模型预筛又可能先删去少数但正确的拓扑。render-and-paste 则提供准确的完整网格与合成遮挡标签，能教“如何补”，但不自动覆盖真实遮挡物与物体形状之间的全部相关性。它们解释了数据引擎为何能提高自然图像表现，也解释了为什么数据飞轮仍需独立隐藏面验真，不能只用筛选后偏好自证正确。

## 原文页码与公式索引

- PDF pp. 1–3：摘要、问题定义、架构；[图 2](#F002)。
- PDF pp. 5–9：几何/细化模型与多阶段训练；[图 4](#F004)；MITL 工作流还见 PDF p. 7 Fig. 5。
- PDF pp. 9–12：实验对照、指标与逐步加训练阶段的结果；[图 6](#F006)、表 2 和表 4。
- PDF p. 31：条件 Flow Matching Eq. (1)；PDF p. 32：DPO Eq. (2)–(3) 和 shortcut 蒸馏 Eq. (4)。原式裁剪在图表处保留；因 DPO 采样下标排版密集，不猜写重排公式。
- PDF pp. 35–38：SA-3DAO 组成、人工标注方式、shape 指标定义和附加 ablations。
- PDF pp. 41–42：Geometry 蒸馏速度范围、mask robustness、架构局限。
