# SSCB：全文中英对照

**原文：** Self-Supervised Conformal Prediction with Equivariant Bootstrapping for Image Uncertainty Quantification

**作者：** Aldridge, Henry J.; Liaudat, Tobías I.; Pereyra, Marcelo; McEwen, Jason D.

**出处：** [arXiv:2605.18655v1](https://arxiv.org/abs/2605.18655v1)，首次公开2026-05-18（2026年05月）；阅读2026-12-08。PDF页眉提及第44届MaxEnt研讨会，正式发表日期未核实。

**许可与范围：** CC BY 4.0；中文是翻译，编辑注释独立标记。9页可选中文本PDF（pdf-text）；正文54个语义块（45个中英对齐文本/标题/图注与9个共享原式）、2图、无表，另37条书目。单位、邮箱及页眉不逐项翻译。PDF与HTML书目编号不同，正文沿用HTML引用并保留书目原文，不把它们当当天新增论文。

**任务边界：** 校准前向算子可观测子空间误差，不提供不可见形状真实性保证。[完整分析长文](../sscb.md)与本文分别保留。

<!-- teaching-guide:start -->

<a id="guide-start"></a>
## 导读一：这篇不生成形状，它检查哪一种“不确定”？

**2026-12-13扩写。** English是独立教学释义，中文逐段对应，“讲解”额外展开。后半部9页原有对照、9式、2图和书目保留。论文事实、解释与未运行迁移分别标记；式7打印疑点保留，未用自行修正版替换原文。代码入口不可用属于历史核验状态，本次没有重新访问或复现实验。

**English:** SSCB wraps an existing reconstructor with uncertainty estimation and calibration. It does not train a new completion model. Its main score measures error after applying the observation operator, so errors invisible to that operator can remain unconstrained.

**中文：** SSCB在已有重建器外增加不确定性估计和校准，并不训练新的补全模型。主要分数衡量经过观测算子之后的误差，因此算子看不到的错误仍可能没有约束。

**讲解：与你任务最重要的关系。** “多次补全结果差不多”可能只是每次都偏向同一种常见椅背；“投影符合深度”也可能只说明正面正确。本文帮助你明确校准对象，避免把可见误差覆盖率宣传成完整三维恢复保证。最接近的目标是已标定可见三维的测量误差；完整mask、隐藏外观和完整三维拓扑都不能直接继承它的结论。出处：[观测模型E001](#E001)、[集合与风险E002–E006](#E002)。

<a id="guide-input"></a>
## 导读二：从一幅含噪剪切图，到一个集合

### 1. 先认清输入、真值和重建

源任务是弱引力透镜质量制图。远处星系的形变提供复数剪切观测 $\gamma$，目标是会聚图 $\kappa$，它与投影质量分布有关。这里不用掌握全部宇宙学：只要知道观测是由真实信号经过已知算子 $A$ 再加噪得到。论文实验每图300×300，复数可拆成实部、虚部；SURE中的维度须与实际表示一致。

记 $x^\star$ 为真实图，$y$ 为含噪观测，$\hat x(y)$ 为固定重建器输出，$\Sigma$ 为已知高斯噪声协方差。测试真实图用于最后独立检验覆盖；“自监督”指校准不要求完整真值，**不是说输入一张观测就自动拥有无限独立校准样本**。

**English:** A point reconstruction is obtained by Kaiser–Squires inversion and Gaussian smoothing. Smoothing suppresses noise but can also remove small structures. Bootstrapping probes how this fixed reconstruction procedure responds to synthetic perturbations; it does not acquire another sky observation.

**中文：** 点重建由Kaiser–Squires反演和高斯平滑得到。平滑抑制噪声，也可能抹掉小结构。自助法检查这套固定重建程序对合成扰动怎样响应，并没有再采集一次天空观测。

### 2. 普通bootstrap为什么可能低估错误？

假设初始平滑已经抹掉一个小峰。只围绕这幅平滑图反复加噪、重建，所有样本都可能没有这个峰。样本很集中，说明这套程序在当前中心附近稳定；没有证明中心准确。第一层根因是样本共同继承点估计偏差，第二层是你用模型自己产生的观测检验自己，缺少对同一偏差的独立反证。

### 3. 等变bootstrap增加了哪种变化？

对 $\hat x$ 施加可逆变换 $T$，经 $A$ 前向生成合成观测并加噪；调用同一重建器；再用 $T^{-1}$ 对齐回原坐标。重复100次，得到一组可比较的重建与每图误差分位数 $q$。

原文变换包括翻转、90°旋转、至多2像素循环平移，以及把频段衰减至5%而非清零的shelving滤波。可逆使结果能变回同一坐标；保信号分布则是另一前提。**可逆不等于一定物理合理**，滤波可能改变真实信号统计。任意旋转椅子图却不变换相机/射线，也不是合法的三维证据变换。

**讲解：把一次重复拆开。** 从当前重建里取一幅图，先旋转90°，再通过观测算子合成一幅含噪测量；把这幅测量交给同一个重建器，最后逆旋转回原坐标。此时才可以与初始重建比较。若省逆旋转，算出的差异主要可能是位置没对齐；若把合成测量当作另一幅真实天空观测，则把同一模型重复使用误写成新增证据。100次重复扩大的是程序敏感性探测，不能自动暴露初始重建已经抹掉的结构。

**English:** The repeated outputs must first be aligned and scored in the same space. Their quantile becomes a scale for a prediction set, not a new estimate of the missing signal. A tight cluster may indicate stability around a biased answer.

**中文：** 重复输出必须先对齐，并在同一个空间评分。它们的分位数成为预测集合的尺度，不是对缺失信号的一次新估计。一簇很集中的结果，也可能表示程序稳定地停在有偏答案附近。

### 4. 为什么还要再校准一次？

**English:** The bootstrap quantile provides a heuristic scale for each image. A separate calibration set chooses a shared multiplier, lambda, using the paper's self-supervised risk construction. Enlarging the multiplier enlarges the prediction set; it does not improve the central reconstruction.

**中文：** Bootstrap分位数给每幅图一个启发式尺度。独立校准集通过论文的自监督风险构造选择公共乘数lambda。乘数变大使预测集合变大，并不改善中心重建。

**讲解：最后交付的究竟是什么？** 中心仍是最初的重建图，外面增加一个由“分数低于阈值”定义的集合。每图的自助尺度反映这幅图对扰动有多敏感，公共乘数用独立校准样本修正整体尺度。校准没有给每幅图补回真实小峰；它试图让集合的统计含义更可信。若分数只读正面，扩集合也仍可能完全不管背面，详见[零空间手算例](#lesson-nullspace)。这也是它与你的非模态补全最值得借鉴、又最容易被误用的地方。

**讲解：完整流程分账。**

| 步骤 | 输入 → 表示 → 输出 | 约束/信号来自哪里 | 删除或出错的后果 |
| --- | --- | --- | --- |
| 固定重建 | $y,A$ → 反演和平滑 → $\hat x$ | 已有重建程序；无新增训练损失 | 平滑偏差被后面所有样本继承 |
| 等变自助 | $\hat x,T,A,\Sigma$ → 合成观测 → 逆变换对齐样本 | 合法变换与噪声模型 | 错变换会把人为失真当不确定性 |
| 每图尺度 | 100次样本 → 投影差分数 → $q$ | 自助变异 | 共同偏差或零空间误差可能始终未被看见 |
| 无真值风险估计 | 1000张校准观测 → 残差、噪声迹、散度 → SURE | 已知噪声与正则性前提 | 错协方差、公式/实现问题使尺度估计失真 |
| 集合校准 | 校准分数和 $q$ → 搜索 $\lambda$ → 集合 | 风险上界及作者给定的构造 | 变大只是更保守；不能等同更准确 |
| 独立检验 | 另1000张测试模拟及真值 → 覆盖统计 | 测试真值，不回流调参 | 不测集合大小时，全空间也能虚假显得“覆盖很好” |

<a id="guide-figures"></a>
## 导读三：两幅图各自能回答什么？

![F001：模拟真值、剪切分量与平滑重建；来源PDF p.5](assets/F001.png)

**讲解：图1先定位真值和观测，再看重建。** 用标题认出会聚真值、剪切实部/虚部与平滑后的会聚图，不把不同物理量的颜色直接相减。然后比较同一物理量中的大结构与细峰。平滑图看起来干净，不表示细峰正确，也不能从这一例推出总体误差率。全文没有数值结果表；不要把这组图当量化消融。

![F002：横轴名义置信水平，纵轴1000张测试模拟上的经验覆盖；来源PDF p.6](assets/F002.png)

**English:** The dashed diagonal marks ideal agreement between nominal and empirical coverage. The uncalibrated parametric curve stays near the bottom. The magenta equivariant curve is strongly distorted, while the SURE-calibrated gold curve is closer to the diagonal overall. Its low-confidence region still falls below the ideal line.

**中文：** 虚线对角线表示名义覆盖与经验覆盖理想一致。未经校准的参数自助曲线接近底部。洋红色等变曲线明显偏离，SURE校准后的金色曲线总体更接近对角线，但低置信区域仍低于理想线。

**讲解：按坐标读图2。** 横轴“要求多大覆盖”，纵轴“测试中实际覆盖多少”；固定一个横坐标，曲线在虚线下表示欠覆盖，上方表示较保守。洋红曲线从低处陡升，说明一个未经校准尺度无法在各阈值都对应正确覆盖。金色更接近虚线支持“校准改善”，不支持“每个水平精确达标”。这里没有读出可复核的原始曲线数值，因此不写某水平的精确百分点。

图中的分母是测试图像数量，不是90,000个像素各自的保证；它也不是隐藏部件命中率。只有同时看集合大小才能判断改进是否有用，单纯把集合扩到极大并无足够任务价值。

<a id="guide-math"></a>
## 导读四：先懂分数，再读SURE和保证

### 1. 投影分数为什么天生看不到某些错误？

主要分数是 $\|A(x^\star-\hat x)\|_2^2/m$。$m$ 是观测维数，$A$ 把信号差异变成测量差异。若某个非零变化 $d$ 满足 $Ad=0$，它在算子的nullspace（零空间）中：真实信号变了，观测却没变。

**讲解：一个两格教学例子。** 设完整信号只有“正面”“背面”两个分量，传感器只读正面。两个对象正面同为1，背面一个为0、另一个为1；测量都为1。无论怎样校准正面误差，都不会发现背面的区别。对真实遮挡，背面横撑有/无就是相似情况。这是我们解释可观测性的简化例子，不是论文新增实验。

源弱透镜算子除了DC模近乎满秩，所以投影误差在该实验中比较接近信号误差；真实遮挡通常强烈丢信息，不能照搬这个便利条件。

### 2. SURE三项分别补偿什么？

先看[原式E007](#E007)，再对照[附录E009](#E009)。它估计期望二次风险，不是新训练损失。

| 部分 | 白话解释 | 忽略时会怎样 |
| --- | --- | --- |
| 观测残差 | 重建经过 $A$ 后与 $y$ 相差多大 | 无法评价当前重建对测量的匹配 |
| 噪声迹扣除 | 残差里有传感器噪声，不能全算重建错误 | 把噪声当结构误差；但协方差错也会扣错 |
| 散度/迹修正 | 重建器本身用同一份含噪 $y$ 拟合，需校正这种依赖 | 过拟合噪声的重建可能被误判为准确 |

迹可以用随机迹估计和自动微分近似，但近似算法不消除噪声假设或重建器正则性要求。

**原式疑点必须保留：** 正文式7的第二项印为 $-\operatorname{tr}(\Sigma)$，附录式9对应项带 $1/m$。PDF和HTML已有这个归一化差异。这里保留两式及原始裁剪，不擅自改成“标准公式”，也不据此宣称已经证明论文错误；实现和推导需进一步澄清。

![E007原始公式裁剪：注意噪声迹项的归一化；来源PDF p.4](assets/equations/E007.png)

### 3. 平均风险无偏，为什么还不能直接读成覆盖保证？

**English:** An unbiased estimator of mean squared risk is not automatically an unbiased estimator of a thresholded failure event. The RCPS statement also concerns probability over calibration samples, rather than a separate guarantee for every pixel or every hidden shape.

**中文：** 平均平方风险的无偏估计，不会自动成为阈值失败事件的无偏估计。RCPS陈述还涉及校准抽样上的概率，并非对每个像素或每个隐藏形状分别保证。

**讲解：两种问题要分开。** “平均误差多大”与“有多少样本误差超过阈值”依赖分布的不同部分。两组误差可有相同平均值，却有不同尾部。原文[E003/E004](#E003)的风险和二项上界必须与实际校准损失对应。我们没有独立完成“用SURE分数替代事件”这一接口的理论审计，因此分别列作者目标、经验图和核验边界，不扩大保证。

<a id="guide-results"></a>
## 导读五：实验支持到哪里，哪里还没有答案？

| 问题 | 实验怎样回答 | 可以说什么 | 尚不能说什么 |
| --- | --- | --- | --- |
| 无完整真值校准是否有帮助？ | κTNG模拟，1000校准/1000测试，每图100次自助，图2对照 | 金色曲线总体更接近理想线 | 任意部署噪声下都达标 |
| 等变变化是否足够？ | 未校准等变与参数自助曲线 | 单靠样本变异仍可能严重失准 | 有多个样本就有正确后验 |
| 真实复杂观测能否继承？ | 常量高斯噪声，未使用真实COSMOS mask | 只在简化协议下有经验支持 | 真实遮挡、相关噪声、未知相机已验证 |
| 隐藏拓扑是否被覆盖？ | 源算子近满秩，没有椅背反例测试 | 无直接目标证据 | 观测覆盖等于完整三维覆盖 |

$\delta=0.1$ 是原文风险控制设置的一部分，不应改写为“每个隐藏面只有10%概率出错”。100次调用在快速反演器上可行，换成慢生成器成本可能完全不同。论文没有在你的任务上运行，也没有可引用的本地成功率。

<a id="guide-transfer"></a>
## 导读六：你能用的是一个分层检验接口

**研究假设，未运行。** 对被桌沿挡住的椅子，输入RGB-D、相机、mask和噪声标定；先让冻结补全器给K个完整SDF候选。把实测表面、射线自由空间和unknown分开，绝不能把先验生成背面也写进“观测误差”。

插入点在生成器之后：从候选渲染可见深度，检查噪声加权残差；只对满足已知噪声、可微/正则重建及适用前向模型的子问题研究SURE。合法几何变换同时改变物体、相机与射线。若遮挡渲染的非线性不满足条件，自助尺度只能当诊断，不能继承原保证。这个包装器没有新增训练损失；可见残差是评估/约束，隐藏监督必须来自独立完整CAD或后续真实显露。

| 你的方向 | 适用性 | 必要边界 |
| --- | --- | --- |
| 二维完整mask / 隐藏外观 | 可借“明确校准目标”和扰动检验 | 离散mask、隐藏RGB及遮挡非线性不直接满足源SURE条件 |
| 可见三维重建 | 标定深度的近线性测量误差最接近 | 噪声、相机和对应必须可信；错误位姿不是简单高斯噪声 |
| 完整三维amodal | 输出可观测误差集合 + 隐藏多候选及来源 | 投影覆盖不能认证全隐藏部件；需独立完整真值或新显露视角 |

**三项最小实验，均未运行。** ①CPU小线性问题中，分开检验SURE均值与阈值事件，记录式7原印版和归一化候选版，不能混称作者实现；②构造同正面异背面对，保持观测完全相同，测投影分数与隐藏拓扑是否脱钩；③固定K和100次调用，对比直接整体置信、分层证据集合、删除等变的普通自助，另设有真值的监督校准参照。固定数据划分、模型、随机种子集合和总预算，报告集合大小、可见覆盖、隐藏召回及时间。

阳性是准确定位不可校准自由度，并在新增实测后排除错解；观测覆盖好但隐藏过度确信是阴性；若算子近满秩、集合始终全空间或候选相同，则无信号，不能说解决了amodal不确定性。详细idea步骤与风险保留在[研究长文](../sscb.md)。

### 深层诊断卡

| 字段 | 本文应记住的内容 |
| --- | --- |
| 表面症状 | 误差条很窄，隐藏结构仍错 |
| 第一层根因 | 自助样本继承偏差，分数看不到隐藏方向 |
| 第二层根因 | 校准目标与完整恢复目标错配；噪声、变换和交换性前提可能失效 |
| 方法作用点 | 每图扰动尺度、无真值风险估计、公共集合缩放 |
| 隐含前提 | 已知适用噪声、合法变换、校准/测试可交换、风险接口正确 |
| 失败触发器 | 强零空间、错噪声、相关样本、非保分布变换、公式实现未澄清 |
| 迁移必要条件 | 可见与未知分层；隐藏独立评价；不冒用观测空间保证 |
| 反证实验 | 同观测异背面、风险均值/事件分开测、改变算子秩 |
| 证据边界 | 作者简化质量制图模拟；图2定性，代码历史不可用，式7待澄清；迁移未运行 |

<a id="source-reading"></a>
## 完整逐段对照：按原页核对

以下完整保留原有对照与九个共享原式。导读English是教学释义，Original是许可范围内原文。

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

## 公式索引

- [E001 · Eq. (1)](#E001)，p.1
- [E002 · Eq. (2)](#E002)，p.3
- [E003 · Eq. (3)](#E003)，p.4
- [E004 · Eq. (4)](#E004)，p.4
- [E005 · Eq. (5)](#E005)，p.4
- [E006 · Eq. (6)](#E006)，p.4
- [E007 · Eq. (7)](#E007)，p.4
- [E008 · Eq. (8)](#E008)，p.7
- [E009 · Eq. (9)](#E009)，p.7

<a id="P01"></a>

### PDF p.1

## 用于图像不确定性量化的等变自助法与自监督保形预测

<a id="S001"></a>

**Source:** p.1 S001

**Original:** SELF-SUPERVISED CONFORMAL PREDICTION WITH EQUIVARIANT BOOTSTRAPPING FOR IMAGE UNCERTAINTY QUANTIFICATION

**中文:** 用于图像不确定性量化的等变自助法与自监督保形预测

<a id="S002"></a>

**Source:** p.1 S002

**Original:** Inverse problems are ubiquitous in modern scientific studies and involve recovering an underlying signal from noisy observations often transformed by a measurement operator. These problems are frequently ill-posed, particularly in imaging, leading to multiple plausible solutions and considerable uncertainty in reconstructed images. In fields like the physical and biological sciences, accurate uncertainty quantification (UQ) is critical for trustworthy scientific analyses and confident diagnoses. Current UQ methods for imaging often fall short; they can be inaccurate, or require unavailable or difficult-to-acquire ground truth data for calibration, which can introduce hidden biases due to distribution shifts between calibration and observed data. We introduce a UQ approach that leverages equivariant bootstrapping to generate heuristic coverages by exploiting data symmetries. We then refine these coverages through a conformal prediction calibration step, while crucially employing a self-supervised approach to avoid the need for ground truth calibration data. We demonstrate this method with weak lensing mass-mapping, where we aim to reconstruct the convergence field from shear measurements of distant galaxies weakly-lensed by gravitational fields. Mass-mapping in particular benefits from the self-supervised approach, as simulating calibration data is expensive and relies on specific cosmological models that could introduce biases in downstream cosmological inference tasks.

**中文:** 逆问题普遍存在于现代科学研究中，任务是从经过测量算子变换且带噪的观测恢复底层信号。尤其在成像中，这些问题往往不适定，因而存在多个合理解，重建图像具有显著不确定性。在物理和生物科学等领域，准确的不确定性量化（uncertainty quantification，UQ）对可信分析和诊断至关重要。现有成像UQ方法可能不准确，也可能依赖不可得或难以获取的校准真值；校准数据与实际观测的分布偏移还会引入隐性偏差。本文利用数据对称性的equivariant bootstrapping生成启发式覆盖区域，再以conformal prediction校准，并采用自监督方法避免依赖校准真值。作者用弱引力透镜质量制图验证：从遥远星系受到引力场弱透镜作用后的剪切测量恢复会聚场。该任务的校准模拟昂贵且依赖特定宇宙学模型，可能使后续宇宙学推断产生偏差，因此尤其适合这种自监督思路。

## 1. 引言

<a id="S003"></a>

**Source:** p.1 S003

**Original:** 1. Introduction

**中文:** 1. 引言

## 成像逆问题

<a id="S004"></a>

**Source:** p.1 S004

**Original:** Inverse imaging problems

**中文:** 成像逆问题

<a id="S005"></a>

**Source:** p.1 S005

**Original:** Inverse imaging is the task of reconstructing an image ${x^{\star}}\in\mathbb{R}^{n}$ from a noisy observation ${y}\in\mathbb{R}^{m}$ that is a realisation of some stochastic process usually arising from a noisy acquisition process. We consider linear inverse imaging problems of the form

**中文:** 成像逆问题从含噪观测 ${y}\in\mathbb{R}^{m}$ 重建图像 ${x^{\star}}\in\mathbb{R}^{n}$；该观测通常来自带噪采集随机过程的一次实现。本文考虑如下线性模型：

<a id="E001"></a>

**Source:** p.1 E001 · Eq. (1)

$$
{y}=\mathbf{A}{x^{\star}}+{\epsilon},
$$

**中文说明：** 观测 ${y}$ 由真实信号经过前向测量算子 $\mathbf A$ 后加噪得到；此处只是观测模型，并非可逆性保证。

<a id="S007"></a>

**Source:** p.1 S007

**Original:** where $\mathbf{A}\in\mathbb{R}^{m\times n}$ is a forward operator that models our measurement process and ${\epsilon}\sim\mathcal{N}(0,\Sigma)$ is additive Gaussian noise with covariance matrix $\Sigma$ . Inverse imaging problems are associated with substantial reconstruction uncertainty due to ill-posed inverse mappings and noisy measurements, which can admit many plausible image reconstructions.

**中文:** 其中 $\mathbf{A}\in\mathbb{R}^{m\times n}$ 建模测量过程，${\epsilon}\sim\mathcal{N}(0,\Sigma)$ 是协方差为 $\Sigma$ 的加性高斯噪声。逆映射的不适定性与噪声允许多个合理重建，因此产生显著不确定性。

<a id="S008"></a>

**Source:** p.1 S008

**Original:** Reliable uncertainty quantification (UQ) in high-dimensional inverse problems is critical in imaging domains like medical diagnostics and astronomy, where uncertainty is tied to diagnoses or downstream scientific analysis. Existing UQ methods in inverse imaging problems often generate heuristic uncertainties that lack accuracy guarantees, or require ground truth data for calibration. We present a general method for performing image uncertainty quantification in a self-supervised manner and demonstrate it for the task of dark matter mass-mapping.

**中文:** 医学诊断和天文学中的不确定性直接关联诊断或下游科学分析，因而需要可靠的高维UQ。现有方法往往只产生无准确性保证的启发式不确定性，或需要真值校准。本文提出自监督图像UQ方法，并以暗物质质量制图为例。

## 高维不确定性量化

<a id="S009"></a>

**Source:** p.1 S009

**Original:** High-dimensional uncertainty quantification

**中文:** 高维不确定性量化

<a id="P02"></a>

### PDF p.2

<a id="S010"></a>

**Source:** pp.1–2 S010

**Original:** Despite strong progress with regards to recovering point estimates of ${x^{\star}}$ , particularly with the advent of modern deep learning frameworks [ 17 ] , estimating accurate and calibrated uncertainties in high dimensions remains a challenge. Existing approaches to UQ are typically formulated with a Bayesian statistical framework. These methods often exploit a physics-based likelihood term and employ different choices of prior models to regularise the ill-posed inverse problem. These priors can rely on simple assumptions like Gaussianity or sparsity in a given wavelet basis, or be data-driven and learned from large datasets of images. In either case, a recent study has shown that, in high dimensions, the probabilities of such models are poorly calibrated when confronted with a frequentist validation test [ 34 ] .

**中文:** 虽然对 ${x^{\star}}$ 的点估计随深度学习而显著进步[17]，高维准确校准仍然困难。常见贝叶斯方法把物理似然与先验结合，对不适定问题进行正则化。先验可假设高斯性、小波稀疏性，也可以从大规模图像数据学习。但近期研究[34]发现：面对频率学验证时，这些高维模型给出的概率可能校准不佳。

<a id="S011"></a>

**Source:** p.2 S011

**Original:** Conformal prediction [ 2 , 1 ] provides a statistically rigorous approach to calibrate uncertainties without assumptions on the error distribution and regardless of reconstruction method. Nevertheless, it relies on the availability of a set of exchangeable ground truth calibration data. In many applications, ground truth data are unavailable, expensive to simulate, or prone to distribution shifts relative to real observations. To ensure robustness in deployment, we must reduce reliance on ground-truth calibration data and move towards self-supervised methods.

**中文:** Conformal prediction[2,1]不依赖误差分布形式或重建方法，为不确定性校准提供统计框架；但它仍需要可交换的真值校准集。真值可能不可得、模拟昂贵，或与实际观测存在分布差异。作者据此主张减少对真值校准的依赖，转向自监督。

<a id="S012"></a>

**Source:** p.2 S012

**Original:** A self-supervised approach to conformal prediction has recently been shown to provide accurate UQ consistent with its supervised counterpart in imaging problems with Gaussian noise statistics [ 8 ] and Poisson noise statistics [ 33 ] . Given only a set of measurements and their reconstructions, the method utilises Stein’s Unbiased Risk Estimator (SURE) [ 29 ] to provide an unbiased estimate of the mean squared error (MSE) between the unknown ground truth and the reconstructed images. Conformal prediction sets are constructed from quantile estimates of the MSE across the set of image reconstructions. Meanwhile, supervised conformalisation procedures have been applied to calibrate heuristic uncertainties, such as in [ 3 , 6 , 14 , 15 ] . Such approaches may generate per-pixel uncertainties and lead to more compact prediction sets.

**中文:** 近期工作在高斯噪声[8]和泊松噪声[33]成像中展示了与监督版本一致的自监督保形UQ。它只用测量及其重建，借Stein无偏风险估计（SURE）[29]无偏估计未知真值与重建之间的MSE，再由重建集合上的MSE分位数构造预测集。另一些监督保形方法校准启发式不确定性[3,6,14,15]，能够产生逐像素不确定性并缩小集合。

<a id="S013"></a>

**Source:** p.2 S013

**Original:** Equivariant bootstrapping [ 31 ] provides a framework for generating per-image UQ, independent of the reconstruction method. The approach leverages symmetries in the imaging task to generate compact confidence regions in situations that are highly ill-posed due to large nullspaces of the forward operator. In CARB [ 6 ] , the equivariant bootstrapping approach was combined with a conformal prediction step to calibrate the resulting UQ. However, the method still relies on the availability of a calibration dataset, which may not be possible to obtain in a realistic setting, and no self-supervised approach has been explored.

**中文:** Equivariant bootstrapping[31]提供与重建方法无关的逐图UQ。它利用成像任务的对称性，在前向算子零空间很大、问题高度不适定时生成紧凑置信区域。CARB[6]已将等变自助法与保形步骤结合，但仍需校准真值，而现实中这些真值可能不可获得；作者认为这一组合的自监督版本尚未得到探索。

## 贡献

<a id="S014"></a>

**Source:** p.2 S014

**Original:** Contributions

**中文:** 贡献

<a id="S015"></a>

**Source:** p.2 S015

**Original:** Our approach aims to combine the method-agnostic uncertainty quantification of the equivariant bootstrapping with a self-supervised SURE-based conformal prediction step. We follow [ 6 ] in using Risk-Controlling Prediction Sets (RCPS) [ 5 , 3 ] , a conformal prediction approach that provides guaranteed coverage to a user-specified level of error, to calibrate the confidence regions provided by equivariant bootstrapping. Notably, the proposed UQ framework is fully self-supervised, requiring no ground truth calibration data and therefore avoiding distribution shifts. We demonstrate the method for weak gravitational lensing mass-mapping, a cosmological inverse imaging problem that aims to reconstruct the dark matter convergence field from noisy shear observations of distant galaxies. Existing UQ methods for mass-mapping often rely on simulated data for training or calibration, which may introduce hidden biases when exposed to real observations. Our self-supervised approach avoids this issue while providing statistically rigorous uncertainty quantification.

**中文:** 本文旨在把等变自助法中不依赖重建方法的不确定性量化，与基于SURE的自监督保形预测步骤结合。沿用[6]，我们采用Risk-Controlling Prediction Sets（RCPS）[5,3]；这种保形预测方法以用户指定的误差水平提供覆盖保证，用于校准等变自助法给出的置信区域。该UQ框架完全自监督，无需真值校准数据，从而避免分布偏移。我们在弱引力透镜质量制图中演示该方法：从遥远星系含噪剪切观测恢复暗物质会聚场。现有质量制图UQ方法常用模拟数据训练或校准，在真实观测上可能引入隐性偏差。我们的自监督方法避免这一问题，同时提供统计严格的不确定性量化。

**阅读注释（解释/证据边界）：** 以上为作者原文主张。自监督减少真值模拟来源的偏移，并不消除观测分布/传感器偏移；后文可交换性条件仍然存在。RCPS在替换成SURE分数后能继承何种有限样本保证，本次未独立证明。

<a id="S016"></a>

**Source:** p.2 S016

**Original:** We continue this article by introducing the weak gravitational lensing mass-mapping inverse problem in Section 1.1 . In Section 2 we present our proposed self-supervised UQ framework. In Section 3 we demonstrate the method for weak lensing mass-mapping and we conclude with final remarks in Section 4 .

**中文:** 下文先在1.1节介绍弱引力透镜质量制图，2节给出UQ框架，3节演示实验，4节总结。

## 1.1 弱引力透镜质量制图逆问题

<a id="S017"></a>

**Source:** p.2 S017

**Original:** 1.1 The weak gravitational lensing mass-mapping inverse problem

**中文:** 1.1 弱引力透镜质量制图逆问题

<a id="P03"></a>

### PDF p.3

<a id="S018"></a>

**Source:** pp.2–3 S018

**Original:** We demonstrate our proposed method with a cosmological application based on weak gravitational lensing, which probes the distribution of dark matter from galaxy observations. The photons emitted by these distant galaxies are weakly lensed by the gravitational potential of intervening matter (predominantly dark matter). By measuring the ellipticities of these galaxies, we obtain an estimate of the cosmic shear map, which constitutes the observation of the mass-mapping inverse problem. The convergence map, describing the extent of magnification of an object in that area of the sky, can then be inferred from the observed shear and forms a key component of modern cosmological analyses [ 16 ] . Large scale surveys such as the ongoing Euclid space mission [ 23 ] and the Vera C. Rubin Observatory [ 37 ] will provide vast amounts of data for unprecedented precision levels of cosmological analysis. It is therefore imperative that UQ for weak lensing mass-mapping is accurate to avoid biases in the estimation of cosmological parameters. Existing UQ approaches are often tied to specific sets of cosmological parameters by the training of data-driven prior models on simulated data [ 24 , 35 ] or by performing conformal prediction with a set of simulated calibration data [ 14 , 15 ] . These methods are therefore prone to exhibit hidden biases when exposed to distribution shifts in the observational data. Other mass-mapping methods with UQ do not rely on simulation-trained models, but they rely on simple priors like sparsity in a wavelet domain [ 21 ] or Gaussian assumptions [ 36 ] . These choices of priors are not complex enough to faithfully represent the underlying convergence field and can also provide uncalibrated probabilities.

**中文:** 作者以弱引力透镜探测暗物质分布作为应用。遥远星系光子受中间物质（主要是暗物质）的引力势弱透镜作用；测量星系椭率可估计宇宙剪切图，构成质量制图的观测。由剪切推断描述天区放大程度的会聚图，是现代宇宙学分析的重要环节[16]。Euclid[23]与Vera C. Rubin Observatory[37]等巡天提供大量数据，因此UQ误差可能影响宇宙学参数估计。模拟学习先验[24,35]和模拟校准[14,15]均可能绑定特定宇宙学参数，在观测分布改变时产生偏差；小波稀疏[21]或高斯[36]等简单先验虽不依赖模拟训练，也可能不足以真实表达会聚场并导致概率失校准。

<a id="S019"></a>

**Source:** p.3 S019

**Original:** In mass-mapping, we aim to recover the convergence map $\kappa\in\mathbb{R}^{m}$ from the observed shear map $\gamma\in\mathbb{C}^{m}$ . The forward measurement process can be recast as a convolution with a lensing operator in the Fourier domain, along with additive Gaussian noise dependent on the standard deviation of galaxy ellipticities and number of galaxies observed per pixel. Following the formalism of ( 1 ), our inverse problem can be expressed as

**中文:** 质量制图由观测剪切图 $\gamma\in\mathbb{C}^{m}$ 恢复会聚图 $\kappa\in\mathbb{R}^{m}$。前向过程是傅里叶域透镜算子的卷积，加上由星系椭率标准差和每像素星系数决定的高斯噪声。按式(1)，得到：

<a id="E002"></a>

**Source:** p.3 E002 · Eq. (2)

$$
\begin{aligned}
\gamma&=\mathbf F^{-1}\mathbf D\mathbf F\kappa+\epsilon,\\
\text{where}\quad
\mathbf D&=\frac{k_x^2-k_y^2+2ik_xk_y}{k_x^2+k_y^2}.
\end{aligned}
$$

**中文说明：** 透镜算子在傅里叶域依赖方向频率 $k_x,k_y$；DC模处不可观测，不能把这一式解释为所有图像分量都可恢复。

<a id="S021"></a>

**Source:** p.3 S021

**Original:** Here, $\mathbf{D}$ is our Fourier-domain lensing operator for Cartesian co-ordinates $x,y$ parametrising the sky, $\mathbf{F}$ and $\mathbf{F}^{-1}$ are Fourier and inverse Fourier transforms, $k_{x}$ and $k_{y}$ are the Fourier frequencies and $\epsilon\sim\mathcal{CN}(0,\Sigma)$ with $\epsilon\in\mathbb{C}^{m}$ , where $\Sigma$ is diagonal. The forward operator, $\mathbf{A}=\mathbf{F}^{-1}\mathbf{DF}$ , is almost full-rank since only the DC Fourier mode is unobservable. For more detail on weak gravitational lensing and mass-mapping, see [ 4 , 16 ] . The classical approach to solving ( 2 ) is known as Kaiser-Squires [ 12 ] and involves simply inverting the lensing operator and applying a smoothing operation. Kaiser-Squires leads to poor reconstructions due to amplification of noise in the inversion resulting in loss of small-scale structure when subsequently smoothed. Research into more advanced reconstruction methods is ongoing; modern approaches typically involve wavelet sparsity regularisation [ 13 , 21 , 19 , 22 , 20 , 28 ] and deep learning [ 10 , 26 , 24 , 35 ] . Our method-agnostic UQ framework provides calibrated uncertainty estimations and complements the ongoing research of powerful reconstruction-methods. For the sake of demonstrating our approach, we use the simple but widely adopted Kaiser-Squires method for reconstruction.

**中文:** $\mathbf D$ 是天空平面坐标对应的傅里叶透镜算子，$\mathbf F,\mathbf F^{-1}$ 分别为傅里叶与逆变换，噪声为对角协方差 $\Sigma$ 的复高斯噪声。$\mathbf A=\mathbf F^{-1}\mathbf D\mathbf F$ 几乎满秩，只有DC傅里叶模不可观测。经典Kaiser–Squires[12]先反演透镜算子再平滑；反演放大噪声，平滑又损失小尺度结构。现代方法采用小波稀疏正则[13,21,19,22,20,28]或深度学习[10,26,24,35]。为展示与重建方法无关的UQ，本文采用简单且常用的Kaiser–Squires。

## 2. 方法

<a id="S022"></a>

**Source:** p.3 S022

**Original:** 2. Methodology

**中文:** 2. 方法

<a id="S023"></a>

**Source:** p.3 S023

**Original:** We propose a UQ framework for inverse imaging problems that generates statistically rigorous per-image measures of uncertainty via a self-supervised conformalisation step.

**中文:** 作者提出通过自监督保形步骤，为成像逆问题生成具有统计依据的逐图不确定性度量。

<a id="S024"></a>

**Source:** p.3 S024

**Original:** By considering a bootstrapping approach, in a method-agnostic framework we can generate compact heuristic per-image uncertainties without requiring training data. Straightforward parametric bootstrapping explores the variability of a reconstruction model for a given image reconstruction. Given some observation ${y}$ , we generate an estimate ${\hat{x}(y)}$ using our reconstruction method of choice. Then, we generate a set of $N_{B}$ bootstrap observations $\{{\tilde{y}_{i}(\hat{x})}\}^{N_{B}}_{i=1}$ from our estimator by passing it through the stochastic process $y\sim P(\mathbf{A}x^{\star})$ described by ( 1 ), where $P(\cdot)$ represents the noise distribution. We pass the bootstrap observations through our chosen reconstruction method to generate $N_{B}$ bootstrap samples $\{{\tilde{x}(\tilde{y}_{i})}\}^{N_{B}}_{i=1}$ . We then compute a set of non-conformity scores $\{s({\tilde{x}}_{i},{\hat{x}(y)})\}^{N_{B}}_{i=1}$ between each bootstrap sample and estimator, e.g. whole-image statistics such as the MSE or pixel-wise residuals. By considering the region for which the top $\alpha$ -quantile has a score $s$ less than $q_{\alpha}$ , we construct confidence regions $\mathcal{C}_{\alpha}({\hat{x}})=\{x:s(x,\hat{x}(y))<q_{\alpha}\}$ for $x^{\star}$ . This serves as a measure of uncertainty for our reconstruction $\hat{x}(y)$ .

**中文:** 采用自助法，可以在不依赖重建方法、无需训练数据的框架内生成紧凑的逐图启发式不确定性。直接参数自助法探索给定图像重建的模型变异。给定观测 ${y}$，用所选重建器得到 ${\hat{x}(y)}$；再把该估计送入式(1)的随机过程 $y\sim P(\mathbf A x^\star)$，生成 $N_B$ 个自助观测 $\{\tilde y_i(\hat x)\}_{i=1}^{N_B}$，其中 $P(\cdot)$ 是噪声分布。把这些观测送入同一重建器，得到 $N_B$ 个自助样本 $\{\tilde x(\tilde y_i)\}_{i=1}^{N_B}$。计算各自助样本与估计之间的non-conformity scores $\{s(\tilde x_i,\hat x(y))\}_{i=1}^{N_B}$，例如整图MSE或逐像素残差。取分数低于 $q_\alpha$ 的顶部 $\alpha$ 分位区域，构造真图像的置信区域 $\mathcal C_\alpha(\hat x)=\{x:s(x,\hat x(y))<q_\alpha\}$，作为重建 $\hat x(y)$ 的不确定性度量。

**阅读注释（解释/证据边界）：** 原文使用“top alpha-quantile”；这里忠实保留，不替作者重定义分位数。实验置信水平按图2横轴1-alpha读取。

<a id="S025"></a>

**Source:** p.3 S025

**Original:** However, parametric bootstrapping has poor performance in imaging settings due to the bias inherent in bootstrapping from a point estimate, particularly in ill-posed settings. Therefore, we adopt an approach tuned to imaging settings. Equivariant bootstrapping [ 31 ] adapts the parametric approach by leveraging symmetries in the imaging problem, leading to more performant imaging UQ when the problem is ill-posed. Given a set of signals $\mathcal{X}$ , for which ${x}^{\star}\in\mathcal{X}$ , equivariant bootstrapping exploits the set of invertible transformations $\mathcal{G}$ that leave $\mathcal{X}$ invariant, while typically the forward operator $\mathbf{A}$ or the reconstruction method $\hat{x}(y)$ are not $\mathcal{G}$ -equivariant. Transformations $T_{g_{i}}$ are randomly sampled from $\mathcal{G}$ and applied to our estimator ${\hat{x}}(y)$ in the process of obtaining a realisation of a bootstrap observation ${\tilde{y}}_{i}\sim P(\mathbf{A}T_{g_{i}}{\hat{x}})$ . Bootstrap samples are then recovered as ${\tilde{x}}_{i}=T^{-1}_{g_{i}}{\hat{x}}({\tilde{y}}_{i})$ . If $\mathbf{A}$ is not $\mathcal{G}$ -equivariant, the transformed forward operators $\mathbf{A}T_{g_{i}}$ have overlapping but distinct nullspaces, allowing the bootstrap to probe uncertainty beyond what $\mathbf{A}$ alone can constrain. This requires careful selection of the transformations $\mathcal{G}$ for the problem at hand. We note that in our self-supervised implementation that follows, we measure error only in the subspace constrained by the forward operator, excluding components in the nullspace of $\mathbf{A}$ that are unobservable from the measurements. This is not in line with the original motivations behind equivariant bootstrapping to produce UQ inclusive of the nullspace of the forward operator. However, we argue that equivariant bootstrapping exposes the non-equivariance of the chosen reconstruction model under transformations $\mathcal{G}$ , and thus generates variability in ( 6 ) that better reflects uncertainty than parametric bootstrapping otherwise would.

**中文:** 普通参数自助法围绕有偏点估计重复采样，在不适定成像中表现差。等变自助法引入保持信号集合 $\mathcal X$ 不变的可逆变换集 $\mathcal G$；前向算子或重建器通常不对此变换等变。随机变换点估计后重新投影与加噪，得 $\tilde y_i\sim P(\mathbf A T_{g_i}\hat x)$；再重建并逆变换，$\tilde x_i=T_{g_i}^{-1}\hat x(\tilde y_i)$。当 $\mathbf A$ 不等变时，$\mathbf A T_{g_i}$ 的零空间重叠但不同，可以探测原算子之外的不确定性，变换须按任务谨慎选择。但作者明确说明：后续自监督分数只测量前向算子约束的子空间，排除了不可观测零空间分量，与等变自助法最初希望覆盖零空间的动机不同。作者认为，暴露重建器的非等变性仍可生成比参数自助法更符合误差的式(6)变异。

<a id="P04"></a>

### PDF p.4

<a id="S026"></a>

**Source:** pp.3–4 S026

**Original:** To achieve statistically accurate coverages, we calibrate our heuristic confidence regions in a finite-sample setting using Risk-Controlling Prediction Sets (RCPS) [ 5 ] , an advanced conformal prediction method, providing a framework with guaranteed coverage to a user-specified level of error. RCPS has proven successful in previous general imaging applications [ 3 ] and equivariant bootstrapping [ 6 ] . Given some target risk level $\alpha\in(0,1)$ and error rate $\delta\in(0,1)$ , calibrated prediction sets contain the fraction $1-\alpha$ of possible predictions with probability $1-\delta$ . This guarantee requires that calibration and test observations are exchangeable. In our self-supervised setting, where no ground truth is used, this reduces to the requirement that calibration and test observations are drawn from the same measurement distribution. RCPS redefines confidence regions $\mathcal{C}_{\alpha}({\hat{x}})$ obtained from equivariant bootstrapping as $\mathcal{C}_{\lambda;\alpha}({\hat{x}})=\{x:s(x,{\hat{x}})<\lambda q_{\alpha}\}$ where $\lambda\in\mathbb{R}_{+}$ is a scalar value adjusted from the RCPS calibration. RCPS seeks to find the smallest $\lambda$ that scales the prediction set $\mathcal{C}_{\lambda;\alpha}$ to meet its target ( $\alpha,\delta$ )-RCPS calibration, that is defined as follows

**中文:** 作者以有限样本RCPS[5]校准启发式区域。目标风险 $\alpha\in(0,1)$、失败概率 $\delta\in(0,1)$ 下，校准集以至少 $1-\delta$ 的概率实现目标覆盖水平。这需要校准与测试观测可交换；自监督情况下仍要求它们来自相同测量分布。RCPS引入正标量 $\lambda$，把区域改成 $\mathcal C_{\lambda;\alpha}(\hat x)=\{x:s(x,\hat x)<\lambda q_\alpha\}$，寻找满足下式约束的最小缩放：

<a id="E003"></a>

**Source:** p.4 E003 · Eq. (3)

$$
\mathbb{P}(R(\mathcal{C}_{\lambda;\alpha}({\hat{x}}))\leq\alpha)\geq 1-\delta,
$$

**中文说明：** 外层概率针对校准样本随机性，内层 $R$ 是预测集的期望风险；不能读成每个像素都以 $1-\delta$ 的概率准确。

<a id="S028"></a>

**Source:** p.4 S028

**Original:** where $R(\mathcal{C}_{\lambda;\alpha}({\hat{x}}))$ is the risk associated with the set $\mathcal{C}_{\lambda;\alpha}({\hat{x}})$ . This risk is modelled as an expectation of some loss function $R(\mathcal{C}_{\lambda;\alpha}({\hat{x}}))=\mathbb{E}\left[L({x}^{\star},\mathcal{C}_{\lambda;\alpha}({\hat{x}}))\right]$ , where the loss $L({x}^{\star},\mathcal{C}_{\lambda;\alpha}({\hat{x}}))$ is a monotonic measure of how wrong our prediction sets are. In the case of a whole-image non-conformity score $s({\cdot,\hat{x}})$ , such as the MSE, our loss function can be a simple indicator function $L({x}^{\star},\mathcal{C}_{\lambda;\alpha}({\hat{x}}))=\mathds{1}_{x^{\star}\notin\mathcal{C}_{\lambda;\alpha}}$ e.g. does the true image lie outside the prediction set $\mathcal{C}_{\lambda;\alpha}({\hat{x}})$ ? An upper confidence bound (UCB) of the risk, $\widehat{R}^{+}(\mathcal{C}_{\lambda;\alpha}({\hat{x}}))$ , can be estimated from the empirical risk, $\widehat{R}(\mathcal{C}_{\lambda;\alpha}({\hat{x}}))$ , computed from an empirical distribution of $N_{C}$ losses measured with a set of $N_{C}$ calibration data. Subsequently, $\lambda$ is tuned to meet the requirement of ( 3 ) via a root-finding algorithm that searches for the smallest $\lambda$ satisfying the constraint. For a loss that takes binary values $\{0,1\}$ , such as ours, the UCB can be precisely derived from an exact binomial result [ 5 , Theorem B.1] , leading to the following UCB

**中文:** 风险 $R$ 是损失期望。整图分数可用二值损失 $\mathds 1_{x^\star\notin\mathcal C_{\lambda;\alpha}}$ 表示真图是否落在集合外。由 $N_C$ 个校准损失计算经验风险及其上置信界 $\widehat R^+$，通过求根搜索满足式(3)的最小 $\lambda$。二值损失的上界可由精确二项分布结果[5,定理B.1]得到：

<a id="E004"></a>

**Source:** p.4 E004 · Eq. (4)

$$
\begin{aligned}
\widehat R^+(\mathcal C_{\lambda;\alpha}(\hat x))={}&\\
\sup\Bigl\{R:\;&P\Bigl(\mathrm{Binom}(N_C,R)\\
&\leq\lceil N_C\widehat R(
\mathcal C_{\lambda;\alpha}(\hat x))\rceil\Bigr)\\
&\geq\delta\Bigr\},
\end{aligned}
$$

**中文说明：** 原式对风险参数取上确界；$\lceil N_C\widehat R\rceil$ 是经验失败次数对应的整数。此处原式是RCPS二值损失上界，使用SURE替换分数时仍需核查它与真实失败事件之间的关系。

<a id="S030"></a>

**Source:** p.4 S030

**Original:** where $\lceil\cdot\rceil$ denotes the ceiling function. See [ 5 ] for further details on ( 4 ) and UCBs for other loss functions.

**中文:** $\lceil\cdot\rceil$ 表示向上取整；其他损失的UCB及式(4)详见[5]。

<!-- nearby-lesson:start -->

<a id="lesson-coverage"></a>
### 覆盖率难点：两个概率、一个阈值，各自改变什么？

**出处与身份：** PDF p.4，[E003](#E003)、[E004](#E004)、[S028](#S028)。下面的二值失败例子是独立手算，不是本文1000张图的实验，也不验证SURE替换真实损失后的事件有效性。

**English:** Alpha is the tolerated population risk of a prediction set. Delta concerns how often the calibration procedure may fail to establish that risk bound across repeated calibration samples. A set-level failure, a pixel error, and calibration failure are different events. Neither parameter is the probability that this particular hidden object has the correct shape.

**中文：** $\alpha$ 是预测集合所容许的总体风险；$\delta$ 则约束反复抽取校准样本时，校准程序未能建立该风险界的频率。集合不覆盖、像素错误、校准失败是不同事件。两个参数都不是“眼前这个隐藏物体形状正确”的概率。

**讲解：把概率分成两层读。** 固定一批校准数据，先求出一个 $\lambda$；它决定此后测试样本的集合。内层 $R$ 问“这类测试样本平均有多少次真信号在集合外”；外层概率问“重新抽校准集、重新求 $\lambda$，有多少次能把内层风险压到 $\alpha$ 以下”。不能把外层的90%写成每个像素90%正确，也不能说每张图必有固定比例像素正确。

**English:** Suppose an independent calibration sample produces zero genuine set failures. For a fixed candidate set, the binomial probability of observing zero failures at population risk R is the quantity one minus R, raised to the sample count. Setting it equal to delta yields the upper risk bound. Zero observed failures therefore does not imply zero population risk.

**中文：** 假设独立校准样本中没有出现真正的集合失败。对固定候选集合，总体失败风险为 $R$ 时，二项分布给出的零失败概率是 $(1-R)$ 的样本数次方。令它等于 $\delta$ 即可求出风险上界。因此，样本里零失败不表示总体风险为零。

**讲解：实际算一遍。** 对固定候选集合，取 $\delta=0.1$、观察失败次数0，式(4)变为 $(1-R)^{N_C}\geq0.1$，上界为 $1-0.1^{1/N_C}$。下表只展示二项上界；自适应搜索最小阈值仍要满足原RCPS程序的条件，不能任意反复挑集合再套固定集合结论。

| 独立样本数 | 观察失败 | 风险上界，约 | 若目标 $\alpha=0.05$ |
| --- | --- | --- | --- |
| 20 | 0 | 0.1087 | 尚不足以认证 |
| 100 | 0 | 0.0228 | 该固定候选通过此上界检查 |

这里增加的是校准证据的数量，**没有提高重建器本身精度**。反之，调大 $\lambda$ 是在同一重建中心周围放宽容许分数；集合变大可以减少“不覆盖”，却可能让结果不够有用。报告覆盖时也要报告集合大小及所度量的误差，不能只报一条接近理想线的曲线。

**English:** SURE estimates an expected quadratic error under a specified noise model. An unbiased score estimate need not preserve the indicator of crossing a threshold. Thus replacing unknown errors with SURE does not, by expectation alone, prove that the binomial set-failure guarantee transfers unchanged.

**中文：** SURE在指定噪声模型下估计二次误差的期望。分数估计无偏，并不意味着它保留了“是否越过阈值”这个指示事件。因此，用SURE替代未知误差，不能仅凭期望无偏就证明二项集合失败保证原样成立。

**讲解：根因在目标变了。** 估计平均误差问的是连续分数；是否超过阈值问的是尾部事件。它们需要的证据不同。论文通过模拟数据检验经验覆盖，这是有价值的证据；它与一般遮挡任务的隐藏表面覆盖定理仍有距离。[E006](#E006)又只测前向投影误差，隐藏零空间错误甚至不进入分数；下一节的两维反例会直接展示这一点。

**读实验时连起来看：** [F002](#F002)横轴为名义置信水平 $1-\alpha$，纵轴为独立测试样本落在预测区域内的比例；越靠近对角线表示该实验设置下越接近名义覆盖，而非三维形状越准确。源实验使用1000张校准、另1000张测试，每图100个bootstrap；300×300模拟图，常量高斯噪声，没有真实巡天mask。不能把同分布模拟结果直接外推到结构相关的真实遮挡。

**你的任务改造（研究假设，未运行）：** 先在RGB-D可见射线残差上校准集合，输出“可观测投影是否可信”；隐藏形状另以独立完整CAD评价，分别报隐藏召回与候选覆盖。用同样重建结果，只改变遮挡布局、噪声与相机误差，比较原校准、按遮挡分组校准、删除校准三组，同校准数和bootstrap预算。投影覆盖保持而隐藏覆盖坍塌，应诊断为评分盲区，不能写成完整amodal已可靠。

<!-- nearby-lesson:end -->

<a id="S031"></a>

**Source:** p.4 S031

**Original:** By leveraging a generalised form of Stein’s unbiased risk estimate (SURE) [ 29 ] , we can alleviate the requirement of ground truth calibration data for RCPS, yielding an approach for image uncertainty quantification that is fully self-supervised. We consider the non-conformity score

**中文:** 借助Stein无偏风险估计（SURE）[29]的广义形式，可以减轻RCPS对真值校准数据的要求，得到完全自监督的图像UQ方法。考虑下面的non-conformity score：

**阅读注释（解释/证据边界）：** HTML原始提取含损坏字符“Stein��s”，PDF p4清楚为“Stein’s”。original_text保留提取原样，repair_notes记录这一标点修复；中文不受其影响。

<a id="E005"></a>

**Source:** p.4 E005 · Eq. (5)

$$
\begin{aligned}
s_{\mathbf M}(x^\star,\hat x(y))
&=\frac1m\|x^\star-\hat x(y)\|_{\mathbf M}^2\\
&=\frac1m(x^\star-\hat x(y))^\top\\
&\qquad\mathbf M(x^\star-\hat x(y)),
\end{aligned}
$$

**中文说明：** $\mathbf M$ 定义二次误差的方向权重；$m$ 为观测维数。它不是额外的完整真值监督。

<a id="S033"></a>

**Source:** p.4 S033

**Original:** with $\mathbf{M}$ being a positive semi-definite matrix that allows us to define prediction sets that are more compact and informative for the inverse problem at hand. A natural choice is an approximation of the inverse-covariance of the error ${x}^{\star}-{\hat{x}}({y})$ [ 11 ] , such as $\mathbf{M}=\mathbf{A}^{\top}\mathbf{A}$ , minimising score variability across images and thus yielding compact prediction sets. Consequently, the non-conformity score can be rewritten as

**中文:** 半正定矩阵 $\mathbf M$ 用于让预测集更紧凑且更符合逆问题结构。误差逆协方差的近似[11]是自然选择；文中采用 $\mathbf M=\mathbf A^\top\mathbf A$，以降低不同图像间分数的变异，于是可改写为：

<a id="E006"></a>

**Source:** p.4 E006 · Eq. (6)

$$
s_{\mathbf{A}^{\top}\mathbf{A}}({x}^{\star},{\hat{x}}({y}))=\frac{1}{m}\|\mathbf{A}{x}^{\star}-\mathbf{A}{\hat{x}}({y})\|^{2}_{2}.
$$

**中文说明：** 该分数只比较无噪前向投影，$\mathbf A$ 零空间中的误差完全不改变分数。这是迁移到遮挡补全时必须保留的边界。

<!-- worked-example:start -->

<a id="lesson-nullspace"></a>
### 算一遍：分数为零，为什么背面仍可能全错？

**例子身份：** 以下是两维线性教学问题，不是论文弱透镜实验，也不是已经验证的三维系统。它直接展开上面的[E006](#E006)，帮助分清“测到的误差”和“希望恢复的误差”。

**English:** Let the two signal coordinates describe a visible front feature and a hidden rear feature. The sensor reads only the first coordinate, so its operator is the row vector (1, 0), with one measurement. The truth is (1, 1). A completion of (1, 0) has a perfectly correct measured front and a completely wrong hidden feature.

**中文：** 让信号的两维分别表示正面可见特征和背面隐藏特征。传感器只读取第一维，因此算子是行向量(1, 0)，测量维数为1。真值是(1, 1)，补全结果是(1, 0)。它的实测正面完全正确，隐藏特征却完全错误。

![独立教学图：正面误差对应竖带，背面方向仍不受约束；非弱透镜实验图](assets/TEACH-nullspace.png)

**讲解：先读轴，再看两个点。** 横轴是传感器看到的正面分量，纵轴是看不到的背面分量。红色预测点与蓝色真值点左右位置相同，因此观测分数无法区分；绿色竖带限制左右宽度，不限制上下延伸。图窗顶部和底部只是绘图裁切，不是隐藏分量的置信边界。

| 要比较什么 | 逐步计算 | 结论范围 |
| --- | --- | --- |
| 完整信号之差 | (1, 1) − (1, 0) = (0, 1) | 错误全部在背面 |
| 算子看到的差 | (1, 0) · (0, 1) = 0 | 测量完全看不到这次错误 |
| E006投影分数 | 0² / 1 = 0 | 只说明投影一致 |
| 未归一化完整平方误差 | 0² + 1² = 1 | 隐藏错误真实存在；这不是E006在量的对象 |
| 另一个预测(1.1, 1) | 投影分数0.01，完整平方误差0.01 | 按投影打分，反而比隐藏全错的预测更差 |

**讲解：为什么会出现这种“倒过来的排名”？** 分数是为某个评价目标定义的。E006先把错误投影到测量空间，再求平方；被投影消掉的方向没有进入最终数字。问题不在于小数点不够精确，也不是bootstrap次数太少，而是目标函数根本不检查那一维。这就是零空间在当前例子里的含义。

**English:** Suppose the set uses a threshold of 0.04 on this score. Its first coordinate must differ from the reconstructed front by less than 0.2; the second coordinate is unrestricted by this score. Multiplying the threshold by four enlarges the first-coordinate radius to 0.4, but still adds no restriction on the hidden coordinate.

**中文：** 假设集合把这个分数的阈值设为0.04，候选第一维与重建正面的距离就须小于0.2；第二维仍不受这个分数限制。把阈值乘以4，第一维允许半径增至0.4，依然没有增加任何背面约束。

**讲解：阈值乘4，半径为什么只乘2？** 分数里是平方距离，所以半径要开平方。这里示意每图自助分位数为0.04，乘数从1变成4时，阈值由0.04变为0.16。扩大集合改变“允许多大测量误差”，不移动中心重建，也不会让隐藏横撑突然变得已知。作者并非声称集合是逐像素小方框；这个两维例子只是把投影分数对应的几何形状摊开。

**English:** A second, genuinely independent observation of the rear feature changes the operator: it now reads both coordinates. The wrong completion then receives a squared-error score of 0.5 after division by the new measurement dimension of two. Re-running the same model on synthetic perturbations does not itself supply this second observation.

**中文：** 若真正新增一次独立背面观测，算子就会改变，开始读取两维。此时错误补全的平方误差除以新的测量维数2，得到0.5。围绕同一模型反复加入合成扰动，本身没有提供这次新的背面观测。

**讲解：分母也变了，不能只横比0与0.5。** 第一次任务的观测维数是1，第二次为2，两者检查的信息不同。这个对照要证明的是原来不可观测的差异现在能被检查，而非报告某个算法的性能提高或下降。真实RGB-D遮挡还涉及非线性可见性、位姿和对应，不能把这个线性手算当成源SURE保证已迁移成功。

**读完应能回答：** SSCB怎样估计和校准投影误差，与完整隐藏结构是否真实，是两件不同的事。论文自己对这一边界的陈述见[S025](#S025)；SURE的归一化疑点保留在[E007](#E007)旁，不用本例替作者修正。

<!-- worked-example:end -->

<a id="S035"></a>

**Source:** p.4 S035

**Original:** Given our observations are Gaussian distributed $y\sim\mathcal{N}(\mathbf{A}x^{\star},\Sigma)$ , we can use the SURE estimator to provide an unbiased estimate of the non-conformity score $s_{\mathbf{A}^{\top}\mathbf{A}}({x}^{\star},{\hat{x}}({y}))$ . The SURE expression is the following

**中文:** 当观测 $y\sim\mathcal N(\mathbf A x^\star,\Sigma)$ 时，作者用下式SURE对式(6)的分数进行无偏估计：

<a id="E007"></a>

**Source:** p.4 E007 · Eq. (7)

$$
\begin{aligned}
\text{SURE}(y)={}&
\frac1m\|y-\mathbf A\hat x(y)\|_2^2\\
&-\text{tr}(\Sigma)\\
&+\frac2m\text{tr}\left(
\Sigma\frac{\partial}{\partial y}\mathbf A\hat x(y)\right).
\end{aligned}
$$

**中文说明：** 保留原文式(7)。PDF p.4 与HTML均把第二项写为 $-\operatorname{tr}(\Sigma)$，其余项含 $1/m$；与式(9)的归一化存在需要核查的问题。本文未擅自补上归一化，也未核验实现。

![式7原始PDF裁剪，供核对归一化](assets/equations/E007.png)

**阅读注释（解释/证据边界）：** PDF p4和HTML的式(7)第二项均为-tr(Sigma)，没有1/m；第一项和第三项有1/m，附录式(9)第二项也有1/m。此处保留原式并标为归一化疑点，不擅自修正式子、不声称已核实现。

<a id="S037"></a>

**Source:** p.4 S037

**Original:** The traces in ( 7 ) can be efficiently computed with the Skilling-Hutchinson trace estimator [ 27 , 9 ] , utilising automatic differentiation to compute the necessary gradients in the third term. Additionally, the covariance matrix $\Sigma$ reduces to a scalar factor $\sigma^{2}$ outside of the traces when $\epsilon\sim\mathcal{N}(0,\sigma^{2}\mathds{1}_{m})$ in our inverse problem ( 1 ), and the trace on the right-hand side becomes a divergence.

**中文:** 式(7)迹项可用Skilling–Hutchinson迹估计器[27,9]高效近似，以自动微分计算第三项梯度。各向同性噪声 $\epsilon\sim\mathcal N(0,\sigma^2\mathds 1_m)$ 时，$\sigma^2$ 可移到迹外，右侧迹对应散度。

<a id="S038"></a>

**Source:** p.4 S038

**Original:** An alternative is to choose $\mathbf{M}=\mathbf{P}=\mathbf{A}^{\dagger}\mathbf{A}$ [ 7 , 30 ] , i.e. the orthogonal projector onto the row space of $\mathbf{A}$ , where $\mathbf{A}^{\dagger}$ denotes the Moore-Penrose pseudoinverse. This score measures error directly in the image-space, while ( 6 ) in the measurement-space. However, for the purpose of conformal prediction whereby we wish to construct prediction sets that are informative and avoid over- and undercoverage, we opt for the score ( 6 ) following [ 8 ] . We provide more detail on this alternative score and its SURE implementation in Appendix A . As noted previously, both scores, approximated with their SURE counterparts, are blind to error in the nullspace of $\mathbf{A}$ .

**中文:** 另一选择为行空间正交投影 $\mathbf M=\mathbf P=\mathbf A^\dagger\mathbf A$[7,30]，其中 $\mathbf A^\dagger$ 为Moore–Penrose伪逆。它直接测图像空间误差，而式(6)测观测空间误差。为避免过覆盖或欠覆盖并使预测集有信息，作者沿用[8]选式(6)；另一分数与其SURE式见附录A。两个分数及其SURE近似均看不到 $\mathbf A$ 的零空间误差。

<a id="P05"></a>

### PDF p.5

<a id="S039"></a>

**Source:** pp.4–5 S039

**Original:** In the context of mass-mapping, shear observations are complex while the SURE formulation ( 7 ) is applicable only to real signals. We thus consider $y=\gamma\in\mathbb{C}^{m}\mapsto\mathbb{R}^{2m}$ , i.e. we consider a real field with twice as many dimensions, and $m\mapsto 2m$ in ( 7 ) accordingly. Additionally, $\mathbf{A}^{\top}\mathbf{A}\approx\mathbf{I}$ (up to the unobservable DC mode), so the unnormalised measurement-space score $\|\mathbf{A}x^{\star}-\mathbf{A}\hat{x}(y)\|_{2}^{2}$ is approximately equivalent to the image-space error $\|x^{\star}-\hat{x}(y)\|^{2}_{2}$ , and the prediction sets constructed from ( 6 ) are approximately equivalent to those constructed from the image-space MSE. In the general setting, our method uses ( 6 ) as the non-conformity score for equivariant bootstrapping and estimates its empirical distribution via SURE ( 7 ) to enable self-supervised RCPS calibration. Our implementation conforms with the DeepInverse library [ 32 ] for easy implementation with other inverse imaging problems and we make our codebase available 1 1 1 https://github.com/astro-informatics/sscb-imaging .

**中文:** 在质量制图中，剪切观测为复数，而SURE式(7)只适用于实信号。因此把 $y=\gamma\in\mathbb C^m$ 映到 $\mathbb R^{2m}$，即使用两倍维数的实场，并在式(7)中以 $2m$ 替换 $m$。此外，除不可观测DC模之外 $\mathbf A^\top\mathbf A\approx\mathbf I$，故未归一化观测空间分数 $\|\mathbf A x^\star-\mathbf A\hat x(y)\|_2^2$ 近似图像空间误差 $\|x^\star-\hat x(y)\|_2^2$，由式(6)构造的集合也近似由图像空间MSE构造的集合。一般情况下，方法用式(6)作为等变自助法的non-conformity score，再用式(7)的SURE估计其经验分布，实现自监督RCPS校准。我们的实现遵循DeepInverse库[32]，方便应用到其他成像逆问题，并公开代码库（原文脚注1）。

**阅读注释（解释/证据边界）：** 作者脚注代码入口为https://github.com/astro-informatics/sscb-imaging；本次GitHub API返回404，代码和权重未核验。不能由论文中的公开声明推出目前可复现。

## 3. 实验结果

<a id="S040"></a>

**Source:** p.5 S040

**Original:** 3. Experimental Results

**中文:** 3. 实验结果

<a id="F001"></a>

### F001 弱透镜模拟观测与重建

**Source:** p.5；Placed near S042

![弱透镜模拟观测与重建](assets/F001.png)

<a id="C001"></a>

**Source:** p.5 C001

**Original:** Figure 1: The weak lensing mass-mapping inverse imaging problem. Ground truth corresponds to simulated convergence maps. Noisy shear map observations are visualised in terms of real and imaginary components. The convergence map is reconstructed from the observed shear with Kaiser-Squires.

**中文:** 图1：弱透镜质量制图逆问题。真值为模拟会聚图；带噪剪切观测分别显示实部与虚部。由观测剪切用Kaiser–Squires恢复会聚图。

<a id="S042"></a>

**Source:** p.5 S042

**Original:** To demonstrate the approach to weak lensing mass-mapping, we follow the methodology in [ 35 ] to generate a set of $300\times 300$ pixel mock COSMOS survey [ 25 ] convergence maps based upon the $\kappa$ TNG suite of convergence map simulations [ 18 ] . We generate mock shear observations by applying the forward process in ( 2 ) to the simulated convergence maps. Rather than following [ 35 ] in applying the realistic spatially varying noise, we simplify our setting and apply a constant Gaussian noise with a standard deviation averaged over the per-pixel standard deviations, and we do not apply the real COSMOS survey mask. Following [ 35 ] , Kaiser-Squires image reconstructions are smoothed with a Gaussian kernel of $\sigma=1/0.29$ pixels. Our mass-mapping inverse imaging problem is illustrated in Fig. 1 .

**中文:** 作者按[35]基于 $\kappa$TNG模拟库[18]生成 $300\times300$ 像素的模拟COSMOS巡天[25]会聚图，再用式(2)生成剪切观测。与[35]采用真实空间变化噪声不同，这里以逐像素噪声标准差的均值作为常量高斯噪声标准差，并且不使用真实COSMOS巡天mask。Kaiser–Squires重建按[35]以 $\sigma=1/0.29$ 像素的高斯核平滑。图1展示该过程。

<a id="S043"></a>

**Source:** p.5 S043

**Original:** We follow the implementation of equivariant bootstrapping in [ 6 ] and randomly sample compositions of transformations including vertical and horizontal flips, $90$ degree rotations, and cyclic image shifts of up to 2 pixels in both horizontal and vertical directions. The approach additionally uses low and high frequency shelving filters where frequencies are attenuated to some fixed small fraction of their original value, maintaining the transformation invertibility necessary to recover bootstrap samples. We apply such filters, attenuating frequencies to $5\%$ of their original amplitude above and below frequency thresholds sampled from a Gaussian distribution tuned to our mass-mapping problem: we sample threshold frequencies centered around $200$ and $350$ , with standard deviations of $50$ . We include a constraint to prevent the low frequency threshold being larger than the high frequency threshold. The geometric transformations leave the convergence field invariant, justified by the statistical isotropy and homogeneity of the field in the flat-sky setting, while the forward operator is not equivariant under these transformations due to its directional dependence. The shelving filters, while relaxing the strict invariance requirement, complement the geometric transformations by probing scale-dependent reconstruction sensitivity and are empirically observed to improve the quality of the generated confidence regions.

**中文:** 作者沿用[6]的等变自助实现，随机组合水平/竖直翻转、$90$度旋转和横纵最多2像素的循环平移。还使用高低频shelving filters：把阈值之外的频率衰减为原振幅的 $5\%$，而非置零，保持变换可逆。低/高阈值分别由中心200/350、标准差50的高斯分布采样，并约束低阈值不大于高阈值。平坦天空近似下的统计各向同性和均匀性支撑几何变换的分布不变性；方向相关的前向算子不等变。频率搁架滤波放宽了严格不变性条件，探测尺度相关重建敏感性；作者经验观察其改善置信区域质量。

<a id="P06"></a>

### PDF p.6

<a id="F002"></a>

### F002 预测置信水平与经验覆盖

**Source:** p.6；Placed near S045

![预测置信水平与经验覆盖](assets/F002.png)

<a id="C002"></a>

**Source:** p.6 C002

**Original:** Figure 2: Coverage test performed with and without self-supervised conformalisation with SURE. Unconformalised corresponds to performing only equivariant or parametric bootstrapping.

**中文:** 图2：有/无基于SURE的自监督保形校准的覆盖检验。Unconformalised表示仅进行等变或参数自助法。

<a id="S045"></a>

**Source:** pp.5–6 S045

**Original:** We evaluate coverage at confidence levels with increments of 0.01, whereby the proportion of test samples lying within the predicted confidence regions are measured. We randomly select $1000$ mock shear observations to generate $1000$ convergence reconstructions. Our equivariant bootstrapping implementation generates $100$ bootstrap samples per image reconstruction to generate heuristic confidence regions with respect to the non-conformity score ( 6 ), which are then conformalised with RCPS using SURE and error rate $\delta=0.1$ . The scaling factors $\lambda$ generated by RCPS for a given confidence level are then tested on a separate test set of $1000$ mock observations. The results of the coverage test are shown in Fig. 2 . The conformalised regions closely track the ideal coverage diagonal. This is notable given that calibration was performed entirely without ground truth data. Deviation above and below the diagonal is permitted by our RCPS formulation ( 3 ), and can be attributed to finite calibration and test set sizes, along with estimator noise inherent to SURE. In the unconformalised setting, equivariant bootstrapping outperforms parametric bootstrapping, which provides negligible coverage across all confidence levels, reflecting its inability to capture adequate reconstruction variability.

**中文:** 我们以0.01为步长改变置信水平，测量落在预测区域中的测试样本比例。随机选择1000个模拟剪切观测并产生1000幅会聚重建；每图生成100个等变自助样本，以式(6)得到启发式区域，再用SURE和 $\delta=0.1$ 的RCPS进行保形校准。对给定置信水平得到的缩放 $\lambda$，在另1000个模拟观测的测试集上检验。图2展示覆盖检验结果：校准后的区域紧跟理想覆盖对角线，尽管整个校准不使用真值。式(3)的RCPS表述允许曲线偏离对角线上下；偏离可归因于有限校准/测试集和SURE固有估计噪声。未校准时，等变自助法优于在所有置信水平几乎没有覆盖的参数自助法，说明后者不能捕获足够的重建变异。

**阅读注释（解释/证据边界）：** 图2是作者在简化模拟上的经验结果。曲线从图上读取，未获得原始数值；低置信水平存在可见欠覆盖，不能概括为每一水平精确达标。无偏MSE不自动推出阈值失败指示函数无偏。

## 4. 结论

<a id="S046"></a>

**Source:** p.6 S046

**Original:** 4. Conclusion

**中文:** 4. 结论

<a id="S047"></a>

**Source:** p.6 S047

**Original:** We present a general method for performing calibrated UQ in inverse imaging problems that is entirely self-supervised, alleviating the need to rely on ground truth data that may be simulated or difficult to acquire, and agnostic to the choice of reconstruction method. Therefore, our framework not only generates statistically accurate confidence regions but avoids risk of distribution shift between calibration data and observation data. This is achieved by utilising equivariant bootstrapping, which exploits data symmetries to generate heuristic uncertainties, thus avoiding any data-driven approach, and is then calibrated in a self-supervised manner with Stein’s unbiased risk estimate. Our framework differs from [ 8 ] in that our bootstrapping approach generates bootstrap quantiles that vary per-image, providing more compact prediction sets. We demonstrate accurate coverage results for weak gravitational lensing mass-mapping, a cosmological inverse imaging problem used to constrain cosmological parameters. Existing UQ methods in this domain either rely on simulated data tied to specific cosmological models or parameters, or are uncalibrated, and therefore lack robustness when deployed.

**中文:** 我们提出一种完全自监督的成像逆问题校准UQ方法，减少对模拟或难以获取真值的依赖，并不绑定重建方法。因此，框架既生成统计准确的置信区域，又避免校准数据与观测数据之间的分布偏移风险。为此，先用数据对称性的等变自助法生成启发式不确定性，从而避免数据驱动方法；再借Stein无偏风险估计进行自监督校准。与[8]不同，本方法的自助分位数因图而异，产生更紧凑的集合。弱引力透镜质量制图实验展示了准确覆盖；该宇宙学逆问题用于约束宇宙学参数。该领域现有UQ方法依赖特定宇宙学模型/参数的模拟，或者未经校准，因此部署时缺少稳健性。

**阅读注释（解释/证据边界）：** 这是作者结论。本文没有在真实COSMOS mask、空间变化噪声或严重秩亏遮挡场景验证，不能把其覆盖结论直接用于隐藏形状。

<a id="P07"></a>

### PDF p.7

<a id="S048"></a>

**Source:** pp.6–7 S048

**Original:** Our approach has several limitations that should guide future work. The calibration step requires access to multiple observations that are exchangeable under the underlying distribution. In our demonstration we assumed access to such observations, whereas in real settings weak lensing mass-mapping will prefer the use of one complete observation of the sky to account for large-scale structures. While shear emulations can be generated from a single observation, such emulations are not necessarily exchangeable with independent samples from the true cosmological distribution, and the impact of this violation on the coverage guarantee warrants further investigation. Furthermore, the framework quantifies uncertainty at the image level (MSE), while existing supervised mass-mapping UQ approaches often provide per-pixel residual uncertainty estimates. More generally, our SURE formulation is blind to error in the nullspace of the forward operator. Therefore, as the rank-deficiency of the forward operator grows, there is greater possibility of underestimating the error in our reconstructions. This is not an issue for mass-mapping where our forward operator is almost full-rank, however in other inverse imaging problems this can become a more significant issue. A self-supervised framework for UQ in severely rank-deficient settings must address the insensitivity of the score to error in the nullspace. Additionally, the computational cost of generating many bootstrap samples favours fast reconstruction techniques, but conversely highlights the importance of continuing the development of efficient reconstruction algorithms. Beyond these limitations, the framework could be extended to support other noise models using generalized SURE formulations [ 7 ] .

**中文:** 作者列出限制。校准仍需多个在底层分布下可交换的观测；真实弱透镜通常希望用一整片天空以保留大尺度结构，从同一天区仿制观测未必与独立宇宙学样本可交换，其对保证的影响待研究。框架目前量化整图MSE，不是监督方法常用的逐像素残差。SURE看不到前向算子零空间误差，秩亏越大，低估总重建误差的机会越大；质量制图几乎满秩，因此此例不突出这一问题，其他逆问题可能更严重。严重秩亏下的自监督UQ必须处理该盲区。大量自助样本还使框架偏向快速重建器；其他噪声模型可考虑广义SURE[7]。

## 附录A 图像空间分数

<a id="S049"></a>

**Source:** p.7 S049

**Original:** Appendix A Image-space Score

**中文:** 附录A 图像空间分数

<a id="S050"></a>

**Source:** p.7 S050

**Original:** Choosing $\mathbf{M}=\mathbf{P}=\mathbf{A}^{\dagger}\mathbf{A}$ , since $\mathbf{P}$ is an orthogonal projector ( $\mathbf{P}^{2}=\mathbf{P}$ , $\mathbf{P}^{\top}=\mathbf{P}$ ), the non-conformity score can be rewritten as

**中文:** 取 $\mathbf M=\mathbf P=\mathbf A^\dagger\mathbf A$。因 $\mathbf P$ 为正交投影，即 $\mathbf P^2=\mathbf P$ 且 $\mathbf P^\top=\mathbf P$，分数可改写如下：

<a id="E008"></a>

**Source:** p.7 E008 · Eq. (8)

$$
\begin{aligned}
s_{\mathbf P}(x^\star,\hat x(y))
&=\frac1m\|\mathbf P x^\star-\mathbf P\hat x(y)\|_2^2\\
&=\frac1m\|\mathbf A^\dagger\mathbf A x^\star\\
&\qquad-\mathbf A^\dagger\mathbf A\hat x(y)\|_2^2,
\end{aligned}
$$

**中文说明：** 图像空间分数仍先投影到可观测行空间；它不是完整图像误差，未知零空间被排除。

<a id="S052"></a>

**Source:** p.7 S052

**Original:** leading to the SURE expression

**中文:** 由此得到如下SURE表达式：

<a id="E009"></a>

**Source:** p.7 E009 · Eq. (9)

$$
\begin{aligned}
\text{SURE}(y)={}&
\frac1m\|\mathbf A^\dagger(\mathbf A\hat x(y)-y)\|_2^2\\
&-\frac1m\text{tr}\left(
(\mathbf A^\dagger)^\top\mathbf A^\dagger\Sigma\right)\\
&+\frac2m\text{tr}\Bigl(\Sigma\frac{\partial}{\partial y}\\
&\qquad\bigl((\mathbf A^\dagger)^\top
\mathbf A^\dagger\mathbf A\hat x(y)\bigr)\Bigr).
\end{aligned}
$$

**中文说明：** 原文式(9)的噪声迹项显式带 $1/m$。伪逆可能放大小奇异值方向的噪声，因此数值可计算性和统计稳定性需分开考虑。

<a id="S054"></a>

**Source:** p.7 S054

**Original:** In the context of mass-mapping, our forward operator $\mathbf{A}=\mathbf{F}^{-1}\mathbf{DF}$ has pseudoinverse $\mathbf{A}^{\dagger}=\mathbf{A}^{\ast}$ . Otherwise, if no closed-form solution exists, $\mathbf{A}^{\dagger}$ may be computed using singular vector decomposition, or its operation can be formulated as an optimisation problem. Additionally, the adjoint $(\mathbf{A}^{\dagger})^{\top}$ can be computed via automatic differentiation 2 2 2 As implemented in the DeepInverse library: https://deepinv.github.io/deepinv/api/stubs/deepinv.physics.adjoint_function.html .

**中文:** 质量制图的 $\mathbf A=\mathbf F^{-1}\mathbf D\mathbf F$ 满足 $\mathbf A^\dagger=\mathbf A^\ast$。其他算子若无闭式伪逆，可用奇异值分解计算，或把伪逆作用写成优化问题；其伴随 $(\mathbf A^\dagger)^\top$ 可用自动微分计算。作者脚注指向DeepInverse的adjoint_function文档。

## References / 参考文献

37条书目按HTML原序保留；与PDF编号/排序不同。页码按题名短语匹配，低置信度时仅确认pp7–9。未逐条核查书目事实；不占每日六篇。

<a id="R001"></a>

**Source:** p.7 R001

[1] A. N. Angelopoulos, R. F. Barber, and S. Bates (2024) Theoretical foundations of conformal prediction . arXiv preprint arXiv:2411.11824 . Cited by: §1 .

<a id="R002"></a>

**Source:** p.7 R002

[2] A. N. Angelopoulos and S. Bates (2022) A Gentle Introduction to Conformal Prediction and Distribution-Free Uncertainty Quantification . arXiv preprint arXiv:2107.07511 . External Links: Document Cited by: §1 .

<a id="R003"></a>

**Source:** p.7 R003

[3] A. N. Angelopoulos, A. P. Kohli, S. Bates, M. Jordan, J. Malik, T. Alshaabi, S. Upadhyayula, and Y. Romano (2022) Image-to-Image Regression with Distribution-Free Uncertainty Quantification and Applications in Imaging . In Proceedings of the 39th International Conference on Machine Learning , pp. 717–730 . External Links: ISSN 2640-3498 Cited by: §1 , §1 , §2 .

<a id="R004"></a>

**Source:** p.7 R004（页码低置信度，以PDF pp7–9为准）

[4] M. Bartelmann and P. Schneider (2001) Weak Gravitational Lensing . Physics Reports 340 ( 4-5 ), pp. 291–472 . External Links: astro-ph/9912508 , ISSN 03701573 , Document Cited by: §1.1 .

<a id="P08"></a>

### PDF p.8

<a id="R005"></a>

**Source:** p.8 R005

[5] S. Bates, A. Angelopoulos, L. Lei, J. Malik, and M. Jordan (2021) Distribution-free, Risk-controlling Prediction Sets . Association for Computing Machinery 68 ( 6 ), pp. 43:1–43:34 . External Links: ISSN 0004-5411 , Document Cited by: §1 , §2 , §2 , §2 .

<a id="R006"></a>

**Source:** p.7 R006

[6] M. Cherif, T. I. Liaudat, J. Kern, C. Kervazo, and J. Bobin (2024) Uncertainty quantification for fast reconstruction methods using augmented equivariant bootstrap: Application to radio interferometry . In NEURIPS 2024 ML4PS : Machine Learning and the Physical Sciences Workshop , Cited by: §1 , §1 , §1 , §2 , §3 .

<a id="P09"></a>

### PDF p.9

<a id="R007"></a>

**Source:** p.9 R007

[7] Y. C. Eldar (2009) Generalized SURE for Exponential Families: Applications to Regularization . IEEE Transactions on Signal Processing 57 ( 2 ), pp. 471–481 . External Links: ISSN 1941-0476 , Document Cited by: §2 , §4 .

<a id="R008"></a>

**Source:** p.7 R008

[8] J. M. Everink, B. T. Amougou, and M. Pereyra (2025) Self-supervised Conformal Prediction for Uncertainty Quantification in Imaging Problems . In Scale Space and Variational Methods in Computer Vision , pp. 108–118 . External Links: Document , ISBN 978-3-031-92366-1 Cited by: §1 , §2 , §4 .

<a id="R009"></a>

**Source:** p.9 R009

[9] M.F. Hutchinson (1989) A Stochastic Estimator of the Trace of the Influence Matrix for Laplacian Smoothing Splines . Communications in Statistics - Simulation and Computation 18 ( 3 ), pp. 1059–1076 . External Links: ISSN 0361-0918 , Document Cited by: §2 .

<a id="R010"></a>

**Source:** p.8 R010

[10] N. Jeffrey, F. Lanusse, O. Lahav, and J. Starck (2020) Deep learning dark matter map reconstructions from DES SV weak lensing data . Monthly Notices of the Royal Astronomical Society 492 ( 4 ), pp. 5023–5029 . External Links: ISSN 0035-8711 , Document Cited by: §1.1 .

<a id="R011"></a>

**Source:** p.9 R011

[11] C. Johnstone and B. Cox (2021) Conformal uncertainty sets for robust optimization . In Proceedings of the Tenth Symposium on Conformal and Probabilistic Prediction and Applications , pp. 72–90 . External Links: ISSN 2640-3498 Cited by: §2 .

<a id="R012"></a>

**Source:** p.8 R012

[12] N. Kaiser and G. Squires (1993) Mapping the Dark Matter with Weak Gravitational Lensing . The Astrophysical Journal 404 , pp. 441 . External Links: ISSN 0004-637X , Document Cited by: §1.1 .

<a id="R013"></a>

**Source:** p.8 R013

[13] F. Lanusse, J.-L. Starck, A. Leonard, and S. Pires (2016) High resolution weak lensing mass mapping combining shear and flexion . Astronomy & Astrophysics 591 , pp. A2 . External Links: ISSN 0004-6361, 1432-0746 , Document Cited by: §1.1 .

<a id="R014"></a>

**Source:** p.7 R014

[14] H. Leterme, J. Fadili, and J.-L. Starck (2025) Distribution-free uncertainty quantification for inverse problems: Application to weak lensing mass mapping . Astronomy & Astrophysics 694 , pp. A267 . External Links: ISSN 0004-6361, 1432-0746 , Document Cited by: §1 , §1.1 .

<a id="R015"></a>

**Source:** p.8 R015

[15] H. Leterme, A. Tersenov, J. Fadili, and J. Starck (2026) A plug-and-play approach with fast uncertainty quantification for weak lensing mass mapping . arXiv . External Links: 2603.22006 , Document Cited by: §1 , §1.1 .

<a id="R016"></a>

**Source:** p.8 R016

[16] R. Mandelbaum (2018) Weak Lensing for Precision Cosmology . Annual Review of Astronomy and Astrophysics 56 , pp. 393–433 . External Links: ISSN 0066-4146 , Document Cited by: §1.1 , §1.1 .

<a id="R017"></a>

**Source:** p.7 R017

[17] G. Ongie, A. Jalal, C. A. Metzler, R. G. Baraniuk, A. G. Dimakis, and R. Willett (2020) Deep Learning Techniques for Inverse Problems in Imaging . IEEE Journal on Selected Areas in Information Theory 1 ( 1 ), pp. 39–56 . External Links: ISSN 2641-8770 , Document Cited by: §1 .

<a id="R018"></a>

**Source:** p.9 R018

[18] K. Osato, J. Liu, and Z. Haiman (2021) $\kappa$ TNG: effect of baryonic processes on weak lensing with IllustrisTNG simulations . Monthly Notices of the Royal Astronomical Society 502 ( 4 ), pp. 5593–5602 . External Links: ISSN 0035-8711 , Document Cited by: §3 .

<a id="R019"></a>

**Source:** p.8 R019

[19] M. A. Price, X. Cai, J. D. McEwen, M. Pereyra, T. D. Kitching, and LSST Dark Energy Science Collaboration (2020) Sparse Bayesian mass mapping with uncertainties: local credible intervals . Monthly Notices of the Royal Astronomical Society 492 ( 1 ), pp. 394–404 . External Links: ISSN 0035-8711 , Document Cited by: §1.1 .

<a id="R020"></a>

**Source:** p.8 R020

[20] M. A. Price, J. D. McEwen, X. Cai, T. D. Kitching, C. G. R. Wallis, and (for the LSST Dark Energy Science Collaboration) (2021) Sparse Bayesian mass mapping with uncertainties: hypothesis testing of structure . Monthly Notices of the Royal Astronomical Society 506 ( 3 ), pp. 3678–3690 . External Links: ISSN 0035-8711, 1365-2966 , Document Cited by: §1.1 .

<a id="R021"></a>

**Source:** p.8 R021

[21] M. A. Price, J. D. McEwen, X. Cai, and T. D. Kitching (for the LSST Dark Energy Science Collaboration) (2019) Sparse Bayesian mass mapping with uncertainties: peak statistics and feature locations . Monthly Notices of the Royal Astronomical Society 489 ( 3 ), pp. 3236–3250 . External Links: ISSN 0035-8711, 1365-2966 , Document Cited by: §1.1 , §1.1 .

<a id="R022"></a>

**Source:** p.8 R022

[22] M. A. Price, J. D. McEwen, L. Pratley, and T. D. Kitching (2020) Sparse Bayesian mass-mapping with uncertainties: Full sky observations on the celestial sphere . Monthly Notices of the Royal Astronomical Society 500 ( 4 ), pp. 5436–5452 . External Links: ISSN 0035-8711, 1365-2966 , Document Cited by: §1.1 .

<a id="R023"></a>

**Source:** p.7 R023（页码低置信度，以PDF pp7–9为准）

[23] R. Laureijs et al. (2011) Euclid Definition Study Report . arXiv . External Links: 1110.3193 , Document Cited by: §1.1 .

<a id="R024"></a>

**Source:** p.8 R024

[24] B. Remy, F. Lanusse, N. Jeffrey, J. Liu, J.-L. Starck, K. Osato, and T. Schrabback (2023) Probabilistic mass-mapping with neural score estimation . Astronomy & Astrophysics 672 , pp. A51 . External Links: ISSN 0004-6361, 1432-0746 , Document Cited by: §1.1 , §1.1 .

<a id="R025"></a>

**Source:** p.9 R025

[25] N. Scoville, R. G. Abraham, H. Aussel, J. E. Barnes, A. Benson, A. W. Blain, D. Calzetti, A. Comastri, P. Capak, C. Carilli, J. E. Carlstrom, C. M. Carollo, J. Colbert, E. Daddi, R. S. Ellis, M. Elvis, S. P. Ewald, M. Fall, A. Franceschini, M. Giavalisco, W. Green, R. E. Griffiths, L. Guzzo, G. Hasinger, C. Impey, J.-P. Kneib, J. Koda, A. Koekemoer, O. Lefevre, S. Lilly, C. T. Liu, H. J. McCracken, R. Massey, Y. Mellier, S. Miyazaki, B. Mobasher, J. Mould, C. Norman, A. Refregier, A. Renzini, J. Rhodes, M. Rich, D. B. Sanders, D. Schiminovich, E. Schinnerer, M. Scodeggio, K. Sheth, P. L. Shopbell, Y. Taniguchi, N. D. Tyson, C. M. Urry, L. Van Waerbeke, P. Vettolani, S. D. M. White, and L. Yan (2007) COSMOS: Hubble Space Telescope Observations . The Astrophysical Journal Supplement Series 172 ( 1 ), pp. 38–45 . External Links: ISSN 0067-0049 , Document Cited by: §3 .

<a id="R026"></a>

**Source:** p.8 R026

[26] M. Shirasaki, K. Moriwaki, T. Oogi, N. Yoshida, S. Ikeda, and T. Nishimichi (2021) Noise reduction for weak lensing mass mapping: an application of generative adversarial networks to Subaru Hyper Suprime-Cam first-year data . Monthly Notices of the Royal Astronomical Society 504 ( 2 ), pp. 1825–1839 . External Links: ISSN 0035-8711, 1365-2966 , Document Cited by: §1.1 .

<a id="R027"></a>

**Source:** p.9 R027

[27] J. Skilling (1989) The Eigenvalues of Mega-dimensional Matrices . In Maximum Entropy and Bayesian Methods: Cambridge, England, 1988 , J. Skilling (Ed.) , pp. 455–466 . External Links: Document , ISBN 978-94-015-7860-8 Cited by: §2 .

<a id="R028"></a>

**Source:** p.8 R028

[28] J.-L. Starck, K. E. Themelis, N. Jeffrey, A. Peel, and F. Lanusse (2021) Weak-lensing mass reconstruction using sparsity and a Gaussian random field . Astronomy & Astrophysics 649 , pp. A99 . External Links: ISSN 0004-6361, 1432-0746 , Document Cited by: §1.1 .

<a id="R029"></a>

**Source:** p.7 R029

[29] C. M. Stein (1981) Estimation of the Mean of a Multivariate Normal Distribution . The Annals of Statistics 9 ( 6 ), pp. 1135–1151 . External Links: ISSN 0090-5364, 2168-8966 , Document Cited by: §1 , §2 .

<a id="R030"></a>

**Source:** p.9 R030

[30] J. Tachella, M. Davies, and L. Jacques (2025) UNSURE: self-supervised learning with Unknown Noise level and Stein’s Unbiased Risk Estimate . arXiv preprint arXiv:2409.01985 . External Links: Document Cited by: §2 .

<a id="R031"></a>

**Source:** p.8 R031

[31] J. Tachella and M. Pereyra (2024) Equivariant Bootstrapping for Uncertainty Quantification in Imaging Inverse Problems: 27th International Conference on Artificial Intelligence and Statistics 2024 . Proceedings of Machine Learning Research 238 , pp. 4141–4149 . Cited by: §1 , §2 .

<a id="R032"></a>

**Source:** p.9 R032

[32] J. Tachella, M. Terris, S. Hurault, A. Wang, L. Davy, J. Scanvic, V. Sechaud, R. Vo, T. Moreau, T. Davies, D. Chen, N. Laurent, B. Monroy, J. Dong, Z. Hu, M. Nguyen, F. Sarron, P. Weiss, P. Escande, M. Massias, T. Modrzyk, B. Levac, T. I. Liaudat, M. Song, J. Hertrich, S. Neumayer, and G. Schramm (2025) DeepInverse: a python package for solving imaging inverse problems with deep learning . Journal of Open Source Software 10 ( 115 ), pp. 8923 . External Links: Document , Link Cited by: §2 .

<a id="R033"></a>

**Source:** p.7 R033

[33] B. Tamo Amougou, M. Pereyra, and B. Pascal (2025) Self-supervised conformal prediction for uncertainty quantification in Poisson imaging problems . In Proceedings of IEEE Statistical Signal Processing Workshop , Cited by: §1 .

<a id="R034"></a>

**Source:** p.7 R034

[34] D. Y. W. Thong, C. K. Mbakam, and M. Pereyra (2024) Do Bayesian imaging methods report trustworthy probabilities? . arXiv preprint arXiv:2405.08179 . External Links: Document Cited by: §1 .

<a id="R035"></a>

**Source:** p.8 R035

[35] J. J. Whitney, T. I. Liaudat, M. A. Price, M. Mars, and J. D. McEwen (2025) Generative modelling for mass-mapping with fast uncertainty quantification . Monthly Notices of the Royal Astronomical Society 542 ( 3 ), pp. 2464–2479 . External Links: ISSN 0035-8711 , Document Cited by: §1.1 , §1.1 , §3 .

<a id="R036"></a>

**Source:** p.8 R036

[36] N. Wiener (1949) Extrapolation, Interpolation, and Smoothing of Stationary Time Series: With Engineering Applications . The MIT Press . External Links: Document , ISBN 978-0-262-25719-0 Cited by: §1.1 .

<a id="R037"></a>

**Source:** p.8 R037

[37] Ž. Ivezić et al. (2019) LSST: from Science Drivers to Reference Design and Anticipated Data Products . The Astrophysical Journal 873 ( 2 ), pp. 111 . External Links: 0805.2366 , ISSN 0004-637X, 1538-4357 , Document Cited by: §1.1 .

## 术语表

| Canonical term | 中文 | 直觉、根因、作用、删除与失败 |

|---|---|---|

| uncertainty quantification (UQ) | 不确定性量化 | 表示估计不确定程度；解决只给点预测的问题。可由样本/集合表达；去掉后无风险说明，先验共同错时仍可能虚假确信。 |

| equivariant bootstrapping | 等变自助法 | 变换点估计、重新测量/重建、逆变换；用任务对称性揭示重建器敏感性。去变换退化为参数自助；变换不保分布或生成器共同偏差时失败。 |

| conformal prediction | 保形预测 | 以校准分数选集合阈值；弥补未经检验的不确定性。去校准只剩启发式集合；分布不交换、分数漏掉目标误差时失效。 |

| Risk-Controlling Prediction Sets (RCPS) | 风险控制预测集 | 用经验风险上界选缩放，使校准样本随机性下风险受控。上界依赖损失与真实风险的对应，不能把平均分数无偏当事件风险保证。 |

| Stein's Unbiased Risk Estimator (SURE) | Stein无偏风险估计 | 以观测残差、噪声扣除和散度补偿估计二次误差期望。无需完整真值但依赖正确高斯噪声及正则性；零空间误差不可见。 |

| non-conformity score | 非一致性分数 | 把偏差变成标量供排序/校准；本文主要测投影误差。去掉无阈值依据，定义错时集合覆盖错误目标。 |

| nullspace | 零空间 | 不同信号经A得到同观测的方向；不是噪声。本文分数忽略它，隐藏拓扑可在此变化而分数不动。 |

| exchangeability | 可交换性 | 校准/测试的联合分布不随次序改变。支持有限样本校准；同一天区相关裁块或部署遮挡变化可能破坏。 |

| Skilling-Hutchinson trace estimator | 随机迹估计器 | 以随机向量与雅可比向量积估迹，避免构造巨大矩阵。去掉需显式迹或其他近似；有限探针增方差。 |

| shelving filter | 搁架滤波器 | 将某频段降至5%而非清零以保持可逆；探查尺度敏感性。删除会少探尺度变化，使用则放宽严格分布不变前提。 |

| Kaiser-Squires | Kaiser-Squires反演 | 傅里叶反演再平滑的快速重建器；使100次自助可行。平滑损失小尺度，UQ不会自动恢复这些结构。 |

| Moore-Penrose pseudoinverse | Moore-Penrose伪逆 | 只在可辨识方向求逆；附录形成行空间投影。不是补齐零空间，小奇异值可放大噪声。 |

## 阅读提示、讨论与未解决问题

【论文事实】作者用1000校准/1000测试模拟图，每图100个自助样本，展示SURE校准后覆盖曲线更接近对角线。实验无真实COSMOS mask，噪声取常量高斯。图1是模拟真值/观测/重建，图2是唯一覆盖曲线，全文没有数值结果表。

【基于证据的解释】图2低置信水平可见欠覆盖，精确幅度无数据不可报。SURE估计平均二次误差，不自动证明二值失败事件风险。式(7)归一化疑点和不可访问代码限制复核。一般秩亏算子的零空间误差被分数完全忽略；本例仅DC模不可观测，因此不能代表真实遮挡。

【我们的迁移推断，未运行】将实测表面/射线自由空间与unknown分开；只对可观测残差尝试自监督校准，隐藏几何保留多候选并用独立显露视角评估。完整二维mask、隐藏外观与完整三维形状不可互相替代。

【未解决问题】怎样为隐藏拓扑给非空洞可证集合；SURE分数噪声怎样影响阈值覆盖；单天区相关样本怎样替代可交换校准；错误噪声模型、频率滤波不保分布、强生成器的100次重建成本，本文均未解决。没有本地复现、没有已验证的新idea。
