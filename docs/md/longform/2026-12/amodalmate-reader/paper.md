# AmodalMate｜中文精读与 English paraphrase

首发2026-12-07；阅读2026-12-09；16页PDF。原始出处：[arXiv v1](https://arxiv.org/html/2612.10420v1)。

**阅读范围与版权**：这是覆盖摘要、正文及附录A–F的双语释义式伴读，不是原文逐段翻译。英文均为重新组织的 paraphrase，中文区分【论文事实】【解释】【我们的推断】；不转载整篇原文。源文件未提供CC BY许可，代码MIT不等于论文MIT。图表仅保留研究讨论所需关键局部，完整图注和书目请见原PDF。

**证据边界**：作者实验未复现；代码仓库公开、选定修订已检查，但依赖/权重/执行未核。PDF16页均可提取，关键图表经页面图像核验，未发现缺页；不能把阅读核验写成实验复现。原HTML自动页码误配已以PDF校正；跨页段落标示跨度。

页面：[p1](#page-1) · [p2](#page-2) · [p3](#page-3) · [p4](#page-4) · [p5](#page-5) · [p6](#page-6) · [p7](#page-7) · [p8](#page-8) · [p9](#page-9) · [p10](#page-10) · [p11](#page-11) · [p12](#page-12) · [p13](#page-13) · [p14](#page-14) · [p15](#page-15) · [p16](#page-16)

## 公式索引

[Eq.1](#E001) · [Eq.2](#E002) · [Eq.3](#E003)

<a id="page-1"></a>

## p1

<a id="S001"></a>

### 摘要 / Abstract

**Source:** p.1 S001；HTML blocks B002

**English paraphrase:** The method combines image-based completion with a known counterpart to recover mechanically usable hidden interfaces. Executable edits and trial assemblies turn compatibility into a checkable constraint; a frozen repair library reuses verified procedures.

**中文:** 【论文事实】任务同时要求可见部分一致和与已知配件兼容。冻结生成模型先给候选，几何程序再诊断、修复并试装；经验库复用通过核验的程序，无需更新模型权重。摘要的重建和装配收益只针对作者协议，未证明全隐藏形状真实。

<a id="page-2"></a>

## p2

<a id="S002"></a>

### 引言：为什么接口值得单独研究

**Source:** p.2 S002；HTML blocks B005, B006

**English paraphrase:** A plausible complete object can still have a hole or socket with unusable dimensions. Pose prediction cannot repair missing material or an incorrect cavity. A fixed mate adds constraints that generic image-conditioned shape priors do not supply.

**中文:** 【论文事实】小到孔径、槽位的错误都可能使机械件不能装配；位姿变换不能把错的几何变成对的几何。【解释】第一层问题是隐藏接口没有像素证据；第二层是生成目标偏向外观而不是公差。固定配件提供额外几何信息，因此任务比严格单图补全多了一个强条件。

<a id="S003"></a>

### 引言：为何不能只做布尔减法

**Source:** p.2 S003；HTML blocks B006, B007, B008

**English paraphrase:** The repair policy depends on the defect: create a missing interface, change its dimensions, move it, or regenerate an upstream representation. A single subtraction rule cannot fill oversized cavities or repair duplicated shells.

**中文:** 【论文事实】作者区分缺失、尺寸错误、位置错误和结构损坏。减去配件只会减材，不能填回过大的孔；姿态错误时还会挖坏可见面。闭环把错误类型连接到不同编辑和回退路径。【解释】贡献应从新增证据如何改变推理来理解，而不是从代理数量理解。

<a id="S004"></a>

### 相关工作 / Related work

**Source:** p.2 S004；HTML blocks B009, B010, B011, B012, B013, B014, B015, B016, B017, B018, B019, B020

**English paraphrase:** The paper distinguishes image completion, complete-shape assembly, connector design, missing-part generation, and tool-using agents. These settings use different evidence and permit different changes to geometry.

**中文:** 【论文定位，§2，p2–3】amodal生成常不使用固定配件；装配通常假设完整几何已对；连接器设计允许改造连接件，未必恢复原目标；缺失件生成又未必保留图像证据。本文将这些条件组合起来。这里只复核作者的定位及所列方法族，未对每一篇参考文献独立全文审计，不能当作穷尽查新。

<a id="page-3"></a>

## p3

<a id="S005"></a>

### 任务变量与总流程

**Source:** p.3 S005；HTML blocks B023, B025

**English paraphrase:** The inputs are a calibrated image, visible and occluder masks, and a complete metric mesh of the mate. The outputs are a target solid and a rigid placement in the mate frame. Stage agents handle completion, shape, and assembly under a coordinator.

**中文:** 【论文事实】I是校准图像，Mvis是可见mask，M是遮挡mask；B是自身坐标系中的固定、有真实尺度的完整配件。输出完整实体A及刚体T，兼顾可见证据和装配。协调器监督2D、3D、装配三个阶段；不是仅凭一张RGB恢复所有隐藏形状。

<a id="F002"></a>

### Fig. 2｜三阶段生成、修复与回退

**Placed near:** S005；**Source:** p.4, B021；裁剪坐标以PDF点为单位。

![Fig. 2: 三阶段生成、修复与回退](assets/F002.png)

**Caption paraphrase:** Generation and repair form a staged loop with independent checks.

**中文图注与阅读注释:** 总流程图：先构造可操作实体，再以配件诊断接口，允许局部编辑及上游回退；不是端到端训练网络。

<a id="S006"></a>

### 候选生成与尺度

**Source:** p.3 S006；HTML blocks B028, B030

**English paraphrase:** A pretrained inpainting stage receives qualitative structural hints from the mate; a frozen image-to-3D model lifts the image. Mesh cleanup, silhouette fitting, and solidification prepare a metric solid for later operations.

**中文:** 【论文事实，§3.1】B在2D提示阶段只作定性语义指导；TRELLIS.2输出归一化网格，随后清理、轮廓拟合尺度并实体化。【证据边界】式1是投影误差目标；若视角包含自由深度，尺度与距离仍可能耦合。本次没有独立审计完整标定实现，不据此宣布绝对尺度可辨识。

<a id="E001"></a>

**Source:** p.3 E001 / Eq. (1)

$$
s^{*}=\arg\min_{s>0}\min_{V}\;\mathcal{L}_{\text{sil}}\!\big(\Pi_{V}(s\bar{\mathcal{A}})\setminus M,\;M_{\text{vis}}\big),
$$

**中文说明:** s为尺度、V为视角、Π为校准投影；去掉遮挡后匹配Mvis。最小化投影差不直接监督隐藏孔径，也不单独证明尺度/距离可分。

<a id="S007"></a>

### 基本几何规整

**Source:** p.3 S007；HTML blocks B032

**English paraphrase:** Visible-supported lines, ellipses, planes, and cylinders are regularized before metric fitting to the mate. Bounded programs and renewed inspection are used to avoid accepting arbitrary shape changes.

**中文:** 【论文事实】2D可拟合锚定可见边缘的多边形/椭圆，3D可修平面、圆柱和伪附着层；这一阶段先不迎合B尺寸。【解释】规整使后续测量稳定，但它引入机械基本形状偏置，真实不规则结构、薄壁或错误对称假设会被抹掉，不能把规整本身当新观测。

<a id="page-4"></a>

## p4

<a id="S008"></a>

### 接口定位与诊断

**Source:** p.4 S008；HTML blocks B034, B036

**English paraphrase:** Candidate correspondences are ranked using visual and geometric cues. Measurements such as sections and bore probes distinguish missing, mis-sized, misplaced, and structurally malformed interfaces; alternative correspondences remain available.

**中文:** 【论文事实，§3.2】先提出接口对应，再按联合证据排名；切片和轴向探孔将症状转成尺寸/结构诊断。相容候选可跳过编辑。若对应错了，后面准确测量仍会修错部位，因此保留备选对应很关键；原文没有证明排名覆盖所有真实对应。

<a id="S009"></a>

### 受限区域编辑

**Source:** p.4 S009；HTML blocks B038, B040

**English paraphrase:** The coordinator approves an edit region. Programs add or remove material using measurements from the mate, while the executor checks unchanged geometry outside the region, valid solids, and fixed mate and scale.

**中文:** 【论文事实】Ω内可增材、减材、填孔再重建；θ(B)来自配件实测。执行器重跑程序并检查Ω外不变、封闭网格以及B和尺度不变。【解释】Ω外不变不等于所有可见面不变：Ω可能包含可见点，必须另做相机下的可见保持检查。

<a id="E002"></a>

**Source:** p.4 E002 / Eq. (2)

$$
\mathcal{A}^{\prime}=\mathcal{F}_{\text{edit}}\!\big(\mathcal{A},\,\Omega;\,\theta(\mathcal{B})\big)\quad\text{s.t.}\quad\mathcal{A}^{\prime}\setminus\Omega=\mathcal{A}\setminus\Omega,
$$

**中文说明:** Fedit是几何程序，θ(B)来自配件，Ω外不变。增材/减材改变局部几何；若Ω含可见面，仍需独立可见保持检查。这是编辑约束，不是训练loss。

<a id="S010"></a>

### 位姿与剩余自由度

**Source:** p.4 S010；HTML blocks B042, B044

**English paraphrase:** Feature alignment determines only constrained components of the pose. Residual symmetries, such as rotation about a bore axis, require an additional search before trial assembly.

**中文:** 【论文事实，p4–5】对齐匹配特征之后，还需在剩余自由群中解析姿态。轴对称孔配轴未必确定绕轴转角。【解释】精确几何也可能留下多姿态；试装成功不代表找到了唯一GT姿态，评估只接受规定的精确对称。

<a id="E003"></a>

**Source:** p.4 E003 / Eq. (3)

$$
T=T_{\text{align}}(f_{\mathcal{A}^{\prime}},f_{\mathcal{B}})\circ G,\qquad G\in\mathcal{G}_{\text{free}}\subseteq\mathrm{SE}(3),
$$

**中文说明:** Talign对齐接口特征，G在剩余自由群内搜索。孔轴对齐仍可能绕轴自由转；单图不能随意消除真实不可辨识自由度。

<a id="page-5"></a>

## p5

<a id="S011"></a>

### 验收、诊断渲染与回退

**Source:** p.5 S011；HTML blocks B046

**English paraphrase:** Deterministic checks precede two visual reviews. Unclear views trigger more renders. Local failures revisit correspondence, pose, or edits; upstream structural faults return to the responsible generation stage within a bounded budget.

**中文:** 【论文事实】验收检查刚体、网格、固定B和候选一致性，再看整体/接口图的就位、接合和可见保持。协调器与装配代理均须通过；不清楚时补渲染。局部不匹配重试T/对应/Ω，上游坏壳则回2D或3D。【证据边界】双评审仍可能共同漏检，附录E正给出反例。

<a id="S012"></a>

### 经验库 / Skill library

**Source:** p.5 S012；HTML blocks B048, B050, B052

**English paraphrase:** Verified procedures are stored with stage, prerequisites, exclusion rules, and parameters. Failed routes become negative records. Retrieval filters by applicability and rechecks every adapted edit on the current geometry.

**中文:** 【论文事实，§3.3】症状归一到问题编码，用倒排索引检索；阶段和排除规则过滤后再看前提。参数重绑定到当前B和A，仍须重新执行验证。50对独立开发集蒸馏后冻结库。【解释】相似症状可能不同根因；没有前提核验，复用会把旧错误放大。

<a id="S013"></a>

### 基准与指标设计

**Source:** p.5 S013；HTML blocks B057, B059, B061, B063, B065

**English paraphrase:** The synthetic CAD benchmark evaluates geometry and assembly separately. Reconstruction alignment removes placement error, while assembly metrics use the submitted pose. Human accuracy and collision rate cover all pairs; continuous metrics use a shared completed subset.

**中文:** 【论文事实，§4.1–4.2，p5–6】100对无初始穿透、封闭CAD；遮挡针对接口。固定种子采10万表面点，距离按GT对角线L归一；CD-R/F-R经刚体ICP看形状，CD-A/F-A在提交T下同时看姿态。Acc有人审正确接口/方向/就位，IPR是超过阈值的非接触重叠比例。全100对和共同完成子集的分母不同，不能混为一谈。

<a id="page-6"></a>

## p6

<a id="S014"></a>

### 实验设置与冻结条件

**Source:** p.6 S014；HTML blocks B068, B070

**English paraphrase:** Six generator–assembler combinations serve as controls. The full system uses frozen completion models, fixed seeds, bounded requests and retries, and a repair library frozen before evaluation.

**中文:** 【论文事实，§4.3】Amodal3R、SAM 3D Objects、2D-then-3D各配RPF/CMNet；换生成器或装配器不等于加入几何修复。原系统用GPT-6 Astra，开发50对与测试分开。本文没有端到端学习loss，本地也没有运行其模型或付费请求。图3位于p6，是6对定性例，不是全样本统计。

<a id="page-7"></a>

## p7

<a id="S015"></a>

### 主结果：形状与功能分别看

**Source:** p.7 S015；HTML blocks B072, B075, B078

**English paraphrase:** On the reported benchmark, the full pipeline improves both shape scores and assembly success. The gain over a 2D-then-3D control shows that plausible geometry plus pose prediction is insufficient under the given setup.

**中文:** 【作者报告，表1】2D-then-3D+RPF的CD-R22.82、F-R0.5531、IoU0.4340、Acc12%、IPR59%；完整方法17.84、0.5664、0.4628、59%、3%。这支持给定B下修复闭环有用，不支持“隐藏形状全真实”。图3/4可帮助定位错孔、漂浮和穿透，不能替代统计或严格因果拆分。

<a id="T001"></a>

### Table 1｜重建和装配主比较

**Placed near:** S015；**Source:** p.7, B072；裁剪坐标以PDF点为单位。

![Table 1: 重建和装配主比较](assets/T001.png)

**Caption paraphrase:** The table separates reconstruction from submitted-pose assembly quality.

**中文图注与阅读注释:** Acc/IPR用全100对，连续指标用共同完成子集；牢记分母差异。数值为作者报告，非本地结果。

<a id="page-8"></a>

## p8

<a id="S016"></a>

### 消融：低穿透为何不够

**Source:** p.8 S016；HTML blocks B076, B081

**English paraphrase:** The same-budget 30-pair ablation tests repair, primitive regularization, rollback, and library reuse. Removing rollback can preserve low overlap while losing correct seating and shape.

**中文:** 【作者报告，表2】完整Acc66.67%；无修复43.33%、无规整46.67%、无回退43.33%、无库53.33%。无回退仍只有3.33% IPR，却不能正确装配许多样本。这是对“无碰撞即可证明补全正确”的直接反例；完整与变体同30对同预算，比不同cohort耗时更适合因果解释。

<a id="T002"></a>

### Table 2｜同30对同预算消融

**Placed near:** S016；**Source:** p.8, B076；裁剪坐标以PDF点为单位。

![Table 2: 同30对同预算消融](assets/T002.png)

**Caption paraphrase:** Component removal changes fit, overlap, and reconstruction differently.

**中文图注与阅读注释:** 无回退低穿透但Acc仍低，适合反证单一碰撞评分。

<a id="S017"></a>

### 应用、结论与作者局限

**Source:** p.8 S017；HTML blocks B082, B085, B087, B089, B091

**English paraphrase:** The paper illustrates fracture restoration and fabrication. Its stated scope remains provided masks, synthetic evaluation, and rigid two-part fits with a complete counterpart; broader scenes and compliant assemblies remain future work.

**中文:** 【论文事实】破损区域可作未知mask，固定配件约束缺失结构；图5展示修复件和3D打印。作者明确局限是已给mask、合成评估、完整配件和双刚体。【解释】少量打印展示不是野外场景、自然物体、柔性件、多部件任务的大规模验证。

<a id="F005"></a>

### Fig. 5｜修复件和打印应用

**Placed near:** S017；**Source:** p.8, B082；裁剪坐标以PDF点为单位。

![Fig. 5: 修复件和打印应用](assets/F005.png)

**Caption paraphrase:** Printed examples illustrate restoration and physical fitting.

**中文图注与阅读注释:** 这是应用展示，不是大规模真实场景统计；橙色修复件与白色配件区分。

<a id="page-9"></a>

## p9

<a id="S018"></a>

### 参考文献 / References I

**Source:** p.9 S018；HTML blocks PDF bibliography

**English paraphrase:** The bibliography provides the method's cited context. Entries are retained in the source PDF rather than reproduced here; citation presence does not establish that a competing result has been independently verified.

**中文:** 【出处导航，p9–10】参考文献留在原PDF，不整段转载；本阅读器不逐条复述书目。正文的相关工作定位来自所读版本，未声称全部参考文献真实有效且已独立审计。经典背景不会占当天六篇名额。

<a id="page-10"></a>

## p10

<a id="S019"></a>

### 参考文献 / References II

**Source:** p.10 S019；HTML blocks PDF bibliography

**English paraphrase:** The remaining references can be checked on this source page. Claims in this reader are anchored to the present paper, not automatically to all works it cites.

**中文:** 【出处导航】需验证某个基线或骨干的具体机制时，应另读它的原文和实现；当前不把一次引用当作独立证据。没有将参考文献段落误判为新方法正文，也未缺失p10。

<a id="page-11"></a>

## p11

<a id="S020"></a>

### 附录A：数据分组与结构相关遮挡

**Source:** p.11 S020；HTML blocks B094, B096, B099

**English paraphrase:** The 100 pairs come from 48 test and 52 mix-test cases; a separate development set builds the library. Interface coverage is controlled at 20%, 65%, and 100%, with 40, 40, and 20 assigned pairs.

**中文:** 【论文事实】关节类型67刚性、21转动、8滑动、3圆柱、1平面。接口几何组57平面安装、10腔体插入、8非圆插口、3开放槽、3角座、2轴孔，17未分组。选择可见主体及接口的相机，单连通遮挡不沿接口轮廓描边。【解释】这是接口中心合成缺失，不能当作任意真实遮挡分布。图6/7在p11。

<a id="S021"></a>

### 附录B：推理与基线预算

**Source:** p.11 S021；HTML blocks B103, B105, B106, B107

**English paraphrase:** The controller shares a per-case request and token budget and restricts upstream recoveries. Baseline assemblers receive the same generated shape within each row; generation and placement settings are specified separately.

**中文:** 【论文事实，p11–12】150请求/例、行动间检查700万报告token阈值，最多3次上游恢复，同问题最多2次、回2D最多1次；种子42。基线同一行共享重建，RPF50 Euler步，CMNet使用作者所述预训练checkpoint；TRELLIS.2为512→1024级联。不能据此认定端到端算力与所有基线严格相同。

<a id="page-12"></a>

## p12

<a id="S022"></a>

### 附录A/C：全遮挡与成本

**Source:** p.12 S022；HTML blocks B100, B101, B108, B113

**English paraphrase:** Known mating geometry remains informative when the interface is fully occluded. Runtime averages compare separate assigned cohorts, whereas selected qualitative examples show individual reuse benefits.

**中文:** 【作者报告，表3】20对Full接口遮挡中Acc55%、IPR0，输入仍有B，不能改说纯图像恢复成功。【表5】完整21.34分钟/例、1.87M报告token；无库27.26分钟、1.79M，来自不同cohort，均含提早停止案例。图8补基线，图9给具体例；均值差不能当严格配对耗时因果效应。

<a id="T003"></a>

### Table 3｜按接口遮挡等级分解

**Placed near:** S022；**Source:** p.12, B100；裁剪坐标以PDF点为单位。

![Table 3: 按接口遮挡等级分解](assets/T003.png)

**Caption paraphrase:** Performance is reported separately for assigned occlusion groups.

**中文图注与阅读注释:** Full20对仍有固定B，55%Acc和0%IPR不能解释成纯单图的真实恢复。

<a id="page-13"></a>

## p13

<a id="S023"></a>

### 附录C：单代理比较的边界

**Source:** p.13 S023；HTML blocks B110, B112, B116

**English paraphrase:** The standalone agent receives the same image and mate but different tools and compute. It solves fewer of the 30 cases, yet the comparison does not isolate the causal effect of agent count.

**中文:** 【作者报告，表6 p14，解释p13】完整20/30，独立单代理12/30。单代理至多12轮、每轮6000输出token，未给完整候选/历史/库；原文明说工具与算力不匹配。因此只能比较这两条端到端系统，不能说“多代理本身提高26.7个百分点”。

<a id="T005"></a>

### Table 5｜不同cohort的平均成本

**Placed near:** S023；**Source:** p.13, B110；裁剪坐标以PDF点为单位。

![Table 5: 不同cohort的平均成本](assets/T005.png)

**Caption paraphrase:** Average runtime and reported tokens include early-stopped cases.

**中文图注与阅读注释:** 两组各30例但不同cohort，不能把均值差当配对加速效应。

<a id="S024"></a>

### 附录D：可量测的局部修复

**Source:** p.13 S024；HTML blocks B119, B120, B121, B122

**English paraphrase:** Examples separately add a rib, enlarge a bore, and move bores. Before-and-after depth coloring identifies altered surfaces rather than interpenetration.

**中文:** 【作者实例，图11 p14】5mm宽肋使中点内半径22.29→7.00mm；z=-1.3mm切片的孔x跨度2.14→4.50mm；一孔中心偏移1.025→0.002mm。橙色是可见表面深度变化超过0.05mm，不能误读成穿透。【解释】这些量是局部编辑证据，不是所有未知表面恢复率。

<a id="page-14"></a>

## p14

<a id="S025"></a>

### 附录C/D：比较和修复可视化

**Source:** p.14 S025；HTML blocks B111, B114, B115

**English paraphrase:** The supplement pairs an isolated-agent comparison with concrete edit visualizations. These figures make the operations inspectable but retain the evaluation and budget limits of their associated experiments.

**中文:** 【图表导航】表6和图10展示系统比较；图11展示create/reshape/reposition。图中局部改动应与Ω、可见保持、整体形状同时读，不能只看最终两件贴在一起。本阅读器保留图11裁剪，并将全部其他图表列入出处覆盖清单。

<a id="F011"></a>

### Fig. 11｜创建、改形与移位

**Placed near:** S025；**Source:** p.14, B115；裁剪坐标以PDF点为单位。

![Fig. 11: 创建、改形与移位](assets/F011.png)

**Caption paraphrase:** Localized operations modify measurable interface geometry.

**中文图注与阅读注释:** 橙色标可见深度改变，不是碰撞；应同时检查已观测面有没有被改坏。

<a id="page-15"></a>

## p15

<a id="S026"></a>

### 附录E：方向与就位失败

**Source:** p.15 S026；HTML blocks B118, B124, B125

**English paraphrase:** A visually reviewed output can use the wrong mating end or flatten depth and seat on the wrong side. Small overlap can evade inspection; single-view evidence also leaves orientation ambiguous.

**中文:** 【论文事实，图12与附录E p14–15】一个例子轴向和配合端错，另一个目标过平、放在配件另一侧，IVR0.1444%的浅重叠漏过视觉评审。【解释】第一类是对应/不可观测多解，第二类是上游表示塌陷叠加审核盲区；应分别做反事实诊断，不能统称遮挡难。

<a id="S027"></a>

### 附录F：替换代理骨干

**Source:** p.15 S027；HTML blocks B127, B129, B130, B131

**English paraphrase:** An alternative backbone uses the same geometry tools and 502-skill frozen library. The ten selected pairs come from the reference system's successes, so retained accuracy is conditional on that cohort.

**中文:** 【作者报告，表7】4 Low/4 Medium/2 Full，两骨干均100% Acc，IPR10%、IVR≤0.0054%。样本来自参考管线成功集，不能外推成全测试100%或普适骨干鲁棒。Gemini自行生成几何/T、不看原预测；本次没有运行任何骨干。

<a id="T007"></a>

### Table 7｜成功集中的骨干替换

**Placed near:** S027；**Source:** p.15, B127；裁剪坐标以PDF点为单位。

![Table 7: 成功集中的骨干替换](assets/T007.png)

**Caption paraphrase:** Both backbones are evaluated on a small success-selected cohort.

**中文图注与阅读注释:** 10对来自原管线成功集，不能当全基准的鲁棒性保证。

<a id="page-16"></a>

## p16

<a id="S028"></a>

### 附录F：定性结果与未解决问题

**Source:** p.16 S028；HTML blocks B128

**English paraphrase:** Matched views show successful assemblies from both backbones. The examples leave unresolved unknown counterpart identity, scale error, perceptual masks, real occlusion, and geometry away from contact.

**中文:** 【图13】同视角/尺度/裁剪方便比较成功例。【我们的推断】错配件会产生很强的错误约束；接口相同而背面不同的物体都能试装，非接触区仍不可辨识。真正值得迁移的是可反证约束与局部更新，不是把功能兼容改写为实例真形状恢复。

## 全部图表的覆盖与未复制项

复制关键图2/5/11及表1/2/3/5/7作讨论，其余不重复出版；以下每项均给原PDF页码，未复制不等于原图不存在。

| 原图表 | 页码 | 作用与限制 |
| --- | --- | --- |
| Fig.1 | 1 | 任务与多个装配展示；没有建立自然场景统计 |
| Fig.2 | 4 | 本伴读F002：生成/修复/回退 |
| Fig.3 | 6 | 六对基线定性比较；不是全100对 |
| Fig.4 | 7 | 四对消融图，对应表2 |
| Fig.5 | 8 | 本伴读F005：打印和破损修复 |
| Fig.6–7 | 11 | 接口类型、固定视角遮挡等级 |
| Fig.8 | 12 | 补充基线；无穿透也可能装错 |
| Fig.9 | 13 | 有/无库个例，不是配对全cohort计时 |
| Fig.10–11 | 14 | 单代理对比与本伴读F011局部修复 |
| Fig.12 | 15 | 方向和就位失败；视觉验收会漏错 |
| Fig.13 | 16 | 骨干成功例；不能外推全基准 |
| Table1–2 | 7–8 | 本伴读T001/T002 |
| Table3 | 12 | 本伴读T003：40/40/20遮挡组 |
| Table4–5 | 13 | 六种管线配置；T005成本不同cohort |
| Table6 | 14 | 工具/算力不匹配的系统比较 |
| Table7 | 15 | 本伴读T007：10对成功集条件结果 |

## 术语表：直觉、根因、作用和失败

| Term | 中文解释 |
| --- | --- |
| mating constraint（配合约束） | 不是物体看起来挨着，而是固定两实体接口的尺寸/形状/姿态兼容；根因是图像不提供隐藏接口量测。作用于θ(B)、编辑和试装，删掉退化为通用先验；错B/公差/材质时最易强迫假形状。 |
| watertight solid（封闭实体） | 网格能界定内外体积，使布尔并差有意义；解决破洞/多壳使体积运算失效。用于修复表示和体积指标，删掉可能布尔失败；薄壁、真实开口被错误封口或体素化时失败。 |
| Ω局部不变约束 | 把允许动的区域与冻结几何分开，防止为接口拟合全局篡改；它作用于程序验收而非学习loss。删掉会以改主体换配合；Ω本身划错或含可见面时仍损伤证据。 |
| residual free subgroup（剩余自由群） | 对齐孔轴后仍可绕轴转，说明几何约束尚不唯一；作用于位姿搜索，删掉可能随意选姿；轴对称和端点不可见时无法从同证据辨识真姿态。 |
| rollback（上游回退） | 不是不断重试同一局部编辑，而是发现错误由2D或3D阶段产生后重新生成相关中间结果；作用于推理路径。删掉会在坏壳上补孔；错误诊断/预算不足时回退也可能重复同偏差。 |
| IPR与CD-R/CD-A | IPR计超过体积阈值的穿透案例，CD-R先对齐看形状，CD-A在预测装配姿态同时看形状/位姿；解决不同失败被单个分数掩盖。删分项难定位；不穿透却未接合、ICP掩姿态误差、共同完成子集选择偏差是盲区。 |

## 与你的任务的直接联系

【论文事实】本文直接处理完整三维amodal中的隐藏接口，输入比单图自然物体多一个完整准确配件。对二维完整mask/隐藏纹理主要提供上游修正思路，对可见三维重建主要提供保持观测面和定位错误的流程；最直接相关的是完整三维补全的可检验局部。

【迁移推断，未运行】把已知B替换为可靠深度/后续显露视角：生成多个完整形状候选→明确surface/free-space/unknown→对违反独立观测的候选局部修复或淘汰→回查2D/3D/配准错误。未被新证据触达的背面仍保留多解。不能用语言先验或无穿透替代真实观测。

【最强反例】同可见面、同接口但背面加强筋不同，两者都能试装；功能兼容不能决定哪一个是真实隐藏形状。错配件还可能逼出准确但错误的孔径。建议先做固定候选、同预算的独立观测约束消融，再决定是否引入整套代理系统。

## 深层诊断卡

| 字段 | 诊断 |
| --- | --- |
| 表面症状 | 补全外观合理但孔/槽不配合；低穿透仍可能装错方向或座面。 |
| 第一层根因 | 生成几何与固定配件尺寸/位置不相容，或上游深度/拓扑已坏。 |
| 第二层根因 | 隐藏不可观测、多解，通用生成目标不保证精密功能，位姿变换不能改变形状。 |
| 方法作用点 | B量测→接口诊断→Ω内程序修复/上游回退→试装，冻结模型外的推理闭环。 |
| 隐含前提 | B正确完整且同尺度，mask/相机可靠，局部对应覆盖真实接口，评审能发现关键错误。 |
| 失败触发器 | 错配件/尺度、公差或材质变化、对称多解、Ω误划、坏壳、浅穿透漏检、预算耗尽。 |
| 迁移必要条件 | 替代B的证据必须是可靠独立几何信息；保护可见/自由空间、保留未辨识多解并独立评估隐藏GT。 |
| 反证实验 | 同接口异背面、错B/尺度与错误源干预；匹配预算比较直接/改造/去关键机制，分别测真实隐藏形状与兼容性。 |
| 证据边界 | 16页全文/公式/表格已核；100对合成CAD和给定完整B；连续指标共同完成子集，消融30对，骨干10对成功集；未本地运行，普通自然场景迁移及18idea均为假设。 |
