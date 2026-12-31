"""Build the source-grounded SLALOM teaching companion and full research essay."""
from __future__ import annotations
import importlib.util
import json
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('reader30', HERE / 'publish_dec30.py')
previous = importlib.util.module_from_spec(spec)
spec.loader.exec_module(previous)
ROOT, DATE, BASE = previous.ROOT, '2026-12-31', 'docs/md/longform/2026-12'
WORK = ROOT / ('.work-' + DATE)
RD = ROOT / BASE / 'slalom-reader'
pair, equation = previous.pair, previous.equation
BLOCKS, EQUATIONS = previous.BLOCKS, previous.EQUATIONS
core, shell = previous.core, previous.shell


def make_reader():
    t = '''<a id="guide-start"></a>

# SLALOM：绕回房间再看见同一把椅子，怎样同时修正相机和物体地图？

2026-12-31精读 · 中文先行教学伴读 / English explanatory companion

**论文：** SLALOM: Streaming Localization And Long-term Object Mapping from Video。Tom Fischer、Xiaojie Zhang、Lukas Rosenberger Schmid、Wolfram Burgard、Cordelia Schmid。原始出处arXiv:2612.42257，**首发2026-12-25 16:21:16 UTC**；读v1，16页含参考文献和附录。当前核到预印本，正式会刊及出版月份未核实；首发月份与阅读月份均为2026-12，不拿会刊年份代替首发。

**与你任务的联系先说清：** 本文直接做RGB视频的**相机定位与持久三维amodal包围盒地图**。它把部分看见的椅子推断成完整外接盒，并在离开视野后保留身份，再次出现时用该物体约束旧相机和新相机。它**不输出完整mesh、隐藏表面、纹理或精细二维完整mask**。对可见三维重建，最值得借的是“相机与对象共同校正、长时身份、别重复计入重叠窗口”；对完整三维amodal，它可做实例坐标/尺度和证据管理前端，不能用一个盒替代真实椅背和后腿。对二维amodal，盒投影最多提供粗范围，椅腿间的空隙不会自动出现。

**贯穿教学输入：** 手持相机在静态房间拍摄。第1–4个采样帧看到桌子后的一把椅子；继续走动后它离开视野；第100帧绕回，从另一侧看见椅子，旁边还挨着同款椅子。希望地图保留同一个实体，不把重现误建为第二把椅子，也不把邻椅拉进旧位置。所有小坐标、残差和遮挡情境均为教学假设，不是作者新增实验。

**来源与写法：** 16页PDF均可提取文字并已渲染，官方HTML恢复双栏顺序和数学源式；关键p3–5、7–8、12–16按PDF图像互核。中文与英文是逐段语义对应的独立释义，额外中文教学分析另列，非原文全文翻译。原论文CC BY 4.0，图摘录保留作者/页码，注明裁剪与栅格化；不重刊参考文献及全部定性图集。官方项目/摘要未核到本方法实现或权重入口，不能把VGGT或GTSAM开源说成本方法代码公开。无模型、GPU或目标迁移运行；所有后续实验与ideas均未运行。

## 1. 摘要与引言：为什么有点云还需要持久物体？
'''
    t += pair(1, 'Abstract; §1 pp.1–2',
        'SLALOM从短RGB窗口共同预测相机运动、完整三维定向包围盒和语义embedding，再把局部检测放入长期物体地图。重见的同一物体通过增量相机–对象因子图连接相隔很远的时刻，让相机与物体几何互相校正。系统推理不接收外部相机位姿或深度。',
        'SLALOM jointly predicts camera motion, amodal oriented 3D cuboids, and semantic embeddings from short RGB windows, then integrates detections into a persistent object map. Reobserved objects connect distant times through an incremental camera–object factor graph, allowing camera and object geometry to refine each other. Inference takes no externally supplied poses or depth.',
        '表面症状是绕回原处却出现两把同一椅子的盒，或者相机走出一个闭合不了的圈。第一层为什么：短窗只有局部几何，跨窗位姿有漂移，物体未被认作同一实体。第二层为什么：局部预测缺少跨长时间共享状态；同一物体的相对测量没有成为约束两段轨迹的共同变量。建立持久对象能约束漂移，但若把两把邻椅认成同一个，错误约束也会反过来拉坏相机。')
    t += pair(2, '§1–2 pp.2–3',
        '相关路线分别擅长SLAM轨迹、前馈稠密几何、多视图检测或依赖已知相机的物体融合。本文继承物体SLAM与多视图几何先验，将无外部位姿的局部检测、长期身份和联合优化接成在线系统。VGGT-Det、Rooms from Motion、DetAny4D等是近邻，本文强调流式持久地图而不是把既有因子图或transformer本身当新发明。',
        'Related lines separately target SLAM trajectories, feed-forward dense geometry, multiview detection, or object fusion with known cameras. This work combines object-SLAM principles and multiview geometric priors into online pose-free local detection, long-term identities, and joint optimization. VGGT-Det, Rooms from Motion, and DetAny4D are close neighbors; the distinction is persistent streaming mapping, not the invention of factor graphs or transformers.',
        '反向重建设计路径是我们的解释：先让同一网络把相机与盒放在相容局部坐标；再问哪些检测是同一实体；最后用同一实体的跨时刻一致性回改相机。核心直觉三句：物体离开画面不等于不存在；同一物体可成为长程几何锚点；只有身份正确，锚点才是帮助而非破坏。与“补一个更好看的背面”是不同问题，本文先解决对象状态是否持续且坐标一致。')
    t += '''## 2. 总图：一把椅子走过哪些表示？

<a id="F001"></a>

![Figure 2，PDF第3页：局部预测、长期关联和联合优化三段流程](assets/pipeline.png)

**图注中文独立释义：** 左边短RGB窗口预测相机、amodal盒和语义；中间匹配旧地标、建立新地标、保留暂未观测者；右边将相机里程计与对象观测组成因子图，优化结果返回后续关联。

**English paraphrase of figure caption:** Short RGB windows predict cameras, amodal cuboids, and semantics; detections match old landmarks, initialize new ones, or leave unobserved landmarks intact. Camera odometry and object observations form a factor graph whose refined estimates feed subsequent association.

<a id="T001"></a>

| 椅子经过的步骤 | 输入证据→中间表示 | 输出/约束来自哪里 | 错误怎样传递 |
|---|---|---|---|
| 局部窗口 | 4个RGB→共享多视图token | 相对相机、每视图100个查询的盒/存在/语义 | 训练域外尺度错，盒和相机可能一起错 |
| 放进世界坐标 | 相机坐标盒+预测相机→世界盒 | 不是额外深度测量，只是坐标变换 | 错相机把原本正确的局部椅子放偏 |
| 关联身份 | 世界中心距离+语义相似→一对一匹配 | 距离和语义阈值先筛，再Hungarian | 同款邻椅可能换身份；没匹配新建重复 |
| 保存/重见 | 盒、平均语义、全部历史→持久地标 | 未看见保留，重见添加同一变量约束 | 静态假设错时，移动椅子变成假闭环 |
| 联合优化 | 相对相机因子+对象角点因子 | iSAM2同时改相机和对象 | 无robust kernel，坏对应可能牵动全图 |
| 输出筛选 | 优化盒与全部旧观测比较 | IoU≥0.25、至少3个不同帧支持 | 多次同源错观测也能过关，支持数非概率 |

'''
    t += pair(3, 'Figure 2; §3.1 pp.3–4',
        '图中紫色左栏是局部多视图预测，绿色中栏做几何加语义匹配，红色右栏执行增量优化。灰色盒表示保留但当前未观测，蓝色为新建，绿色为匹配更新；右侧实线对象连接跨时刻相机，点线为相机里程计，底部箭头把改好的地图和轨迹送回下一窗口。深度头只作为训练辅助。',
        'The purple left panel predicts locally, the green middle panel matches geometry and semantics, and the red right panel optimizes incrementally. Gray cuboids are retained but unobserved, blue cuboids are new, and green cuboids are updated matches. Object edges link distant cameras, dotted edges denote odometry, and the lower feedback reuses refined maps and poses. The depth head is auxiliary during training.',
        '按图从左读到右，不把颜色当置信度热图。椅子消失期间，灰盒是状态保留，非灰色区域被实际看见。图中没有完整shape decoder，也没有用独立传感器验证隐藏后腿的回路。闭环箭头说明结果会影响后续输入资格，因此错误身份不只错一个盒，还可能改变下一轮世界坐标和匹配。')
    t += '## 3. 局部预测：为什么要同时估计相机与amodal盒？\n'
    t += pair(4, '§3.2; Appendix A p.12',
        '骨干为1B参数VGGT-Ω。图像编码器冻结，多视图aggregator、相机/深度头微调，检测器联合训练。检测器取第4/11/17/23层2048维token投影到256维，经两阶段deformable结构和6层decoder，每视图预测100个查询。窗口默认4帧，学习共享跨视图表示，而非逐帧盒事后拼接。',
        'The backbone is 1B-parameter VGGT-Ω. Its image encoder is frozen, while the multiview aggregator and camera/depth heads are adapted with the detector. Tokens from layers 4/11/17/23 are projected from 2048 to 256 dimensions for a two-stage deformable detector with six decoder layers and 100 queries per view. Four-frame windows provide shared cross-view features rather than merely fusing independent boxes.',
        'deformable attention的直觉是在预测参考位置周围取少量相关特征，减轻密集注意的计算；它不意味着自动知道物体后面。中心直接回归，尺寸用log，旋转用连续6D表示，每层旋转更新限每轴π/4。4帧可让椅背随视角变化提供约束，但共同模型的尺度先验也会造成相关误差。删跨视图信息不只是少几帧，还改变表示和可观测基线，需固定参数/训练预算才可归因。')
    t += equation(4, 'Eq.(1)', r'\begin{aligned}\mathcal D_{k\mid t}&=\{(B^C_{ki},o_{ki},s_{ki})\}_{i=1}^{N_{k\mid t}},\\B^C_{ki}&=(c^C_{ki},d_{ki},R^C_{ki}).\end{aligned}',
        r'源式(1)定义每视图检测集，第二行展开紧邻原文的盒定义，不是新增loss。$k$为窗口内相机，$i$为检测，$c^C\in\mathbb R^3$是中心，$d\in\mathbb R_+^3$是三边长，$R^C\in SO(3)$是朝向；$o$是objectness，$s$是语义embedding。相机头$T_{tk}$把相机$k$坐标变到本窗口最后相机$t$。**教学例：** 椅子的$c^C=(0.2,0,2)$米、$d=(0.6,0.6,1)$米只是完整外接盒；盒内部既有椅子也有腿间空气，不能当实心几何或深度。')
    t += pair(4, '§3.2 geometric supervision; Table 4 p.7',
        '训练时以objectness和三维几何做Hungarian预测/真值分配，监督完整中心、尺寸、朝向及投影二维框。相同空间盒存在24种保向轴重排参数化，匹配和几何损失处理这些等价表示。amodal监督让不同视角预测同一完整空间范围；改用truncated盒会降低映射结果。',
        'Training assigns predictions to ground truth through objectness and 3D geometry, supervising complete centers, dimensions, orientations, and projected 2D boxes. Matching and geometric losses account for 24 orientation-preserving axis reparameterizations of the same spatial cuboid. Amodal targets encourage a stable full extent across views; truncated-box supervision degrades mapping results.',
        '为什么完整盒有用：只见椅背时的可见盒中心偏向椅背，露出椅腿后中心又移，第一层是中心随可见片变化，第二层是监督对象变成“当时看见的碎片”而非同一实体。完整盒监督把变量定义对齐。注意24种只是坐标轴符号/尺寸排列后的同一盒，**不是椅子物理上有24重对称**，更不能据此镜像生成后腿。')
    t += '## 4. 训练信号：metric尺度、类别语义从哪里来？\n'
    t += equation(4, 'Eq.(2)', r'\begin{aligned}\mathcal L&=\lambda_{\rm det}\mathcal L_{\rm det}+\lambda_{\rm cam}\mathcal L_{\rm cam}\\&\quad+\lambda_{\rm depth}\mathcal L_{\rm depth}.\end{aligned}',
        r'这是**训练loss**。检测包含几何、objectness、二维框、语义；相机和深度沿用VGGT-Ω目标。深度是训练辅助，不是测试输入，也不是因子图实测深度。源文给检测内部权重，未在此完整展开两个骨干loss，不臆造缺失公式/顶层权重。训练所有metric量除以固定$\rho=1.7$米再在推理还原；固定归一化不是每窗口用GT拟合尺度，也不使单目尺度成为可观测真值。')
    t += pair(12, 'Appendix A architecture/data/losses p.12',
        '训练使用CA-1M的3118个训练场景、512×512图像、窗口间隔随机1–5帧，并做光度增强及同步更新内参的主点缩放裁剪。完整模型训练100k步、4张H100、有效batch48，约两天；消融为50k步、2张H100、batch24。检测器/骨干初始学习率分别1e-4/1e-5，AdamW与cosine下降到十分之一。',
        'Training uses 3,118 CA-1M scenes, 512×512 images, random gaps of one to five frames, photometric augmentation, and principal-point zoom crops with updated intrinsics. The full model takes 100k iterations on four H100s with effective batch 48, roughly two days. Ablations use 50k iterations, two H100s, and batch 24. AdamW starts at 1e-4/1e-5 for detector/backbone and decays to one tenth.',
        '检测内部权重按源为objectness5、center7.5、log-size2、rotation0.5、cosine0.25、InfoNCE0.1、2D L1 2、GIoU1，窗口各视图平均。不能仅因中心权重7.5就推断其真实梯度最大。更不能把50k消融表和100k主表的绝对值当同一训练预算。本文在线的是推理，非每新场景再训练这个1B模型。')
    t += pair(12, 'Appendix A semantic targets; §3.2 p.4',
        '类别名称经SigLIP2文本编码，减去训练类别embedding均值再归一化，作为cosine和InfoNCE监督；温度0.07。505333个标注对象中211713个泛称object，不施加语义监督，293620个即58.1%有该监督。推理直接预测embedding，无需额外图像编码器或文本提示。',
        'SigLIP2 encodes category names, which are mean-centered and renormalized for cosine and InfoNCE supervision at temperature 0.07. Of 505,333 annotated objects, 211,713 with the generic label object receive no semantic supervision, leaving 293,620 or 58.1% supervised. Inference predicts embeddings directly without an extra image encoder or text prompts.',
        '两层根因：同款邻椅的语义很像，第一层是embedding不能区分身份，第二层是类别监督只要求chair靠近chair，并没要求椅A远离椅B；去均值只缓解共享方向，不会凭空补实例监督。因果链：类别词+图像→中心化语义空间→类别对齐loss→关联过滤异类→减少错合；失效触发器是同类近邻、错误标签和缺语义监督对象。删语义门控原文有消融，但加实例监督的收益仍是我们的研究假设。')
    t += '## 5. 世界坐标与持久身份：不在画面也保留，但别算两遍\n'
    t += equation(4, 'Eq.(3)', r'\mathcal M_t=\{(B^W_j,\bar s_j,\mathcal H_j)\}_{j=1}^{K_t}.',
        r'这是地图的状态定义，非loss。$j$是持久地标，$B^W_j$是世界坐标完整盒，$\bar s_j$是历史语义均值，$\mathcal H_j$是观测历史。$T_k$是camera-to-world，故本地盒用$T_k\cdot B^C$进世界，优化预测观测用$T_k^{-1}\cdot B^W$回相机。**教学例：** 暂设相机只有$x$向1米平移，椅中心$(0.2,0,2)$变为$(1.2,0,2)$米；误把逆变换用于前向会变$(-0.8,0,2)$，即使局部检测完全对也放错2米。')
    t += pair(4, '§3.3 pp.4–5; Appendix B pp.12–13',
        '初始4帧窗口贡献所有视图的检测，以后每次默认前进一帧，只把最新视图加入地图一次。窗口重叠用于几何上下文，不可反复把相同帧当新检测；未观测地标继续保留。新地标在与旧盒IoU>0.25且语义cosine≥0.8时合并，保留较旧身份且每帧最多一条观测。',
        'The initial four-frame window contributes all its views, while each subsequent one-frame advance integrates only the newest view. Overlap supplies geometric context rather than repeated independent detections. Unobserved landmarks persist. A new landmark merges with an old one when cuboid IoU is above 0.25 and semantic cosine is at least 0.8, retaining the older identity and at most one observation per frame.',
        '例如[1,2,3,4]已接入4次观测，下一窗口[2,3,4,5]只增加第5帧，不会变成8次。第一层根因是重叠重复计数，第二层是把相关证据误当独立来源；“每帧一次”只去掉精确重复，不消除相邻帧共享像素和模型先验的相关性。合并阈值比普通关联更严，仍不能保证两把同款邻椅不会误合并。')
    t += '## 6. 关联的精确规则：先可匹配，再一对一指派\n'
    t += equation(4, 'Eq.(4)', r'\begin{aligned}D_{ij}&=\|c^W_i-c^W_j\|_2\leq\tau_c,\\\operatorname{sim}(s_i,\bar s_j)&\geq\tau_s,\\\tau_c&=0.5\ {\rm m},\qquad\tau_s=0.5.\end{aligned}',
        r'这是**推理关联门槛**。源式(4)给两条件，$D$定义及数值来自相邻正文/Appendix B。两者同时成立才是合法边；Hungarian**先最大化合法匹配数，再最小化总中心距离**，不是随意把距离与cosine加权求和。**教学例：** 检测A到旧椅1为0.2m/0.7，到旧椅2为0.3m/0.8，均可；检测B只到椅1合法，则一对一会把B给1、A给2，不能A先贪心占1再让B新建。若椅2实际是同款他物，组合可行也不等身份真实。')
    t += pair(4, '§3.3; Appendix B pp.12–13',
        '匹配上的观测更新原地标和历史，没匹配上的检测初始化新地标，后续再检验合并。关联使用当前优化后的地图/相机，语义为全部历史embedding的running mean。几何提供位置约束，类别语义排除部分不相容物体，但系统未显式给出实例级身份概率。',
        'Matched observations update existing landmarks and histories; unmatched detections initialize landmarks that are subsequently checked for merging. Association reuses refined maps and poses, with semantics averaged over the complete history. Geometry constrains location and category semantics reject some incompatible objects, but the system does not explicitly supply instance-identity probabilities.',
        '椅A离开后椅B挪到A原地时，中心很近且都像chair，两门槛都会通过；running mean还可能逐渐把B写进A。根因不是“遮挡难”四个字，而是身份不可由类别+接近唯一确定，静态假设也被破坏。因果链：RGB/旧地图→门控二部图→一对一分配→持久地标和远程因子→轨迹约束；失效一旦发生，会沿优化反馈扩大，不是只影响标签。')
    t += '## 7. 因子图：同时移动相机和盒，到底在最小化什么？\n'
    t += equation(5, 'Eq.(5)', r'\begin{aligned}\min_{\mathcal P_t,\mathcal B_t}\;&\sum_{(a,b)\in\mathcal E_t^{\rm cam}}\|\operatorname{Log}(T_{ab}^{-1}T_a^{-1}T_b)\|^2_{\Sigma^{\rm cam}_{ab}}\\&+\frac18\sum_{(k,i,j)\in\mathcal K_t}\min_{\pi\in\Pi}\|\mathcal C(T_k^{-1}\cdot B^W_j)\\&\hspace{42mm}-\mathcal C_\pi(B^C_{ki})\|^2_{\Sigma_{\rm box}}.\end{aligned}',
        r'这是**测试时增量几何优化**，不是Eq2训练loss；为手机分行，括号/求和范围不变。$\mathcal P_t$为全局相机，$\mathcal B_t$为全局盒；$T_{ab}$测量把$b$到$a$，预测$T_a^{-1}T_b$，两者相除后的Log给6D位姿残差。对象项先把世界盒变回相机$k$，$\mathcal C$堆8角点的24个坐标，$\pi\in\Pi$选24个等价轴参数化中的最小残差。$\|r\|_\Sigma^2=r^\top\Sigma^{-1}r$，小方差表示高权重；$1/8$归一化角点项，不表示8个独立传感器。')
    t += pair(5, '§3.4; Appendix B p.13',
        '相机因子连接每窗口最新帧和上下文帧，重见物体的观测则共享同一个全局盒变量，形成跨长时间约束。系统用GTSAM的iSAM2增量求解，固定第一相机消除整体坐标自由度，每帧一次更新，不做最终batch refinement；盒的对称参数化在每次线性化重新选择。',
        'Camera factors connect each newest frame to its context views, while reobserved objects share one global cuboid variable and thus provide long-range constraints. GTSAM iSAM2 solves incrementally with the first camera fixed, one update per frame, and no final batch refinement. Equivalent cuboid parameterizations are reconsidered at each linearization.',
        '**教学手算：** 假设24个角点坐标每个相差0.1m，源对象σ=0.5m，平方加权和是24×(0.1/0.5)²=0.96，乘1/8得0.12。优化可移盒中心、尺寸、朝向，也能改相机，以同时减小两类残差；不是“把盒完全相信再改相机”。若一个同类错关联带来系统性0.5m偏差，Gaussian平方项会施加强拉力，优化收敛也不等身份变真。删对象因子退化为相机约束；删相机因子会缺局部运动锚。源无robust kernel及尺寸先验，不擅加鲁棒机制替原文圆场。')
    t += '## 8. 相关性与噪声：为什么看见很多次还不等很可信？\n'
    t += equation(13, 'Eq.(6)', r'\begin{aligned}\Sigma^{\rm cam}_{tk}&=(w-1)(t-k)^2\\&\quad\cdot\operatorname{diag}(\sigma_R^2 I_3,\sigma_p^2 I_3),\\\sigma_R&=0.005\ {\rm rad},\qquad\sigma_p=0.02\ {\rm m}.\end{aligned}',
        r'附录源式(6)，用于推理因子权重。$w=4$时，相邻帧平移方差$3\times0.02^2=0.0012\,\mathrm m^2$，标准差约0.0346m；同样0.1m单坐标残差贡献约8.33。间隔3时方差变0.0108，贡献约0.926，权重是间隔1的1/9。$(w-1)$减弱重叠预测的相关影响，$(t-k)^2$减弱长间隔测量，不是学出的置信概率。若真误差随场景/速度异方差，固定经验权重仍可错配。')
    t += pair(13, 'Appendix B representative observations/factor graph',
        '相近视角连续帧按相对组首相机距离0.2m内、旋转10°内分成非重叠组，只把离组中位盒最近的观测放进因子图；所有历史仍用于语义和支持统计。对象协方差为0.5²I24，尺寸参数逐元素max(|δ|,ε)确保正值；所有因子使用Gaussian，没有robust kernel和尺寸先验。',
        'Consecutive views within 0.2 m and 10° of the first camera of a nonoverlapping group share one representative observation, chosen closest to the median cuboid. All history remains available for semantics and support. Object covariance is 0.5²I24, positive dimensions use elementwise max(|δ|,ε), and every factor is Gaussian without robust kernels or dimension priors.',
        '代表观测解决计算冗余，经验协方差缓和重复权重，但二者不证明统计独立。原地轻抖相机看同一张错误椅背100帧，语义均值和支持数都可能更加稳定地错。第一层是重复误差，第二层是证据相关结构未被完整建模；删相近视角分组主要加计算/相关约束，不能笼统称“加入更多证据”。')
    t += pair(5, '§3.4 geometric support filtering p.5',
        '优化后，将每地标与它全部关联的旧观测比较；与优化盒定向三维IoU≥0.25的观测才算几何支持。至少3个不同帧有支持才输出，排名按支持观测数，而不是全部观测数或网络objectness。因子图只用代表帧，输出支持却用全部历史，两处集合不同。',
        'After optimization, each landmark is compared with every associated observation. An observation supports it when oriented 3D IoU with the refined cuboid is at least 0.25. Output requires support from three distinct frames and is ranked by supporting observations rather than total observation count or network objectness. Optimization representatives and full-history support are different sets.',
        '**教学例：** 某地标10帧被指派，其中3帧IoU≥0.25，支持分为3，刚好可输出；另7帧即使objectness很高也不加支持。3帧都来自同一错误尺度不代表有3个独立真测量，分数3不是“75%可靠”。支持过滤是紧凑地图的取舍，源消融保留all tracks反而AP/AR略升，因此不能说删过滤必然降低AP。')
    t += '''## 9. 主实验：它赢了什么，又没有赢什么？

<a id="T002"></a>

| 论文实验问题 | 数据/输入与评价 | 它实际回答的范围 |
|---|---|---|
| 无外部相机能否建对象地图 | CA-1M每5帧、ScanNet200 val每25帧；主结果只SE(3)对齐 | 保留预测尺度的盒级检测，不是完整表面精度 |
| 定位能否兼顾 | ScanNetV2 100个test场景、均每5帧 | Sim(3)去全局尺度与SE(3)保尺度分开 |
| 哪些模块必要 | 推理消融、50k训练消融 | 固定tracks与不同训练预算须分别解释 |
| 缺什么造成误差 | matched detection替GT量后重跑 | oracle诊断，不是可部署模块或完整因果分解 |

'''
    t += pair(5, '§4.1; Appendix C pp.5–6,13',
        'CA-1M评定向盒IoU；ScanNet200把预测改成enclosing AABB，GT是实例点的轴对齐外接盒，且不筛类别。主地图结果用相机中心估计尺度固定为1的SE(3)对齐后评价。window Sim(3)另外利用GT相机和逐窗尺度拟合，并重跑关联与对象优化，是诊断oracle。',
        'CA-1M uses oriented cuboid IoU. ScanNet200 converts predictions to enclosing AABBs and uses boxes of instance points without category filtering. Primary maps are evaluated after camera-center-based SE(3) alignment with scale fixed to one. The window Sim(3) diagnostic additionally uses ground-truth cameras, per-window scale fitting, and reruns association and object optimization.',
        'ScanNet实例点包围盒不等独立完整扫描真背面，AABB还忽略部分朝向误差；这些分数不能验证精细三维amodal。AP是按分数排序后的精确率–召回折中，AR是召回上限，两者都要看。源文明确100个定位test场景和3118训练场景，但未在本文同处给所有映射样本/实例分母及多seed区间；不补造显著性或样本量。')
    t += '''
<a id="T003"></a>

| 方法/额外输入 | CA AP15 | CA AP25 | CA AP50 | CA AR25 | ScanNet AP15 | ScanNet AP25 | ScanNet AP50 |
|---|---|---|---|---|---|---|---|
| MapDet3D RGB+GT poses | 16.5 | 10.6 | 1.4 | 50.8 | 27.6 | 22.7 | 6.2 |
| Boxer RGB+GT poses | 12.3 | 8.3 | 2.0 | 16.6 | 25.9 | 20.6 | 5.1 |
| SLALOM RGB-only主设置 | 20.7 | 14.2 | 3.5 | 24.0 | 30.1 | 20.2 | 2.6 |
| Boxer RGB-D+GT poses | 29.9 | 25.4 | 9.2 | 33.8 | 32.3 | 28.4 | 11.4 |
| SLALOM window Sim(3) oracle | 32.7 | 26.1 | 8.7 | 35.1 | 42.7 | 35.1 | 10.1 |

表中数值为Table 1选行，单位%，不是本地复跑。BoxFusion RGB-D另为CA AP25=21.6、ScanNet AP25=21.0，不是无相机基线。

'''
    t += pair(6, '§4.2; Table 1 p.5',
        'CA-1M上SLALOM AP25为14.2，比MapDet3D的10.6高3.6个百分点，但AR25为24.0，远低于50.8；原文解释对照发布约8倍盒。ScanNet AP15较高，却在AP25/AP50未超过两个pose-assisted RGB对照。oracle改善幅度显示相机/尺度仍是瓶颈，不是主设置已获得该结果。',
        'On CA-1M, SLALOM reaches 14.2 AP25 versus 10.6 for MapDet3D, a 3.6-point gain, but its 24.0 AR25 is far below 50.8; the paper notes roughly eight times more output boxes for the comparator. ScanNet AP15 is higher, whereas AP25/AP50 do not exceed the two pose-assisted RGB baselines. Oracle gains expose remaining camera/scale limitations rather than deployed performance.',
        '回答实验问题：少外部输入也能得到有竞争力、较紧凑的对象地图；**没有回答**“所有物体找得更全”“所有阈值更准”“隐藏形状真实恢复”。CA AP25的相对提升约34%，更易误导读者，优先写+3.6pp并并列召回损失。不同骨干、GT位姿、深度和输出数量都不同，不能把差异全部归因amodal盒或joint optimization。')
    t += '''## 10. 轨迹、语义与长时重见：分母和坐标对齐改变结论

<a id="F002"></a>

![Figure 4，PDF第8页：最大关联间隔与AP25/ATE](assets/association-gap.png)

**图注中文独立释义：** 横轴为同一物体允许的最大观测间隔；超出间隔就新建身份。红线AP25用左轴百分数，蓝线ATE用右轴厘米；Unrestricted是系统默认的不限间隔。

**English paraphrase of figure caption:** The horizontal axis limits the gap between associated observations of one object; longer gaps start new tracks. Red AP25 uses the left percentage axis, blue ATE the right centimeter axis, and unrestricted association is the default.

'''
    t += pair(8, 'Figure 4; §4.3–4.5 pp.6–8',
        '允许长时间重见时，CA AP25为14.2、metric ATE约8.7cm；限制30帧降至10.7并升至10.5cm，限制1帧AP25仅7.6，FPE从10.4升至16.1cm。这里改变的是跨长间隔共享对象身份，不是让transformer一次读取整个视频。',
        'With unrestricted reobservation, CA AP25 is 14.2 and metric ATE about 8.7 cm. A 30-frame cap gives 10.7 AP25 and 10.5 cm ATE; a one-frame cap gives 7.6 AP25 and raises FPE from 10.4 to 16.1 cm. The intervention changes shared object identities across gaps, not the transformer context to the entire video.',
        '读红线从左到右是增加，读蓝线是减少；双轴单位不同，曲线相交没有物理含义。支持“长程对象约束有帮助”，不能推出任意长遮挡都能重认正确。重见与相机漂移共同影响匹配，这是系统层证据；没有独立的隐藏形状测量。')
    t += '''
<a id="T004"></a>

| 定位/语义对照 | SLALOM | 关键参照与边界 |
|---|---|---|
| ScanNet100 Sim(3) ATE/FPE | 10.2/13.0cm | LingBot-Map 9.3/9.7，更低全局误差不是SLALOM |
| 相邻评估帧RPE translation/rotation | 1.68cm/0.51° | 表中最低相对误差，不等最低ATE |
| 保尺度SE(3) ATE/FPE | 16.9/17.9cm | 相比Sim(3)暴露尺度误差，不把两口径混用 |
| 单H100每处理帧吞吐 | 16.0FPS | 网络+mapping；图优化在单独CPU线程，不等任意设备实时 |
| ScanNet200 matched对象Top1/Top5 | 65.09/89.96% | 几何召回38.70%；只在已匹配对象上分类 |
| RGB-D Boxer matched Top1/Top5 | 63.35/89.78% | 几何召回60.86%；输入有深度与GT相机 |

语义Top1不是所有真实对象的识别率。若只找到了容易的大物体，matched accuracy可能升高而完整性变差；表5特意同时给AR，不能只拿65.09胜63.35宣称全场景语义更好。正文未给多种子/置信区间，不把小数点位数当统计可靠性。

## 11. 消融：删掉的到底是哪种能力？

<a id="T005"></a>

| CA-1M推理变体 / Table 3 | AP25差值pp | AR25差值pp | ATE差值cm | 实际变化与不能外推的部分 |
|---|---|---|---|---|
| Full绝对值 | 14.20 | 24.02 | 8.69 | 本行不是差值 |
| No refinement | −2.81 | −3.57 | +2.75 | 固定full tracks，非独立重新跟踪的无优化系统 |
| Camera-only | −1.68 | −2.34 | +0.98 | 盒固定在未优化估计，不是去掉对象检测 |
| Object-only | −2.67 | −4.50 | +2.75 | 相机固定，不能回改轨迹 |
| Center only | −0.36 | −0.58 | +0.12 | 仍优化中心，不是只用2D中心 |
| Center+size | −0.22 | −0.35 | +0.19 | 朝向不优化；额外角度作用较小但非零 |
| No semantic gating | −2.34 | −3.87 | +1.08 | 改关联资格，不是删全部语义学习 |
| All tracks | +0.72 | +3.28 | 0 | 保留更多对象，AP/AR都略升却地图更杂 |
| Count-based ranking | −3.52 | 0 | 0 | 换排序，召回不变；几何支持优于简单次数 |

'''
    t += pair(7, '§4.4 Table 3; Appendix C p.13',
        '为隔离refinement，论文保留full系统的track assignments，再比较链式相机/融合盒、camera-only、object-only和joint。No refinement实际AP25为11.39、ATE为11.44cm。保留all tracks增加AP/AR但更杂乱，作者保留过滤是偏好紧凑地图；几何支持排名的收益与删除地标的收益不是同一件事。',
        'To isolate refinement, the paper retains full-system track assignments before comparing chained cameras/fused cuboids, camera-only, object-only, and joint refinement. No refinement gives 11.39 AP25 and 11.44 cm ATE. Keeping all tracks raises AP and AR but clutters maps; compactness motivates filtering. Better geometric-support ranking and landmark removal are distinct effects.',
        '为什么固定tracks重要：联合优化会改变后续关联，若完整移除它再在线运行，身份路径也会变。现有设计有利于分析已给身份下的几何校正，不足以量化完整部署闭环总收益。center-only损失小，支持中心一致性是主要渠道之一；但不能推出尺寸/朝向在amodal形状中不重要，因为评价仅盒级且细IoU已低。')
    t += '''
<a id="T006"></a>

| 50k训练消融 / Table 4 | CA AP25变化pp | ScanNet AP25变化pp | 能解释什么 |
|---|---|---|---|
| Full绝对值 | 14.2 | 19.0 | 50k、batch24，不等100k主checkpoint |
| Frozen backbone | −9.9 | −9.8 | 多视图特征适配关键，不是图像encoder被解冻 |
| Truncated cuboids | −4.0 | −4.3 | 可见片段盒监督不利稳定实体中心 |
| Learned window scale | −0.7 | −1.0 | 在该训练预算下无收益，不是尺度已被解决 |
| No depth prediction | −0.2 | 0.0 | 辅助depth对该映射指标影响小，不等可见深度无价值 |
| Latest-view only | −0.7 | +0.2 | 数据集间混合；仍有多视图骨干上下文 |

## 12. Oracle与成本：用什么证据定位瓶颈？

'''
    t += pair(14, 'Appendix D Table 7 p.14',
        '在匹配检测上替换一个量为GT并重跑，CA中心oracle将AP25从14.2提高到25.4，ScanNet从20.2到37.2；仅替GT相机为19.0/21.4，GT尺寸为15.6/23.6，GT朝向为14.7/18.3。相机与检测同窗耦合，仅换相机保留原检测可能低估相机误差，且ScanNet朝向oracle甚至降低AP25。',
        'Replacing one quantity of matched detections with ground truth and rerunning gives center-oracle AP25 of 25.4 versus 14.2 on CA and 37.2 versus 20.2 on ScanNet. Camera-only oracle yields 19.0/21.4, size oracle 15.6/23.6, and rotation oracle 14.7/18.3. Camera and detections are coupled within windows, so replacing cameras alone may understate pose effects; ScanNet rotation replacement even lowers AP25.',
        '问题→设计→答案：问瓶颈是否中心/尺度；设计是单量GT替换；回答是当前系统对中心纠正很敏感。它不是“真实中心占总误差的某百分比”的可加分解，因为匹配、优化与尺度互相作用，替换只在已匹配检测上发生。不能补漏掉的对象，更不能证明学一个更好中心头就能获得全部oracle提升。')
    t += pair(14, 'Appendix D Tables 8–10, Figure 5 pp.14–15',
        '随机2–8视图训练的窗口变体在4视图得AP25 14.6/16FPS，10视图16.6/6.8FPS；不是同一个主4视图checkpoint简单延长。主模型stride1/2/3每次加入最新1/2/3视图，AP25为14.2/13.6/13.1，吞吐15.8/31.7/43.4FPS。30Hz ScanNet全帧的定位反而较差，训练10Hz和帧间运动范围不同是作者解释。',
        'A variant trained with two to eight random views gives 14.6 AP25/16 FPS at four views and 16.6/6.8 FPS at ten, not a simple context extension of the main checkpoint. Main-model strides of one/two/three integrate that many newest views, yielding 14.2/13.6/13.1 AP25 and 15.8/31.7/43.4 FPS. Full-rate 30 Hz ScanNet localization is worse; the authors attribute it to different 10 Hz training motion statistics.',
        'stride s是从原视频隔几帧取一次，窗口stride r是每次前向推进几个已采样帧，不能混用。10Hz训练的s1中位旋转/平移2.6°/2.8cm，ScanNet30Hz为0.6°/1.0cm；更密帧可能小基线不可观测且超训练运动分布，不是“帧越多一定越好”。FPS有并行CPU优化和H100条件；s/r/窗口长度改变了输入预算及延迟，泛化到UAV大运动或动态物体无直接实证。')
    t += '''## 13. 关键成功与失败图：先看来源，再看它不能证明什么

<a id="F003"></a>

![Figure 3局部，PDF第8页：左侧一个场景的输入视角与累计对象地图](assets/map-example.png)

**图注中文独立释义：** 上方为一个CA-1M场景的选中RGB帧和局部盒，下面是累计物体地图叠加GT点云；圆圈编号把输入视角与地图位置对应。

**English paraphrase of figure caption:** Selected RGB frames and local cuboids from one CA-1M scene appear above an accumulated object map overlaid on the ground-truth point cloud. Numbered circles connect the views to their map locations.

'''
    t += pair(8, 'Figure 3; §4.6',
        '累计地图能把不同视角看到的盒放到同一场景，颜色区分盒/对象，图中GT点云只作可视化，不是RGB-only推理输入。成功例展示大尺度布局和持久对象的可读性；它不是系统生成了下面那张完整彩色场景mesh。',
        'The accumulated map places cuboids from different views into one scene. Colors distinguish objects; the ground-truth point cloud is for visualization, not RGB-only inference input. The success case illustrates layout and readable persistent objects, not a complete colored scene mesh generated by the system.',
        '先从上方编号1找到下方同编号相机位置，再看同一物体的盒是否在统一坐标。点云中椅腿的细节不是盒模型预测能力，不能拿背景点云的精细度替方法背书。此图只能定性显示选择场景，没有错误率或完整真形分母。')
    t += '''<a id="F004"></a>

![Figure 7，PDF第16页：真实源失败，杂乱、尺度、语义、关联四列](assets/failures.png)

**图注中文独立释义：** 两行为ScanNet和CA-1M，四列分别展示杂乱场景、尺度偏移、错误语义和关联失败；红箭头指出正文讨论的错误。

**English paraphrase of figure caption:** ScanNet and CA-1M occupy the two rows. The four columns show clutter, scale shift, wrong semantics, and association failure; red arrows mark errors discussed in the paper.

'''
    t += pair(16, 'Figure 7; Appendix D failure cases p.15',
        '源失败包括密集小物体的漏检/合并/重复，metric尺度错导致盒位移与变形，洗手台底座等被错标语义，以及相邻同类物体的错误关联。ScanNet堆叠音箱落在多个地标距离阈值内，可能错配，未匹配检测又新建且重叠不足以合并，从而留下重复盒。',
        'Source failures include missed/merged/duplicated small objects in clutter, metric-scale errors that displace and resize cuboids, wrong labels such as a sink pedestal, and association errors between nearby same-category objects. Stacked ScanNet speakers can lie inside several admissible distance gates; wrong assignments and insufficient overlap for later merging leave duplicate cuboids.',
        '逐列读：左列拥挤处没有“每物体恰一盒”保证；第二列比较盒与门/床的空间位置，不是光照问题；第三列红箭头是错语义，不是高不确定性标记；第四列音箱/家具重复盒是身份问题。语义错在class-agnostic几何AP里不直接罚，却可通过门控间接伤几何，形成指标盲区。全局尺度错先破坏距离门槛，错对应又破坏优化，是互相放大的系统链。图中案例是真实论文报告，下面移动椅子/异背面则是我们的反例，二者分开。')
    t += r'''**可选局部放大：** 下图保留Figure 7右两列的标题/红箭头，便于读语义与身份错误，不是另一组独立实验。

<a id="F005"></a>

![Figure 7右两列局部放大，PDF第16页：错误语义与同类关联](assets/failures-detail.png)

**图注中文独立释义：** 同一Figure 7的右半局部，语义标签与重复盒的红箭头可分开检查。

**English paraphrase of figure caption:** This enlarged right-hand excerpt of the same Figure 7 separates the semantic-label and duplicate-cuboid errors marked by red arrows.

## 14. 三条任务怎样迁移：具体插入点、监督与代价

以下均为我们的**未运行研究假设**。源方法直接输出amodal cuboid，不把“物体框完整”写成“物体表面完整”。

### A. 二维amodal：盒给粗范围，不能给精细轮廓或隐藏RGB

**具体输入：** 标定多视图房间视频、椅子可见mask，桌子挡住椅腿。源变量$B_j^W$对应目标完整实例的空间范围，$\mathcal H_j$对应可追溯视图历史。插在二维分割器prompt/跨帧身份接口：投影持久盒给ROI，再输入当前RGB、visible mask、相机和观测来源，输出完整mask及unknown区域。不能直接填满盒投影，因为腿间空隙也在盒内；隐藏外观无直接可迁移证据。

**因果链：** RGB与可见mask→持久实例盒/历史→训练GT完整mask BCE/Dice加可见像素保持与跨视图投影一致→粗ROI稳定身份、mask头细化→目标完整mask→同类换身份/相机错/细长部件出盒触发失败。完整mask标注只训练与独立测试用，推理不偷看隐藏真值。成本增加mask网络、每对象投影和多视图状态，不可用源16FPS冒充全系统吞吐。必要条件是盒覆盖真目标且身份相机可靠；最危险错配是盒监督把空隙/桌子错误当实体。**反例：** 两把椅子完整外接盒相同，但一把四腿一把悬臂，盒不能决定2D隐藏轮廓。

### B. 可见三维：联合对象状态做几何融合的资格管理

**具体输入：** RGB-D室内序列与传感器标定，只把真实深度/可见像素反投影成表面点。插在对象分配及融合前端：源$T_k,B_j,\mathcal H_j$对目标相机、实例索引和可见测量历史；新增深度残差/自由空间约束，只用实测可见点更新TSDF或surfel。盒是关联边界，不是表面测量；先验盒内不能全部填实，前景遮挡物也不能写进椅子。

**因果链：** 可见深度/图像→来源标记的实例点与持久盒→可见重投影/深度及一对一身份约束→拒绝错对象融合、轨迹可撤回校正→干净可见几何→相机/深度系统偏差、动态物体或错关联失败。训练可用位姿/实例ID，推理相机仍估计；传感器新增预算要单列。成本是深度、体素存储和联合图优化，不是RGB-only便利不变。**反例：** 玻璃深度全错但轮廓/语义完全对，稳定对象状态仍不能保证表面正确。

### C. 完整三维amodal：持久盒作前端，多解shape必须经新证据检验

**具体输入：** 椅背和前腿可见，后腿从未出现；使用标定RGB-D或可信深度及实例可见mask。插在完整形状生成器的对象规范化与观测管理层：SLALOM盒提供姿态/尺度初值，持久ID聚合测得表面，shape模型给K=4完整mesh候选；每候选保留observed/past-observed/prior/unknown来源。不能用自己生成的mesh/2D完整mask互相验证。

**损失/监督：** 可见点保持、可见深度渲染一致、实测自由空间不侵入；隐藏表面loss仅有同实例完整扫描训练时用，独立测试新侧视/完整扫描评隐藏F1与真候选保留。不把包围盒角点loss当隐藏表面监督。**因果链：** 部分实例观测→有来源的多视图状态+多解shape→测量约束与完整扫描训练先验分开→新侧视否定错误候选→兼容实例证据的完整几何集合→真形不在先验支持/错身份/所有视图同遮挡时失败。成本K次生成和渲染、额外新视角采集及mesh存储。

必要条件是真实实例对应、可见性/标定可信、候选支持包含真形或近似，且承认不可识别性；最危险错配是把静态刚体盒误差硬施给非刚体或细部形状。**最强反例：** 同盒同可见椅背，一把后腿断裂一把完整；在所有输入相同且背后始终遮住时没有方法能唯一判真。source无shape解码、无隐藏RGB、无未知拓扑真值，不能直接迁移这些输出。

### 匹配预算的一周最小复现/判别设计

第1天核官方代码是否发布、数据许可与版本；若无实现，仅能称机制代理，不宣称复现作者数值。第2天取20个独立静态室内序列，分开同类邻居、长间隔、尺度偏移、弱/强遮挡；保留一个独立新视角与完整扫描测试集。第3–4天缓存同一检测/相机前端输出，重放关联/因子图，固定w4、图更新数、每帧观测一次；第5天只改可撤回身份/来源机制，第6天做反事实干预，第7天审阅失败。这里只给可执行计划，不启动GPU或自动下载数据集。

A直接源盒/单状态；B目标改造加入可撤回关联及来源；C同参数/数据/预算删除撤回来源。3D扩展另与等总K次解码/渲染的无来源多候选比较，避免把多采样当机制。必要时用等容量哑门控匹配参数，全部选择阈值只用训练/验证集。报告对象ID切换、重复/漏盒、AP/AR、SE(3) ATE、可见深度误差、隐藏扫描F1、自由空间侵入、预算/墙钟/内存；二维另报full/occ mask和可见损伤。单全局IoU不够。

**阳性：** 同类错配干预组在新证据出现后纠错，且可见几何和全局轨迹不伤，支持资格/来源机制。**阴性：** 更紧凑却漏真物体，或改图导致相机更差，说明抑制证据/错误回撤。**无信号：** 前端真盒未进入候选、干预未跨门槛、新视角仍不区分，不能据零改善否认核心假设。真实遮挡依赖形状/视角/布局，不等随机mask；至少并列真实遮挡分组，不用随机缺失成绩代替迁移验证。

## 15. 三个深层idea：隐含前提、反事实与amodal连接

1. **隐含前提：类别接近、位置接近，足以生成不可撤回的身份边吗？** 步骤：缓存20序列前端，在同款邻椅/堆叠音箱组构造已知错关联，并保留稍后能区分身份的新侧视。A源Gaussian硬边；B可撤回switchable边及新观测身份检验；C相同门控容量但打乱独立身份信号。假设是类别门控不足以区分同类，错误硬边会反向拉坏相机。最小实验先只重放图优化，匹配检测/轨迹初值、边总数上限和迭代预算；之后再测在线重关联，别复用full tracks伪装端到端。阳性：只在真错边组减少ID切换和ATE、正确闭环不伤；阴性：把正确长程边关掉导致漂移更大；无信号：没有可区分新证据，或错误边被阈值本来就拒绝。贡献是可修正对象身份而非换一个语义encoder；风险为新信号仍同源、测试GT决定开关、增加优化状态。与原文关系是挑战硬关联/静态假设，非论文已有模块。**高优先诊断，未运行；新颖性未穷尽。**

2. **反事实：同样10个支持，是10个视角还是一帧的10次近重复？** 步骤：从独立序列构成等长度/等对象可见面积组，一组几乎原地轻抖，一组改变基线但保持同样测量噪声；再加入共同尺度偏差。A源支持数；B按视角簇/误差相关性计算有效支持并记录来源；C随机分簇保持同样簇大小与参数。假设：支持数并非独立信息，稳定错误可以累加。最小实验固定w4、相同检测数/前向次数/因子预算，以20独立序列为统计单元，比较错误盒进入输出的比例和后续真侧视推翻率，并报AP/AR和ATE，不报虚构概率。阳性：重复误差组误自信减少，真实新基线组保留收益；阴性：分簇把弱小物体真证据全丢、召回损失抵消收益；无信号：干预未改变有效几何基线或已被原代表观测处理。贡献是区分计数、几何一致和信息独立；风险为簇启发式错配、按同一真值定义可信度。与原文关系是细化去重复/固定协方差，不是已证明校准。**高优先试验，未运行。**

3. **amodal/3D：从盒级持久状态升级为能被新观测推翻的完整形状集合。** 对20个有完整扫描的对象构造同可见异背面、细腿/断腿与同盒不同拓扑配对。源盒只给规范坐标，B在盒下维护K=4有来源mesh，只有实测可见深度/自由空间能排除候选；C删除来源但保留相同4次生成/渲染和模型参数，另给源单状态等总预算重采样。假设：盒一致与多次自洽并不保证隐藏形状正确，真实新侧视应能改变候选排序或公开承认无解。步骤是先缓存输入/候选，再做新视角测量反证，最后才研究可学习更新。阳性：无信息时不假装唯一真形，新侧视后淘汰错形且hidden F1改善/可见面不伤；阴性：真候选被错自由空间删掉或来源版只是更保守；无信号：真shape从未在支持、相机错误或侧视仍未见差异。贡献是把Object SLAM前端接到可反证的完整实例状态；风险为生成器共同偏差、完整扫描泄漏、动态变形。与原文关系是新增shape接口，不把源cuboid结果冒充3D completion实证。**有条件研究，未运行。**

非增量后续方向：不再只追求“更稳定的单个盒”，而把实例身份、测量来源、可撤回长程边和不可识别形状集合统一为状态。先用以上反证确认自证/身份风险确实存在，再谈训练更大模型。创新性仅同系审阅后的初步判断，非已确认研究空白。

## 16. 术语表：根因、作用位置、删掉与失败

<a id="T007"></a>

| Canonical term / 中文 | 直觉与解决的根因 | 表示/损失/推理作用；删除后与易失败处 |
|---|---|---|
| amodal cuboid 完整定向盒 | 对被挡物体的完整空间范围，避免可见片段中心漂移 | 训练监督与对象变量；删成truncated中心漂；盒内空隙/隐藏拓扑不可得 |
| persistent landmark 持久地标 | 看不见也保留同一对象，连接长程信息 | 地图状态；删除重见新建；移动物体/同类换身份 |
| deformable detector 可变形采样检测器 | 在相关位置少量取特征，减少稠密计算 | 特征读取与查询更新；删改容量/预算；参考点错/小物体漏 |
| Hungarian assignment 一对一指派 | 处理两个检测争同一个地标 | 门控后组合推理；删成贪心冲突；权重错时最优错身份 |
| category vs instance embedding | chair类别不等椅A身份 | 语义loss与关联资格；删语义异类错配，保留也同类混淆 |
| factor graph 因子图 | 多个测量共同约束相机/对象变量 | 推理优化不是网络训练；无对象边缺长程，有错边拉坏图 |
| iSAM2 增量平滑 | 新因子到来只更新必要求解结构 | 在线几何后端；全batch成本不同；非凸初值/错关联 |
| cuboid axis equivalence | 同空间盒可换轴符号和尺寸次序 | 匹配/几何loss取24种最小；删等价会罚同盒，不表示物理对称 |
| covariance inflation 协方差膨胀 | 承认重叠测量相关，降权避免过信 | 因子权重；删会重复施压；固定噪声不能代表域外真实误差 |
| geometric support 几何支持 | 旧观测是否与优化盒相容 | 输出筛选和排序；删会地图更杂，支持数不等概率 |
| SE(3) / Sim(3) alignment | 前者刚体保尺度，后者还校正全局尺度 | 评价坐标口径；混用藏尺度错；逐窗GT校正更是oracle |
| partial identifiability 部分可识别 | 同观测兼容多个隐藏实例 | 限定可声称恢复的内容；删边界把合理先验当真实背面 |

同一概念统一用amodal cuboid/完整盒、persistent landmark/持久地标、geometric support/几何支持；Boxer/MapDet3D等模型名不随意翻译改名。物体objectness、几何支持数、语义cosine三者不是同一个“置信度”。

## 17. 真正结论、未解决问题与证据边界

本文留下的可核结论是：短RGB窗口共同预测相机/完整盒并结合长期对象约束，可以在不接外部位姿/深度的条件下得到有竞争力的对象地图和轨迹；完整盒监督比可见截断盒更有利跨视角中心一致。代价是1B前端、训练预算、静态室内假设与未公开实现核验缺口。它不是首次发明语义SLAM、没有恢复完整mesh，更没解决所有不可观测真形。

最脆弱前提是同类近邻仍能凭位置/语义正确共享同一地标，以及静态场景/metric中心在域外足够准。源真实失败支持这类风险，强度与频率没有系统分组分母；我们设计的移动椅子、近重复计数、同可见异背面是研究反例，不冒称作者实验。未核实现、权重、多seed、全部映射样本分母和正式出版月份；无GPU/模型/目标实验，未知项不补造。PDF无缺页；p12重复一次association段是源排版重复，不当第二机制或独立证据。

## 18. 深层诊断卡

<a id="T008"></a>

| 项目 | 回答 |
|---|---|
| 表面症状 | 漏/重盒、同类身份交换、尺度偏移、轨迹漂移、完整盒却没有真隐藏表面 |
| 第一层根因 | 中心/相机误差、错配、视角冗余、遮挡后观测不足 |
| 第二层根因 | 类别监督不是实例监督、静态/训练运动域错配、相关证据自证、不可观测多解、盒/AP指标盲区 |
| 方法作用点 | 共享多视图预测→完整盒监督→距离/语义指派→持久地标→相机对象联合优化→几何支持输出 |
| 隐含前提 | 静态刚体室内、中心尺度初值可用、门槛内同类可辨、同一盒跨时刻成立 |
| 失败触发器 | 同款紧邻/堆叠物、运动物体、尺度偏差、域外小基线或大运动、小且部分遮挡对象 |
| 迁移必要条件 | 保留真实测量/先验来源、可靠相机与身份、盒非表面、同预算、独立隐藏真值或新视角 |
| 反证实验 | 错身份边可撤回；等次数异基线/共同偏差；同盒同可见异背面后加真实新视角 |
| 证据边界 | 16页PDF/HTML与源失败；盒级非mesh；固定tracks消融/GT oracle分开；代码未核；全部目标ideas未运行 |

**出处：** [官方元数据](https://arxiv.org/abs/2612.42257) · [v1 HTML](https://arxiv.org/html/2612.42257v1) · [作者项目](https://fischer-tom.github.io/projects/slalom) · [研究长文](../slalom.md) · [来源映射](source_map.json) · [提取说明](translation_notes.md)。
'''
    return t + '\n## 公式索引\n\n' + '\n'.join(f"- [{e['id']}](#{e['id']})：p.{e['page']}，论文{e['original_number']}" for e in EQUATIONS) + '\n'


def main():
    assert json.loads((WORK / 'zotero-verified.json').read_text(encoding='utf8'))['status'] == 'verified'
    BLOCKS.clear()
    EQUATIONS.clear()
    text = make_reader()
    RD.mkdir(parents=True, exist_ok=True)
    (RD / 'assets').mkdir(exist_ok=True)
    pdf = WORK / 'download-cache/SLALOM-2612.42257v1.pdf'
    doc = core.fitz.open(pdf)
    figures = []
    for i, (page, box, name, description) in enumerate([
        (3, (58, 69, 556, 276), 'pipeline.png', 'Figure 2 full pipeline, caption excluded'),
        (8, (67, 274, 298, 396), 'association-gap.png', 'Figure 4 curve and both axis labels'),
        (8, (58, 68, 228, 219), 'map-example.png', 'Figure 3 left scene, labels retained'),
        (16, (58, 440, 556, 625), 'failures.png', 'Figure 7 all four failure columns, both rows'),
        (16, (332, 440, 556, 625), 'failures-detail.png', 'Figure 7 right two columns enlarged, same experiment')], 1):
        doc[page - 1].get_pixmap(matrix=core.fitz.Matrix(3, 3), clip=core.fitz.Rect(*box)).save(RD / 'assets' / name)
        figures.append(dict(id=f'F{i:03d}', page=page, file='assets/' + name, crop_pdf_points=box,
            source=description, license='CC BY 4.0; Fischer et al., SLALOM, arXiv:2612.42257v1',
            modifications='crop and 3x rasterization; no alteration of plotted data'))
    core.write(RD / 'paper.md', text)
    mapping = dict(paper_title='SLALOM: Streaming Localization And Long-term Object Mapping from Video',
        arxiv='2612.42257v1', source_format='pdf-text', date=DATE, source_pdf_sha256=core.sha(pdf),
        pages=[dict(page=i, block_ids=[], status='text extracted; independent bilingual explanation, not full translation',
            visually_checked=i in [3, 4, 5, 7, 8, 12, 13, 14, 15, 16]) for i in range(1, 17)],
        blocks=BLOCKS, equations=EQUATIONS, figures=figures, bilingual_pairs=[],
        tables=[dict(id=f'T{i:03d}', page=page, source=source) for i, (page, source) in enumerate([
            (3, 'Figure 2 pipeline teaching table'), (5, '§4.1/Appendix C evaluation scope'),
            (5, 'Table 1 selected rows'), (6, 'Table 2 p6 and Table 5 p8 selected values'),
            (7, 'Table 3 full rows'), (7, 'Table 4 AP25 selected columns'),
            (4, 'Terminology ledger and analysis'), (8, 'Limitations and our diagnostic card')], 1)],
        glossary=[dict(term=s) for s in ['amodal cuboid', 'persistent landmark', 'deformable detector',
            'Hungarian assignment', 'category vs instance embedding', 'factor graph', 'iSAM2',
            'cuboid axis equivalence', 'covariance inflation', 'geometric support', 'SE(3) / Sim(3) alignment', 'partial identifiability']],
        rights=dict(license='CC BY 4.0', license_url='https://creativecommons.org/licenses/by/4.0/',
            evidence='official abstract .abs-license link', full_text_translation=False,
            mode='independent Chinese/English explanatory companion and attributed figure excerpts'),
        omissions=['references not translated individually', 'not a full paragraphwise source translation',
            'complete qualitative galleries and remaining comparator rows not republished',
            'official implementation/weights and formal venue date unverified',
            'no model, GPU, transfer or novelty-confirmation experiment'])
    dest = ROOT / 'docs/html/longform/2026-12/slalom-reader.html'
    shell.READER = RD / 'paper.md'
    shell.READER_HTML = dest
    stats = shell.build_reader_html(mapping)
    output = dest.read_text(encoding='utf8').replace('agt-reader/', 'slalom-reader/').replace('2026-12/agt.md', '2026-12/slalom.md').replace('2612.12136v1', '2612.42257v1').replace('AGT · 图文双语精读', 'SLALOM · 图文双语精读')
    soup = core.BeautifulSoup(output, 'html.parser')
    for a in soup.select('main a[href]'):
        href = a['href']
        if not href.startswith(('#', 'https:', 'http:', 'mailto:')):
            path, sep, fragment = href.partition('#')
            a['href'] = os.path.relpath((RD / path).resolve(), dest.parent).replace(os.sep, '/') + (sep + fragment if sep else '')
    for a in list(soup.select('.source-nav a')):
        if a.get('href') == '#guide-start':
            a.decompose()
    aside = soup.select_one('.contents')
    aside.find('strong', recursive=False).decompose()
    details = soup.new_tag('details', attrs={'class': 'reader-toc', 'open': ''})
    summary = soup.new_tag('summary')
    summary.string = '目录'
    details.append(summary)
    for child in list(aside.contents):
        details.append(child.extract())
    aside.append(details)
    style = soup.new_tag('style')
    style.string = '.reader-toc>summary{cursor:pointer;font-weight:600;padding:8px 0}.source-nav{display:flex;flex-wrap:wrap;gap:8px}.source-nav>strong{flex-basis:100%}main [id]{scroll-margin-top:78px}'
    soup.head.append(style)
    script = soup.new_tag('script')
    script.string = 'if(matchMedia("(max-width:900px)").matches)document.querySelector(".reader-toc").open=false;'
    soup.body.append(script)
    for b in mapping['blocks']:
        b.update(type='prose', confidence='high', order=text.find('id="' + b['id'] + '"'))
    for cap in mapping['bilingual_pairs']:
        if cap['source_anchor'].startswith('F'):
            fig = next(f for f in figures if f['id'] == cap['source_anchor'])
            cap['page'] = fig['page']
            mapping['blocks'].append(dict(id=fig['id'], page=fig['page'], type='caption',
                chinese_text=cap['chinese_text'], english_text=cap['english_text'],
                source_location=fig['source'], confidence='high', order=text.find('id="' + fig['id'] + '"')))
    for e in EQUATIONS:
        e.update(type='equation', order=text.find('id="' + e['id'] + '"'))
    mapping['blocks'].extend(EQUATIONS)
    mapping['blocks'].sort(key=lambda b: b['order'])
    for p in mapping['pages']:
        p['block_ids'] = [b['id'] for b in mapping['blocks'] if b['page'] == p['page']]
    core.write(dest, str(soup))
    core.save(RD / 'source_map.json', mapping)
    core.save(WORK / 'reader-stats.json', stats)
    core.write(RD / 'translation_notes.md', '''# SLALOM提取、术语与核验说明

- arXiv2612.42257v1，首发2026-12-25 16:21:16 UTC，16页文字提取与渲染，无缺页；p3–5/7–8/12–16关键图表公式视觉互核。PDF双栏错序用官方HTML恢复；p12重复association段为源文排版重复，不双重解释。
- 中文先行/英文逐段独立释义，额外中文教学另列，非全文翻译或原英文转载。覆盖摘要、引言/相关工作、方法、实验、结论/局限和附录关键证据；参考文献不逐条翻译、非完整图集重刊。
- 官方abs许可CC BY4.0；5图摘录含同一Fig7右半放大，注明作者/版本/页/裁剪坐标，非5个独立实验。Figure2三栏/颜色、Figure4双轴、Figure3 GT点云只可视化、Figure7四列真实失败均带读。
- 6个源编号式均保留原式位置指针：Eq1旁的盒定义、Eq4的D定义/数值、Eq6噪声常数来自同段/附录；Eq2/5/6为手机阅读等价分行，不改目标。手算坐标/残差是假设，不冒充结果或学得校准。24轴等价不表示物体物理对称；支持数不等概率。
- RGB-only推理无外部位姿/深度；depth仅辅助训练。w4每帧只积分一次，代表帧用于图、全部历史用于支持，两者不混。固定rho1.7不是GT逐窗尺度。
- Table1 AP和AR并列；ScanNet高IoU不占优，AABB来自实例点而非独立完整形状。主SE3保尺度与windowSim3用GT相机/逐窗尺度的oracle分开。
- Table3固定full tracks，all-tracks AP/AR略升；几何支持排名与滤除轨迹不同。Table4为50k/batch24不同训练预算。Table7 matched oracle耦合，非可加误差分解。Table8窗口变体与主模型不同，s视频采样stride与r窗口推进不同。
- 官方代码/权重、正式会刊月份、多seed/全部映射样本分母未核。不从cuboid推出完整mesh、隐藏纹理或精细mask；全部三任务改造/3ideas未运行、创新未穷尽。
- source_map逐块对应实际文字及图注；独立研究长文完整保留机制/推导/实验/迁移，不缩短历史长文。本次只完成2026-12-31这篇新稿。桌面/手机/数学/附件验收记录见当日audit。
''')
    intro = '''# SLALOM研究长文：从持久amodal盒到可验证的完整对象状态

阅读2026-12-31；原始出处arXiv2612.42257v1，首发2026-12-25，预印本月份2026-12，正式会刊/月份未核实。作者Fischer、Zhang、Rosenberger Schmid、Burgard、Schmid。独立研究长文与[中文先行图文双语伴读](slalom-reader/paper.md)分别存档；以下完整保留全部机制、数学、实验、反证与迁移深度，不用短摘要替代研究长文。

## 研究定位

昨日SAMVAS讨论二维完整mask中哪些历史预测有资格成为后续证据；今日SLALOM把这个问题推进到世界坐标与对象身份：同一个椅子地标既约束旧轨迹，也影响新相机和后续关联。它的amodal输出只是完整定向包围盒，不能借GT点云可视化或“完整”一词跨越到真实完整mesh。反过来，这个限制也指出很清楚的研究接口：对象坐标/尺度、可追溯观测与可撤回身份边。

## 从根因到可证伪设计

局部几何不闭环的根因是缺少跨时间共享变量；硬共享的风险则是类别监督无法保证实例身份。更多帧并不自动提供更多独立信息，固定Gaussian与几何支持数可以把同源错误稳定下来。下一步应先研究错误身份/相关测量能否被新观测推翻，再接多候选完整形状生成，而不是直接将盒当实心物体。下文保留全部逐段证据解释与预算匹配实验；均未运行，不宣称已证实新颖性。

'''
    body = text[text.index('## 1.'):text.index('**出处：**')].replace('(assets/', '(slalom-reader/assets/')
    core.write(BASE + '/slalom.md', (intro + body).rstrip() + '\n')
    print(json.dumps(stats, ensure_ascii=False))


if __name__ == '__main__':
    main()
