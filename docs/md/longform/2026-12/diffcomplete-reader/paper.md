# DiffComplete: Diffusion-based Generative 3D Shape Completion｜Nature Reader

**Source format:** selectable-text NeurIPS PDF (16 pages); extracted text checked with pypdf. The reader separates paper facts, evidence-based interpretation, and transfer hypotheses.

[原文 PDF](https://arxiv.org/pdf/2306.16329) · [项目页](https://ruihangchu.com/diffcomplete.html) · [精读长文](../diffcomplete.md) · [证据索引](source_map.json) · [提取边界](translation_notes.md)

## 公式索引

- [E001](#E001)：forward diffusion
- [E002](#E002)：noise-prediction objective
- [E003](#E003)：occupancy-aware fusion

## 摘要与引言

<a id="S001"></a>
**Source:** p.1, Abstract

**Original:** “We introduce a new diffusion-based approach for shape completion on 3D range scans.”

**中文：** 作者把 range-scan shape completion 建模为以 incomplete shape 为条件的 diffusion generation，并明确追求 realism、multi-modality 与 high fidelity 的平衡。

<a id="S002"></a>
**Source:** p.1–2, Introduction

**Original:** “We approach this task as a conditional generation with the proposed diffusion model named DiffComplete.”

**中文：** DiffComplete 不是只训练一个 partial-to-complete 回归器，而是逐步去噪得到候选形状；层级特征聚合提供空间对应控制，occupancy-aware fusion 支持多个 partial scans。

## 方法

<a id="E001"></a>
**Source:** p.3, Eq. (1)–(2)

**Equation:** q(x_t|x_0)=N(sqrt(alpha_bar_t)x_0,(1-alpha_bar_t)I)

**中文说明：** x_0 是完整 TSDF/TUDF 体积，x_t 是第 t 步噪声体积，alpha_bar_t 控制信号保留比例。前向过程逐步抹掉形状，反向网络学习如何结合 partial condition 恢复结构。

<a id="E002"></a>
**Source:** p.3, Eq. (3)

**Equation:** E[||epsilon-epsilon_theta(x_t,t,c)||_2^2]

**中文说明：** epsilon 是注入的高斯噪声，c 是 incomplete scan condition。训练目标让网络预测噪声，而不是直接平均多个完整形状；迁移到 amodal 时仍需额外 measured-ray residual 才能锁定可见证据。

<a id="E003"></a>
**Source:** p.5–6, occupancy-aware fusion

**Original:** “the occupancy mask as a weight to adaptively fuse all observed geometry features from various incomplete shapes”

**中文：** 多个 partial 输入先按 occupancy mask 加权融合，再在多尺度特征空间中控制扩散。该机制适用于多视角证据合并，但前提是各输入属于同一实例且已对齐。

## 结果与图表

<a id="R001"></a>
**Source:** p.7, Table 1

**中文：** 论文报告 3D-EPN known-category 平均 l1 error 为 0.053，PatchComplete 为 0.088；作者将其解释为更高的 completion fidelity。该表不测真实遮挡者身份或 hidden posterior coverage。

<a id="R002"></a>
**Source:** p.8–9, Table 2 and multi-condition analysis

**中文：** 未见类别上作者报告多类 CD/IoU；多条件输入由一个增加到两个时，表 5 的 l1 error 从 0.07 降到 0.05，同时多样性指标变化。精读长文将这些数字与 coverage、校准和反证实验区分开。

## 讨论、术语表与证据边界

- **Diffusion model：** 通过逐步加噪/去噪建模条件分布；删掉它会退化为单一回归或其他生成器，最易失败于多解被平均。
- **TSDF/TUDF：** 在体素中编码到表面的有符号/截断距离；它保留空间对应，但分辨率和截断会抹掉薄结构。
- **Occupancy-aware fusion：** 用占据状态作为多输入融合权重；删掉后不同 partial scan 可能互相覆盖或平均。
- **Evidence boundary：** 原文验证的是 scan completion accuracy/diversity；我们的 complete 3D amodal transfer 仍是研究假设。

**未解决问题：** 结构相关遮挡是否与训练 partialness 匹配；多候选是否真正覆盖 hidden truth；新视角能否淘汰错误样本；跨实例输入是否会产生混合拓扑。
