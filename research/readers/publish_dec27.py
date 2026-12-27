"""Build the Chinese-first, evidence-grounded ContactGen3D companion."""
from __future__ import annotations
import importlib.util
import json
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('r26', HERE/'publish_dec26.py')
r = importlib.util.module_from_spec(spec)
spec.loader.exec_module(r)
ROOT, DATE, BASE = r.ROOT, '2026-12-27', 'docs/md/longform/2026-12'
WORK = ROOT/f'.work-{DATE}'
RD = ROOT/BASE/'contactgen3d-reader'
BLOCKS, EQUATIONS = [], []


def pair(page, location, cn, en, lesson=''):
    ident = f'S{len(BLOCKS)+1:03d}'
    BLOCKS.append(dict(id=ident,page=page,source_location=location,chinese_text=cn,english_text=en,
        teaching_note=lesson,source_mode='independent explanatory paraphrase; not source transcription'))
    out = f'\n<a id="{ident}"></a>\n\n**原文定位：** p.{page} · {location}\n\n**中文独立释义：** {cn}\n\n**English paraphrase (not original wording):** {en}\n'
    return out + (f'\n**中文教学解释（我们的分析）：** {lesson}\n' if lesson else '')


def equation(page, number, tex, note):
    ident = f'E{len(EQUATIONS)+1:03d}'
    EQUATIONS.append(dict(id=ident,page=page,original_number=number,equation_number=number,latex=tex,
        confidence='high',verification='official HTML equation cross-checked with PDF page render',explanation=note))
    return f'\n<a id="{ident}"></a>\n\n**读本公式{len(EQUATIONS)} · 原文{number}，p.{page}：**\n\n$$\n{tex}\n$$\n\n{note}\n'


def make_reader():
    t='''<a id="guide-start"></a>

# ContactGen3D：看不见的物体表面，接触一下就能补对吗？

2026-12-27精读 · 中文先行教学伴读 / English explanatory companion

**论文：** Object Reconstruction under Occlusion with Generative Priors and Contact-induced Constraints。Minghan Zhu、Zhiyi Wang、Qihang Sun、Maani Ghaffari、Michael Posa。原始出处arXiv:2512.05079，**首发2025-12-04**；本次读v2（2026-08-28），8页。作者记录标IROS 2026，正式出版月份未独立核实，不能用会议年掩盖首发时间。ContactGen3D是项目名。

**先回答与你的任务的关系：** 它直接研究遮挡下的**完整三维物体重建**：可见RGB给外观与局部形状，生成器提出完整形状，稀疏接触点让某些隐藏表面必须靠近真实接触位置。你最值得借鉴的是“外部证据怎样进入完整形状生成过程”，不是又换一个更大的生成器。二维完整mask只能通过三维候选投影间接得到，隐藏纹理没有接触证据；可见三维应保住真实深度；完整三维amodal可用接触消除部分歧义，但同一组接触仍容许许多不同背面。

**贯穿教学输入：** 柜子里的瓶子右半边被纸盒挡住。我们有一张RGB、瓶子可见mask、遮挡mask，以及在统一物体坐标里的若干接触点。无引导模型把瓶子补得偏窄，接触点落在它的表面之外。下文沿着“怎样让这个表面靠近接触点”逐步解释。这个瓶子情境和手算数字是教学假设，不是作者新增实验。

**阅读与许可：** PDF文本层可提取，使用官方HTML恢复双栏阅读顺序，并用PDF第3–7页核对公式与关键图表。本文是覆盖摘要、引言、相关工作、方法、实验、讨论与局限的独立中英教学伴读，英文不是原文，中文不是整篇翻译。论文采用arXiv非独占分发许可，不把它误写成CC BY；只作带出处的少量关键图局部批评性解读，不重刊全文/完整图集。代码非商业许可与基础模型/权重许可分别核对。未安装或运行模型、训练或GPU。

## 1. 摘要与引言：为什么需要像素之外的信息
'''
    t+=pair(1,'Abstract; §I Introduction',
        '遮挡让不同完整形状产生同一张可见图。大规模生成先验能给出合理模型，却不一定是这个实例；接触只能发生在物体边界，因此可为隐藏几何提供额外约束。作者将两者结合，在生成过程中引导完整形状，而非先重建后只挪动网格。',
        'Occlusion allows different complete shapes to explain the same visible image. A large generative prior proposes plausible objects, but not necessarily the actual instance. Contact occurs on an object boundary and supplies an additional geometric constraint. The paper combines both by guiding shape generation rather than merely repositioning a completed mesh.',
        '两层为什么：第一层，右半瓶身没有像素，模型没有直接量到宽度；第二层，可见投影对隐藏形状是多对一映射，训练集中常见瓶型只能提供先验，不能变成该实例证据。接触位置能排除某些过窄形状，却不能决定瓶底凹槽或背后标签。这里修的是可观测性的一部分，不是消灭所有未知。')
    t+=pair(2,'§II Related Work; p.3 §III-C',
        '作者把方法放在图像条件三维生成、可控生成编辑和物理重建之间。Amodal3R负责遮挡图到完整形状；Vysics从交互视频估计接触；drag-based editing提供“把源位置的局部表示带到目标位置”的引导思路。本文新增的是将这套编辑式能量用于原生三维生成的接触条件。',
        'The work connects image-conditioned 3D generation, controllable editing, and physics-based reconstruction. Amodal3R supplies complete shapes from occluded images; Vysics estimates contacts from interaction video; drag-based editing motivates moving a local source representation toward a target location. The added mechanism is contact-conditioned guidance inside native 3D generation.',
        '反向重建作者思路（我们的解释）：直接拿接触点优化最终网格可能偏离生成流形；让生成轨迹中的目标邻域像参考表面邻域，可能同时保留“像瓶子”与“这里有表面”。这是设计动机，不是已证明的流形保持定理。昨天的SimuScene用内部仿真诊断；本篇接触来自真实交互的估计，两类信号不能混称。')
    t+='''## 2. 先认清输入、坐标与两次生成

| 阶段 | 实际输入 | 中间表示与输出 | 新增约束来自哪里 | 可能传下去的错误 |
|---|---|---|---|---|
| 接触准备 | RGB-D交互视频、机器人运动、mask | Vysics几何/位姿与估计接触点 | 视频与动力学模型，不是完美触觉真值 | 位姿、接触归属和物理假设错 |
| 无引导参考 | 单帧遮挡RGB、可见/遮挡mask | 完整参考占据与表面 | Amodal3R预训练先验 | 瓶身拓扑、尺度或姿态先验错 |
| 对应 | 目标接触点与参考表面 | 每个接触的最近源表面点 | 距离定义，不是已知语义对应 | 源点落到错误部件 |
| 引导采样 | 带噪潜变量、参考局部表示、接触 | 改变后的稀疏三维结构 | 推理能量梯度 | 局部满足但全局扭曲 |
| 解码 | 修改后的稀疏结构 | 细节潜变量、网格及外观 | 原有第二阶段生成先验 | 未测背面仍可被编造 |

'''
    t+=pair(3,'§III-A TRELLIS and Amodal3R',
        'TRELLIS先生成64³占据网格，第一阶段的稠密潜变量为16³空间格点、每点8维；第二阶段在占据位置生成结构化潜变量，得到细节和外观。Amodal3R在这套模型中加入可见mask和遮挡mask。本文主要引导第一阶段，保留第二阶段不变。',
        'TRELLIS first generates a 64³ occupancy grid from a dense latent with 16³ spatial locations and eight channels per location. A second stage places structured latents on occupied sites to produce detail and appearance. Amodal3R adds visibility and occlusion masks. The paper mainly guides the first stage and leaves the second stage unchanged.',
        '占据格是“这里是否属于物体”的粗结构；潜变量是解码器能读懂的压缩表示，不是米制点坐标；feature则是网络去噪时的内部激活。DiT是Diffusion Transformer，即在带噪表示上预测生成变化的Transformer骨干，这里不重新训练它。16³不是网格只有16个顶点，也不是最终纹理分辨率。第一阶段改对宽度后，第二阶段仍可能补错凹槽或纹理。')
    t+=pair(4,'§IV-B reference and source point construction',
        '先无引导生成一个参考形状，再对每个目标接触点寻找参考表面最近点作为源点。引导时比较目标点周围与源点周围的局部表示。它不是把一组已知对应的真实表面点刚性配准，也不是直接把最终网格顶点吸到接触点。',
        'An unguided pass first creates a reference shape. For each target contact, the nearest reference-surface point becomes the source. Guidance compares neighborhoods around the target and source. This is neither rigid registration of known true correspondences nor direct attraction of final mesh vertices to contacts.',
        '瓶子例：接触点在瓶身右侧外部，最近源点在生成瓶身右侧，将“像表面的局部模式”迁向目标位置。如果参考生成了两个瓶颈，最近点可能来自错误瓶颈；距离近不代表部件对。作者在结论明确要求参考大体结构正确。删去参考就没有该drag目标，必须另定义接触似然，不能继续称相同方法。')
    t+='## 3. 一个生成步内：引导改变的究竟是什么\n\n<a id="F001"></a>\n\n![ContactGen3D Figure 2局部，PDF第4页：三个能量在同一生成步中的位置；裁剪放大](assets/guidance.png)\n'
    t+=pair(4,'Figure 2; §IV-A',
        '图中左边带噪状态进入DiT，得到速度预测与中间特征；中间得到无噪状态估计，右边经解码器变成占据。特征、潜变量、体素三种引导分别在这三个位置计算偏差，梯度最终影响采样状态。越靠右，回到采样状态的反向传播路径越长。',
        'In the diagram, a noisy state enters the DiT, which produces a velocity prediction and intermediate features. A clean-state estimate is formed and then decoded into occupancy. Feature, latent, and voxel guidance measure discrepancy at these three locations, ultimately affecting sampling. Moving right lengthens the backward path to the sampling state.',
        '读图先沿顶部左→右，再沿下方三个能量箭头看它们接在哪个变量。蓝块表示网络模块，不是置信度。图支持梯度路径比较，不证明短路径总是更准，也没有给出每种方案同算力耗时。瓶子宽度不是直接改一个标量，而是通过许多潜变量共同改变。')
    t+=equation(3,'Eq.(1)',r'g_t(x_t)=-\lambda_t\nabla_{x_t}J(x_t;c)',
        r'这是**推理引导能量**，不是新训练loss。$x_t$是当前带噪潜变量，$c$是接触条件，$J$越小代表局部越兼容，$\lambda_t$为步长；原文把引导加到模型速度场。这里不把ODE积分方向、离散求解器和梯度步混成同一个操作。**局部下降教学例（非论文实际采样）：** 若只用标量$x=0.2$演示$J=(x-0.6)^2$，梯度为−0.8，取$\lambda=0.1$，一次显式能量下降得到0.28，能量0.16→0.1024；去引导则该局部修正为零。这个例子只解释负梯度，不是TRELLIS的实际latent、作者loss或米制位移；完整生成还有模型速度、时间与求解器。')
    t+='## 4. 体素引导：最直观，却为什么不一定最稳\n'
    t+=equation(4,'Eq.(2)',r'\begin{aligned}J_{\mathrm{vox}}={1\over|\mathcal N_\epsilon|}\sum_{\Delta p\in\mathcal N_\epsilon}\big|&\hat s_0(p^c+\Delta p)\\&-s_0^*(p^s+\Delta p)\big|^2.\end{aligned}',
        r'$p^c$是目标接触，$p^s$是参考最近源表面点，$\Delta p$遍历邻域，$s_0^*$是参考占据，$\hat s_0$是当前预测的无噪占据。原文用$\hat s_0=\mathcal D(x_t-v_t t)$从无噪latent估计解码；不是对真实扫描直接算重建loss。**教学手算：** 只取两格示意，参考占据为(1,0)，目标邻域为(0.2,0.4)，平均平方差为(0.64+0.16)/2=0.40；若变为(0.6,0.2)，则为0.10。复制邻域模式比只让中心格为1多保留边界局部结构，但不能证明整瓶正确。去参考邻域只约束中心，会丢掉这种局部形态目标。')
    t+=pair(4,'§IV-B1; §V-A',
        '体素空间有较高空间分辨率，但能量要穿过解码器、无噪估计和DiT回传，数值噪声可累积。原文邻域为21³体素；粗特征邻域为5³，旨在近似覆盖同一空间范围，而不是用同样格数表示公平。',
        'Voxel space offers higher spatial resolution, but its gradient traverses the decoder, clean-state estimate, and DiT, allowing numerical noise to accumulate. The paper uses 21³ voxel neighborhoods and 5³ coarse feature neighborhoods to cover roughly comparable physical regions, not identical index counts.',
        '证据→表示→信号→行为→结果→触发器：接触位置与参考表面→解码占据邻域→平方差→改采样latent→把局部边界推向接触→解码非线性/长反传/错误源点时可能破坏形状与纹理。高分辨率不等于更强可观测性，21³格里仍是同一生成参考的模式。')
    t+='## 5. 潜变量与特征：不要把余弦距离写错\n'
    t+=equation(4,'Eq.(3)',r'\begin{aligned}J_{\mathrm{lat}}={1\over|\mathcal N_\epsilon|}\sum_{\Delta p\in\mathcal N_\epsilon}D\big(&\hat x_0(p^c+\Delta p),\\&x_0^{**}(p^s+\Delta p)\big).\end{aligned}',
        r'$\hat x_0$是当前无噪latent估计；$x_0^{**}$来自将参考占据在64³格上平移后重新编码，目的是让源/目标差在16³粗格中成为整数位置，实现sub-coarse-grid精度。它不是任意连续高精度观测，更不是新增真值。绕过decoder的反传会少一段路径，但重编码仍增加计算，且无噪估计仍可能带来不稳定。')
    t+=equation(4,'unnumbered definition after Eq.(3)',r'D(x,y)={1\over 0.5\,{x\cdot y\over\|x\|\|y\|}+0.5}',
        r'原文是**归一余弦相似度的倒数**，不是$1-\cos$。向量表示局部特征方向，非三维位置。**教学手算：** 同向时cos=1，$D=1$；正交时cos=0，$D=2$；cos=−0.5时$D=4$，越不相似惩罚越大。最小值1不表示存在1厘米误差，常数下界也不妨碍对方向求梯度。反向时分母为0，零范数向量也未定义；显示公式没有给出稳定化常数，读本不擅自补写作者实现。若复现必须查代码的归一化/截断与精度。')
    t+=equation(4,'Eq.(4)',r'\begin{aligned}J_{\mathrm{feat}}={1\over|\mathcal N_\epsilon|}\sum_{\Delta p\in\mathcal N_\epsilon}D\big(&F_t(p^c+\Delta p),\\&F_t^*(p^s+\Delta p)\big).\end{aligned}',
        r'$F_t$是当前DiT的中间特征，$F_t^*$是参考轨迹的特征。作者选中间及最后的块以平衡语义/几何，不经过预测无噪占据再回传。**延续计算：** 若目标和参考方向由正交变成同向，单邻域项由2降到1，表明内部表示更像参考局部表面；这不等于目标点已经精确落在最终mesh上。显示原式未展开多接触/多层的全部聚合细节，不编造权重或求和约定。')
    t+=pair(4,'§IV-B3; §V-B p.6',
        '特征引导缩短反传路径并避开无噪状态估计的不稳定，但受16³粗空间分辨率限制。实验使用12个生成步；体素/latent每步重复引导3次，步长按每4步分0.2、1.0、0.5；论文特征引导用步长1且不重复。',
        'Feature guidance shortens the gradient path and avoids instability from clean-state prediction, but is limited by the 16³ spatial grid. There are 12 sampling steps. Voxel and latent variants apply three recurrent guidance iterations per step with step sizes 0.2, 1.0, and 0.5 over groups of four steps. The paper uses feature step size one without recurrence.',
        '删掉特征引导回到无引导先验，不是删掉所有视觉条件。体素/latent与feature的反传次数不同，所以表格是作者配置比较，不是严格同墙钟/同梯度预算的层级因果证明。公开feature演示脚本写step_size=5.0，与论文1不同；这项差异需先解决再谈复现。')
    t+='''## 6. 真实接触怎样进入生成坐标：最容易跳过的一步

<a id="F002"></a>

![Figure 4坐标转换流程局部，PDF第6页；对象坐标、尺度和位姿必须一起转换](assets/frames.png)
'''
    t+=pair(6,'Figure 4; §V-D real-world protocol',
        'Vysics使用约10秒的RGB-D交互视频与机器人运动估计接触、物体几何和逐帧位姿；生成器则只取可见mask面积最大的单帧。先用OBB对角线匹配初始化两个物体尺度，再用FoundationPose及尺度细化对齐RGB-D，最后把Vysics物体坐标中的接触转到Amodal3R物体坐标。',
        'Vysics uses roughly ten-second RGB-D interaction videos and robot motion to estimate contacts, geometry, and per-frame poses; generation uses only the frame with the largest visible-mask area. The protocol initializes scale by matching OBB diagonals, refines pose and scale with FoundationPose against RGB-D, and transforms contacts from the Vysics object frame into the Amodal3R frame.',
        '读图先看左上Video→Vysics，右侧黄框是转换后接触；下方Image→Amodal3R给另一物体模型，最右FoundationPose用来对齐。两条线不是两个独立真值扫描。若坐标旋转错10度，几乎正确的形状可能被错误接触“拉坏”。公式层面是坐标变换，而不是把厘米点直接塞进单位立方体格点。')
    t+=pair(6,'§III-B p.3; §V-D',
        'Vysics常得到数百个接触点，作者用最远点采样取20个用于引导。它们可来自推、绕支点转和倾倒等连续交互中高接触力区域，也包括面接触；接触点个数不是独立戳刺次数。',
        'Vysics often produces hundreds of contacts; twenty are retained by farthest-point sampling for guidance. They may arise from high-force regions during pushing, pivoting, or toppling and include surface contacts. The number of retained points is not a count of independent pokes.',
        '系统预算必须完整：单帧图像生成器和本文完整系统传感器预算不同，后者额外用RGB-D时序、运动信息、Vysics和姿态细化。20点只是几何子采样，不等于20次独立、无偏、精确测量；同一段错位轨迹可产生一片相关错误。')
    t+='''## 7. 合成实验：到底是接触有效，还是裁剪偷偷告诉了形状？

实验问题 → 用同一批200个GSO对象、半图遮挡、从隐藏真表面抽10点，比较两种裁剪和四条引导路径 → 看独立全形几何、接触距离及外观。合成接触来自GT，检验的是理想接触条件下的机制，不代表已解决真实接触估计。

<a id="T001"></a>

**Table I少量决定性列摘录，PDF第5页。** CD和Contact Distance越低越好，均在单位立方体归一化；LPIPS越低越好。这里只列均值，不复制完整表。

| 裁剪条件 | 路径 | CD ↓ | Contact Distance ↓ | LPIPS ↓ |
|---|---|---:|---:|---:|
| 真完整对象居中/尺度 oracle | 无引导 | 0.0390 | 0.0169 | 0.154 |
| 同上 | Feature | 0.0375 | 0.0149 | 0.156 |
| 仅可见部分启发式裁剪 | 无引导 | 0.0475 | 0.0213 | 0.161 |
| 同上 | Voxel | 0.0473 | 0.0207 | 0.303 |
| 同上 | Latent | 0.0467 | 0.0185 | 0.175 |
| 同上 | Feature | 0.0430 | 0.0179 | 0.162 |

'''
    t+=pair(5,'Table I; §V-C and V-E p.6',
        '完整对象原裁剪把真中心和尺度带给了模型，因此无引导基线也占便宜。只按可见部分裁剪时，特征引导CD由0.0475降到0.0430，接触距离由0.0213降到0.0179；LPIPS却由0.161略升到0.162。两种裁剪下特征路径均改善几何，但没有各项同时最好。',
        'The original full-object crop leaks true centering and scale, benefiting even the unguided baseline. With visible-part cropping, feature guidance reduces CD from 0.0475 to 0.0430 and contact distance from 0.0213 to 0.0179, while LPIPS slightly worsens from 0.161 to 0.162. Feature guidance improves geometry under both crops without winning every metric.',
        '教学计算：(0.0475−0.0430)/0.0475≈9.47%是这个CD均值的相对下降，不是9.47%的完整恢复成功率。接触误差下降约15.96%，也不是隐藏所有点误差。表中没有给我们200个对象独立差值/置信区间，不能在此宣称统计显著或稳定提升。真实遮挡相关缺失也比人工半图截断更复杂。')
    t+='''<a id="F003"></a>

![Figure 3局部：仅第一件物体两种crop与列标签，PDF第5页；误差热图为预测到真值单向距离](assets/geometry.png)
'''
    t+=pair(5,'Figure 3 selected rows',
        '先固定同一物体，比较oracle与visible-part两行，再横向比较无引导与引导。网格蓝色为无引导、绿色为引导，灰色为真值；黄色叉为接触，红点是放大的一个接触，黑线连接它与预测最近表面点。热图只显示预测到真值的单向距离。',
        'For one object, first compare the oracle and visible-part rows, then compare unguided and guided columns. Blue denotes unguided geometry, green guided geometry, and gray ground truth. Yellow crosses are contacts; a red selected contact is enlarged with a black residual line to its nearest predicted surface point. Heatmaps show only prediction-to-ground-truth distance.',
        '不能把绿色读成低误差，绿色只是方法身份。黑线变短支持该局部更接近指定接触；单向热图不充分惩罚漏掉的GT结构，必须另看反向距离/完整表面。图片也没有证明每个案例都改善。原图其余对象不在此重复转载，可按第5页原图检视。')
    t+='''## 8. 真实实验：平均改善为什么仍会失败

<a id="T002"></a>

**Table II关键行列摘录，PDF第7页，单位cm，越低越好。** 表格列出7个名称类别，不擅自把它们当7段视频；全文说每物体有多段约10秒交互，独立视频总数本轮未核明。

| 方法 | bottle | milk | all |
|---|---:|---:|---:|
| Amodal3R | 1.32 | 1.42 | 1.18 |
| 本文Feature | 1.54 | 1.60 | 1.11 |

<a id="F004"></a>

![Figure 5局部，PDF第7页：成功与失败两行及完整列标签](assets/success-failure.png)
'''
    t+=pair(7,'Table II; Figure 5; §V-F',
        '真实数据的总体CD由1.18降到1.11厘米，但bottle从1.32恶化到1.54，milk从1.42恶化到1.60。Figure 5上行成功、下行失败，说明接触引导有时纠正长宽比例，有时把合理初值推向错误形状。',
        'On real data, overall CD drops from 1.18 to 1.11 cm, but bottle worsens from 1.32 to 1.54 and milk from 1.42 to 1.60. Figure 5 shows success above and failure below: contact guidance may correct aspect ratio but can also push a plausible initialization toward incorrect geometry.',
        '读图左→右：原始视频帧、裁剪输入、无引导、引导、GT物体；不要将GT物体照片当输出渲染。下行是反例而非被省略的成功。总体下降约5.93%只针对表中的聚合CD；聚合权重、独立视频分母与误差条不足，不能变成机器人成功率。和BundleSDF/Vysics的对照也涉及有无形状先验与不同推理链，不是单一引导模块的等预算消融。')
    t+=pair(7,'§VI Conclusions and explicit limitations',
        '作者承认三条限制：结果可能只靠近而不精确通过接触；引导会产生伪影；drag式能量依赖无引导形状大体结构正确。稀疏接触补充了视觉，却没有让未知几何唯一可识别。',
        'The authors explicitly note that guided shapes may approach rather than exactly meet contacts, guidance can introduce artifacts, and drag-based energy assumes a roughly correct unguided structure. Sparse contacts complement vision without making all hidden geometry identifiable.',
        '最强反例：两个瓶子可见左半、20个接触及外部接触凸包完全相同，但背面分别有凹槽/无凹槽。两者通过同样接触约束，至多一个是实例真值。更小的J只能说明更贴参考/接触，不足以证明选对。这里的缺陷来自不可观测多解与参考表示偏置，不只是“泛化差”。')
    t+='''## 9. 代码核验与一周内最小复现

作者公开仓库包含baseline与feature引导演示，README、SETUP与脚本仅阅读，未安装依赖/权重。SETUP列测试环境NVIDIA A40、CUDA12.1；基础权重可能首次执行自动下载，不能自动启动。本机没有跑作者结果。关键配置差异是论文feature步长1，公开演示为5.0；脚本的feature开关与通用guidance_mode名称应联读，不能只按字符串判断实际模式。

**一周最小复现计划（未执行）：** 第1–2天用作者提供的一个小样例固定输入、mask、接触、模型版本与seed，人工核坐标/尺度；第3天比较无引导、论文步长1、demo步长5，同12步且完整记录反传次数；第4天只扰动一个接触或位姿；第5–7天在10个可获得完整GT的样例上重复并报告所有失败。先验证机制与配置，不声称重现200对象全表。记录墙钟、显存、生成次数、接触估计成本；提前得到用户允许与算力条件后才运行。

**必须保留的读后问题：** 多点/多层如何精确聚合，余弦倒数怎样数值稳定，reference噪声轨迹/seed如何共享，真实视频总分母及随机性结果，接触误差对性能的响应曲线，是否存在分离未知形状与位姿的估计。原文没有充分回答的，不用想当然补成实现事实。

## 10. 三任务迁移：先说明能插到哪里，再谈收益

以下全是**未运行研究假设**。共同原则是保留measured / inferred-contact / prior / unknown来源，不把生成面写成实测；真实遮挡通常与几何相关，不是均匀随机丢点。

### A. 二维完整mask与隐藏外观

目标输入：纸盒挡瓶子的单RGB、可见mask，另有标定的三维接触。插在现有三维amodal候选生成与二维mask输出之间：原RGB/mask→K个完整占据候选→接触兼容软筛选→按原相机投影→多个完整mask。输出需分开可见mask、隐藏mask及候选分歧，不能把纸盒区域整片抹掉。若没有三维标定或接触，只能借鉴“外部约束引导”的思想，不能直接套原式。

监督来自训练集同实例完整mask/扫描；推理引导不新增训练loss。若学习mask头，可见一致性加训练期完整mask监督，隐藏外观另由图像先验生成并标注推断。接触没有颜色，不能证明隐藏标签/纹理。成本为K次生成和渲染、标定及接触估计；最危险错配是接触投影在遮挡物上，但错误地把遮挡物颜色当目标隐藏外观。

### B. 可见三维重建

目标输入：瓶子的标定RGB-D短视频、实例mask和机器人运动。插在真实点云融合之后的几何纠正处：真实深度/空域保留为硬证据层，接触及其协方差为软因子，生成参考只补未测部分。输出含来源标签的可见mesh与隐藏候选。可见深度重投影与自由空间约束只对有效观测射线使用，返回后方仍未知；没有新训练时这些是推理拟合项。

必要条件是身份、位姿、尺度和时间同步。若为了接触对齐移动已测可见表面，应首先检查接触坐标而非抹掉深度。新损失若采用深度残差、contact robust penalty及参考保持，都是目标改造，不是原文loss。成本增加坐标联合优化、可靠性估计和候选渲染。UAV视频若对象运动而对应未跟踪，不能直接融合各帧接触/深度。

### C. 完整三维amodal

目标输入：柜中瓶子仅有两视角前半面与一次推碰视频。插在完整生成的第一阶段，但不只拖一个参考：固定K个不同隐藏结构候选，每候选用接触误差协方差形成软约束、真实可见面作保持约束；输出仍兼容全部证据的完整形状集合及未解决区域。完整GT只用于训练/校准/独立测试，不可用于推理挑真候选。

需要真模式在候选池内、刚体假设有效、接触确属目标、帧变换可靠。成本约为K倍首阶段采样，另计接触估计与校准；共享计算可能减少成本但未验证。最危险错配是把同一错参考复制K次当多样性；最强反例是同接触凸包不同背腔。接触能修局部，不保证拓扑、背面凹腔和完整形状真实。

### 匹配预算的最小判别实验

计划20个有独立完整扫描的刚体，固定输入视角、接触数20、8候选、骨干参数、12生成步及总反传/时间上限；实例级拆分，完整扫描仅评测。对照①直接源方法单参考引导（多余预算用于相同候选数，避免预算偷换）；②目标改造：多结构候选、接触可靠性、可见保持；③删可靠性但保留同K与参数；④删contact而用相同生成/排序预算。一次只归因一个因素，额外候选和约束的全因子对照按预算允许展开。

分开评价二维隐藏mask IoU/可见保持、实测三维残差、从未观测表面CD/F、接触误差、细孔/把手拓扑、真候选集合覆盖、误删率与总时间。阳性：隐藏扫描与可见面同时改善且噪声接触时不崩；阴性：contact distance降而隐藏扫描更差，说明代理/对应错配；无信号：真形状不在候选或所有接触不触及争议区，不能据此判方法有效。单报best-of-K会掩盖无法选中的问题，必须报可部署选择与集合覆盖两项。

## 11. 三个深层idea：挑战前提，不堆模块

1. **隐含前提检验：最近表面点是否真是应移动的部件？** 固定瓶子的真接触与图像，分别用结构正确/瓶颈错位/缺把手的参考；记录最近点部件归属、J与隐藏真误差。比较源最近点、部件/法向兼容软对应、删除兼容项，匹配同候选、反传数和预算。假设是初始拓扑错会使局部drag强化错部件。阳性为J下降与真误差背离、软对应仅在错配组修复；阴性为全部失败且软对应无改善，可能是候选支持缺真形；无信号为参考扰动未改变源点。贡献是对应归因；风险是语义标签引入额外监督需同预算标明。与原文关系：直接检验作者承认的参考大体正确前提。**高优先试验**，未运行。
2. **反事实失败诊断：错误坐标的接触能否把正确形状拉坏？** 保持RGB、真形状、接触个数与空间覆盖不变，只在物体坐标施加旋转/尺度偏差或把一个遮挡物接触归错对象。源式等权、带不确定性鲁棒接触、去鲁棒项三组；20实例、相同seed/12步/反传上限，报告可见破坏、隐藏误差及拒绝错误接触率。假设是系统目前可能把配准误差当形状缺口。阳性为等权J改善而真形恶化、鲁棒组保护真形；阴性为鲁棒组全拒绝也错失真接触，说明可靠性设计失效；无信号为偏差太小或梯度未影响形状。贡献是证据资格审计；风险是人为噪声不代表真实Vysics相关误差。关系：新增可靠性改造，不声称原文已有。**高优先试验**，未运行。
3. **三维amodal连接：接触究竟排除了哪些隐藏模式？** 构造同前视、同接触凸包但背腔不同的CAD对，保留8个不同结构候选；再增加一次真实侧视或针对争议区的新接触。比较单参考硬输出、多候选来源分离、删新证据，匹配生成与采集预算。假设是旧接触对凹腔无信息，只有真正命中争议区的新观测才可消歧。阳性为不可辨识时保留多解、新证据后真候选保留且错候选减少；阴性为未新增信息就自信选真或新证据误删真形，需检查泄漏/似然；无信号为新增视角仍看不到争议面。贡献是可被反证的完整形状状态，而非把合理单网格当真值；风险是对应或传感器失效。关系：扩展源单候选引导，不是其已验证结果。**有条件试验**，未运行。

三项均是同系初步研究假设，未完成穷尽查新，不给成功概率。非增量方向不是单纯更强contact loss，而是**可以拒绝、撤回、请求新证据的多模态完整形状估计**：当接触、深度与先验冲突时先问哪个来源错，允许结果保持未辨识。

## 12. 术语、结论与深层诊断卡

| 术语 | 直觉、根因与作用位置 | 删除行为与最危险场景 |
|---|---|---|
| generative prior 生成先验 | 从训练形状学来的可能结构，补足像素无法决定的隐藏面 | 无它只靠稀疏接触欠定；类别偏置/罕见拓扑时会补错 |
| flow matching | 用速度场把噪声变为形状；本篇在推理轨迹加能量引导 | 去引导仍有原速度场；大梯度可能破坏采样稳定 |
| drag-based guidance | 将参考源表面邻域的模式迁向接触邻域，修局部不兼容 | 去参考需重定义约束；最近点来自错部件时强化错误 |
| latent / feature / occupancy | 压缩状态/网络内部激活/空间占据，三者非同一坐标含义 | 互换会误把特征相似当物理吻合；粗格与细孔最危险 |
| sub-coarse-grid shift | 在细占据格移位再编码，避免粗latent只能整格移动 | 去掉定位更粗；不是无限亚像素精度，编码仍可失真 |
| inverse normalized cosine | 用特征方向相似性的倒数作为能量 | 换1−cos是另一目标；零向量/反向向量存在病态 |
| FPS 最远点采样 | 保留几何分散接触，减少重复约束 | 无它点密集处可能主导；不自动消除同轨迹相关偏差 |
| OBB / frame registration | 对齐不同重建的尺度与物体坐标 | 不转换接触就拉错位置；对称物体和错误OBB最危险 |
| one-sided Chamfer | 只问预测点离GT多远，漏掉GT部分不被充分罚 | 需另看反向/完整距离；省掉隐藏部件也可能好看 |
| identifiability 可识别性 | 不同隐藏真形能否产生同样图像与接触，限定结论上限 | 不处理会把低能量当真恢复；同凸包不同背腔是反例 |

| 诊断层级 | 本篇的答案 |
|---|---|
| 表面症状 | 单图完整形状合理，但宽度、隐藏表面与接触不符 |
| 第一层根因 | 可见图未量到隐藏面，生成参考和接触对应/坐标可错 |
| 第二层根因 | 投影与稀疏接触共同欠定；局部特征目标与实例真实形状不等价 |
| 方法作用点 | 无引导参考→最近源点→局部表示匹配能量→首阶段生成轨迹→网格 |
| 隐含前提 | 参考大体结构正确，接触属于该物体且尺度/位姿转换可靠 |
| 失败触发器 | 错部件、相关接触误差、粗格薄结构、梯度伪影、同接触异背腔 |
| 迁移必要条件 | 独立观测/先验来源分开；真实遮挡、对应与可辨识性分层评测 |
| 反证实验 | 固定真形只扰动坐标；错参考最近点；同凸包不同背腔与新增证据 |
| 证据边界 | 8页提取，关键3–7页核图式；200合成对象、真实独立视频分母未核；无本机复现/迁移实验 |

**论文真正留下的结论：** 稀疏物理线索可以在预训练三维生成过程中起作用，且选择引导空间会影响数值稳定与几何/外观权衡；这比只说“多模态融合更好”具体得多。但接触兼容、视觉合理、真实实例完整恢复是三层不同结论。对你的任务，应继承“外部约束进入生成”的接口，补上可靠性、来源、候选多解与反证，而不是照搬单参考后宣称找到了真背面。

**来源：** [arXiv元数据](https://arxiv.org/abs/2512.05079) · [v2 HTML](https://arxiv.org/html/2512.05079v2) · [作者代码](https://github.com/minghanz/ContactGen3D) · [研究长文](../contactgen3d.md) · [来源映射](source_map.json) · [提取说明](translation_notes.md)。
'''
    t+='\n## 公式索引\n\n'+'\n'.join(f"- [{e['id']}](#{e['id']})：p.{e['page']}，{e['original_number']}" for e in EQUATIONS)+'\n'
    return t


def main():
    text = make_reader()
    RD.mkdir(parents=True,exist_ok=True)
    (RD/'assets').mkdir(exist_ok=True)
    doc = r.r.fitz.open(WORK/'download-cache/ContactGen3D-2512.05079v2.pdf')
    figures=[]
    for i,(page,box,name,desc,block) in enumerate([
        (4,(310,47,558,125),'guidance.png','Figure 2 three guidance paths, caption excluded','S005'),
        (6,(53,49,297,151),'frames.png','Figure 4 complete coordinate conversion','S008'),
        (5,(51,64,558,181),'geometry.png','Figure 3 first object and complete column labels','S011'),
        (7,(55,155,297,278),'success-failure.png','Figure 5 success and failure with labels','S012')],1):
        doc[page-1].get_pixmap(matrix=r.r.fitz.Matrix(3,3),clip=r.r.fitz.Rect(*box)).save(RD/'assets'/name)
        figures.append(dict(id=f'F{i:03d}',page=page,file='assets/'+name,crop_pdf_points=box,
            source=desc,caption_block=block,license='arXiv nonexclusive distribution; no CC reuse claim',
            use='limited attributed excerpt for critical explanation',modifications='crop and 3x rasterization'))
    r.r.write(RD/'paper.md',text)
    mapping=dict(paper_title='Object Reconstruction under Occlusion with Generative Priors and Contact-induced Constraints',
        arxiv='2512.05079v2',source_format='pdf-text',date=DATE,
        source_pdf_sha256=r.r.sha(WORK/'download-cache/ContactGen3D-2512.05079v2.pdf'),
        pages=[dict(page=p,block_ids=[b['id'] for b in BLOCKS if b['page']==p],
            status='text extracted; independently paraphrased sections, not full translation',visually_checked=p in [3,4,5,6,7]) for p in range(1,9)],
        blocks=BLOCKS,equations=EQUATIONS,figures=figures,bilingual_pairs=[],
        tables=[dict(id='T001',page=5,source='Table I selected means'),dict(id='T002',page=7,source='Table II selected rows/columns')],
        glossary=[dict(term=x) for x in ['generative prior','flow matching','drag-based guidance','latent','feature','occupancy','sub-coarse-grid shifting','inverse normalized cosine','FPS','OBB','one-sided Chamfer','identifiability']],
        rights=dict(license='arXiv nonexclusive distribution',mode='independent bilingual critical companion; limited attributed figure excerpts',full_text_translation=False),
        omissions=['full references not reproduced','not a full-text translation','only four key figure excerpts','real video denominator and venue month unverified','code not executed; paper/demo step-size discrepancy retained'])
    dest=ROOT/'docs/html/longform/2026-12/contactgen3d-reader.html'
    r.r.previous.READER=RD/'paper.md'
    r.r.previous.READER_HTML=dest
    stats=r.r.previous.build_reader_html(mapping)
    output=dest.read_text(encoding='utf-8').replace('agt-reader/','contactgen3d-reader/').replace('2026-12/agt.md','2026-12/contactgen3d.md').replace('2612.12136v1','2512.05079v2').replace('AGT · 图文双语精读','ContactGen3D · 图文双语精读')
    soup=r.r.BeautifulSoup(output,'html.parser')
    for a in soup.select('main a[href]'):
        href=a['href']
        if not href.startswith(('#','https:','http:','mailto:')):
            path,sep,fragment=href.partition('#')
            a['href']=os.path.relpath((RD/path).resolve(),dest.parent).replace(os.sep,'/')+(sep+fragment if sep else '')
    for a in list(soup.select('.source-nav a')):
        if a.get('href')=='#guide-start': a.decompose()
    aside=soup.select_one('.contents')
    aside.find('strong',recursive=False).decompose()
    details=soup.new_tag('details',attrs={'class':'reader-toc','open':''})
    summary=soup.new_tag('summary'); summary.string='目录'; details.append(summary)
    for c in list(aside.contents): details.append(c.extract())
    aside.append(details)
    style=soup.new_tag('style'); style.string='.reader-toc>summary{cursor:pointer;font-weight:600;padding:8px 0}.source-nav{display:flex;flex-wrap:wrap;gap:8px}.source-nav>strong{flex-basis:100%}'
    soup.head.append(style)
    script=soup.new_tag('script'); script.string='if(matchMedia("(max-width:900px)").matches)document.querySelector(".reader-toc").open=false;';soup.body.append(script)
    r.r.write(dest,str(soup))
    r.r.save(RD/'source_map.json',mapping)
    r.r.save(WORK/'reader-stats.json',stats)
    r.r.write(RD/'translation_notes.md','''# ContactGen3D提取、许可与证据说明

- 阅读2512.05079v2，8页文本PDF；全部页提取与渲染。HTML恢复双栏阅读顺序；本轮实际视觉核对PDF3、4、5、6、7页。第1/2/8页提取不等于每图视觉验收。
- arXiv非独占分发许可，不冒称CC BY。独立中文/英文释义，不是原文转录或全文翻译；四个有页码/坐标的小范围图摘录用于批评讲解，不重刊完整图集或全文。正文与关键图解释逐段对应，额外教学分析另列。
- 原Eq1–4及未编号余弦倒数定义以HTML/PDF核对；长式只按逻辑分行。D不是1−cos；反向向量、零范数病态未擅补数值稳定项。标量梯度算例非原采样器实现。
- 合成Table I单位立方体，Table II厘米。Figure3热图单向；颜色身份不是误差。真实独立视频分母、正式出版月份、多层/多点聚合细节未核明，保留未知。
- 代码README/SETUP/演示脚本已读，未运行。论文feature步长1，demo为5；不宣称复现。权重/依赖许可另核，不自动下载或启动GPU。
- 源公式、事实、我们的解释与迁移假设分开。所有20实例/8候选方案与三个ideas均未运行，无成功概率。接触来自估计不是完美测量，生成可行不等于实例真形。
- 桌面/手机截图及交互验收见当日audit；静态检查不冒充视觉通过。仅完成2026-12-27新读本，不宣称重写旧文。
''')
    longform='''# ContactGen3D研究长文：稀疏接触如何约束完整形状，为什么仍不能辨识真背面

阅读日期2026-12-27；原始出处arXiv:2512.05079，首发2025-12-04，读v2（2026-08-28）；作者标IROS2026，正式出版月份未核。独立研究分析与[图文双语伴读](contactgen3d-reader/paper.md)分别归档；新文章不替换或缩短历史研究长文。所有实验与迁移未运行。

## 问题、根因与源工作位置

遮挡图到完整三维是欠定逆问题：可见轮廓与纹理对背面是多对一映射，类别先验可以提供合理性，却不能提供实例真实性。第一层表现是宽度、底部、背部几何猜错；第二层是信息不可观测与目标错配，生成模型奖励常见形状/图像兼容，不强制接触发生在边界。接触物理增加的是稀疏边界约束，未增加密集隐藏扫描。真实交互估计的接触又依赖位姿/动力学，不能当完美触觉真值。

相对Amodal3R，本文不重训遮挡生成器，而在第一阶段flow中引入drag式局部表示能量；相对Vysics，本文用生成先验补足稀疏物理辨识；相对SimuScene，本文使用真实交互估计而非仅对静态生成场景做内部仿真。上述相对关系来自原文机制比较，不是完整2026文献的新颖性证明。

## 作者设计的逆向解释

我们的解释是：最终mesh优化容易离开先验支持，因此把局部几何条件拉回生成内部；接触仅说目标处应该是边界，不说是哪类局部表面，于是从无引导参考找最近源点，再借其邻域表示。这个设计降低手写几何能量需求，却把参考大体结构正确、最近点有意义当作核心前提。特征空间短梯度路径缓解数值噪声，但只在16³粗格；更高空间精度的体素路径反而可能因长反传损伤外观。

## 三层表示与误差传播

RGB/mask→无引导参考→最近源点→目标局部表示差→采样latent更新→64³占据→第二阶段细节mesh，是生成链。Vysics视频→物体位姿/接触→OBB尺度匹配→FoundationPose细化→生成坐标接触，是证据链。两链在局部能量相遇；如果配准错，正确形状可能被改坏；如果拓扑错，接触可能被配到错误部件；若候选支持集没有真形状，最小化能量只挑到更兼容的错误模式。

推理能量不是训练loss。Jvox匹配占据邻域，Jlat匹配重编码参考latent，Jfeat匹配中间激活方向。余弦倒数同向为1、正交为2、反向奇异，不能误换1−cos。特征方向相似不保证精确表面接触，作者明确承认近而不准。多接触/多层聚合及稳定化未从正文充分核出，不补造实现。

## 实验回答与没有回答的事

200GSO对象/半图遮挡/10个隐藏GT表面点，能比较理想接触下引导空间与裁剪先验。visible-part特征CD0.0475→0.0430、接触距离0.0213→0.0179，LPIPS0.161→0.162；支持几何收益与外观权衡。oracle中心/尺度泄漏说明裁剪本身是隐含形状条件；人工半图不等于真实结构相关遮挡。体素/latent每步三次引导与feature无复发不是等梯度预算，未给墙钟就不宣称效率严格胜出。

真实TableII总体CD1.18→1.11cm，但bottle与milk变差；7名称类别不等于7独立试验，视频分母未核。单最大可见帧生成与额外RGB-D视频、运动、Vysics的完整系统不同预算。Figure3单向热图不充分惩罚漏结构，Figure5失败例要求保留参考/坐标错误解释。公开脚本feature步长5与论文1冲突，足以阻止“下载代码即复现”的说法。

## 最脆弱前提与后续方向

同可见面同接触凸包但不同背腔构成强反例：全部通过局部接触，不能由低J得出实例真实。最应优先验证参考对应、坐标可靠性与未知区支持，而非先堆更强loss。非增量方向是带来源、可拒绝证据、可保留多个拓扑并能请求反证测量的完整形状估计；接触和新视角只在能区分候选时提供辨识。

'''
    longform+=text[text.index('## 9.'):text.index('**来源：**')]
    r.r.write(BASE+'/contactgen3d.md',longform)
    print(json.dumps(stats,ensure_ascii=False))


if __name__=='__main__': main()
