"""Build the source-grounded Axolotl3D teaching companion."""
from __future__ import annotations
import importlib.util
import json
import os
from pathlib import Path

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('p27',HERE/'publish_dec27.py')
p=importlib.util.module_from_spec(spec)
spec.loader.exec_module(p)
ROOT=p.ROOT
DATE='2026-12-28'
WORK=ROOT/f'.work-{DATE}'
BASE='docs/md/longform/2026-12'
RD=ROOT/BASE/'axolotl3d-reader'
pair,equation=p.pair,p.equation
core=p.r.r
shell=core.previous

def make_reader():
    t='''<a id="guide-start"></a>

# Axolotl3D：图像看不全、点云缺一块，怎样补成完整三维物体？

2026-12-28精读 · 中文先行教学伴读 / English explanatory companion

**论文：** Axolotl3D: a Unified Framework for Faithful 3D Shape Completion。Anita Hu、Maria Shugrina。原始出处arXiv:2607.20660，**首发2026-07-22**，本次读v1，共32页（含参考文献和补充材料）。作者记录标Accepted to ECCV 2026；正式出版月份尚未独立核实。首发月份2026-07与阅读月份2026-12分别保留。

**先回答与你的任务的关系：** 这篇直接做**不完整观测条件下的完整三维形状补全**。可见图像说明物体长什么样，残缺点云给出一部分空间位置，相机将不同视角对齐，遮挡mask防止把前景遮挡物读成目标。最值得借鉴的是“哪些输入有资格影响完整形状、不同证据怎样进入同一个生成器”。它不输出纹理，也没有证明从未观测的背面是真实实例背面。二维amodal mask需要把完整形状再投影；可见三维需要检查输出是否保住测量；完整三维amodal是最直接的研究联系，但仍存在多解。

**贯穿教学输入：** 桌上的玩具马被纸盒挡住腹部与两条后腿。两张RGB里能看到头、前腿和一部分背；有可见/遮挡mask、标定相机，以及深度反投影出的残缺点云。我们想得到完整马形，但不能把“模型补出四条腿”当成“这只马的四条腿都恢复正确”。此场景与下文小数字是教学假设，不是作者额外实验。

**阅读方式与许可：** 以可提取文字的32页PDF为基础，官方HTML恢复阅读顺序和公式，关键图式用PDF图像核对。中文与英文均为独立释义，逐段对应；额外中文教学解释是我们的分析。不是原文全文翻译。arXiv为非独占分发许可，不冒称CC BY；仅使用少量有页码与裁剪记录的关键图局部作批评讲解。参考文献不逐条翻译，完整定性图集不重刊。未运行模型、训练、GPU或迁移实验。

## 1. 摘要与引言：补全为什么不能只靠更强生成先验
'''
    t+=pair(1,'Abstract; §1 Introduction pp.1–3',
        '作者针对只有局部图像和部分几何时的完整形状生成。单图三维生成有强类别先验，却可能忽略已知几何；只靠残缺点云又缺少外观和类别线索。Axolotl3D让图像、相机、可见性mask和点云共同条件化一个预训练三维生成模型，覆盖单视图、多视图及编辑。',
        'The paper studies complete shape generation from partial visual and geometric observations. Single-image generation offers strong category priors but may disregard known geometry, while partial points lack appearance and semantic cues. Axolotl3D jointly conditions a pretrained 3D generator on images, cameras, visibility masks, and points for single-view completion, multiview completion, and editing.',
        '两层为什么：第一层，纸盒后面没有马腿像素，点云也没有返回；第二层，成像是多对一的，可见马头无法唯一决定后腿姿态。先验提供可能性，点云提供部分实例约束，二者都不能单独消灭不可观测多解。源任务输出完整shape，不是只把测得点连成面。')
    t+=pair(3,'§2 Related Work; §3 opening p.4',
        '相关路线包括图像到三维、点云补全和遮挡感知的生成。作者在Hunyuan3D 2.1的形状VAE与flow生成骨干上增加多模态条件通道，并以统一的数据合成覆盖不同缺失方式。工作重点是让已有生成先验服从更多输入，而不是从零训练一个新的三维表示。',
        'Related lines include image-to-3D generation, point completion, and occlusion-aware generation. The method adds multimodal conditioning to the shape VAE and flow backbone of Hunyuan3D 2.1, and synthesizes diverse missing-observation regimes during training. Its focus is stronger conditioning of an existing generative prior rather than a new 3D representation trained from scratch.',
        '反向重建作者思路：先保留大模型的完整形状先验，再补“图像在哪里看、哪些像素可信、哪些点已知”三个接口，最后用多种缺失组合教模型不要只依赖某一种输入。此段是设计解释，不是作者思想过程的历史事实，也不是穷尽查新的创新性判定。')
    t+='''## 2. 总流程：先把每个输入送到正确位置

<a id="F001"></a>

![Figure 2架构主体，PDF第5页：图像与点云两路条件，经掩码cross-attention进入形状生成器](assets/architecture.png)

| 马的输入 | 变成什么 | 为什么需要它 | 不能替代什么 |
|---|---|---|---|
| 最多6张RGB | DINOv2局部视觉token | 识别头、腿、整体类别与局部外观 | 不是隐藏面的深度测量 |
| 每张相机参数 | 每像素Plücker射线编码，加到视觉特征 | 区分相似像素来自哪条空间射线 | 不校正错误外参/尺度 |
| 有效观测mask | 14×14 patch级有效标记 | 排除被遮挡的图像条件 | 不直接屏蔽错误点云token |
| 残缺点云P | VecSetX固定长度几何token | 将可见表面的位置带进生成器 | 不是完整mesh，也不是无噪真值 |
| 随机形状latent与时间 | DiT里的shape token | 从先验逐步生成完整形状 | 不是把未测区域变成实测 |

'''
    t+=pair(5,'Figure 2; §3.1 pp.5–6',
        '图像特征与相机编码相加后，经视觉专用FFN和模态标记；点云经VecSetX后进入另一专用FFN和模态标记。两路token拼接，作为DiT cross-attention的键和值；生成中的shape token是查询。最后由ShapeVAE解码成完整形状。',
        'Image features receive camera embeddings, a visual FFN, and a modality embedding. VecSetX point features pass through a separate FFN and point-modality embedding. Concatenated tokens provide keys and values for DiT cross-attention, while evolving shape tokens provide queries. The ShapeVAE finally decodes a complete shape.',
        '读图从左上蓝色图像路和左下点云路开始，沿加号到中间竖排条件token，再看右侧latent→DiT→VAE→椅子。下方灰/蓝小格是attention有效性，不是置信度热图。雪花表示对应模块冻结；不能据此声称整个模型都不训练。输出椅子只是架构示意，非贯穿马例的实测结果。删去模态标记会让共享attention更难区分“视觉描述”与“空间几何”，这是结构动机，原表未独立消融该标记。')
    t+='## 3. 相机编码：同一个像素特征到底从哪里看见物体\n'
    t+=equation(5,'Eq.(1)',r'\mathbf p_{u,v}=\left(\mathbf o\times\mathbf d_{u,v},\;\mathbf d_{u,v}\right)\in\mathbb R^6',
        r'$\mathbf o$是相机中心，$\mathbf d_{u,v}$是该像素对应射线方向；前3维为线矩、后3维为方向。这是**条件表示**，不是训练loss。每像素先形成射线编码，平均池化到图像特征分辨率，经线性层后加到DINOv2特征。所有相机与点必须在兼容坐标系。**教学手算：** 若$\mathbf o=(1,0,0)$，$\mathbf d=(0,0,1)$，则$\mathbf o\times\mathbf d=(0,-1,0)$，编码为$(0,-1,0,0,0,1)$。沿该射线移动起点不改变线矩，表示同一条空间直线；只读方向会丢掉不同平行射线的位置。它不额外测出纸盒后的腿。')
    t+=pair(5,'§3.1 Visual Encoding; camera ablation §4.5 p.13',
        '相机编码旨在让多视角视觉特征具有共同空间依据。无相机对照用可学习的逐视图embedding替代Plücker编码，仍保留每张图的身份；不能称为完全没有视图信息。多视图时部分指标变化很小，作者认为网络也能从多图外观推断相对相机关系。',
        'Camera embeddings give multiview features a common spatial reference. The no-camera variant replaces Plücker embeddings with learned per-view embeddings, so it still knows view identity. Some multiview metrics change little, which the authors interpret as evidence that visual cues can also reveal relative camera positions.',
        '马例：两张图都有一条细腿，射线帮助网络判断它们可能对应同一条腿还是不同腿。外参错会把原本一致的点/图强行解释成两个位置，错误进入后续共享token。相机编码只提供线索，不是显式三角化保证。删去射线并不使所有重建必然失败，消融数字必须允许这种反例。')
    t+='## 4. 遮挡mask：先排除坏像素，仍要问点云有没有错\n'
    t+=equation(6,'Eq.(2)',r'\begin{aligned}&\operatorname{CrossAttn}\\&\quad=\operatorname{Softmax}\left({QK^\top\over\sqrt D}+B\right)V,\\&Q=ZW_Q,\quad K=FW_K,\\&V=FW_V.\end{aligned}',
        r'$Z$是当前shape token，$F$是拼接后的条件token，$D$为每个attention head维度。$B$在被遮挡视觉token处为$-\infty$，在有效视觉token及**全部点云token**处为0。每个14×14图像patch只有完全未遮挡才有效；背景也被视为未遮挡以学习自由空间线索。**教学手算：** 一个查询面对三个条件的logit为(2,1,0)，中间对应遮挡纸盒。屏蔽后权重约为(0.881,0,0.119)，不是原来的(0.665,0.245,0.090)。坏像素直接贡献归零；余下信息重新归一化。若所有有效图像都没有后腿，attention仍不能创造真实测量，只能用点云与先验。')
    t+=pair(6,'§3.1 Masked-biased Cross-Attention',
        'mask作用在条件cross-attention的视觉项，点云编码由于固定长度而不被此mask逐点遮掉。背景参与条件，作者用它帮助学习自由空间；这是学习到的约束作用，不是一个显式保证输出绝不侵入空域的硬几何投影。',
        'The mask affects visual entries in conditioning cross-attention. Fixed-length point encodings are not individually masked by this image mask. Background tokens help the model learn free-space constraints, but the architecture does not implement a hard geometric projection guaranteeing zero violations.',
        '两层缺陷：第一层，错误深度在纸盒边缘产生一串假点；第二层，图像可见性与几何可靠性不是同一变量，固定长度点token混合了多个点，不能由一个像素mask简单对应删除。链条为有效RGB/残缺点→联合token→训练flow条件化→完整shape→可能保住已知几何，也可能追随假点。最危险触发器是系统性深度错、错实例点和跨视角未对齐，不能只说“泛化差”。')
    t+='''## 5. 几何编码和生成：条件不是最终网格顶点

'''
    t+=pair(6,'§3.1 Geometry Encoding and Multi-Modal Fusion; Appendix A.1 p.21',
        'VecSetX把无序点集变为固定长度latent codes。图像与点特征分别经过gated FFN，统一到1024维，再加入各自的模态embedding。生成器在这些条件下更新形状latent，VAE负责从latent解码表面。',
        'VecSetX maps an unordered point set to fixed-length latent codes. Separate gated FFNs map visual and geometric features to 1024 channels before modality embeddings are added. The generator updates shape latents under these conditions, and the VAE decodes their surface representation.',
        'token是网络能读的向量，不是一枚网格顶点；1024是通道宽度，不是点数。马背上的某个测量点会影响几何编码，却没有“该顶点被硬钉住”的保证。误差传播可能来自编码丢细节、融合不采纳几何、flow先验偏置或VAE解码平滑，不能把输出缺腿都归因图像遮挡。')
    t+=equation(21,'Eq.(3)',r'\begin{aligned}&\operatorname{FFN}(x)\\&\quad=W_2\left(\operatorname{SiLU}(W_1x)\odot(W_3x)\right)\end{aligned}',
        r'一支变换后经SiLU门控，另一支保留可调内容，逐元素相乘后投影。SiLU为$z\,\sigma(z)$；它决定特征经过多少，不是物理可见概率。PDF文字提取曾破坏括号，但实际页面排版清楚，已用页面图像与HTML核对，不能把提取问题说成论文公式坏了。原文矩阵维度与列向量写法的约定仍需查实现。教学上两支为(0.5,1)与(2,3)时门控积为(1,3)，移除门控会改变条件变换，但原表未隔离其独立贡献。')
    t+='''<a id="F002"></a>

![原Eq3的PDF局部，PDF第21页；用页面图像核对文本提取丢失的括号](assets/ffn-source.png)

**中文图注独立释义：** 这是原PDF公式与变量说明的局部，页面公式清楚，用它核对上方转写；自动提取文本不可靠，不代表原页面有误。<br>
**English caption paraphrase:** This excerpt shows the equation and adjacent variable definitions in the PDF. The rendered formula is clear and checks the transcription above; unreliable text extraction does not imply a damaged source page.

**训练与推理必须分开：** 论文微调flow生成骨干，新增条件层从头训练；DINOv2、点编码器和VAE的冻结状态以架构为准。正文没有单独展示一个新的“Axolotl专属flow训练loss”公式，我们不补造。相机编码与attention bias是表示/推理计算，不能叫监督loss。推理用50个采样步、CFG=5，训练CFG drop=0.1；CFG调条件强度，不提供额外观测。完整训练为407k形状、500k步、batch16、8×A100、AdamW学习率1e−5，不能描述为一周可轻松重训。

## 6. 训练怎样让模型处理不同缺失：不仅随机挖洞

<a id="F003"></a>

![Figure 3三类数据合成，PDF第7页：稀疏/遮挡、大区域点丢弃、局部编辑](assets/augmentation.png)
'''
    t+=pair(7,'Figure 3; §3.2 pp.7–8',
        '训练时等概率采样三类条件：稀疏视图/遮挡、大区域点云丢失、局部编辑。第一类按可见性删点并对图像施加遮挡；第二类沿随机轴大块丢点，同时排除会直接看到缺失区的相机；第三类移除编辑框内的点，在其他视图屏蔽编辑区，让指定修改视图提供新形状提示。',
        'Training samples three equally likely regimes: sparse views and occlusion, large-area point dropout, and local editing. The first removes points by visibility and masks images. The second drops a large geometric region and excludes cameras that would directly reveal it. The third removes points inside an edit region and masks that region in other views, leaving a designated modified view as the shape-edit cue.',
        '按图中三列分别读上方点云、下方图像：灰块是遮挡/屏蔽，不是目标颜色。左列有些点本来可测却随遮挡去掉；中列不是独立均匀删点，而是整片表面缺失；右列人为让一个视图独享编辑线索。马例中，大块后腿缺失迫使模型学会从头身推断，而不是复制局部点；但训练缺失仍由合成规则定义，不等于覆盖所有真实MNAR遮挡。')
    t+=pair(7,'§3.2 Sparse Views & Occlusions; pp.8 editing',
        '稀疏/遮挡分支中，额外图像mask概率为0.5；单视图遮挡概率0.25，多视图为1。训练相机从每形状150个渲染视角中采样。局部编辑的完整提示是用户希望生成的结构，不是对真实隐藏面的独立观察。',
        'In the sparse/occlusion regime, additional image masking uses probability 0.5; occlusion probability is 0.25 for single-view and one for multiview. Cameras are sampled from 150 rendered views per shape. A complete edited-view cue expresses a desired structure, not an independent measurement of a real hidden surface.',
        '监督从完整训练mesh来，缺失输入由它合成，所以能学到“给定这些条件时什么形状合理”。这不等于部署时用不到完整监督，也不等于编辑结果证明恢复实例。真实遮挡与部件/摆放相关；如果训练马总是完整四腿，测试断腿玩具可能被先验修成四腿，视觉漂亮但事实错误。')
    t+='''## 7. 主实验：先看比较条件，再看数字

**问题→设计→答案：** 增加几何与遮挡条件，能否在完整形状几何上优于现有方法？作者在Toys4K和OmniObject3D，用单视图/6视图、有/无遮挡四种条件比较。前者数据集约4k对象/105类，后者约6k/190类；这是数据集规模，正文未在此清楚给出每个评估格的实际有效对象分母，不能直接写成“4000次/6000次独立评估”。

测量点来自渲染深度反投影，本文/ShapeR为8192点，Hy3D-Omni最多2048点，SAM3D用518×518×3 pointmap；Amodal3R不接收点。Hy3D-Omni另用Pix2Gestalt先补输入图、多图时选最好的一张；ShapeR还接收caption/类别。**这是完整方法的配置比较，不是所有方法同输入同工具同算力。** 表3另控制2048点，局部缓解点数混杂，但不自动消除其他差异。

评估先将网格归一化到[-1,1]、再ICP对齐，分别采100万表面点；F-score阈值0.05，vIoU网格64³，表中CD显示为**CD×10**。这些都不是厘米。ICP帮助比较形状，也可能掩盖原坐标放置错误；附录Table5另给不做ICP结果。

<a id="T001"></a>

**Table1关键行列，PDF第10页；↑越大越好，CD×10↓越小越好。** 为清晰不复制完整表，保留能检验主张的三种遮挡条件。

| 数据/条件 | 方法 | F-score↑ | vIoU↑ | CD×10↓ |
|---|---|---:|---:|---:|
| Toys4K，单视图遮挡 | ShapeR | 0.7453 | 0.2285 | 0.4622 |
| 同上 | Axolotl3D | 0.9046 | 0.3265 | 0.2402 |
| Toys4K，6视图遮挡 | ShapeR | 0.9190 | 0.4002 | 0.2040 |
| 同上 | Axolotl3D | 0.9689 | 0.4187 | 0.1448 |
| OmniObject3D，6视图遮挡 | ShapeR | 0.9532 | **0.4123** | **0.1443** |
| 同上 | Axolotl3D | **0.9755** | 0.3967 | 0.1467 |
'''
    t+=pair(10,'Table 1; §4.3',
        'Axolotl3D在Toys4K遮挡条件有较强结果；OmniObject3D六视图遮挡时F-score更高，但ShapeR的vIoU和CD更好。三种指标对细表面、覆盖与体积有不同敏感性，不能把“部分指标领先”压成“所有场景各项最优”。',
        'Axolotl3D performs strongly under Toys4K occlusion. For six-view occluded OmniObject3D, it has higher F-score, while ShapeR has better voxel IoU and Chamfer distance. These metrics emphasize different aspects of surface matching, coverage, and volume, so partial advantages do not imply dominance on every metric.',
        '教学计算：Toys单视图表中CD×10由0.4622到0.2402，相对下降约48.0%，只是这个平均距离的变化，不是48%的实例恢复成功率。Omni多视图反例说明表面阈值内点比例提高，仍可伴随体积/距离变差。没有每例配对误差和推断检验，不宣称统计显著。')
    t+='''## 8. 预测深度实验：忠实于输入，也可能忠实于错误

<a id="F004"></a>

![Figure 5局部比较，PDF第13页：预测深度带来的几何条件与输出，最后一行展示严重错误输入](assets/depth-failure.png)
'''
    t+=pair(13,'Figure 5; Table 2 p.10; §4.3',
        '预测深度测试先把DepthAnything3输出按每场景的scale/shift对齐到GT深度，再用GT相机反投影。Table2是在Toys4K、无额外遮挡条件；本文F-score为0.7616，加入特定相机扰动后0.7620。这支持该实验范围内的稳定性，不能解释成不需要标定、真实深度或任意相机的鲁棒恢复。',
        'The predicted-depth test aligns DepthAnything3 output to ground-truth depth by per-scene scale and shift, then backprojects it with ground-truth cameras. Table 2 uses Toys4K without additional occlusion. F-score is 0.7616, or 0.7620 under the specified camera perturbations. This supports stability within that setup, not uncalibrated recovery under arbitrary real depth or cameras.',
        '读图每行先看左侧输入RGB、再看稀疏蓝点，再横向读各方法两面输出。蓝色是统一渲染材质，不代表可靠度；最后一行输入点已严重畸变，输出跟随了错误几何。图没有逐点真值热图，不靠视觉判断哪边精确多了几毫米。源图直接说明“更遵守点”有条件：点要值得遵守。马的假后腿点会变成完整shape错误，mask不能自动救回。')
    t+='''**控制与代价：** 相机扰动为10°旋转、10%平移尺度、高斯噪声及焦距±5%的设置，不包括所有系统性标定误差。GT对齐消除了部分单目尺度歧义，真实部署不一定可得。表3在同2048点下，Toys单视图遮挡F-score本文0.8738、ShapeR0.6956；支持不是仅靠8192对2048点数差，却仍不能排除模型、文本、训练与工具不同。预测深度实验与主遮挡实验不能拼接成“预测深度且强遮挡已全面验证”。

## 9. 消融：真正删掉了什么，比“去掉模块下降”更重要

<a id="T002"></a>

**Table4，PDF第14页，本表与Table1独立保留原数值，不混抄。** 这里只摘F-score与vIoU，完整CD见原文。

| 变体 | 实际改变 | 单视图F↑ | 多视图F↑ | 多视图vIoU↑ |
|---|---|---:|---:|---:|
| w/o Points | 去点条件，**同时移除多模态融合层** | 0.8074 | 0.9097 | 0.2881 |
| w/o Mask | 去图像attention mask bias | 0.8968 | 0.9655 | 0.4151 |
| w/o Camera | 射线编码换逐视图learned embedding | 0.9002 | **0.9689** | 0.4153 |
| Full | 全条件 | **0.9036** | 0.9688 | **0.4185** |
'''
    t+=pair(14,'Table 4; Figure 7; §4.5 pp.12–13',
        '去点变体损失最大，但它还改变了融合层，不能将全部差异严格归因点信息本身。去mask数值变化较小；去camera在多视图F-score甚至略高0.0001。整体结果支持几何条件的重要性与部分互补性，不支持“每个模块在每项指标都严格必要”。',
        'The no-points variant drops the most, but also removes fusion layers, so the entire difference cannot be assigned solely to point information. Removing masks causes smaller numerical changes. The no-camera variant is even 0.0001 higher in multiview F-score. The study supports useful geometry and complementary conditioning, not strict necessity of every module for every metric.',
        '应问的问题→实验设计→能答什么：点信息有无价值→去点/融合联合改动→只能答联合配置；mask有无影响→只去bias→能看当前测试范围；相机几何有无独立价值→换view embedding→仍保留视图身份。马例想隔离点可靠性，应保持层数、token数、参数和训练预算，只打乱点与图像对应，并另做点噪声干预。这样的反证才检验究竟用了什么。')
    t+='''## 10. 应用与补充材料：完整mesh可用，不等于隐藏真形已核
'''
    t+=pair(26,'§4.6; Appendix C.3 Figure 11',
        '单图应用用SAM2分割目标与地面，MapAnything估点和相机，再通过地面法向与主轴对齐到训练约定；没有地面时可用OrientAnything v2，但可能要人工纠正。补充图标题写自动流程，正文保留了这个人工纠正条件。',
        'The single-image application uses SAM2 for object and ground masks, MapAnything for points and cameras, and ground-normal plus principal-axis alignment to match training conventions. OrientAnything v2 can replace the ground-based orientation step, but manual correction may be needed. This qualification remains relevant despite the automated-pipeline figure caption.',
        '坐标链是RGB→mask→点/相机→方向/中心/尺度→生成→逆变换。地面估错使马侧躺，主轴的正负模糊可能让前后颠倒，错误不是补全网络能保证纠正的。项目网页的演示描述还提到Pi3X，读本以所读v1 PDF/HTML方法为准，不把网页演示实现混成论文统一协议。')
    t+=pair(27,'Appendix C.4 capture and simulation',
        '真实采集演示人工挑选代表视图；用单图DepthAnything3避免多图深度对齐问题，将深度scale/shift对齐到Gaussian splat场景深度，人工定向后归一化。裁剪多视图条件下还关闭了camera conditioning。得到完整mesh后放进混合splat/mesh模拟，展示可用性。',
        'The capture demonstration manually selects views, uses single-image DepthAnything3 to avoid multiview depth inconsistency, aligns depth scale and shift to a Gaussian-splat scene, and manually orients the points before normalization. Camera conditioning is disabled for the cropped multiview inputs. Completed meshes are then used in mixed splat/mesh simulation as a usability demonstration.',
        '不能把它写成“全自动、全camera-conditioned、野外真实隐藏面有GT”的测试。仿真物体不会从缺口漏出，最多说明拓扑更适合模拟，不能说明碰撞边界、质量分布或隐藏凹槽与实物相同。编辑图是指令；由它生成的新腿也不是测量。')
    t+='''**补充处理公式与算法（证据范围）：** 附录B先剔除大部包在其他组件内部的mesh组件，再采外表面；Algorithm1用粗z-buffer、归一化深度容差0.05、跨视图OR判可见性。OR只问至少一次可见，不证明所有跨视图对应可靠。表面内部剔除也意味着真实封闭内腔不是该输入采样的直接证据。
'''
    t+=equation(22,'Eq.(4)',r'f_{i,j}={|V_i\cap V_j|\over|V_i|}',
        r'$V_i$为填充体素的组件体积；交叠比达到0.95可删内部组件。分母是组件i，交换i/j结果通常不同。若i体积100、其中96在j中，比为0.96；删除的是训练采点来源，不是部署时证明那个零件不存在。')
    t+=equation(24,'Eq.(5)',r'V_{\mathrm{occ}}=s^3 V_{\mathrm{obj}}',
        r'为测试的三维遮挡基本体定体积，$V_{\mathrm{obj}}$实际为对象轴对齐包围盒AABB体积，并非mesh实体体积；s是相对线尺度。s=0.5时遮挡体体积是AABB体积的1/8，不是遮挡图像50%。屏幕遮挡比例仍受相机与位置影响。附录未编号的box/球/柱/锥尺寸公式是满足这个体积的几何换算，非训练loss；以下保留。')
    t+=equation(25,'unnumbered primitive dimensions, Appendix C.1',r'\begin{aligned}l_i&=r_i\left({V_{\mathrm{occ}}\over r_xr_yr_z}\right)^{1/3},\\&\quad i\in\{x,y,z\},\\r_{\mathrm{sphere}}&=\left({3V_{\mathrm{occ}}\over4\pi}\right)^{1/3},\\r_{\mathrm{cyl}}&=\left({V_{\mathrm{occ}}\over2\pi a}\right)^{1/3},\\r_{\mathrm{cone}}&=\left({3V_{\mathrm{occ}}\over\pi a}\right)^{1/3}.\end{aligned}',
        r'上方box的$r_i$是随机长宽高比例，$l_i$是实际边长；下方半径符号加下标只为辨别各基本体，原文各写r。圆柱的高/直径比为a，圆锥高/半径比为a；两种a定义不同，故体积公式的系数不同。属于合成数据协议；改尺寸影响遮挡分布，不自动改善恢复。已用第25页图像核对自动提取中损坏的分式与指数。')
    t+=equation(25,'Eq.(6), displayed across pp.25–26',r'F_m={\sum M_{\mathrm{occ}}\over\sum M_{\mathrm{obj}}},\qquad F_c={\sum M_{\mathrm{obj}}\over R^2}',
        r'$F_m$为物体前景中被挡比例，$F_c$为整幅图里物体覆盖比例。Hy3D-Omni有遮挡时选最大$F_c(1-F_m)$的视图，无挡时选最大$F_c$；这是基线输入选择规则，不是本文训练loss。教学例：A覆盖0.4、遮挡0.5，得0.2；B覆盖0.3、遮挡0.1，得0.27，选B。更大物体投影不总是更多有效信息。公式在第25页、变量解释延到26页；文本提取损坏已用实际页面核对，不是原页公式有错。')
    t+='''## 11. 讨论、局限与一周内能做的复现

作者附录E（pp.28–29）明确：训练相机距离/内参固定且要求物体在画面内；薄结构可断裂、平滑或变粗；没有显式噪声输入训练；极稀疏而锐利的SfM点也不是训练输入分布。输出只有形状，**无纹理**。这使“忠实补全”必须拆成保住正确测量、排除遮挡伪证据、未知区保持合理三个层次；前两项做得好仍不证明第三项是真实实例。

**代码证据：** 已读取NVIDIA官方项目页，核到Paper/Suppl链接，未见可公开运行的Axolotl3D代码入口；VecSetX有独立上游链接，不等于完整本文实现开源。曾试探的非官方猜测域名返回404，已丢弃，不能作为出处。公开代码是优先条件，本次因直接任务关联及完整证据选择该文，同时明确牺牲了可运行性；不伪称已复现。

**一周最小复现计划，未执行：** 第1天重算本文表格差值并核可见性/相机坐标；第2–3天用20个可合法使用且有完整扫描的对象合成RGB、mask、真点和可控错点，保存同实例真值划分；第4天在已有可运行基线固定8192点、相同候选数与50步，检查mask与点冲突；第5–7天做“真点/遮挡物错点/相机错位”重放，分开测可见与隐藏误差。作者代码若仍不可得，只能称机制代理实验，不能称精确复现Axolotl3D。完整训练8×A100/500k步不在本计划预算里，任何实际GPU运行须另行安排。

未解决问题包括实际评估分母、独立采样方差、点噪声及标定系统偏差曲线、模块等参数消融、原始点到token的证据归属、完整实例拓扑及真实隐藏GT、官方实现/权重可用性。自动提取不可靠处已用页面图像核对；网页/PDF演示差异仍保留，不能靠合理想象补齐。

## 12. 三任务迁移：具体输入、插入点、约束和反例

以下全部为**我们的未运行研究假设**；源方法已有多模态补全，不把“加点云到生成器”重新包装成新idea。

### A. 二维完整mask与隐藏外观

输入是纸盒挡马的RGB、目标可见mask、遮挡mask；若有两帧标定深度，另输入真实几何。插在现有amodal mask解码前：完整三维生成器输出K=8形状候选→按原相机投影→完整mask候选；可见mask与真实自由空间只检验兼容性，隐藏mask保留候选分歧。训练用同实例完整mask及相机监督，可见保持项不把遮挡内未知像素设背景。没有三维标定时，只能借鉴token资格/来源分层，不能直接套射线/点接口。

输出是完整mask和未辨识区域；隐藏纹理需独立外观模型，本文无纹理输出，不能声称有直接迁移。成本是K次形状生成/投影、mask与标定；最强反例是两只马的可见轮廓相同，隐藏后腿姿态不同，所有候选投影都兼容当前证据。

### B. 可见三维重建

输入为带mask的标定RGB-D短视频，点带来源、时间和噪声估计。插在点云融合与形状生成的条件接口：先剔除错实例/无效深度，再将可靠性编码随点特征进入融合，生成后检查有效射线深度与自由空间。目标可增加鲁棒可见深度拟合项或观测保持头；这些是新改造，不是原文已展示loss。已有深度是测量，模型修正它需有独立理由，不能因为先验更平滑就覆盖细腿。

监督来自真实深度与训练完整扫描，推理拟合仅使用当前有效观测。成本包括可靠性估计、跨视角对应、候选渲染检查；UAV/开放场景要先验证动目标身份、尺度与时序，不直接把所有帧点塞进一个刚体。反例是纸盒边缘的连片错点：逐点独立低噪模型低估相关性，会把它当真实马身。

### C. 完整三维amodal

输入是两张遮挡RGB、mask、相机和残缺马点。插在联合条件生成接口与最终形状选择之间：保留K=8跨后腿姿态/断腿状态的候选；分别保存observed / predicted-depth / prior / unknown来源，真实可见证据只排除不兼容候选；从未见过的后腿不提供假测量。用一次允许的新侧视检验最有分歧的部位，输出仍兼容证据的完整形状集合。

训练可用完整mesh多模态监督；新增可靠性头用受控真/错深度标签，部署不读GT。推理以有效深度和自由空间残差筛候选，不用测试完整CD挑真形。成本为K候选×50步及渲染、新采集；对照必须共享总预算。必要条件是真模式在候选支持内、相机/实例可靠且新增视角能显露差异。最强反例是始终被不透明盒子包住的后腿：八候选均合理也不能知道真实断了哪条腿。

### 匹配预算的最小实验

20个有独立完整扫描的刚体，实例级拆分，固定两初始视图、8192点、K=8、同骨干参数/50步/训练次数与渲染墙钟上限。对照A直接源式联合条件，B加来源/几何可靠性而保持容量，C删可靠性但保留同参数与token，D打乱点-视图对应但保留点分布。再单独比较0/1次真正新视角，计入采集路径与时间。精确源实现不可得时标机制代理，不冒称原方法。

报告可见深度残差、隐藏surface F/CD、完整mask/隐藏mask、薄结构连通、候选覆盖与可部署选择、内存/时间。阳性：错点组真隐藏误差下降且不毁正确可见面，新增视角只在可辨识组排错；阴性：条件残差更小却隐藏扫描更差，说明跟随错误输入/先验；无信号：候选缺真模式或新增视角仍看不到后腿，不能把“没有效果”解释成模块无用。单报best-of-K不等于实际能选真候选。

## 13. 三个深层idea：先挑战隐含前提

1. **隐含前提检验：点云可靠时有用，相关错点时会不会更坏？** 固定马图像/mask/相机和8192点预算，只在纸盒边缘引入成片偏移点，另设独立噪声同RMSE组。源式全点条件、来源可靠性门控、删除门控三组同参数/生成预算。假设是像素mask无法对几何token作同等资格过滤，相关错点会被先验解释成真实部件。最小实验为上述20扫描实例，每例0/小/大错点三层，50步/8候选；阳性：源更忠实错点、真隐藏误差变差，门控保护正确测量；阴性：门控也删掉正确细腿，说明可靠性目标错配；无信号：编码已忽略干预点或偏移太小。贡献是分开输入忠实与实例忠实；风险为人工错点不代表真实传感器，需真实深度重放。与原文关系是检验其未显式噪声训练与点token不屏蔽前提。**高优先试验，未运行。**

2. **反事实失败诊断：相机偏差是否伪装成形状缺失？** 保持同一RGB与真点，只对一视角旋转/尺度施加系统偏差；比较源Plücker、learned view embedding、带可撤回位姿可靠性，保持token/参数与推理次数，另做真相机上限。假设是模型可用错误形状吸收跨模态坐标冲突。20实例按遮挡/对称性分层，记录原坐标误差与ICP后误差、可见保持、后腿拓扑。阳性：ICP掩盖定位恶化、可靠性只在错相机组改善；阴性：无相机也同样错，应查点/图本身而非怪射线；无信号：对象对称导致变换不可辨。贡献是拆开配准与补全；风险是可靠性需要额外位姿证据，不能偷读GT。与原文关系是扩展相机噪声实验，不宣称其已有联合校准。**高优先试验，未运行。**

3. **amodal连接：生成器能否承认断腿比四腿更符合证据？** 构造可见头身相同、盒内后腿完整/断裂/不同姿态的同实例CAD组；K=8跨拓扑候选，先无新增证据，再加真正露出后腿的一帧。比较单mesh、来源分层候选、删新帧；同总生成/渲染/采集预算。假设是类别先验可能把真实异常修正常见结构，只有新证据应让未知变确定。阳性：无信息时保留多解，新帧后保真删错；阴性：新帧仍选四腿，说明候选支持/对应/评分失败；无信号：新视角仍挡或池中从无真形。贡献是可被推翻的完整形状状态，风险为候选先验共同错误；与原文关系是增加可辨识性评测与来源输出，不把其单结果当后验。**有条件试验，未运行。**

三项均为同系初步研究假设，新颖性未穷尽核查，不给成功概率。非增量方向是可保留多拓扑、撤回错误深度/位姿并主动请求反证的补全系统；不能只增加一个更强融合层。

## 14. 术语表：知道删掉什么，才算理解术语

| 术语 | 直觉、根因与作用位置 | 删掉后的行为、最易失败处 |
|---|---|---|
| amodal completion 非模态补全 | 超出当前可见部分推断完整对象，根因是观测欠定 | 只保可见面则不是完整补全；从未见区多解 |
| Plücker embedding | 用方向+线矩告诉模型像素射线在哪里，修跨视角空间混淆 | 换view ID仍有身份但少几何；错外参/裁剪最危险 |
| VecSetX / point tokens | 把无序点压为固定集合向量，接入三维先验 | 无点少几何锚；压缩丢薄结构、相关错点最危险 |
| masked cross-attention | 在条件权重里排除遮挡视觉token，防纸盒伪证据 | 去bias仍有其余条件；漏标遮挡、错点云不受保护 |
| gated FFN | 两支特征相乘调节内容，适配模态到共享通道 | 去门控改变融合表示；无独立消融不能宣称其必要 |
| ShapeVAE latent | 压缩形状供flow生成，再解码mesh | 不是直接测量点；VAE平滑和稀有拓扑可丢细节 |
| CFG | 调条件对生成轨迹的强度，非置信度/新证据 | 关掉条件引导更偏先验；强错条件可更坚定地错 |
| ICP | 评估前刚体对齐，减少坐标差异干扰 | 不做时暴露放置错；做了也可能掩盖部署定位误差 |
| structure-dependent missingness | 哪些面缺失取决几何/遮挡/相机，不是随机洞 | 忽略后训练/测试缺失分布错配，罕见后腿最危险 |
| identifiable 可识别 | 不同真形能否给同一输入，决定恢复上限 | 不分析会把合理生成当真恢复；同可见异背面反例 |

## 15. 论文真正留下的结论与深层诊断卡

论文支持：在作者的合成缺失、点云和评估设置下，联合图像/几何/相机/可见性条件能产生更忠实输入的完整形状，并可支持编辑和模拟。它没有证明任意噪声输入、开放场景或从未观测背面的真实实例恢复；若输入错误，“忠实”还可能成为失败路径。对你的任务，优先借鉴条件资格、跨模态空间对齐和缺失分布训练，再补来源、多解与反证实验。

| 深层诊断项 | 本篇答案 |
|---|---|
| 表面症状 | 完整mesh合理，却不贴可见点、薄腿缺失或错误点被补成真结构 |
| 第一层根因 | 图像遮挡、点云缺失/错点、相机或实例对应不准 |
| 第二层根因 | 可观测多解、视觉资格与几何可靠性不同、条件忠实不等于实例真实性 |
| 方法作用点 | 多模态编码→带相机视觉/点token→masked cross-attention→完整形状flow |
| 隐含前提 | 点值得遵守，坐标一致，训练缺失模式与目标大体匹配，真模式在先验支持 |
| 失败触发器 | 相关深度错误、系统标定错、裁剪/固定相机域错、断腿异常、薄结构、极稀疏SfM |
| 迁移必要条件 | measured/predicted/prior/unknown分离；真实遮挡；可靠跨视角对应与完整GT独立评估 |
| 反证实验 | 同RMSE相关错点、仅扰相机、同可见异隐藏拓扑与真正新增侧视 |
| 证据边界 | 全32页提取；关键图式视觉核验不等于每页逐图；分母/正式月份/代码未核；所有迁移未运行 |

**出处：** [arXiv元数据](https://arxiv.org/abs/2607.20660) · [v1 HTML](https://arxiv.org/html/2607.20660v1) · [NVIDIA项目](https://research.nvidia.com/labs/sil/projects/axolotl3d) · [研究长文](../axolotl3d.md) · [来源映射](source_map.json) · [提取说明](translation_notes.md)。
'''
    t+='\n## 公式索引\n\n'+'\n'.join(f"- [{e['id']}](#{e['id']})：p.{e['page']}，{e['original_number']}" for e in p.EQUATIONS)+'\n'
    return t

def main():
    p.BLOCKS.clear();p.EQUATIONS.clear()
    text=make_reader()
    RD.mkdir(parents=True,exist_ok=True);(RD/'assets').mkdir(exist_ok=True)
    doc=core.fitz.open(WORK/'download-cache/Axolotl3D-2607.20660v1.pdf')
    figures=[]
    for i,(page,box,name,desc) in enumerate([
        (5,(132,110,482,250),'architecture.png','Figure 2 architecture only'),
        (21,(134,448,480,506),'ffn-source.png','Eq3 and adjacent variable definitions'),
        (7,(134,112,480,179),'augmentation.png','Figure 3 augmentation panel only'),
        (13,(136,110,480,306),'depth-failure.png','Figure 5 comparison panel with labels')],1):
        doc[page-1].get_pixmap(matrix=core.fitz.Matrix(3,3),clip=core.fitz.Rect(*box)).save(RD/'assets'/name)
        figures.append(dict(id=f'F{i:03d}',page=page,file='assets/'+name,crop_pdf_points=box,source=desc,
            license='arXiv nonexclusive; limited attributed critical excerpt',modifications='crop and 3x rasterization'))
    core.write(RD/'paper.md',text)
    mapping=dict(paper_title='Axolotl3D: a Unified Framework for Faithful 3D Shape Completion',arxiv='2607.20660v1',
        source_format='pdf-text',date=DATE,source_pdf_sha256=core.sha(WORK/'download-cache/Axolotl3D-2607.20660v1.pdf'),
        pages=[dict(page=i,block_ids=[b['id'] for b in p.BLOCKS if b['page']==i],status='text extracted; independent paraphrase, not full translation',
            visually_checked=i in [5,6,7,10,13,14,21,22,24,25]) for i in range(1,33)],
        blocks=p.BLOCKS,equations=p.EQUATIONS,figures=figures,bilingual_pairs=[],
        tables=[dict(id='T001',page=10,source='Table1 selected rows/columns'),dict(id='T002',page=14,source='Table4 selected columns')],
        glossary=[dict(term=x) for x in ['amodal completion','Plücker embedding','VecSetX','masked cross-attention','gated FFN','ShapeVAE latent','CFG','ICP','structure-dependent missingness','identifiability']],
        rights=dict(license='arXiv nonexclusive distribution',mode='independent bilingual explanation; limited critical excerpts',full_text_translation=False),
        omissions=['not a source full-text translation','references and full qualitative gallery not reproduced','equations recovered from HTML and page images after unreliable text extraction','evaluation cell denominators, venue month, runnable code unverified'])
    dest=ROOT/'docs/html/longform/2026-12/axolotl3d-reader.html'
    shell.READER=RD/'paper.md';shell.READER_HTML=dest
    stats=shell.build_reader_html(mapping)
    output=dest.read_text(encoding='utf8').replace('agt-reader/','axolotl3d-reader/').replace('2026-12/agt.md','2026-12/axolotl3d.md').replace('2612.12136v1','2607.20660v1').replace('AGT · 图文双语精读','Axolotl3D · 图文双语精读')
    soup=core.BeautifulSoup(output,'html.parser')
    for a in soup.select('main a[href]'):
        href=a['href']
        if not href.startswith(('#','https:','http:','mailto:')):
            path,sep,fragment=href.partition('#')
            a['href']=os.path.relpath((RD/path).resolve(),dest.parent).replace(os.sep,'/')+(sep+fragment if sep else '')
    for a in list(soup.select('.source-nav a')):
        if a.get('href')=='#guide-start':a.decompose()
    aside=soup.select_one('.contents');aside.find('strong',recursive=False).decompose()
    details=soup.new_tag('details',attrs={'class':'reader-toc','open':''})
    summary=soup.new_tag('summary');summary.string='目录';details.append(summary)
    for c in list(aside.contents):details.append(c.extract())
    aside.append(details)
    style=soup.new_tag('style');style.string='.reader-toc>summary{cursor:pointer;font-weight:600;padding:8px 0}.source-nav{display:flex;flex-wrap:wrap;gap:8px}.source-nav>strong{flex-basis:100%}main [id]{scroll-margin-top:78px}'
    soup.head.append(style)
    script=soup.new_tag('script');script.string='if(matchMedia("(max-width:900px)").matches)document.querySelector(".reader-toc").open=false;';soup.body.append(script)
    core.write(dest,str(soup));core.save(RD/'source_map.json',mapping);core.save(WORK/'reader-stats.json',stats)
    notes='''# Axolotl3D提取、许可与不确定性

- 可提取文字PDF共32页，全部提取/渲染，HTML恢复顺序。实际视觉核对5/6/7/10/13/14/21/22/24/25页，不把提取等同全32页逐图验收。
- 中文先行、英文逐段独立释义，额外教学分析分开；不是原文转录/全文翻译。非独占分发许可；仅4个小范围有坐标图摘录，参考文献和完整定性图集不重刊。
- Eq1–6及基本体尺寸按HTML与实际PDF页面核对。文本提取对分式/括号损坏，页面实际排版清楚，不能将提取故障误报成论文错误。Eq3矩阵方向约定待实现；Eq5的Vobj为AABB体积，表中CD为×10非厘米。
- v1 PDF应用用MapAnything；网页演示提Pi3X，不能混成一个统一协议。真实capture人工选视图/定向、对齐splat深度、裁剪输入关闭camera条件。
- 项目未核到完整公开代码；上游VecSetX不等于本文实现。猜测域名404已排除。模型/实验/GPU均未运行。
- 数据集总量不等于每格评估分母；输入点数/文本/预处理/工具预算不同。Omni6view遮挡并非各项第一；去点同时去融合层。
- 只制作2026-12-28新读本，独立研究长文保留深度，不宣称完成历史重写。浏览器检查结果另存当日audit，不预先宣称通过。
'''
    core.write(RD/'translation_notes.md',notes)
    long_intro='''# Axolotl3D研究长文：条件忠实与真实完整恢复之间还缺什么

阅读2026-12-28；原始出处arXiv:2607.20660v1，首发2026-07-22。作者Anita Hu、Maria Shugrina。ECCV2026接收信息按作者记录，正式出版月份未核。本文与[中文先行图文双语读本](axolotl3d-reader/paper.md)分开归档，以下保留完整方法与迁移分析，不替换/缩短历史长文。

## 核心研究判断

对amodal任务最有价值的不是更多生成能力，而是把输入资格和隐藏不确定性拆开。视觉mask防遮挡物污染、相机射线为多图提供坐标、残缺点云给实例局部几何。三者进入统一token后，flow先验补未知。该结构解决条件接口与训练分布的一部分，却没有硬保证保住实测、没有点级可靠性资格过滤，也没有显式跨拓扑多解输出。输入忠实、证据正确、实例真实是三个不同性质。

## 需要验证的因果机制

图像/相机→相机增强视觉token→mask bias排除坏视觉条件→联合点token→训练后flow推理→VAE完整mesh；失效可能在相机坐标、点可靠性、token压缩、先验支持及解码细节。两层根因必须分别归因：不见后腿来自可观测性，点云有假后腿来自传感器/实例对应，输出保留假点来自目标忠实性与可靠性建模错配。不能用一个“遮挡严重”概括。

## 相关工作与证据定位

Hunyuan3D2.1提供先验骨干，VecSetX提供点编码；Amodal3R提供遮挡生成背景，ShapeR提供并行多模态完整形状对照。与昨日ContactGen3D相比，本篇学习联合条件而非推理期接触drag；两者都需要验证输入证据及未观测支持。FloWM/AQD/ReCIRC仅提供后续记忆、采证、风险诊断机制，不能据此宣称这些组合已经新颖或有效。所有目标改造均待实验。

'''
    long_body=text[text.index('## 1.'):text.index('**出处：**')]
    long_body=long_body.replace('(assets/', '(axolotl3d-reader/assets/')
    core.write(BASE+'/axolotl3d.md',(long_intro+long_body).rstrip()+'\n')
    print(json.dumps(stats,ensure_ascii=False))

if __name__=='__main__':main()
