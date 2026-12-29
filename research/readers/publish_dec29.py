"""Build the FIRE3D Chinese-first source-grounded teaching companion."""
from __future__ import annotations
import importlib.util
import json
import os
from pathlib import Path

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('previous28',HERE/'publish_dec28.py')
previous=importlib.util.module_from_spec(spec);spec.loader.exec_module(previous)
ROOT,DATE,BASE=previous.ROOT,'2026-12-29','docs/md/longform/2026-12'
WORK=ROOT/('.work-'+DATE)
RD=ROOT/BASE/'fire3d-reader'
pair=previous.pair
BLOCKS,EQUATIONS=previous.p.BLOCKS,previous.p.EQUATIONS
core,shell=previous.core,previous.shell


def equation(page, number, tex, note):
    return previous.equation(page, number, tex, note).replace('· 原文教学推导', '· 教学推导')


def make_reader():
    t='''<a id="guide-start"></a>

# FIRE3D：桌子挡住椅子，怎样从视频得到可单独移动的完整三维物体？

2026-12-29精读 · 中文先行教学伴读 / English explanatory companion

**论文：** FIRE3D: Feed-forward Interactive 3D Scene Reconstruction Within A Minute。作者Hongchi Xia、Tianhang Cheng、Wei-Chiu Ma、Shenlong Wang。原始出处arXiv:2609.08848，**首发2026-09-08**；读v3（2026-11-20），31页含补充材料。作者代码仓库标注ICLR 2027，正式会议信息与出版月份未独立核实；不能用2027覆盖2026首发。阅读月份为2026-12。

**先回答与你任务的联系：** 本文直接做**场景中的完整三维amodal物体重建**，不只给可见点云：先找物体并估计坐标，再给每个物体生成完整形状和材质，最后拼回场景。最值得借鉴的是“场景解析→对象条件→完整生成”之间的接口，以及如何用GT解析和预测解析分开定位误差。可见三维可借其空间对齐和实例组织，但仍要检查实测表面是否被先验改坏；二维完整mask可由完整mesh投影得到候选，隐藏外观虽然会被生成，却不是已证实的真实背面颜色。

**贯穿输入，教学假设：** 60帧静态房间视频里，一张桌子挡住椅子的后腿；桌面还有一个把手很细的杯子。我们希望移动椅子、检查完整轮廓，并用于机器人场景。下文始终追问三件不同的事：椅子有没有被找到，找到的点有没有落进正确物体坐标，未见后腿是测量约束还是先验猜测。情境与手算数字不是作者新增实验。

**来源、许可与阅读范围：** 使用31页可提取文字PDF和官方v3 HTML，关键页另用PDF图像核对。中文和英文均为有定位的独立释义，逐段语义对应；额外教学分析另列，覆盖摘要、引言、相关工作、方法、实验、讨论、补充关键证据。不是英文原文转载或全文翻译。arXiv非独占分发许可不等于CC BY；只保留4个就近讲解的小范围图摘录，不重刊完整图集、参考文献及全部架构表。源公式只有2个编号式；其余推导明确标为教学式。未训练、未跑模型/GPU，所有目标改造和ideas均未运行。

## 1. 摘要与引言：为什么“看起来像房间”还不够
'''
    t+=pair(1,'Abstract; §1 pp.1–2',
        '论文希望从单张RGB或随手拍的RGB视频得到对象级场景资产：每个被检测物体有位姿、包围盒、完整mesh和纹理，并有一个背景实例。网络接口实际是带相机位姿的RGB-D观测；RGB-only输入先由Pi3X估计点图与相机。论文在特定计时协议下报告，含背景的12个带纹理实例可在一分钟内完成。',
        'The paper turns an RGB image or casual RGB video into object-level scene assets: each detected object has a pose, box, complete mesh, and texture, alongside one background instance. The network actually consumes posed RGB-D observations; Pi3X first estimates point maps and cameras for RGB-only input. Under the reported timing protocol, twelve textured instances including background are reconstructed within a minute.',
        '第一层为什么：只重建相机看过的表面，移动椅子就可能露出空洞；只输出漂亮的新视图，也未必有可单独编辑的椅子。第二层为什么：像素/场表示没有强制“哪些点属于同一个实体、如何补实体背面”的分解；而背面缺测本身又是不可观测多解。对象化表示解决操作接口，生成先验填可行形状，两者都不自动证明实例真背面。')
    t+=pair(3,'§2 Related Works pp.2–3',
        '相关工作分别擅长感知框与mask、可见场重建、单物体生成或逐场景优化。FIRE3D把共享三维特征点云上的实例解析与对象条件生成连接起来，避免额外二维mask跨视角关联和生成后再次对象对齐。它仍依赖RGB几何预处理，而且感知与生成分别训练。',
        'Prior work separately addresses boxes and masks, visible-scene reconstruction, single-object generation, or per-scene optimization. FIRE3D connects instance parsing and object-conditioned generation through one shared 3D feature cloud, avoiding a separate 2D mask-association stage and post-generation object realignment. It still needs RGB geometric preprocessing, and perception and generation are trained separately.',
        '反向重建作者设计路径（我们的解释）：若先有共同三维坐标，就可直接把实例点交给生成器；若每个物体的latent足够小，就可同时生成多个物体。于是先解决表示容量，再设计感知接口与批量解码。相对ShapeR、TRELLIS.2、HoloScene的区别是系统接口与吞吐的组合，不应把原有flow、VAE或DINO本身写成本文新发明；这里也不是穷尽查新。')
    t+='''## 2. 看总图：一把椅子依次经历什么

<a id="F001"></a>

![Figure 2流程主体，PDF第3页：共享三维点云→实例解析→形状/材质→场景拼装](assets/pipeline.png)

**图注中文独立释义：** 带位姿RGB-D先生成共享特征点云，再预测实例与物体坐标；各实例点条件化紧凑latent，解码完整带纹理mesh并变回场景坐标。

**English paraphrase of figure caption:** Posed RGB-D forms a shared feature cloud for instance and pose prediction; instance points condition compact latents that decode into textured meshes and return to scene coordinates.

| 步骤 | 输入与中间表示 | 新增什么 | 出错会传到哪里 |
|---|---|---|---|
| 几何预处理 | RGB→相机点图、camera-to-world位姿 | 估计空间坐标，非新增实测 | 尺度/位姿错污染全部实例 |
| 特征提升 | 像素DINOv3特征+三维点→共享特征点云 | 外观与位置对齐 | 桌面点可能混入椅子 |
| 实例解析 | 稀疏体素token→有效性、相似变换、逐点mask | 对象身份及规范坐标 | 漏物体无条件，错框扭曲生成 |
| 完整生成 | 对象点/特征→稀疏结构→shape→material | 学习先验提出未见结构 | 常见四腿可能覆盖异常断腿 |
| 解码与导出 | HC/SC解码→mesh、UV、纹理→世界变换 | 可独立编辑资产 | 压缩丢细节、错变换错放置 |

'''
    t+=pair(3,'Figure 2; §3; Appendix B.3–B.4',
        '图左上是图像与几何输入，左下是三维提升；中间体素token进入transformer，由不同输出头得到pose与mask；右上对多个实例同时采样结构、形状和材质，右下拼装场景。这里的并行主要是批量计算，不是通过对象间接触约束联合求解。',
        'The upper left shows image and geometric inputs and the lower left their 3D lifting. Central voxel tokens feed a transformer whose heads predict poses and masks. The upper right samples structure, shape, and material for multiple instances, and the lower right assembles the scene. This parallelism primarily batches computation rather than jointly enforcing inter-object contact.',
        '读图按箭头走，别把色块当误差热图：中间颜色区分token/实例，左侧几何色图不是遮挡置信度。椅子后腿没有对应像素；生成器获得的是椅子可见点和学到的先验。图中完整沙发/椅子只是流程示意，不是证明每个隐藏部件都恢复对。')
    t+='## 3. 先把像素放到同一个三维空间\n'
    t+=pair(5,'§3.2; Appendix B.4.1 pp.29–30',
        '每个观测包含RGB图像、相机坐标点图和camera-to-world变换。网络将点变到世界坐标，并附上对应像素的DINOv3特征，再稀疏体素化；DINOv3冻结。正文以深度和已知内参解释等价输入。单图以相机为参考，尺度跟随输入几何，不凭RGB额外获得绝对尺度真值。',
        'Each observation contains an RGB image, camera-frame point map, and camera-to-world transform. Points are transformed to world coordinates and paired with DINOv3 pixel features before sparse voxelization; DINOv3 is frozen. Depth with known intrinsics is an equivalent input. A single image uses its camera frame as reference, and scale follows input geometry rather than being independently established by RGB.',
        '椅子例：第1帧椅背点和第20帧侧边点必须先在同一坐标才有资格合并。若相机错，把同一椅背投成两层，后续模型可能用更厚的椅背解释冲突；若杯子深度混入桌面，外观再好也可能生成错误尺度。第一层根因是对应/深度错，第二层是把预测坐标当可靠条件；更多帧不保证更多独立正确信息。真实传感器RGB-D与Pi3X预测深度应保留不同来源。')
    t+='## 4. 实例解析：生成前先决定“有哪几个物体”\n'
    t+=equation(5,'Eq.(1)',r'\begin{aligned}\left\{\hat v^{(k)},\hat{\boldsymbol\pi}^{(k)},\hat{\mathbf m}^{(k)}\right\}_{k=1}^{K_Q}\\=f_{\mathrm{percept}}(\mathcal P).\end{aligned}',
        r'这是**预测接口定义**，不是loss。$\mathcal P$为带特征点云，$K_Q=384$含背景；$\hat v$是有效性，$\hat{\boldsymbol\pi}$为对象范围的相似变换，$\hat{\mathbf m}$为对输入点的实例mask。粗体写法用标准LaTeX替代HTML的bm宏，含义未变。**教学手算：** 某候选$\hat v=0.18$低于0.2被弃，另一候选0.75保留；若两框IoU为0.55，NMS在0.4阈值下抑制重复框。阈值改变保留谁，不能把未见的杯把变成新测量，也不能保证低分真物体被找回。')
    t+=pair(5,'§3.2; §3.5 p.6; Table A4/A5 p.20',
        'query-based transformer联合预测对象有效性、位姿/尺度与逐点实例mask。推理默认有效性阈值0.2，OBB NMS阈值0.4。作者的阈值实验显示，从默认阈值到完全不筛有效性，recall提升不足0.01；主要漏检来自小物体，而非仅仅阈值太高。',
        'A query-based transformer predicts validity, pose/scale, and point-level instance masks. Inference uses validity threshold 0.2 and OBB NMS threshold 0.4. In the reported threshold study, removing validity filtering improves recall by less than 0.01 relative to the default. Small objects account for most misses, so lowering the threshold alone does not resolve the bottleneck.',
        '因果链是“点/特征→实例token→框mask监督→候选过滤→对象条件集合→生成资产”。杯子若根本没有被query正确分离，后面的完整形状模型没有杯子输入，不能寄望它凭空加回同一真实杯子。两层根因是小物体的稀少/混叠证据，再加实例表示与训练监督对小目标分离不足；具体是哪一个占主因，原文没有控制架构和数据完成归因。')
    t+='''<a id="T001"></a>

**把“小目标困难”读成可检验数字（Table A5，PDF第20页；仅摘录recall）：**

| 测试集 | GT尺寸最小三分之一 | 中间三分之一 | 最大三分之一 |
|---|---:|---:|---:|
| iTHOR | 0.125 | 0.376 | 0.714 |
| Imaginarium | 0.241 | 0.598 | 0.795 |

这些是按GT对象尺寸分组的召回，不是隐藏面积恢复率。阈值研究基于5+5个场景；不能把分组率当所有真实场景的固定概率。最小组低recall意味着完整场景评价必须把漏物体计入，不能只看成功匹配的漂亮mesh。

## 5. 规范化：椅子坐标错了，生成器会怎样错
'''
    t+=pair(5,'§3.2–3.3; Appendix B.3.2 p.29',
        '保留候选后，系统用预测相似变换将每个实例点与特征映射到规范对象坐标。生成器在规范空间输出mesh，再用相应变换放回世界。背景作为一个实例，使用房间包围盒规范化，进入同一套生成和解码流程。',
        'After filtering, predicted similarity transforms map each instance cloud and its features into canonical object coordinates. The generator outputs a canonical mesh that is transformed back to the world. Background is one instance canonicalized with a room box and passed through the same generation and decoding pipeline.',
        '为什么要这一步：相似椅子可能在房间各处、朝向和大小不同；规范化让生成器集中学椅子结构，变换负责场景位置。删去规范化，生成器需同时吸收姿态/尺度变化，但原文未给“完全删除”的独立消融。危险错配是把错框尺度当对象固有形状：细椅腿和桌腿混在一起，规范化后看似合理的输入其实已是另一物体。')
    t+=equation(5,'教学推导A，非论文编号式',r'\begin{aligned}\mathbf x_c&=s^{-1}R^\top(\mathbf x_w-\mathbf t),\\\mathbf x_w&=sR\mathbf x_c+\mathbf t.\end{aligned}',
        r'这是为理解相似坐标变换写出的标准示意约定，**不声称作者实现变量方向完全如此**。$R$旋转、$s$统一尺度、$\mathbf t$平移。若$R=I,s=2,\mathbf t=(1,0,0)$米，世界点$(3,0,0)$对应规范点$(1,0,0)$；若误把$s$估成1，它会被当成规范坐标2。即便生成器输出同一标准椅子，逆变换后世界尺寸也会错。不能只用规范空间或ICP对齐后的低误差代替部署坐标正确。')
    t+='''## 6. HC-VAE：压得更小，节约了什么，又可能丢了什么

<a id="F002"></a>

![Figure 3，PDF第4页：mesh与O-Voxel、SC-VAE和HC-VAE两级latent](assets/compression.png)

**图注中文独立释义：** 形状和材质的SC-VAE字段再经HC-VAE压成更小字段，名义格点特征容量减少32倍，以支持多对象批量生成。

**English paraphrase of figure caption:** HC-VAE further compresses SC-VAE shape and material fields, reducing nominal grid-feature capacity by 32 times to support batched multi-object generation.

'''
    t+=pair(4,'§3.1; Tables A12/A13 pp.24–25; Appendix B.3',
        'SC-VAE把O-Voxel编码为分开的形状和材质latent，各为32³格点、32通道；HC-VAE以稀疏三维卷积进一步压到8³、64通道。压缩减少生成器处理的空间token，使更多对象能共存于批量。形状HC-VAE使用L1、KL与subdivision信号，材质分支使用L1与KL；这些是训练项，不是在测试视频上优化的损失。',
        'SC-VAE encodes O-Voxels into separate shape and material latents, each with a nominal 32³ grid and 32 channels. A sparse 3D convolutional HC-VAE reduces each to 8³ with 64 channels. Fewer spatial tokens permit larger object batches. Shape HC-VAE uses L1, KL, and subdivision signals; material HC-VAE uses L1 and KL. These are training terms, not losses optimized on the test video.',
        '读图从左侧椅子到O-Voxel，再到中间两个字段，最后看右侧更粗色块；颜色表示latent示意，不是材质已经精确恢复。训练完整mesh提供压缩重建监督；推理只解码学到的表示，未见杯把仍靠先验。第一层损伤是薄结构平滑；第二层是有限编码容量/学习目标对高曲率细节分配不足，厘米指标可能看不见。去HC可减轻压缩失真但增加生成成本，不能把“更大”直接推成“同训练预算更好”。')
    t+=equation(4,'教学推导B，依据§3.1尺寸',r'\begin{aligned}C_{\rm SC}&=32^3\cdot32=1{,}048{,}576,\\C_{\rm HC}&=8^3\cdot64=32{,}768,\\C_{\rm SC}/C_{\rm HC}&=32,\\M&=2\cdot C_{\rm HC}\cdot4\;\mathrm{bytes}\\&=262{,}144\;\mathrm{bytes}\\&=256\;\mathrm{KiB}.\end{aligned}',
        'M是两个float32特征网格的名义存储容量，4 bytes是单个float32。它排除稀疏坐标/metadata、模型权重、attention激活、解码缓存、mesh和纹理，不等于整系统只用256KB显存，也不意味着显存或墙钟必然缩小32倍。稀疏实际占用随活跃支持变化。图中的O-Voxel分辨率也不能当成最终每个隐藏细节都被测到的证据。')
    t+='## 7. 结构→形状→材质：补出的后腿从哪里来\n'
    t+=equation(5,'Eq.(2)',r'\begin{aligned}\{\mathbf y_{\mathrm{shape}}^{(k)},\mathbf y_{\mathrm{mat}}^{(k)}\}_{k=1}^{K}\\=f_{\mathrm{recon}}\!\left(\{\hat{\mathcal P}^{(k)}\}_{k=1}^{K}\right).\end{aligned}',
        r'这是**条件生成接口定义**；仅为手机断行，左右对应与原式一致。$\hat{\mathcal P}^{(k)}$是规范化实例点/特征；两种$\mathbf y$为紧凑形状、材质码。函数内部不是一步直接回归完整mesh，而是稀疏结构、shape、material三个flow阶段。**教学跟算：** 若解析只保留椅子和背景，$K=2$就有两组对象输出；被漏掉的杯子不会因后续解码自动成为第三组。改变输入点或随机采样可能改变后腿，但没有新侧视时仍不知道哪种后腿为真。')
    t+=pair(30,'Appendix B.4.2; §3.3; §4.1',
        '附录将生成展开为三个点云条件flow：先生成稀疏占据支持，再在支持上生成64通道shape，最后用形状上下文生成64通道material。形状与材质经HC-VAE、SC-VAE解码和O-Voxel mesh转换。所有实验采用12采样步、CFG尺度3；因此feed-forward表示无逐场景参数优化，并不表示没有迭代采样。',
        'The appendix specifies three point-conditioned flows: sparse occupancy support first, 64-channel shape features on that support next, and 64-channel material features with shape context last. HC-VAE and SC-VAE decoding plus O-Voxel conversion produce meshes. Experiments use twelve sampling steps and CFG scale three. Feed-forward thus means no per-scene parameter optimization, not an absence of iterative sampling.',
        '为何分阶段：先决定哪些空间位置存在，形状再细化那些位置，材质依赖表面才有落点。若第一阶段没容纳杯把，后续丰富材质不能修回拓扑。CFG加强条件作用，不是校准置信度；输入把桌腿混为椅腿时，更强引导可能更坚定地错。正文没给可直接抄用的完整flow loss推导，不擅造其噪声时刻/权重实现；源证据支持的是结构和训练接口。')
    t+=pair(29,'Appendix B.3.2; §3.5 p.6',
        '同批实例以稀疏坐标(b,x,y,z)打包，b标记对象索引，使不同对象的稀疏支持保持分离。解码、网格后处理、UV和纹理烘焙也批量执行；超过容量就分块。论文配置可在80GB A100上同时生成至多16个对象，但完整导出速度还受后处理制约。',
        'Instances are packed with sparse coordinates (b,x,y,z), where b identifies the object and keeps supports separate. Decoding, mesh postprocessing, UV generation, and texture baking are also batched, with chunks beyond capacity. The paper reports simultaneous generation of up to sixteen objects on an 80GB A100, while full export remains limited by postprocessing.',
        '把椅子和桌子放进同一GPU batch减少调度与重复开销，却不增加它们之间的真实接触信息；b反而明确区分对象。不能据并行声称已解决穿插/物理稳定。背景也占一个实例名额，16对象吞吐与“12带纹理实例一分钟”的端到端协议是两件事。')
    t+='## 8. 监督和训练：数据规模不能替代证据质量\n'
    t+=pair(7,'§3.4–4.1; Appendix B.1–B.5 pp.27–31',
        '感知和生成分别训练，DINOv3冻结。场景数据为80k场景、138,202原始渲染视频和79,672外观编辑视频，共217,874序列，另有500k物体用于生成训练。感知使用3D框、位姿和逐点实例标签；400k步、学习率1e-5。flow训练200k步、学习率1e-4，条件dropout为0.1；不把序列数当独立场景数。',
        'Perception and generation are trained separately with frozen DINOv3. Data includes 80k scenes, 138,202 rendered videos, and 79,672 appearance-edited videos, totaling 217,874 sequences, plus 500k objects for generation. Perception uses 3D boxes, poses, and point-instance labels for 400k steps at 1e-5. Flows train for 200k steps at 1e-4 with conditioning dropout 0.1. Sequence counts are not independent scene counts.',
        '椅子的训练链：完整资产→渲染可见点/真实mask→感知监督；同完整资产→VAE码→条件flow监督。部署没有完整椅子GT，因此不能拿训练时的隐藏监督当当前房间的新证据。感知loss含translation/scale/rotation/validity/segmentation；附录的matching cost权重不是所有训练loss系数的完整清单，不能照搬成自创公式。')
    t+=pair(28,'Appendix B.2; §6 AI disclosure p.10',
        'Flux.2对渲染图作外观编辑而保留原深度、位姿和实例标签。作者在100场景3,000帧检查边界：97.0%的实例边界像素在2像素内有图像边缘，原渲染为97.6%；render/edit中位光流0.40像素。逐帧外观仍可变化。深度/平移噪声标准差0.02米，旋转噪声0.01度。',
        'Flux.2 edits rendered appearance while preserving render-derived depths, poses, and labels. On 3,000 frames from 100 scenes, 97.0% of instance-boundary pixels have an image edge within two pixels, compared with 97.6% for original renders; median render-to-edit flow is 0.40 pixels. Appearance can still vary between frames. Depth/translation noise has standard deviation 0.02 meters and rotation noise 0.01 degrees.',
        '两层风险：外观编辑可能移动局部物体边界，深层是输入图像与固定几何标签脱钩，伪监督会教错对应。边界统计只查这一局部性质，不证明材质、跨帧身份、所有内部像素或隐藏几何均真。p.10 AI disclosure写未用generative AI生成synthetic datasets，与明述Flux编辑的口径存在张力；可能区分新数据集与外观增强，但原文未解释，保留未澄清，不能代作者消解。')
    t+='''## 9. 感知与重建实验：先分清在比较谁

<a id="T002"></a>

**Table 2/3关键摘录，PDF第8页；原表太密，这里重排，未列全部行列：**

| 问题 / 条件 | FIRE3D | 对照 | 能回答什么 |
|---|---|---|---|
| AEO感知，mAP↑ / mIoU↑ | 0.25 / 0.11 | Boxer 0.23 / 0.22 | 检测AP更高，mask重叠并非更高 |
| iTHOR，GT解析，CD cm↓ / F1↑ / NC↑ | 1.38 / 0.71 / 0.81 | 本方法预测解析6.15 / 0.29 / 0.72 | 解析错误对最终几何影响很大 |
| ShapeR真实数据，GT解析，CD cm↓ / F1↑ / NC↑ | 1.64 / 0.52 / 0.73 | ShapeR 1.37 / 0.58 / 0.81 | 本方法不在真实几何上全面胜出 |
| Imaginarium，GT解析，CD cm↓ / F1↑ / NC↑ | 1.08 / 0.68 / 0.82 | ShapeR 1.54 / 0.72 / 0.83 | CD更低并不等于F1/法向都更好 |

'''
    t+=pair(8,'Tables 2/3; Appendix A pp.17–18',
        'AEO感知评估25场景，按场景平均class-agnostic AP，3D IoU阈值0.25；未找回前景实例在mask mIoU中记零，框基线以框内点派生mask。主要视频重建覆盖67个iTHOR与120个Imaginarium场景；ShapeR真实集为7场景178个标注物体。CD用10万表面采样点、双向平均距离并报厘米，主表F1阈值1厘米。预测解析的几何指标只在匹配对象上算。',
        'AEO perception uses twenty-five scenes with scene-averaged class-agnostic AP at 3D IoU 0.25. Missed foreground instances contribute zero to mask mIoU, and box baselines derive masks from enclosed points. Main video reconstruction covers sixty-seven iTHOR and 120 Imaginarium scenes; real ShapeR has 178 annotated objects in seven scenes. CD uses 100,000 surface samples and bidirectional mean distances in centimeters; main F1 uses a one-centimeter threshold. Inferred-perception geometry is scored only on matched objects.',
        '问题→设计→答案：先用GT解析隔离生成，再用预测解析看系统；iTHOR的1.38→6.15厘米暴露上游瓶颈，不能说生成器在所有物体上都只差6.15。若杯子漏掉，它可能从matched-object CD分母消失，所以必须同时看AP、recall和漏物体计零的指标。AEO框与mask构造不同，mIoU也不是完全同表示对照。')
    t+='''<a id="F003"></a>

![Figure 6，PDF第7页：预测解析条件下的两组场景，背景省略](assets/inferred-scenes.png)

**图注中文独立释义：** 预测实例条件下比较重建，两视角帮助检查布局与结构；示例也包含上游解析传下来的错误。各列都省略背景。

**English paraphrase of figure caption:** Reconstruction from predicted instances is compared from two views to inspect layout and structure; the examples also contain errors inherited from perception. Background is omitted from every column.

读图先看左边GT两视角确定对象数和位置，再看右边Ours两视角；同一对象须跨视角对应，不能只看单列是否“像房间”。中间ShapeR只有几何，Ours有纹理，不应把有颜色直接读成几何更好。这里没有误差色条，颜色主要是外观；图很小，需要放大。源图没有逐个标出所有错物体，不能凭这张小图精确声称是哪条椅腿失败；定量瓶颈以上表与分组recall为依据。

## 10. 真实场景、单图和鲁棒性：成功证据覆盖到哪里
'''
    t+=pair(19,'Tables A2/A3; Table 4 p.9; Table A6 pp.20–21',
        'ScanNet++以同样60帧比较10个场景，FIRE3D的CD为16.95厘米、F1@5cm为0.458、NC为0.610；评价对完整扫描表面，因缺乏完整逐物体GT。单图在20张图上作整场景相似对齐，CD/F1/NC为11.24厘米/0.10/0.66。另一个20场景输入敏感性实验，GT位姿深度的mAP/CD为0.54/7.98厘米，Pi3X两者为0.46/8.99厘米。',
        'ScanNet++ compares ten scenes using the same sixty frames. FIRE3D obtains CD 16.95 centimeters, F1 at five centimeters 0.458, and NC 0.610 against the scanned surface because complete per-object ground truth is unavailable. Single-image evaluation aligns entire scenes by one similarity transform over twenty images and obtains 11.24 centimeters/0.10/0.66 for CD/F1/NC. A separate twenty-scene sensitivity test gives mAP/CD 0.54/7.98 centimeters for GT poses and depth versus 0.46/8.99 for both Pi3X estimates.',
        '扫描表面也可能没有看到椅子背面，因此低扫描误差不能证明真隐藏恢复。单图F1是1厘米阈值，ScanNet++为5厘米，两者不能直接排大小。位姿敏感性也非所有指标单调：COLMAP位姿+Pi3X深度CD为7.23厘米，低于GT组7.98；不能从一两个总量断言预处理误差必然逐项恶化。要检查几何先验、对齐和样本方差。')
    t+=pair(21,'Table A6; Tables A7–A11 pp.21–24',
        '生成鲁棒性只用3+3场景并固定GT位姿/实例，加入高斯噪声或用平面切掉连续点。iTHOR从clean CD1.18厘米到2厘米噪声1.74、保留10%点3.42；这隔离了生成器，不是全系统抗错实例的证明。与组合管线比较是30个Imaginarium场景的系统比较，感知、条件和训练都不同，无法把全部收益归因HC-VAE。',
        'Generator robustness uses three scenes from each synthetic dataset with GT poses and instances, adding Gaussian noise or contiguous plane-cut missingness. iTHOR CD changes from 1.18 centimeters clean to 1.74 with two-centimeter noise and 3.42 with ten percent points retained. This isolates generation rather than validating robustness to wrong instances. The thirty-scene Imaginarium composed-pipeline comparison changes perception, conditioning, and training, so its gains cannot all be attributed to HC-VAE.',
        'HoloScene比较中本法CD/F1有收益而场景NC/PSNR落后，说明效率与各项质量需分开。agent比较只4场景136GT对象，FIRE3D匹配89、agent119，几何只在各自匹配对象上；mask与box口径、分钟/秒和工具都不同。它说明某种速度/精度权衡，不是任何agent或任何场景的普遍结论。杯把若跨实例错分，高斯点噪声实验并未直接覆盖。')
    t+='''## 11. 压缩消融和细节失败：别被厘米级分数遮住杯把

<a id="F004"></a>

![Figure A13，PDF第27页：两级压缩的细节和GT到输出距离，色条0到0.2厘米](assets/fine-details.png)

**图注中文独立释义：** 左侧比较GT、SC-VAE与增加HC-VAE的重建；中间是从GT表面到解码结果的距离，右侧放大框选细节。总体形状保留，但高曲率细节可能平滑。

**English paraphrase of figure caption:** The left compares GT, SC-VAE, and additional HC-VAE reconstruction; the center shows GT-to-decoded-surface distances and the right enlarges boxed details. Overall form is retained while high-curvature details can smooth out.

读图先按行选壶嘴或鹿角，再横看左三列，最后对照右三列放大；中间蓝→绿→黄对应距离变大，色条上限0.2厘米，不是物理碰撞或不确定性。距离是GT→输出方向，单看它不充分惩罚多长出的表面。壶嘴/鹿角示例不能代替我们假设的杯把实测，但提示该优先查哪类细节。

<a id="T003"></a>

**Table A15节选，100 Toys4K对象；另有100 Imaginarium对象，PDF第26页：**

| 指标 | SC-VAE | 加HC-VAE | 读法 |
|---|---:|---:|---|
| F1@1cm ↑ | 1.000 | 0.999 | 厘米指标几乎看不出差别 |
| F1@0.1cm ↑ | 0.985 | 0.869 | 毫米阈值暴露损伤 |
| NC，曲率最高10% ↑ | 0.953 | 0.866 | 高曲率细部法向更敏感 |

'''
    t+=pair(25,'Tables A12/A13 p.25; Table A15 p.26; Figure A13 p.27',
        'A12先测已有mesh编码再解码的失真；A13再用相同flow训练GPU小时比较生成，未压缩flow在该预算未收敛，且匹配预算不含HC-VAE训练。两种实验分别回答表示保真与有限预算生成效率。A15显示厘米尺度接近并不能排除毫米和高曲率损伤。',
        'A12 measures distortion when existing meshes are encoded and decoded. A13 instead compares generation at equal flow-training GPU hours; uncompressed flows have not converged within that budget, which excludes HC-VAE training. The tests address representation fidelity and finite-budget generation efficiency respectively. A15 shows that near-equal centimeter scores do not rule out millimeter or high-curvature damage.',
        '为何不把A13写成“压缩提高模型最终上限”：较大latent需要更难的高维映射，同算力下未学完是优化/预算约束，不等于收敛后容量更差。对你任务，压缩可能节省K个完整候选的成本，但罕见细腿和异常缺口刚好是不能牺牲的部分，应按部件与尺度单独评价。')
    t+='## 12. 一分钟：把网络、mesh与纹理时间分别加出来\n'
    t+=equation(26,'教学推导C，Table A14原数据',r'\begin{aligned}t_{\rm obj}&=0.601+4.181\\&=4.782\approx4.783\;\mathrm s,\\t_{12}&=12\cdot4.783+1.05\\&=58.446\approx58.4\;\mathrm s.\end{aligned}',
        '0.601秒是每对象network inference，4.181秒是后处理；分项四舍五入产生0.001秒差异。1.05秒为60帧Pi3X网络时间；12实例**含背景**。0.601不是完整对象导出时长，16并行也不能直接写16个带纹理对象一分钟。几何路径1.844秒/对象另有不同计时范围，不能与带纹理总量混用。手算说明导出占大头，删纹理可省开销，却没有增加隐藏几何真实性。')
    t+=pair(26,'Table A14; §5 p.10; official code README',
        '本文的interactable仅指可单独编辑资产，不保证watertight、物理稳定、关节运动或重打光；机器人示例未验证sim-to-real。官方GitHub已提供推理/训练入口、模型及数据链接，代码标MIT，第三方组件和权重许可另列。README的发布协议在96GB GPU验证，与论文80GB A100计时配置不同；未运行或核完整复现。',
        'Interactable means independently editable assets; the paper does not guarantee watertightness, physical stability, articulation, or relightability, and the robotics demonstration does not validate sim-to-real transfer. Official GitHub supplies inference/training entry points and model/data links, with MIT code and separate third-party/weight terms. README release protocols are validated on a 96GB GPU, distinct from the paper’s 80GB A100 timing setup. No model run or full reproduction has been performed.',
        '对桌椅场景，“能把椅子挪走”只证明对象接口可用；挪后椅子悬空、腿穿桌子、隐藏后腿猜错，都还可能发生。未见表面与接触支持应独立核验。系统限制落在可观测性、实例/尺度接口和物理约束，而不是笼统说“泛化差”。正式会议标签仅来自作者仓库，保留来源边界。')
    t+='''## 13. 三任务迁移：具体插入点、监督、成本与反例

以下是**我们的未运行研究假设**。FIRE3D已做完整对象生成，不把“将实例点送入flow”重新包装成新idea。最有价值的变化是让它区分哪些是可靠观测、哪些是先验输出，并能暴露失败。

### A. 二维完整mask与隐藏外观

**输入：** 桌子遮椅子的RGB、椅子可见mask、相机；若有RGB-D则附观测点来源。**插入点：** 现有amodal mask解码前的候选几何支路。用实例解析得到椅子，固定总预算生成K=4完整mesh，按原相机投影为完整mask；与可见mask重合的部分是证据兼容检查，遮挡区分歧作为未辨识部分，不能直接设背景。**监督：** 训练可用同实例完整mask/完整扫描，可见保持项只约束确实可见像素；部署不能偷读完整mask挑候选。源模型没有这个新mask loss，需另训练目标头或只作推理候选检查。

**因果链：** 可见证据→对象规范点→多个完整几何假设→投影及可见一致性→可部署候选筛选→完整mask集合；触发器是相机错、椅子没被解析、真拓扑不在候选内。成本为K次生成/投影与相机估计；无相机RGB可借实例分层，但不能直接宣称几何投影有效。隐藏外观能被材质模型生成，却无独立观测，必须标“先验外观”。最强反例：两把可见椅背相同但隐藏后腿形状不同，当前投影都兼容；不能由流畅纹理选真形。

### B. 可见三维重建

**输入：** 静态房间标定RGB-D，目标mask与带相机/时间来源的深度点。**插入点：** 世界点融合→实例条件，以及mesh导出后。先对跨视角几何冲突/实例不一致点作来源标记，生成后渲染回真正观测射线，分别报告可见深度残差、自由空间侵入和未见区域。可训练可靠性头用受控真/错深度标签；若新增推理拟合，只对可靠观测作鲁棒残差，不能把模型自己预测深度当独立量测。

**因果链：** 真实深度→有来源的对象点→观测保持约束→减少先验覆盖真细腿→更忠实可见面；触发器是相关深度偏差被误判高可靠。成本为可靠性估计、渲染和可能的固定次数拟合，须记总墙钟。UAV/动态视频还需时序身份/非刚性处理，本文静态房间假设不直接适用。反例：透明杯系统性深度错误与所有视角一致，内部一致性仍不是真值；冻结或拟合错误深度都可能更坏。

### C. 完整三维amodal

**输入：** 同60帧桌椅视频、可靠点/相机及遮挡关系；椅子后腿一直未知。**插入点：** 感知到规范化接口、完整shape候选选择接口。输出保留observed / predicted geometry / generated prior / unknown来源，K=4候选覆盖后腿拓扑；源模型一次输出不等于校准后验。新采一帧真正露出后腿后再检验候选，不能用同一预测几何自证。**监督与损失：** 训练用独立完整扫描及同实例划分；新增候选覆盖/可靠性目标是我们的改造，部署仅用可获取证据。未知区保持多解；不能把遮挡内无点标成空域。

**因果链：** 规范实例证据→跨拓扑候选+来源→可见深度/自由空间及新增侧视约束→排除已被反证的形状→保留兼容的完整几何；失效触发器是真形不在先验支持、错坐标、无信息侧视、相关伪证据。成本为4候选生成、渲染、新采集路径，不能与单次源方法按裸推理时间不公平比较。最强反例是同可见椅背、后腿完整/断一腿两种实例始终被桌子遮住：无论场景多逼真，都无足够信息判真。

### 匹配预算最小实验与一周计划

20个有独立完整扫描的刚体场景，实例级训练/测试隔离，按小对象、薄结构、遮挡和异常拓扑分层；固定60初始帧、输入点上限、参数规模、训练步数、总4候选/12flow步和渲染墙钟。A直接源式条件，B来源/可靠性改造，C同参数但删可靠性语义，D打乱跨视角身份保持每帧边缘分布。将GT解析和预测解析分开跑；再独立比较0/1新侧视，计入采集时间。若原环境无法在一周内配置，只能先重放缓存做机制代理，不能称精确复现FIRE3D；不自动启动GPU。

第1天核代码协议与数据许可；第2–3天准备真/错位姿、相关错点和同可见异背面干预；第4–5天固定条件重放并核源坐标；第6–7天整理分组指标与失败。评价同时含实例recall/漏物体、可见残差、隐藏扫描CD/F1、薄结构连接、2D隐藏mask、候选覆盖与可部署选择、峰值显存及总时间。best-of-K只衡量候选池上限，不能当可部署选择表现。

**阳性解释：** B仅在错误条件组保护真表面，新增侧视仅在可辨识组排除错背面，说明证据资格与新信息有效。**阴性解释：** 条件残差更低但独立隐藏GT更差，说明追随伪证据或压掉罕见拓扑。**无信号解释：** 干预没进入编码、候选缺真形或侧视仍被遮挡，都不能推出机制无用。所有这些为实验设计，不是已取得结果。

## 14. 三个深层idea：检验前提、定位失败、连接amodal

1. **隐含前提：紧凑表示会不会系统删除最该保留的薄部件？** 保持同mesh，分层控制杯把/椅腿的厚度与拓扑，先仅做SC与SC+HC编码解码，再在同总flow训练预算和同4候选/12步下比较生成。假设是总体厘米指标和压缩目标隐去稀有局部结构。20扫描场景及其可控变体，报告0.5/1/2/10毫米F1、部件连通、整物CD与成本；另用延长训练组区分未收敛和表示上限。阳性：编码阶段已丢部件且毫米/连通下降，说明表示瓶颈；阴性：编码保住而生成漏，指向条件/学习；无信号：干预厚度没跨表示分辨界限或扫描本身不可靠。贡献是分开编码、优化预算和感知损伤；风险为合成薄件与真实材质不同；与原文关系是挑战A12–A15保真证据的目标相关性。**高优先试验，未运行，新颖性未穷尽核查。**

2. **反事实诊断：完整形状错在实例还是规范坐标？** 同视频做GT/预测mask×GT/预测pose的2×2替换，再对一个相机施系统旋转误差；固定几何点和生成种子/预算，比较世界坐标、规范坐标及整场景对齐后误差。假设是错误尺寸/对应被生成器解释为形状，ICP可能遮住放置错。20场景、同参数和4候选，额外基线保持点分布但打乱身份。阳性：换真mask或pose只救对应干预组，且对齐后指标掩盖世界误差；阴性：所有替换都不救，查latent先验或输入缺信息；无信号：旋转对称物体或误差小于噪声。贡献是可归因的上游误差分解；风险为GT替换是诊断oracle、不能当部署算法；与原文关系是把GT/Infer差距细分，未声称作者已做此析因。**高优先试验，未运行。**

3. **amodal连接：生成器能否保留“断腿也可能为真”？** 构造同可见椅背、隐藏后腿完整/断裂/异形的配对扫描或CAD，输出有来源的4候选与未辨识区域，再获取一帧真正看见后腿的侧视。比较源单结果、等总计算的多解来源版、删除来源/删除新帧；共享训练、候选总量和采集时间。假设是先验常见四腿会压掉异常，而新测量应改变选择而不是重复先验评分。阳性：无新信息时保留异拓扑，新帧后独立隐藏GT改善；阴性：新帧仍坚持四腿，需查支持、对应或评分；无信号：所有候选均无断腿或新帧仍挡。贡献是让完整场景输出接受反证；风险为多候选共同先验错、选择器偷用GT；与原文关系是扩展其单次资产生成为可撤回状态。**有条件试验，未运行。**

非增量方向：构建能撤回错误实例/坐标、保留跨拓扑未知并主动寻求反证的对象级完整场景状态，而非只在相同单mesh管线里继续压缩latent。三项均为初步研究假设，不给成功概率，不把同系评审当外部证实。

## 15. 术语表：删掉它会怎样

| 规范术语 | 直觉、根因及作用位置 | 删除后的行为 / 最易失效场景 |
|---|---|---|
| amodal completion 非模态补全 | 从可见证据推断完整实体，处理缺测欠定 | 只出可见面不算完整补全；同可见异背面无法唯一恢复 |
| posed RGB-D | RGB、深度/点图和相机位姿，统一空间 | 无坐标难融合；系统位姿/尺度错会一致地错 |
| DINOv3 feature lifting | 将像素外观附到三维点，减少空间语义分离 | 少外观类别线索；遮挡边界和错深度会贴错点 |
| query / validity / NMS | 候选槽预测对象、评分过滤、重叠去重 | 无过滤增伪框、无query无实例；小对象根本未分离时降阈值无效 |
| canonicalization 规范化 | 将对象移到共享坐标，减少姿态/尺度学习负担 | 生成需吸收更多变换；错实例框会扭曲条件 |
| SC-VAE / HC-VAE | mesh先压latent再压空间token，为批量flow省预算 | 去HC增成本可能保细节；薄结构/高曲率最敏感 |
| O-Voxel | 占据与属性体素接口，连接latent和mesh | 缺mesh转换接口；不是隐藏区的实测体素 |
| flow matching / CFG | 学习生成路径，条件引导控制采样 | 少条件更偏先验；强错条件可更坚定地错，CFG不是置信度 |
| packed sparse coordinates | b标对象，xyz标格点，计算共享而实例分离 | 不打包吞吐低；它不提供接触/碰撞约束 |
| matched-object CD | 只在成功匹配物体上算几何双向距离 | 不配合recall会漏罚缺物体；对齐/厘米阈值掩盖细节 |
| identifiability 可识别性 | 不同完整真形能否产生同证据，决定恢复上限 | 不分析易把合理资产当真实实例；始终遮挡的断腿强反例 |
| evidence/prior separation | 测得、估计、生成、未知分开保存 | 混合后预测自证；相关错深度可自强化 |

## 16. 真正留下的结论、未解决问题与深层诊断卡

FIRE3D支持的结论是：共享三维实例条件、紧凑latent和批量导出能在作者静态室内协议下快速得到完整带纹理对象资产；GT/预测解析差距、小对象分组和精细尺度消融明确暴露瓶颈。论文没有证明所有真实数据上几何最优、漏物体都能被找回、任意RGB输入都保尺度，也没有证明未观测背面是真实实例或输出物理稳定。对你的三条主线，完整三维amodal直接相关，可见重建要补证据保持，二维完整mask需投影/监督接口；未知外观始终与真值区分。

未解决：数据与感知结构的受控贡献、端到端联合训练、相关深度/身份错的鲁棒性、真实完全隐藏GT、候选支持和置信度校准、动态/UAV场景、物理/接触稳定、发布环境与论文计时是否等价。完整论文31页均提取，视觉核对的是关键3/4/5/7/8/9/25/27页；其余图表以官方HTML/文本检查，不冒称逐图视觉核验。公式只有两处源编号，未读清的实现细节不靠合理想象补齐。

| 深层诊断项 | 本篇回答 |
|---|---|
| 表面症状 | 场景好看但小杯子漏了、椅腿变粗、隐藏后腿猜错、物体错放 |
| 第一层根因 | 解析漏检/混点，位姿尺度错，压缩损伤，未知几何无测量 |
| 第二层根因 | 表示与监督对小部件不足；条件可靠性错配；不可观测多解；指标分母/尺度盲区 |
| 方法作用点 | 共享三维特征→实例规范化→紧凑条件flow→批量完整mesh与材质 |
| 隐含前提 | 静态刚体、相机/实例可靠、真形在先验支持、压缩保住目标相关细节 |
| 失败触发器 | 相关错深度、身份错连、异常断腿、毫米薄件、动态物体、过大场景 |
| 迁移必要条件 | 来源分离、可靠跨视角对应、同实例完整GT、漏物体计入、总预算匹配 |
| 反证实验 | 细件压缩分解、GT/预测mask×pose替换、同可见异隐藏拓扑和新侧视 |
| 证据边界 | 官方v3与31页PDF；关键页视觉核对；源码入口核到未运行；会议月份未独立核；全部迁移未实验 |

**出处：** [官方元数据](https://arxiv.org/abs/2609.08848) · [v3 HTML](https://arxiv.org/html/2609.08848v3) · [项目](https://xiahongchi.github.io/Fire3D/) · [官方代码](https://github.com/xiahongchi/Fire3D) · [研究长文](../fire3d.md) · [来源映射](source_map.json) · [提取说明](translation_notes.md)。
'''
    t+='\n## 公式索引\n\n'+'\n'.join(f"- [{e['id']}](#{e['id']})：p.{e['page']}，{e['original_number']}" for e in EQUATIONS)+'\n'
    return t


def main():
    BLOCKS.clear();EQUATIONS.clear();text=make_reader()
    RD.mkdir(parents=True,exist_ok=True);(RD/'assets').mkdir(exist_ok=True)
    pdf=WORK/'download-cache/FIRE3D-2609.08848v3.pdf';doc=core.fitz.open(pdf)
    figures=[]
    for i,(page,box,name,desc) in enumerate([
        (3,(107,80,504,242),'pipeline.png','Figure 2 pipeline only'),
        (4,(145,79,466,150),'compression.png','Figure 3 compression diagram only'),
        (7,(107,76,505,166),'inferred-scenes.png','Figure 6 inferred-perception panels and labels'),
        (27,(107,78,505,264),'fine-details.png','Figure A13 panels, enlargement and distance legend')],1):
        doc[page-1].get_pixmap(matrix=core.fitz.Matrix(3,3),clip=core.fitz.Rect(*box)).save(RD/'assets'/name)
        figures.append(dict(id=f'F{i:03d}',page=page,file='assets/'+name,crop_pdf_points=box,source=desc,
            license='arXiv nonexclusive; limited attributed critical excerpt',modifications='crop and 3x rasterization'))
    core.write(RD/'paper.md',text)
    checked=[3,4,5,7,8,9,25,27]
    mapping=dict(paper_title='FIRE3D: Feed-forward Interactive 3D Scene Reconstruction Within A Minute',arxiv='2609.08848v3',
        source_format='pdf-text',date=DATE,source_pdf_sha256=core.sha(pdf),
        pages=[dict(page=i,block_ids=[b['id'] for b in BLOCKS if b['page']==i],
            status='text extracted; independent companion, not full translation',visually_checked=i in checked) for i in range(1,len(doc)+1)],
        blocks=BLOCKS,equations=EQUATIONS,figures=figures,bilingual_pairs=[],
        tables=[dict(id='T001',page=20,source='Table A5 recall rows'),dict(id='T002',page=8,source='Tables 2/3 selected metrics'),dict(id='T003',page=26,source='Table A15 selected Toys4K metrics')],
        glossary=[dict(term=x) for x in ['amodal completion','posed RGB-D','DINOv3 feature lifting','query / validity / NMS','canonicalization','SC-VAE / HC-VAE','O-Voxel','flow matching / CFG','packed sparse coordinates','matched-object CD','identifiability','evidence/prior separation']],
        rights=dict(license='arXiv nonexclusive distribution',mode='independent bilingual explanation and limited critical figure excerpts',full_text_translation=False),
        omissions=['not a full source translation','references and complete qualitative galleries not reproduced','two official numbered equations plus three explicitly labelled teaching derivations','formal venue/date not independently verified','source implementation and models not executed','not every PDF page visually inspected'])
    dest=ROOT/'docs/html/longform/2026-12/fire3d-reader.html'
    shell.READER=RD/'paper.md';shell.READER_HTML=dest;stats=shell.build_reader_html(mapping)
    output=dest.read_text(encoding='utf8').replace('agt-reader/','fire3d-reader/').replace('2026-12/agt.md','2026-12/fire3d.md').replace('2612.12136v1','2609.08848v3').replace('AGT · 图文双语精读','FIRE3D · 图文双语精读')
    soup=core.BeautifulSoup(output,'html.parser')
    for a in soup.select('main a[href]'):
        href=a['href']
        if not href.startswith(('#','https:','http:','mailto:')):
            path,sep,fragment=href.partition('#');a['href']=os.path.relpath((RD/path).resolve(),dest.parent).replace(os.sep,'/')+(sep+fragment if sep else '')
    for a in list(soup.select('.source-nav a')):
        if a.get('href')=='#guide-start':a.decompose()
    aside=soup.select_one('.contents');aside.find('strong',recursive=False).decompose()
    details=soup.new_tag('details',attrs={'class':'reader-toc','open':''});summary=soup.new_tag('summary');summary.string='目录';details.append(summary)
    for c in list(aside.contents):details.append(c.extract())
    aside.append(details)
    style=soup.new_tag('style');style.string='.reader-toc>summary{cursor:pointer;font-weight:600;padding:8px 0}.source-nav{display:flex;flex-wrap:wrap;gap:8px}.source-nav>strong{flex-basis:100%}main [id]{scroll-margin-top:78px}'
    soup.head.append(style)
    script=soup.new_tag('script');script.string='if(matchMedia("(max-width:900px)").matches)document.querySelector(".reader-toc").open=false;';soup.body.append(script)
    for b in mapping['blocks']:
        b.update(type='prose',confidence='high',order=text.find('id="'+b['id']+'"'))
    for cap in mapping['bilingual_pairs']:
        if cap['source_anchor'].startswith('F'):
            fig=next(x for x in figures if x['id']==cap['source_anchor'])
            cap['page']=fig['page']
            mapping['blocks'].append(dict(id=fig['id'],page=fig['page'],type='caption',
                chinese_text=cap['chinese_text'],english_text=cap['english_text'],
                source_location=fig['source'],confidence='high',order=text.find('id="'+fig['id']+'"')))
    for e in EQUATIONS:
        e.update(type='equation',order=text.find('id="'+e['id']+'"'))
    mapping['blocks'].extend(EQUATIONS)
    mapping['blocks'].sort(key=lambda b:b['order'])
    for page in mapping['pages']:
        page['block_ids']=[b['id'] for b in mapping['blocks'] if b['page']==page['page']]
    core.write(dest,str(soup));core.save(RD/'source_map.json',mapping);core.save(WORK/'reader-stats.json',stats)
    core.write(RD/'translation_notes.md','''# FIRE3D提取、来源和证据说明

- 源arXiv 2609.08848v3，首发2026-09-08，读v3 2026-11-20；PDF31页均有文字提取与页面渲染。实际视觉核对3/4/5/7/8/9/25/27页，非31页逐图核验。
- 中文先行/英文逐段独立释义，额外教学解释另列。非全文翻译/英文原文转载。arXiv非独占许可；仅4处有坐标裁剪作批评讲解，参考文献/全图集不重刊。源有2编号式；教学变换、容量、计时3式另标。
- Figure2/3/6/A13实际裁剪；A13色条GT→decoded距离0–0.2cm，非碰撞/不确定性，单向误差不足惩罚增生。Table2/3/A5/A15关键行列重排保留条件、单位及分母口径。
- AEO检测AP不等mask领先；真实ShapeR几何本法落后ShapeR；GT/Infer分开；matched-object几何会漏罚缺对象。ScanNet++无完整逐对象GT，扫描一致不等真隐藏恢复。源AI disclosure与Flux外观增强口径张力未澄清。
- A12是编码失真；A13匹配flow训练算力但未压缩未收敛且未含HC训练；A15毫米细节不被1cm主指标充分反映。0.601s非总导出，12实例含背景，80GB论文/96GB发布环境分列。
- 已核官方GitHub README/MIT/训练推理入口、模型和数据链接；没有下载模型、安装环境或启动GPU。作者仓库标ICLR2027，正式会议/出版月份未独立核实。第三方/权重许可不由MIT代码统一覆盖。
- 所有20场景、K=4、GT替换和新侧视均为未运行研究假设。来源、未知与先验必须分开；生成完整不等真实恢复。静态与桌面/手机验收另见当日audit。
- 只完成2026-12-29新读本，不宣称旧文重写；独立研究长文保留完整方法、实验和迁移内容。
''')
    intro='''# FIRE3D研究长文：快速完整场景资产与真实隐藏几何之间的距离

阅读2026-12-29；首发2026-09-08，arXiv2609.08848v3（2026-11-20）。作者仓库标ICLR2027，正式出版月份未独立核实。以下独立研究稿与[中文先行双语读本](fire3d-reader/paper.md)分别存档；新稿不缩短历史研究长文，全部迁移与实验计划未运行。

## 核心研究判断

这篇与完整三维amodal直接相关：解析实例、规范化、完整生成再拼装，把场景变成独立可编辑实体。关键研究缺口在“对象是否存在、坐标是否可靠、未知几何是否可辨识”三个接口。紧凑latent让吞吐可用，不能代替证据资格；批量支持分离不能代替接触约束；完整纹理不能代替真实背面测量。GT/Infer差距和毫米尺度消融比笼统的快/准更能指导下一步。

## 相关工作与因果定位

TRELLIS.2提供压缩对象表示先验，ShapeR提供对象重建对照，Pi3X提供RGB几何估计；FIRE3D的接口把共享三维点直接送往对象生成。与昨日Axolotl3D的已给实例多模态条件不同，本文额外承担场景解析，故漏检必须计入完整场景分母。与ContactGen3D的接触引导不同，本文不在测试时加入真实接触测量。RDA/Emputation/测量校准/CLARiM/PaletteSim可提供历史撤回、缺失辨识、采证与条件物理检验的后续思路，但拼接本身不构成已验证新方法。

## 先做什么实验

优先做GT/预测mask×pose析因、相关错点而非仅独立噪声、压缩前后毫米部件和同可见异拓扑配对。先判断失败来自上游证据、有限表示还是不可辨识，再决定是否训练新的可靠性接口。候选真形缺失和采证仍不可见时应报告无信号，而非以生成美观代替真恢复。下面保留读本全部详细研究分析。

'''
    body=text[text.index('## 1.'):text.index('**出处：**')].replace('(assets/','(fire3d-reader/assets/')
    core.write(BASE+'/fire3d.md',(intro+body).rstrip()+'\n')
    print(json.dumps(stats,ensure_ascii=False))


if __name__=='__main__':main()
