# NeuralRecon｜全文中英对照阅读器

**原始出处：** arXiv:2104.00681v1，2021-04-01；CVPR 2021。阅读归档 2026-12，修订核验 2026-12-07。

**来源：** 10 页可选文本 PDF 为页码/版面基准；arXiv HTML 用于恢复段落及数学，逐段对应 PDF。已目视检查第1、3、4、5、6、7、8页；第2页文本交叉核验；第9–10页书目未逐条目视核验。

[原论文](https://arxiv.org/abs/2104.00681) · [HTML](https://arxiv.org/html/2104.00681v1) · [代码](https://github.com/zju3dv/NeuralRecon) · [研究长文](../neuralrecon.md) · [证据索引](source_map.json) · [修订边界](translation_notes.md)

**使用边界：** 下文 Original/中文为原文与对应翻译；阅读提示是解释；最后的 amodal 迁移是未运行假设。作者的“首次”“先进”仅指 2021 年原文语境。正文没有单列 Discussion，不能把我们的限制分析伪装成作者讨论。

**许可与改编：** arXiv 原始条目标示 [CC BY 4.0](http://creativecommons.org/licenses/by/4.0/)，2026-12-07 核实。原作者署名保留；中文为本地阅读译文，图表为原PDF裁剪，解释与迁移段为新增改编，原作者未为这些内容背书。

## 页面与章节索引

- [PDF p.1](#page-1)
- [PDF p.2](#page-2)
- [PDF p.3](#page-3)
- [PDF p.4](#page-4)
- [PDF p.5](#page-5)
- [PDF p.6](#page-6)
- [PDF p.7](#page-7)
- [PDF p.8](#page-8)
- [PDF p.9](#page-9)
- [PDF p.10](#page-10)

公式：原文四条 GRU 更新式合并在 [E001](#E001)；代码推得的有符号对数损失另见 [代码核验](#code-loss)，不算原论文编号公式。

<a id="page-1"></a>

## 标题、作者与摘要

NeuralRecon: Real-Time Coherent 3D Reconstruction from Monocular Video；Jiaming Sun、Yiming Xie、Linghao Chen、Xiaowei Zhou、Hujun Bao。浙江大学、商汤研究院。Sun/Xie 等贡献，Hujun Bao 为通讯作者。

<a id="A001"></a>

**Source:** PDF p.1 A001

**Original:** We present a novel framework named NeuralRecon for real-time 3D scene reconstruction from a monocular video. Unlike previous methods that estimate single-view depth maps separately on each key-frame and fuse them later, we propose to directly reconstruct local surfaces represented as sparse TSDF volumes for each video fragment sequentially by a neural network. A learning-based TSDF fusion module based on gated recurrent units is used to guide the network to fuse features from previous fragments. This design allows the network to capture local smoothness prior and global shape prior of 3D surfaces when sequentially reconstructing the surfaces, resulting in accurate, coherent, and real-time surface reconstruction. The experiments on ScanNet and 7-Scenes datasets show that our system outperforms state-of-the-art methods in terms of both accuracy and speed. To the best of our knowledge, this is the first learning-based system that is able to reconstruct dense coherent 3D geometry in real-time. Code is available at the project page: https://zju3dv.github.io/neuralrecon/ .

**中文:** 我们提出名为 NeuralRecon 的新框架，用于从单目视频实时重建三维场景。以往方法在各关键帧分别估计单视图深度图，之后再融合；我们则提出由神经网络按视频片段依次直接重建以稀疏 TSDF 体积表示的局部表面。基于门控循环单元的学习式 TSDF 融合模块引导网络融合先前片段的特征。这一设计使网络在顺序重建表面时能够捕获三维表面的局部平滑先验与全局形状先验，从而得到准确、连贯、实时的表面重建。ScanNet 和 7-Scenes 数据集上的实验表明，本系统在精度和速度方面超过当时的先进方法。据作者所知，这是首个能够实时重建稠密、连贯三维几何的学习式系统。代码见项目页面 https://zju3dv.github.io/neuralrecon/。

## 1. Introduction｜引言

<a id="P001"></a>

**Source:** PDF p.1 P001

**Original:** 3D scene reconstruction is one of the central tasks in 3D computer vision with many applications. In augmented reality (AR) for example, to enable realistic and immersive interactions between AR effects and the surrounding physical scene, 3D reconstruction needs to be accurate, coherent and performed in real-time. While camera motion can be tracked accurately with state-of-the-art visual-inertial SLAM systems [ 3 , 35 , 1 ] , real-time image-based dense reconstruction remains to be a challenging problem due to low reconstruction quality and high computation demands.

**中文:** 三维场景重建是三维计算机视觉的核心任务之一，应用广泛。例如在增强现实（AR）中，要让 AR 效果与周围物理场景之间产生真实而沉浸的交互，三维重建需要准确、连贯且实时。尽管先进的视觉惯性 SLAM 系统 [3,35,1] 已能准确跟踪相机运动，基于图像的实时稠密重建仍因重建质量较低、计算需求较高而具有挑战。

<a id="P002"></a>

**Source:** PDF p.1–2 P002

**Original:** Most image-based real-time 3D reconstruction pipelines [ 38 , 52 ] adopt the depth map fusion approach, which resemble RGB-D reconstruction methods like KinectFusion [ 31 ] . Single-view depth maps from each key frame are first estimated with real-time multi-view depth estimation methods like [ 48 , 24 , 13 , 46 ] . The estimated depth maps are later filtered with criteria like multi-view consistency and temporal smoothness, and fused into a Truncated Signed Distance Function (TSDF) volume. The reconstructed mesh can be extracted from the fused TSDF volume with the Marching Cubes algorithm [ 27 ] . This depth-based pipeline has two major drawbacks. First, since single-view depth maps are estimated individually on each key frame, each depth estimation is from scratch instead of conditioned on the previous estimations even the view-overlapping is substantial. As a result, the scale-factor may vary even with the correct camera ego-motion. Due to depth inconsistencies between different views, the reconstruction result is prone to be either layered or scattered. One example is shown in the red boxes in Fig. 1 , where the depth-based method struggles to produce coherent depth estimations on the chairs and wall. Second, since key-frame depth maps need to be estimated separately in overlapped local windows, geometry of the same 3D surface is estimated multiple times in different key frames, causing redundant computation.

**中文:** 大多数基于图像的实时三维重建流程 [38,52] 使用深度图融合，类似 KinectFusion [31] 等 RGB-D 重建方法。首先，以 [48,24,13,46] 等实时多视图深度估计方法估计每个关键帧的单视图深度图；随后依据多视图一致性和时间平滑性等准则过滤深度图，并融合到截断有符号距离函数（TSDF）体积中；最后用 Marching Cubes [27] 从融合后的体积提取网格。这条深度流程有两个主要缺点。第一，各关键帧的深度独立估计，即使视图大量重叠，每次也从头计算，而不以先前估计为条件。因此，即便相机自运动正确，尺度因子仍可能变化。不同视图的深度不一致容易形成分层或散乱的重建；图 1 红框中的椅子和墙面就是例子。第二，重叠的局部窗口需要分别估计关键帧深度，同一三维表面的几何因此在不同关键帧重复计算，造成冗余。

<a id="F001"></a>

### F001 · 深度后融合与直接 TSDF 重建

**Placed near:** P002；**Source:** PDF p.1 C001

![深度后融合与直接 TSDF 重建](assets/F001.png)

<a id="C001"></a>

**Source:** PDF p.1 C001

**Original:** Figure 1: Comparison between depth-based 3D reconstruction methods and the proposed method. In depth-based methods, key-frame depths are estimated separately from each key frame, and later fused into a TSDF volume. In the proposed method, the TSDF volume is directly predicted with all the key frames in a local window. This design leads to a much more coherent reconstruction and real-time speed.

**中文:** 深度方法分别从各关键帧估计深度，之后融合到 TSDF；本文用局部窗口全部关键帧直接预测 TSDF，从而提高连贯性和实时速度。

**阅读提示（解释）：** 图中计时是所示序列的对比；不能当作所有硬件或全流程速度保证。

<a id="page-2"></a>

<a id="P003"></a>

**Source:** PDF p.2 P003

**Original:** In this paper, we propose a novel framework for real-time monocular reconstruction named NeuralRecon that jointly reconstructs and fuses the 3D geometry directly in the volumetric TSDF representation. Given a sequence of monocular images and their corresponding camera poses estimated by a SLAM system, NeuralRecon incrementally reconstructs local geometry in a view-independent 3D volume instead of view-dependent depth maps. Specifically, it unprojects the image features to form a 3D feature volume and then uses sparse convolutions to process the feature volume to output a sparse TSDF volume. With a coarse-to-fine design, the predicted TSDF is gradually refined at each level. By directly reconstructing the implicit surface (TSDF), the network is able to learn the local smoothness and global shape prior of natural 3D surfaces. Different from depth-based methods that predict depth maps for each key frame separately, the surface geometry within a local fragment window is jointly predicted in NeuralRecon, and thus locally coherent geometry estimation can be produced. To make the current-fragment reconstruction to be globally consistent with the previously reconstructed fragments, a learning-based TSDF fusion module using the Gated Recurrent Unit (GRU) is proposed. The GRU fusion makes the current-fragment reconstruction conditioned on the previously reconstructed global volume, yielding a joint reconstruction and fusion approach. As a result, the reconstructed mesh is dense, accurate and globally coherent in scale. Furthermore, predicting the volumetric representation also removes the redundant computation in depth-based methods, which allows us to use a larger 3D CNN while maintaining the real-time performance.

**中文:** 本文提出实时单目重建框架 NeuralRecon，直接在体积 TSDF 表示中联合重建与融合三维几何。给定单目图像序列及 SLAM 系统估计的相机位姿，NeuralRecon 在与视角无关的三维体积中增量重建局部几何，而不使用与视角相关的深度图。具体而言，它先反投影图像特征构造三维特征体积，再用稀疏卷积处理，输出稀疏 TSDF 体积；通过由粗到细的设计，各级逐步细化预测 TSDF。直接重建隐式表面（TSDF）使网络能够学习自然三维表面的局部平滑先验和全局形状先验。不同于逐关键帧分别预测深度，NeuralRecon 联合预测局部片段窗口内的表面几何，从而产生局部连贯的几何估计。为使当前片段与已重建片段全局一致，作者提出基于门控循环单元（GRU）的学习式 TSDF 融合模块，使当前片段重建以先前全局体积为条件，形成联合重建与融合。所得网格稠密、准确，尺度全局连贯。此外，体积预测消除了深度方法的重复计算，因而能够在保持实时性的同时使用更大的三维 CNN。

<a id="P004"></a>

**Source:** PDF p.2 P004

**Original:** We validate our system on the ScanNet and 7-Scenes datasets. The experimental results show that NeuralRecon outperforms multiple state-of-the-art multi-view depth estimation methods and the volume-based reconstruction method Atlas [ 30 ] by a large margin, while achieving a real-time performance at 33 key frames per second, ${\sim}10\times$ faster compared to Atlas. As shown in the supplementary video, our method is able to reconstruct large-scale 3D scenes from a video stream on a laptop GPU in real-time. To the best of our knowledge, this is the first learning-based system that is able to reconstruct dense and coherent 3D scene geometry in real-time.

**中文:** 作者在 ScanNet 和 7-Scenes 上验证系统。实验表明，NeuralRecon 明显超过多种当时先进的多视图深度估计方法及体积重建方法 Atlas [30]，同时达到每秒 33 个关键帧，约为 Atlas 的 10 倍。补充视频展示其在笔记本 GPU 上由视频流实时重建大规模三维场景。据作者所知，这是首个能够实时重建稠密且连贯三维场景几何的学习式系统。

## 2. Related Work｜相关工作

<a id="P005"></a>

**Source:** PDF p.2 P005

**Original:** Multi-view Depth Estimation. The most related line of research is real-time methods for multi-view depth estimation. Before the age of deep learning, many renowned works in monocular 3D reconstruction [ 47 , 21 , 38 , 34 ] have achieved good performance with plane-sweeping stereo and depth filters under the assumption of photo-consistency. [ 46 , 51 ] optimize this line of research towards low power consumption on mobile platforms. Learning-based methods on real-time multi-view depth estimation try to alleviate the photo-consistency assumption with a data-driven approach. Notably, MVDepthNet [ 48 ] and Neural RGB- $>$ D [ 24 ] use 2D CNNs to process the 2D depth cost volume constructed from multi-view image features. CNMNet [ 26 ] further leverages the planar structure in indoor scenes to constrain the surface normals calculated from the predicted depth maps to obtain smooth depth estimation. These learning-based methods use 2D CNNs to process the depth cost volume to maintain a low computational cost for near real-time performance.

**中文:** 多视图深度估计。最相关的研究是实时多视图深度估计。在深度学习时代之前，单目三维重建中的许多知名工作 [47,21,38,34] 在光度一致性假设下，利用平面扫描立体匹配和深度滤波取得良好表现。[46,51] 进一步面向移动平台的低功耗进行优化。学习式实时多视图深度估计尝试用数据驱动方式减轻光度一致性假设。MVDepthNet [48] 和 Neural RGB->D [24] 用二维 CNN 处理由多视图图像特征构造的二维深度代价体积。CNMNet [26] 还利用室内平面结构，约束从预测深度计算的表面法向，获得平滑深度。这些方法使用二维 CNN 处理深度代价体积，以较低计算成本实现近实时性能。

<a id="P006"></a>

**Source:** PDF p.2 P006

**Original:** When the input images are high-resolution and offline computation is allowed, multi-view depth estimation is also known as the Multiple View Stereo (MVS) problem. PatchMatch-based methods [ 56 , 37 ] have achieved impressive accuracy and are still the most popular methods applicable to high-resolution images. Learning-based approaches in MVS have recently dominated several benchmarks [ 2 , 20 ] in terms of accuracy, but are only limited to processing mid-resolution images due to the GPU memory constraint. Different from the real-time methods, 3D cost volumes are constructed and 3D CNNs are used to process the cost volume as proposed in MVSNet [ 53 ] . Some recent works [ 12 , 4 ] improve this pipeline with a coarse-to-fine approach. Similar design can also be found in many learning-based SLAM systems [ 45 , 57 , 42 , 44 ] .

**中文:** 当输入图像分辨率较高且允许离线计算时，多视图深度估计也称多视图立体视觉（MVS）。基于 PatchMatch 的方法 [56,37] 精度突出，仍是适用高分辨率图像的常用方法。学习式 MVS 最近在若干基准 [2,20] 的精度上占优，但受 GPU 显存限制，只能处理中等分辨率图像。不同于实时方法，MVSNet [53] 构建三维代价体积，并用三维 CNN 处理。一些后续工作 [12,4] 用由粗到细方法改进该流程，许多学习式 SLAM 系统 [45,57,42,44] 也有类似设计。

<a id="P007"></a>

**Source:** PDF p.2 P007

**Original:** All the above-mentioned works adopt single-view depth maps as intermediate representations. SurfaceNet [ 15 , 16 ] takes a different approach and uses a unified volumetric representation to predict the volume occupancy. Recently, Atlas [ 30 ] also proposes a volumetric design and direct predicts TSDF and semantic labels with 3D CNN. As an offline method, Atlas aggregates the image features of the entire sequence and then predicts the global TSDF volume only once with a decoder module. We further elaborate the relationship between the proposed method and Atlas in the supplementary material. The proposed method is also related to [ 5 , 18 ] in terms of using recurrent networks for multi-view feature fusion. However, their recurrent fusion is applied to only the global features and their focus is to reconstruct single objects.

**中文:** 上述方法都以单视图深度图为中间表示。SurfaceNet [15,16] 采用不同路线，以统一体积表示预测体积占据。Atlas [30] 最近也提出体积设计，用三维 CNN 直接预测 TSDF 和语义标签。作为离线方法，Atlas 聚合整个序列的图像特征，再由解码模块一次性预测全局 TSDF。作者在补充材料中进一步说明与 Atlas 的关系。本方法也与 [5,18] 使用循环网络融合多视图特征有关，但那些方法只对全局特征做循环融合，且主要重建单个物体。

<a id="P008"></a>

**Source:** PDF p.2–3 P008

**Original:** 3D Surface Reconstruction. After depth maps are estimated and converted to point clouds, the remaining task for 3D reconstruction is to estimate the 3D surface position and produce the reconstructed mesh. In an offline MVS pipeline [ 37 ] , Poisson reconstruction [ 19 ] and Delaunay triagulation [ 22 ] are often used to fulfill this purpose. Proposed by the seminal work KinectFusion [ 31 ] , incremental volumetric TSDF fusion [ 7 ] gets widely adopted in real-time reconstruction scenarios due to its simplicity and parallelization capability. [ 32 , 10 ] improve KinectFusion by making it more scalable and robust. RoutedFusion [ 49 , 50 ] changes the fusion operation from a simple linear addition into a data-dependent process.

**中文:** 三维表面重建。估计深度图并转成点云之后，余下任务是估计三维表面位置、生成重建网格。离线 MVS 流程 [37] 通常以 Poisson 重建 [19] 或 Delaunay 三角剖分 [22] 完成。KinectFusion [31] 采用的增量体积 TSDF 融合 [7] 因简单且易于并行，广泛用于实时重建。[32,10] 提升了其可扩展性和稳健性。RoutedFusion [49,50] 则将融合从简单线性相加变成依赖数据的过程。

<a id="page-3"></a>

<a id="P009"></a>

**Source:** PDF p.3 P009

**Original:** Neural Implicit Representations. Recently, neural implicit representations [ 29 , 33 , 36 , 17 , 54 , 25 ] have gained significant advances. Our work also learns a neural implicit representation by predicting SDF with the neural network from the encoded image features similar to PIFu [ 36 ] . The key difference is that we are using sparse 3D convolution to predict a discrete TSDF volume, instead of querying the MLP network with image features and 3D coordinates.

**中文:** 神经隐式表示。神经隐式表示 [29,33,36,17,54,25] 最近进展显著。本工作同样学习神经隐式表示，类似 PIFu [36]，从编码图像特征通过神经网络预测 SDF。关键区别是：本工作用稀疏三维卷积预测离散 TSDF 体积，而不是以图像特征和三维坐标查询 MLP。

## 3. Methods｜方法

<a id="P010"></a>

**Source:** PDF p.3 P010

**Original:** Given a sequence of monocular images $\{\mathbf{I}_{t}\}$ and camera pose trajectory $\{\xi_{t}\}\in\mathbb{SE}(3)$ provided by a SLAM system, the goal is to reconstruct dense 3D scene geometry accurately in real-time. We denote the global TSDF volume to reconstruct as $\mathbf{S}_{t}^{g}$ , where $t$ represents the current time step. The system architecture is illustrated in Fig. 2 .

**中文:** 给定单目图像序列 $\{\mathbf I_t\}$ 和 SLAM 系统提供的相机位姿轨迹 $\{\xi_t\}\in\mathbb{SE}(3)$，目标是准确、实时地重建稠密三维场景几何。待重建的全局 TSDF 体积记作 $\mathbf S_t^g$，其中 $t$ 表示当前时间步。系统结构见图 2。

<a id="F002"></a>

### F002 · 三级由粗到细结构

**Placed near:** P010；**Source:** PDF p.3 C002

![三级由粗到细结构](assets/F002.png)

<a id="C002"></a>

**Source:** PDF p.3 C002

**Original:** Figure 2: NeuralRecon architecture. NeuralRecon predicts TSDF with a three-level coarse-to-fine approach that gradually increases the density of sparse voxels. Key-frame images in the local fragment are first passed through the image backbone to extract the multi-level features. These image features are later back-projected along each ray and aggregated into a 3D feature volume $\mathbf{F}_{t}^{l}$ , where $l$ represents the level index. At the first level ( $l=1$ ), a dense TSDF volume $\mathbf{S}_{t}^{1}$ is predicted. At the second and third levels, the upsampled $\mathbf{S}_{t}^{l-1}$ from the last level is concatenated with $\mathbf{F}_{t}^{l}$ and used as the input for the GRU Fusion and MLP modules. A feature volume defined in the world frame is maintained at each level as the global hidden state of the GRU. At the last level, the output $\mathbf{S}_{t}^{l}$ is used to replace corresponding voxels in the global TSDF volume $\mathbf{S}_{t}^{g}$ , yielding the final reconstruction at time $t$ .

**中文:** NeuralRecon 通过三级由粗到细逐步增加稀疏体素密度。局部片段关键帧先经图像骨干提取多级特征，再沿射线反投影并聚合到三维特征体积 $\mathbf F_t^l$，$l$ 是级别。第一级预测稠密 TSDF $\mathbf S_t^1$。第二、三级将上一级上采样结果 $\mathbf S_t^{l-1}$ 与当前特征拼接，输入 GRU 融合与 MLP。每一级维护世界坐标中的特征体积作为 GRU 全局隐状态。最后一级以输出替换全局 TSDF 对应体素，得到时刻 $t$ 的重建。

**阅读提示（解释）：** 区分特征隐状态与 TSDF 输出；两者不是同一个概率对象。

## 3.1 Key Frame Selection｜关键帧选择

<a id="P011"></a>

**Source:** PDF p.3 P011

**Original:** To achieve real-time 3D reconstruction that is suitable for interactive applications, the reconstruction process needs to be incremental and the input images should be processed sequentially in local fragments [ 40 ] . We seek to find a set of suitable key frames from the incoming image stream as input for the networks. To provide enough motion parallax while keeping multi-view co-visibility for reconstruction, the selected key frames should be neither too close nor far from each other. Following [ 13 ] , a new incoming frame is selected as a key frame if its relative translation is greater than $t_{max}$ and the relative rotation angle is greater $R_{max}$ . A window with $N$ key frames is defined as a local fragment. After key frames are selected, a cubic-shaped fragment bounding volume (FBV) that encloses all the key frame view-frustums is computed with a fixed max depth range $d_{max}$ in each view. Only the region within the FBV is considered during the reconstruction of each fragment.

**中文:** 要实现适合交互应用的实时三维重建，过程必须增量进行，输入图像需按局部片段顺序处理 [40]。作者从输入图像流选取适合网络的关键帧。为兼顾足够运动视差与多视图共视，关键帧间距不能过近或过远。依照 [13]，当新帧相对平移大于 $t_{max}$ 且相对旋转角大于 $R_{max}$ 时，原文将其选为关键帧。含 $N$ 个关键帧的窗口定义为局部片段。选帧后，以各视图固定最大深度 $d_{max}$ 计算包围全部关键帧视锥的立方体片段包围体（FBV）。重建每个片段时只考虑该 FBV 内区域。

## 3.2 Joint Reconstruction and Fusion｜联合重建与融合

<a id="P012"></a>

**Source:** PDF p.3 P012

**Original:** We propose to simultaneously reconstruct the TSDF volume of a local fragment $\mathbf{S}_{t}^{l}$ and fuse it with global TSDF volume $\mathbf{S}_{t}^{g}$ with a learning-based approach. The joint reconstruction and fusion is carried out in the local coordinate system. The definition of the local and global coordinate systems as well as the construction of FBV are illustrated in Fig. 1 of the supplementary material.

**中文:** 作者以学习式方法同时重建局部片段 TSDF 体积 $\mathbf S_t^l$，并将其与全局 TSDF 体积 $\mathbf S_t^g$ 融合。联合重建与融合在局部坐标系内进行。局部和全局坐标系定义及 FBV 构建见补充材料图 1。

<a id="P013"></a>

**Source:** PDF p.3–4 P013

**Original:** Image Feature Volume Construction. The $N$ images in the local fragment are first passed through the image backbone to extract the multi-level features. Similar to previous works on volumetric reconstruction [ 18 , 15 , 30 ] , the extracted features are back-projected along each ray into the 3D feature volume. The image feature volume $\mathbf{F}_{t}^{l}$ is obtained by averaging the features from different views according to the visibility weight of each voxel. The visibility weight is defined as the number of views from which a voxel can be observed in the local fragment. A visualization of this unprojection process can be found in Fig. 3 i.

**中文:** 图像特征体积构建。先将局部片段的 $N$ 张图像输入图像骨干，提取多级特征。与既有体积重建工作 [18,15,30] 类似，沿每条射线把特征反投影到三维特征体积。图像特征体积 $\mathbf F_t^l$ 按每个体素的可见性权重，对不同视图特征取平均得到。原文把可见性权重定义为局部片段内能够观测到该体素的视图数量。图 3(i) 展示反投影过程。

<a id="F003"></a>

### F003 · 反投影、状态更新与稀疏 TSDF

**Placed near:** P013；**Source:** PDF p.4 C003

![反投影、状态更新与稀疏 TSDF](assets/F003.png)

<a id="C003"></a>

**Source:** PDF p.4 C003

**Original:** Figure 3: 2D toy examples to illustrate the unprojection, GRU fusion and sparse TSDF representation. In figure i and ii, the colored grids mean different features. In figure iii, the colored grids mean different TSDF values. Best viewed in color.

**中文:** 二维玩具例子说明反投影、GRU 融合和稀疏 TSDF。子图 (i)、(ii) 彩格表示不同特征；子图 (iii) 彩格表示不同 TSDF 值。建议彩色查看。

**阅读提示（解释）：** occupancy 在这里表示截断带内体素，不能直接等同实体内部占据或隐藏几何真值概率。

<a id="page-4"></a>

<a id="P014"></a>

**Source:** PDF p.4 P014

**Original:** Coarse-to-fine TSDF Reconstruction. We adopt a coarse-to-fine approach to gradually refine the predicted TSDF volume at each level. We use 3D sparse convolution to efficiently process the feature volume $\mathbf{F}_{t}^{l}$ . The sparse volumetric representation also naturally integrates with the coarse-to-fine design. Specifically, each voxel in the TSDF volume $\mathbf{S}_{t}^{l}$ contains two values, the occupancy score $o$ and the SDF value $x$ . At each level, both $o$ and $x$ are predicted by the MLP. The occupancy score represents the confidence of a voxel being within the TSDF truncation distance $\lambda$ . The voxel whose occupancy score is lower than the sparsification threshold $\theta$ is defined as void space and will be sparsified. This representation of sparse TSDF volume is visually illustrated in Fig. 3 iii. After the sparsification, $\mathbf{S}_{t}^{l}$ is upsampled by $2\times$ and concatenated with the $\mathbf{F}_{t}^{l+1}$ as the input for the GRU Fusion module (introduced later) in the next level.

**中文:** 由粗到细的 TSDF 重建。作者逐级细化预测 TSDF，以三维稀疏卷积高效处理特征体积 $\mathbf F_t^l$。稀疏体积表示也自然适合由粗到细设计。TSDF 体积 $\mathbf S_t^l$ 的每个体素含占据分数 $o$ 和 SDF 值 $x$，各级均由 MLP 预测两者。占据分数表示体素位于 TSDF 截断距离 $\lambda$ 以内的置信度。低于稀疏化阈值 $\theta$ 的体素被定义为空区并删去；图 3(iii) 展示这一表示。稀疏化后，将 $\mathbf S_t^l$ 上采样 $2\times$，与 $\mathbf F_t^{l+1}$ 拼接，作为下一级 GRU 融合模块的输入。

<a id="P015"></a>

**Source:** PDF p.4 P015

**Original:** Instead of estimating single-view depth maps for each key frame, NeuralRecon jointly reconstructs the implicit surface within the bounding volume of the local fragment window. This design guides the network to learn the natural surface prior directly from the training data. As a result, the reconstructed surface is locally smooth and coherent in scale. Notably, this design also leads to less redundant computation compared to depth-based methods since each area on the 3D surface is estimated only once during the fragment reconstruction.

**中文:** NeuralRecon 不逐关键帧估计单视图深度，而在局部片段窗口的包围体中联合重建隐式表面。这引导网络直接从训练数据学习自然表面先验，使重建表面局部平滑、尺度连贯。由于片段重建时每个三维表面区域只估计一次，这种设计相较深度方法也减少重复计算。

<a id="P016"></a>

**Source:** PDF p.4 P016

**Original:** GRU Fusion. To make the reconstruction consistent between fragments, we propose to make the current-fragment reconstruction to be conditioned on the reconstructions in previous fragments. We use a 3D convolutional variant of Gated Recurrent Unit (GRU) [ 6 ] module for this purpose. As illustrated in Fig. 3 ii, at each level the image feature volume $\mathbf{F}_{t}^{l}$ is first passed through the 3D sparse convolution layers to extract 3D geometric features $\mathbf{G}_{t}^{l}$ . The hidden state $\mathbf{H}_{t-1}^{l}$ is extracted from the global hidden state $\mathbf{H}_{t-1}^{g}$ within the fragment bounding volume. GRU fuses $\mathbf{G}_{t}^{l}$ with hidden state $\mathbf{H}_{t-1}^{l}$ and produces the updated hidden state $\mathbf{H}_{t}^{l}$ , which will be passed through the MLP layers to predict the TSDF volume $\mathbf{S}_{t}^{l}$ at this level. The hidden state $\mathbf{H}_{t}^{l}$ will also be updated to global hidden state $\mathbf{H}_{t}^{g}$ by directly replacing the corresponding voxels. Formally, denoting $z_{t}$ as the update gate, $r_{t}$ as the reset gate, $\sigma$ as the sigmoid function and $W_{*}$ as the weight for sparse convolution, GRU fuses $\mathbf{G}_{t}^{l}$ with hidden state $\mathbf{H}_{t-1}^{l}$ with the following operations:

**中文:** GRU 融合。为使片段间重建一致，当前片段重建以先前片段重建为条件。作者为此使用 GRU [6] 的三维卷积变体。图 3(ii) 中，各级图像特征体积 $\mathbf F_t^l$ 先经稀疏三维卷积提取几何特征 $\mathbf G_t^l$。从全局隐状态 $\mathbf H_{t-1}^g$ 裁出 FBV 内的局部隐状态 $\mathbf H_{t-1}^l$。GRU 融合 $\mathbf G_t^l$ 与历史状态，产生更新后的 $\mathbf H_t^l$；它经 MLP 预测该级 TSDF $\mathbf S_t^l$，并直接替换全局对应体素，更新全局隐状态 $\mathbf H_t^g$。形式上，$z_t$ 为更新门、$r_t$ 为重置门、$\sigma$ 为 Sigmoid、$W_*$ 为稀疏卷积权重，融合操作见下列原式。

<a id="E001"></a>

**Source:** PDF p.4 E001（原文未编号，四条更新式）

$$
\begin{aligned}
z_t&=\sigma(\operatorname{SparseConv}([\mathbf H^l_{t-1},\mathbf G^l_t],W_z))\\
r_t&=\sigma(\operatorname{SparseConv}([\mathbf H^l_{t-1},\mathbf G^l_t],W_r))\\
\widetilde{\mathbf H}^l_t&=\tanh(\operatorname{SparseConv}([r_t\odot\mathbf H^l_{t-1},\mathbf G^l_t],W_h))\\
\mathbf H^l_t&=(1-z_t)\odot\mathbf H^l_{t-1}+z_t\odot\widetilde{\mathbf H}^l_t.
\end{aligned}
$$

![原公式裁剪](assets/equations/E001.png)

**中文说明:** 更新门调节新旧状态占比，重置门调节构造候选状态时读入的历史；这不是显式贝叶斯后验更新。

<a id="P017"></a>

**Source:** PDF p.4 P017

**Original:** Intuitively, in the context of joint reconstruction and fusion of TSDF, the update gate $z_{t}$ and forget gate $r_{t}$ in the GRU determine how much information from the previous reconstructions (i.e. hidden state $\mathbf{H}^{l}_{t-1}$ ) is fused to the current-fragment geometric feature $\mathbf{G}_{t}^{l}$ , as well as how much information from the current-fragment will be fused into the hidden state $\mathbf{H}^{l}_{t}$ . As a data-driven approach, the GRU serves as a selective attention mechanism that replaces the linear running-average operation in conventional TSDF fusion [ 31 ] . By predicting $\mathbf{S}_{t}^{l}$ after the GRU, the MLP network can leverage the context information accumulated from history fragments to produce consistent surface geometry across local fragments. This is also conceptually analogous to the depth filter in a non-learning-based 3D reconstruction pipeline [ 38 , 34 ] , where the current observation and the temporally-fused depths are fused with the Bayesian filter. The effectiveness of joint reconstruction and fusion is validated in the ablation study.

**中文:** 直观而言，在 TSDF 联合重建与融合中，GRU 的更新门 $z_t$ 和遗忘门 $r_t$ 决定多少历史重建信息（隐状态 $\mathbf H_{t-1}^l$）融入当前片段几何特征 $\mathbf G_t^l$，以及多少当前信息融入隐状态 $\mathbf H_t^l$。作为数据驱动方法，GRU 充当选择性注意机制，替代传统 TSDF 融合 [31] 的线性运行平均。在 GRU 之后预测 TSDF，MLP 可利用从历史片段累积的上下文，使不同局部片段的表面几何一致。概念上它也类似非学习三维重建流程 [38,34] 中以贝叶斯滤波融合当前观测与时间融合深度的深度滤波器。联合重建与融合的效果由消融实验验证。

<a id="P018"></a>

**Source:** PDF p.4–5 P018

**Original:** Integration to the Global TSDF Volume. At the last coarse-to-fine level, $\mathbf{S}_{t}^{3}$ is predicted and further sparsified to $\mathbf{S}_{t}^{l}$ . Since the fusion between $\mathbf{S}_{t}^{l}$ and $\mathbf{S}_{t}^{g}$ has been done in GRU Fusion, $\mathbf{S}_{t}^{l}$ is integrated into $\mathbf{S}_{t}^{g}$ by directly replacing the corresponding voxels after being transformed into the global coordinate. At each time step $t$ , Marching Cubes is performed on $\mathbf{S}_{t}^{g}$ to reconstruct the mesh.

**中文:** 集成到全局 TSDF。最后一个由粗到细层级预测 $\mathbf S_t^3$，再稀疏化为 $\mathbf S_t^l$。局部与全局的融合已在 GRU 中完成，因此将局部体积变换到全局坐标后，直接替换 $\mathbf S_t^g$ 中对应体素即可。每个时间步在全局 TSDF 上执行 Marching Cubes，得到网格。

<a id="page-5"></a>

<a id="P019"></a>

**Source:** PDF p.5 P019

**Original:** Supervision. Following [ 9 ] , two loss functions are used to supervise the network. The occupancy loss is defined as the binary cross-entropy (BCE) between the predicted occupancy values and the ground-truth occupancy values. The SDF loss is defined as the $\ell_{1}$ distance between the predicted SDF values and the ground-truth SDF values. We log-transform the SDF values of predictions and ground-truth before applying the $\ell_{1}$ loss. The supervision is applied to all the coarse-to-fine levels.

**中文:** 监督。依照 [9]，使用两项损失监督网络：占据损失是预测占据值与真值之间的二元交叉熵（BCE）；SDF 损失是预测 SDF 与真值的 $\ell_1$ 距离。在计算 $\ell_1$ 前，对预测和真值 SDF 做对数变换。所有由粗到细层级都接受监督。

## 3.3 Implementation｜实现

<a id="P020"></a>

**Source:** PDF p.5 P020

**Original:** We use torchsparse [ 43 ] as the implementation of 3D sparse convolution. The image backbone is a variant of MnasNet [ 41 ] and is initialized with the weights pretrained from ImageNet. Feature Pyramid Network [ 23 ] is used in the backbone to extract more representative multi-level features. The entire network is trained end-to-end with randomly initialized weights except for the image backbone. The occupancy score $o$ is predicted with a Sigmoid layer. The voxel size of the last level is $4cm$ and the TSDF truncation distance $\lambda$ is set to $12cm$ . $d_{max}$ is set to $3m$ . $R_{max}$ and $t_{max}$ are set to 15°and $0.1m$ respectively. $\theta$ is set to $0.5$ . Nearest-neighbor interpolation is used in the upsampling between coarse-to-fine levels.

**中文:** 稀疏三维卷积使用 torchsparse [43]。图像骨干是 MnasNet [41] 的变体，使用 ImageNet 预训练权重；骨干内采用特征金字塔网络（FPN）[23] 提取更有表现力的多级特征。除图像骨干外，网络从随机初始化端到端训练。占据分数经 Sigmoid 输出。最后一级体素大小为 4 cm，TSDF 截断距离 $\lambda$ 为 12 cm；$d_{max}=3$ m，$R_{max}=15^\circ$，$t_{max}=0.1$ m，$\theta=0.5$。层级间上采样使用最近邻插值。

## 4. Experiments｜实验

<a id="P021"></a>

**Source:** PDF p.5 P021

**Original:** In this section, we conduct a series of experiments to evaluate the reconstruction quality and different design considerations of NeuralRecon.

**中文:** 本节通过一系列实验，评估 NeuralRecon 的重建质量及不同设计选择。

## 4.1 Protocols｜数据与协议

<a id="P022"></a>

**Source:** PDF p.5 P022

**Original:** Datasets. We perform the experiments on two indoor datasets, ScanNet (V2) [ 8 ] and 7-Scenes [ 39 ] . The ScanNet dataset contains 1613 indoor scenes with ground-truth camera poses, surface reconstructions, and semantic segmentation labels. There are two training/validation splits commonly used in previous works (defined in [ 30 ] and [ 42 ] ) for the ScanNet dataset. We use the same training and validation data with the corresponding baseline methods to make a fair comparison. The 7-Scenes dataset is another challenging RGB-D dataset captured in indoor scenes. Following the baseline method [ 26 ] , we use the model trained on ScanNet to perform the validation on 7-Scenes.

**中文:** 数据集。实验使用 ScanNet V2 [8] 和 7-Scenes [39] 两个室内数据集。ScanNet 包含 1613 个室内场景，具有相机位姿、表面重建和语义分割真值。既有工作常用两种训练/验证划分，分别由 [30] 和 [42] 定义；作者与对应基线使用相同划分，以便公平比较。7-Scenes 是另一个具有挑战的室内 RGB-D 数据集。依照基线 [26]，使用只在 ScanNet 上训练的模型验证 7-Scenes。

<a id="P023"></a>

**Source:** PDF p.5 P023

**Original:** Metrics. The 3D reconstruction quality is evaluated using 3D geometry metrics presented in [ 30 ] , as well as standard 2D depth metrics defined in [ 11 ] . The definitions of these metrics are detailed in the supplementary material. Among these 3D and 2D metrics, we consider F-score as the most suitable metrics to measure 3D reconstruction quality since both the accuracy and completeness of the reconstruction are considered.

**中文:** 指标。重建质量采用 [30] 的三维几何指标和 [11] 的标准二维深度指标，定义详见补充材料。作者认为 F-score 同时考虑准确性和完整性，是这些指标中最适合衡量三维重建质量的指标。

<a id="P024"></a>

**Source:** PDF p.5 P024

**Original:** Baselines. We compare our method with the following baseline methods in three categories: 1) Real-time methods for multi-view depth estimation [ 48 , 13 , 24 , 26 ] . Due to the efficiency constraints, the estimated depth accuracy by these methods is rather limited. We compare with these methods to demonstrate the better reconstruction accuracy of NeuralRecon given the same efficiency. 2) Multiple View Stereo methods [ 37 , 14 , 53 , 30 , 28 ] . These offline methods have much higher accuracy compared to real-time methods. These baselines are used to demonstrate that NeuralRecon achieves a reconstruction quality on-par with offline methods but runs in real-time. 3) Learning-based SLAM methods [ 45 , 42 , 44 ] . These monocular SLAM methods estimate camera poses and perform reconstruction simultaneously, thus the scale factor of pose and depth is usually not accurately estimated. For a fair comparison, we use ground-truth camera poses for these methods and apply a scaling factor to the predicted depth map using ground-truth depth. Among all these baseline methods, GPMVS [ 13 ] and Atlas [ 30 ] are the most relevant real-time and offline methods, respectively.

**中文:** 基线分三类。第一类是实时多视图深度估计 [48,13,24,26]，其效率约束限制了深度精度；比较用于说明同等效率下 NeuralRecon 的精度。第二类是离线 MVS [37,14,53,30,28]，精度通常较高；比较用于说明 NeuralRecon 可实时达到接近离线方法的质量。第三类是学习式 SLAM [45,42,44]，它们同时估计位姿和几何，尺度通常不准确。为公平比较，作者为这些方法使用相机位姿真值，并用深度真值给预测深度施加尺度因子。GPMVS [13] 和 Atlas [30] 分别是最相关的实时和离线基线。

<a id="P025"></a>

**Source:** PDF p.5 P025

**Original:** Evaluation Protocols. Since our method does not estimate depth maps explicitly, we render the reconstructed mesh to the image plane and obtain depth map estimations [ 30 ] . Key frames used for evaluation are sampled from the video sequence with an interval of 10 frames for both depth-based methods and Atlas. Following [ 30 , 26 ] , [ 53 , 48 , 14 , 13 ] are fine-tuned on ScanNet. To evaluate depth-based methods [ 37 , 48 , 13 , 14 ] in 3D, we use the point cloud fusion to obtain the 3D reconstruction following Atlas. For other depth-based methods, we use the standard TSDF fusion proposed in [ 31 , 7 ] . For the reasons we detailed in the supplementary material, in order to make a fair comparison with Atlas, we also report the evaluation results using the double-layered mesh (same as Atlas). The evaluation of 3D geometry on 7-Scenes uses the single-layered mesh. We also evaluate the depth filtering operation with multi-view consistency check, which will be elaborated in the supplementary material.

**中文:** 评价协议。NeuralRecon 不显式估计深度图，因此将重建网格渲染到图像平面获得深度估计 [30]。对深度方法和 Atlas，每隔 10 帧选取评估关键帧。依照 [30,26]，在 ScanNet 上微调 [53,48,14,13]。按 Atlas 的做法，对 [37,48,13,14] 以点云融合得到三维重建；其他深度方法使用 [31,7] 的标准 TSDF 融合。为公平比较 Atlas，还报告与其一致的双层网格结果，原因详见补充材料。7-Scenes 的三维几何用单层网格评估。作者还测试多视图一致性深度过滤，细节见补充材料。

## 4.2 Results｜结果

<a id="P026"></a>

**Source:** PDF p.5–6 P026

**Original:** ScanNet. 2D depth metrics and 3D geometry metrics are used on the ScanNet dataset. The 3D geometry evaluation results are shown in Tab. 1 . Our method produces much better performance than recent learning-based methods and achieves slightly better results than COLMAP. We believe that the improvements come from the joint reconstruction and fusion design achieved by the GRU Fusion module. Compared to depth-based methods, NeuralRecon can produce coherent reconstructions both locally and globally. Our method also surpasses the volumetric baseline method Atlas [ 30 ] on the accuracy, precision, and F-score. The improvements potentially come from the design of local fragment separation in our method, which can act as a view-selection mechanism that avoids irrelevant image features to be fused into the 3D volume. In terms of completeness and recall, the proposed method has an inferior performance compared to both depth-based methods and Atlas. Since depth-based methods predict pixel-wise depth maps on each view, the coverage of their predictions is high by nature, but with the cost of accuracy. Being an offline approach, Atlas has the advantage of having a global context from the entire sequence before predicting the geometry. As a result, Atlas sometimes achieves even better completeness compared to the ground-truth due to its TSDF completion capability. However, Atlas tends to predict over-smoothed geometries, and the completed regions may be inaccurate. As for 2D depth metrics, NeuralRecon also outperforms previous state-of-the-art methods for almost all 2D depth metrics, as shown in Tab. 2 .

**中文:** ScanNet。采用二维深度和三维几何指标；三维结果见表 1。作者报告比近期学习方法好得多、略优于 COLMAP，并认为收益来自 GRU 实现的联合重建与融合。相比深度方法，NeuralRecon 可产生局部和全局连贯重建。在准确性、精确率和 F-score 上也优于 Atlas [30]；潜在原因是局部片段划分起到视图选择作用，防止无关图像特征融入三维体积。然而，其完整性和召回率均逊于深度方法与 Atlas。深度方法每视图逐像素预测，天然覆盖更多，但以精度为代价；离线 Atlas 可先利用全序列全局上下文，因此其 TSDF 补全有时甚至得到比数据真值更好的完整性数值，但倾向于过平滑，补全部分可能不准确。二维深度结果见表 2，作者报告多数指标也优于既有方法。

<a id="page-6"></a>

<a id="T001"></a>

### T001 · ScanNet 三维几何

**Placed near:** P026；**Source:** PDF p.6 C006

![ScanNet 三维几何](assets/T001.png)

<a id="C006"></a>

**Source:** PDF p.6 C006

**Original:** Table 1: 3D geometry metrics on ScanNet. We use two different training/validation splits following Atlas [ 30 ] (top block) and BA-Net [ 42 ] (bottom block). We elaborate the meaning of the single and double layer in the supplementary material.

**中文:** ScanNet 三维几何指标。上、下块分别使用 Atlas [30] 和 BA-Net [42] 的训练/验证划分；单层与双层含义详见补充材料。

**阅读提示（解释）：** 上块单层 Ours F-score 0.562、precision 0.684、recall 0.479；双层 F-score 0.516、recall 0.609。比较必须保持划分与网格层数一致。

<a id="T002"></a>

### T002 · ScanNet 二维深度

**Placed near:** P026；**Source:** PDF p.6 C007

![ScanNet 二维深度](assets/T002.png)

<a id="C007"></a>

**Source:** PDF p.6 C007

**Original:** Table 2: 2D depth metrics on ScanNet. We use two different training/validation splits following Atlas [ 30 ] (top block) and BA-Net [ 42 ] (bottom block).

**中文:** ScanNet 二维深度指标。上、下块分别使用 Atlas [30] 与 BA-Net [42] 的训练/验证划分。

**阅读提示（解释）：** 上块 Ours RMSE 0.195；下块存在其他方法更好的 Sq Rel、RMSE log、Sc Inv，不能写成全部指标最优。

<a id="P027"></a>

**Source:** PDF p.6 P027

**Original:** 7-Scenes. 2D depth metrics and 3D geometry metrics are evaluated on the 7-Scenes dataset. As shown in Tab. 3 , our method achieves comparable performance to the state-of-the-art method CNMNet [ 26 ] and outperforms all other methods. We believe that the accuracy of the proposed method can be further improved by leveraging the planar structure information as in CNMNet. Since the model used here is only trained on ScanNet, the results also demonstrate that NeuralRecon can generalize well beyond the domain of the training data.

**中文:** 7-Scenes。表 3 评估二维深度和三维几何；作者称本方法与 CNMNet [26] 表现相当，优于其他方法，并认为引入 CNMNet 的平面结构信息可能进一步提高精度。由于模型只在 ScanNet 训练，这些结果也表明能够迁移到训练域之外。

<a id="page-7"></a>

<a id="T003"></a>

### T003 · 7-Scenes 迁移评估

**Placed near:** P027；**Source:** PDF p.7 C008

![7-Scenes 迁移评估](assets/T003.png)

<a id="C008"></a>

**Source:** PDF p.7 C008

**Original:** Table 3: 3D geometry metrics (top block) and 2D depth metrics (bottom block) on 7-Scenes. Time is measured in milliseconds.

**中文:** 7-Scenes 三维几何（上块）及二维深度（下块）指标，时间以毫秒计。

**阅读提示（解释）：** Ours 三维 F-score 0.282、precision 0.389；completeness 0.228 劣于所列基线。只检验 ScanNet→7-Scenes 室内迁移。

<a id="P028"></a>

**Source:** PDF p.6 P028

**Original:** Efficiency. We also report the average running time of the baselines and our method in Tab. 1 . Only the inference time on key frames is computed. A detailed timing analysis for each module of NeuralRecon is presented in Table 4 . For volumetric methods (Atlas and ours), the running time is obtained by dividing the time of reconstructing the TSDF volume of a local fragment by the number of key frames in the local fragment. Notice that the time for TSDF fusion is not included for depth-based methods. The running time for [ 44 , 28 , 24 , 26 , 45 ] and NeuralRecon is measured on an NVIDIA RTX 2080Ti GPU. We use running time reported in [ 30 ] and [ 55 ] for [ 48 , 14 , 37 , 13 , 30 ] and [ 53 ] , respectively.

**中文:** 效率。表 1 报告基线与本方法平均运行时间，仅统计关键帧推理。各模块时间见表 4。Atlas 和本方法等体积方法以局部片段 TSDF 重建时间除以关键帧数得到每关键帧时间。深度方法的时间不包含 TSDF 融合。[44,28,24,26,45] 和 NeuralRecon 在 NVIDIA RTX 2080Ti 上测量；[48,14,37,13,30] 的时间引用 [30]，[53] 的时间引用 [55]。

<a id="T004"></a>

### T004 · 按模块计时

**Placed near:** P028；**Source:** PDF p.7 C009

![按模块计时](assets/T004.png)

<a id="C009"></a>

**Source:** PDF p.7 C009

**Original:** Table 4: Timing analysis of NeuralRecon measured in milliseconds per key frame. The level number indicates the different coarse-to-fine level. Img. Enc. stands for image encoder, Unproj. stands for unprojection.

**中文:** NeuralRecon 每关键帧毫秒计时。Level 是由粗到细级别；Img. Enc. 指图像编码器，Unproj. 指反投影。

**阅读提示（解释）：** 总计 29.56 ms；不包括独立 SLAM、采集及本次尚未测量的部署开销。

<a id="P029"></a>

**Source:** PDF p.6–7 P029

**Original:** As shown in Tab. 1 , our time cost is 30ms per key frame, achieving real-time speed at 33 key frames per second and outperforming all previous methods. Specifically, our method runs $\sim$ 10 $\times$ faster than Atlas, and 77 $\times$ faster than Consistent Depth. Predicting the volumetric representation removes the redundant computation in depth-based methods, which contributes to the fast running speed of our method. Compared to Atlas, incrementally reconstructing geometry in local fragment avoids processing a huge 3D volume, leading to a faster speed than Atlas. The use of sparse convolution also contributes to the superior efficiency of NeuralRecon.

**中文:** 表 1 中本方法每关键帧耗时 30 ms，即每秒 33 个关键帧。作者报告约比 Atlas 快 10 倍、比 Consistent Depth 快 77 倍。体积表示减少了深度方法的重复计算，有助于提高速度；相较 Atlas，局部片段增量重建避免处理巨大三维体积；稀疏卷积也提高了效率。

## 4.3 Ablation｜消融

<a id="P030"></a>

**Source:** PDF p.7 P030

**Original:** In this section, we conduct several ablation experiments on the ScanNet dataset to discuss the effectiveness of components in our method.

**中文:** 本节在 ScanNet 上进行若干消融实验，讨论不同组件的有效性。

<a id="P031"></a>

**Source:** PDF p.7 P031

**Original:** GRU Fusion. We validate the GRU Fusion design by comparing rows from (i) to (iv) in Tab. 5 .

**中文:** GRU 融合。作者通过比较表 5 的 (i) 至 (iv) 行验证 GRU 融合设计。

<a id="T005"></a>

### T005 · 融合与片段长度消融

**Placed near:** P031；**Source:** PDF p.7 C010

![融合与片段长度消融](assets/T005.png)

<a id="C010"></a>

**Source:** PDF p.7 C010

**Original:** Table 5: Ablation study. We report 3D geometry metrics on ScanNet. OCC : fuse 3D geometric features $\mathbf{G}_{t}^{l}$ within the occupied area where occupancy score $o>\theta$ . FBV : fuse 3D geometric features $\mathbf{G}_{t}^{l}$ within the fragment bounding volume. Linear : remove GRU-Fusion and use the conventional running-average-based linear TSDF fusion to update the global TSDF volume. Avg : fuse 3D geometric features $\mathbf{G}_{t}^{l}$ with the average operation. GRU : fuse 3D geometric features $\mathbf{G}_{t}^{l}$ with GRU. We use row (v) in all other experiments. More details about ablation experiments can be found in the supplementary material.

**中文:** 报告 ScanNet 三维指标。OCC：在占据分数 $o>\theta$ 区域融合几何特征；FBV：在片段包围体内融合；Linear：去掉 GRU，以传统运行平均 TSDF 融合更新全局体积；Avg：平均融合三维几何特征；GRU：以 GRU 融合三维几何特征。其他实验均用 (v) 行。细节见补充材料。

**阅读提示（解释）：** ii→iii recall 0.535→0.572，是 +0.037 绝对值；5→9 视图 F-score 0.494→0.516，但 11 视图降至 0.474，更多视图并非单调更好。

<a id="F005"></a>

### F005 · 消融的对应可视化

**Placed near:** P031；**Source:** PDF p.8 C005

![消融的对应可视化](assets/F005.png)

<a id="C005"></a>

**Source:** PDF p.8 C005

**Original:** Figure 5: Ablation study. The indications of Roman numerals are in Tab. 5 . The analysis is presented in Sec. 4.3 .

**中文:** 消融研究。罗马数字对应表 5，分析见第 4.3 节。

**阅读提示（解释）：** i→ii→iii→iv→v 分别改变融合位置、GRU、融合范围及视图数；不能归因于单一组件。

<a id="P032"></a>

**Source:** PDF p.7 P032

**Original:** To validate the benefit of feature fusion, we compare row (i) and row (ii) in Tab. 5 . Using feature fusion with the average operation obtains nearly 5% improvement for the precision metric than conventional linear TSDF fusion. Visualization in Fig. 5 shows that feature fusion with the average operation can reconstruct smoother geometry. These results demonstrate that feature fusion can be more effective than TSDF fusion using the same average operation.

**中文:** 比较表 5 的 (i)、(ii) 行验证特征融合：相较传统线性 TSDF 融合，用平均操作融合特征后，精确率提高近 5%。图 5 显示平均特征融合可以重建更平滑几何，说明在同为平均操作时，特征融合可比 TSDF 融合更有效。

<a id="P033"></a>

**Source:** PDF p.7 P033

**Original:** Comparing row (ii) and row (iii) in Tab. 5 shows that replacing average operation with GRU gives 4% improvement in terms of recall. The mesh in Fig. 5 (iii) is also more complete than that in Fig. 5 (ii). These results demonstrate that the GRU is more effective to selectively integrate only the consistent information from the current-fragment to the hidden state.

**中文:** 比较表 5 的 (ii)、(iii) 行，平均操作换成 GRU 后，召回率提高约 4%。图 5(iii) 网格也比 (ii) 更完整。作者据此认为 GRU 更有效地有选择地将当前片段中的一致信息集成到隐状态。

<a id="P034"></a>

**Source:** PDF p.7 P034

**Original:** The recalls in row (iii) and row (iv) in Tab. 5 show that fusion in the fragment bounding volume can produce much more complete results. Visualization results in Fig. 5 (iii) and (iv) show that, with fusion in the fragment bounding volume, our method produces fewer artifacts on the ground. Fusion in the fragment bounding volume can leverage the context information in boundaries and produce more consistent and complete surface estimation.

**中文:** 表 5 的 (iii)、(iv) 行召回率说明，在 FBV 内融合可以产生更完整结果。图 5 的对应结果显示地面伪影更少。FBV 内融合能够利用边界上下文，得到更一致且完整的表面估计。

<a id="P035"></a>

**Source:** PDF p.7 P035

**Original:** Number of views. We set 5, 7, 9 and 11 views as the length of a fragment respectively. As shown in row (v) in Tab. 5 , the F-score has over 2% improvement when 9 views are used as a fragment. As shown in visualization results in Fig. 5 (v), with more views in a fragment, the geometry can be reconstructed more accurately compared to Fig. 5 (iv).

**中文:** 视图数量。作者分别以 5、7、9、11 视图作为片段长度。表 5 的 (v) 行显示，9 视图片段的 F-score 相较 5 视图提高超过 2%。图 5(v) 对比 (iv) 也显示更多视图能更准确重建几何。

<a id="P036"></a>

**Source:** PDF p.7 P036

**Original:** Qualitative Results. We provide the qualitative results and the corresponding analysis in Fig. 4 .

**中文:** 定性结果及相应分析见图 4。

<a id="page-8"></a>

<a id="F004"></a>

### F004 · ScanNet 定性结果

**Placed near:** P036；**Source:** PDF p.8 C004

![ScanNet 定性结果](assets/F004.png)

<a id="C004"></a>

**Source:** PDF p.8 C004

**Original:** Figure 4: Qualitative results on ScanNet. Compared to depth-based methods, NeuralRecon can produce much more coherent reconstruction results. Notice that our method also recovers sharper geometry compared to Atlas [ 30 ] , which illustrates the effectiveness of the local fragment design in our method. Reconstructing only within the local fragment window avoids irrelevant image features from far-away camera views to be fused into the 3D volume. The color indicates surface normal. More qualitative results can be found in the supplementary material and the project webpage . Zoom in for details.

**中文:** NeuralRecon 比深度方法产生更连贯重建，并较 Atlas [30] 恢复更锐利几何，说明局部片段设计的作用。只在局部窗口重建可避免远处无关视图特征进入三维体积。颜色表示表面法向。更多结果见补充材料和项目网页；请放大查看。

**阅读提示（解释）：** 定性示例展示连贯与锐利程度，不证明从未观测表面真实。

## 5. Conclusion｜结论

<a id="P037"></a>

**Source:** PDF p.7 P037

**Original:** In this paper, we introduced a novel system NeuralRecon for real-time 3D reconstruction with monocular video. The key idea is to jointly reconstruct and fuse sparse TSDF volumes for each video fragment incrementally by 3D sparse convolutions and GRU. This design enables NeuralRecon to output accurate and coherent reconstruction in real-time. Experiments show that NeuralRecon outperforms state-of-the-art methods in both reconstruction quality and running speed. The sparse TSDF volume reconstructed by NeuralRecon can be directly used in downstream tasks like 3D object detection, 3D semantic segmentation and neural rendering. We believe that, by jointly training with the downstream tasks end-to-end, NeuralRecon enables new possibilities in learning-based multi-view perception and recognition systems.

**中文:** 本文提出由单目视频实时重建三维几何的 NeuralRecon。核心思想是用稀疏三维卷积和 GRU，按视频片段增量联合重建并融合稀疏 TSDF，从而实时输出准确连贯的重建。实验表明其重建质量与速度优于当时先进方法。所得稀疏 TSDF 可用于三维物体检测、语义分割和神经渲染等下游任务。作者认为，与下游任务端到端联合训练将为学习式多视图感知与识别带来新可能。

<a id="P038"></a>

**Source:** PDF p.7 P038

**Original:** Acknowledgement. The authors would like to acknowledge the support from the National Key Research and Development Program of China (No. 2020AAA0108901), NSFC (No. 61806176), and ZJU-SenseTime Joint Lab of 3D Vision.

**中文:** 致谢。研究获得国家重点研发计划（2020AAA0108901）、国家自然科学基金（61806176）和浙江大学-商汤三维视觉联合实验室支持。

## 参考文献（PDF p.9–10）

保留 57 条出处、作者、题名和编号，书目题名不做中文改写；正文相关工作已逐段翻译。

<a id="page-9"></a>

<a id="R001"></a>
**Source:** p.9 R001

[1] Augmented Reality with ARKit- Apple Developer .

<a id="R002"></a>
**Source:** p.9 R002

[2] Henrik Aanæs, Rasmus Ramsbøl Jensen, George Vogiatzis, Engin Tola, and Anders Bjorholm Dahl. Large-Scale Data for Multiple-View Stereopsis. IJCV , 2016.

<a id="R003"></a>
**Source:** p.9 R003

[3] Carlos Campos, Richard Elvira, Juan J. Gómez Rodríguez, José M. M. Montiel, and Juan D. Tardós. ORB-SLAM3: An Accurate Open-Source Library for Visual, Visual-Inertial and Multi-Map SLAM. ArXiv , 2020.

<a id="R004"></a>
**Source:** p.9 R004

[4] Shuo Cheng, Zexiang Xu, Shilin Zhu, Zhuwen Li, Li Erran Li, Ravi Ramamoorthi, and Hao Su. Deep stereo using adaptive thin volume representation with uncertainty awareness. In CVPR , 2020.

<a id="R005"></a>
**Source:** p.9 R005

[5] Christopher B Choy, Danfei Xu, JunYoung Gwak, Kevin Chen, and Silvio Savarese. 3D-R2N2: A unified approach for single and multi-view 3D object reconstruction. In ECCV , 2016.

<a id="R006"></a>
**Source:** p.9 R006

[6] Junyoung Chung, Caglar Gulcehre, Kyunghyun Cho, and Yoshua Bengio. Empirical evaluation of gated recurrent neural networks on sequence modeling. In NeurIPS 2014 Workshop on Deep Learning , 2014.

<a id="R007"></a>
**Source:** p.9 R007

[7] Brian Curless and Marc Levoy. A Volumetric Method for Building Complex Models from Range Images. In SIGGRAPH , 1996.

<a id="R008"></a>
**Source:** p.9 R008

[8] Angela Dai, Angel X Chang, Manolis Savva, Maciej Halber, Thomas Funkhouser, and Matthias Nießner. ScanNet: Richly-annotated 3D Reconstructions of Indoor Scenes. In CVPR , 2017.

<a id="R009"></a>
**Source:** p.9 R009

[9] Angela Dai, Christian Diller, and Matthias Nießner. SG-NN: Sparse Generative Neural Networks for Self-Supervised Scene Completion of RGB-D Scans. In CVPR , 2020.

<a id="R010"></a>
**Source:** p.9 R010

[10] Angela Dai, Matthias Nießner, Michael Zollhöfer, Shahram Izadi, and Christian Theobalt. BundleFusion: Real-time globally consistent 3d reconstruction using on-the-fly surface reintegration. ACM TOG , 2017.

<a id="R011"></a>
**Source:** p.9 R011

[11] David Eigen, Christian Puhrsch, and Rob Fergus. Depth map prediction from a single image using a multi-scale deep network. In NeurIPS , 2014.

<a id="R012"></a>
**Source:** p.9 R012

[12] Xiaodong Gu, Zhiwen Fan, Siyu Zhu, Zuozhuo Dai, Feitong Tan, and Ping Tan. Cascade cost volume for high-resolution multi-view stereo and stereo matching. In CVPR , 2020.

<a id="R013"></a>
**Source:** p.9 R013

[13] Yuxin Hou, Juho Kannala, and Arno Solin. Multi-view stereo by temporal nonparametric fusion. In ICCV , 2019.

<a id="R014"></a>
**Source:** p.9 R014

[14] Sunghoon Im, Hae-Gon Jeon, Stephen Lin, and In So Kweon. DPSNet: End-to-end Deep Plane Sweep Stereo. In ICLR , 2019.

<a id="R015"></a>
**Source:** p.9 R015

[15] Mengqi Ji, Juergen Gall, Haitian Zheng, Yebin Liu, and Lu Fang. SurfaceNet: An end-to-end 3D neural network for multiview stereopsis. In ICCV , 2017.

<a id="R016"></a>
**Source:** p.9 R016

[16] Mengqi Ji, Jinzhi Zhang, Qionghai Dai, and Lu Fang. SurfaceNet+: An End-to-End 3D Neural Network for Very Sparse Multi-View Stereopsis. IEEE TPAMI , 2020.

<a id="R017"></a>
**Source:** p.9 R017

[17] Chiyu Jiang, Avneesh Sud, Ameesh Makadia, Jingwei Huang, Matthias Nießner, and Thomas Funkhouser. Local implicit grid representations for 3d scenes. In CVPR , 2020.

<a id="R018"></a>
**Source:** p.9 R018

[18] Abhishek Kar, Christian Häne, and Jitendra Malik. Learning a Multi-View Stereo Machine. In NeurIPS , 2017.

<a id="R019"></a>
**Source:** p.9 R019

[19] Michael Kazhdan and Hugues Hoppe. Screened Poisson Surface Reconstruction. ACM TOG , 2013.

<a id="R020"></a>
**Source:** p.9 R020

[20] Arno Knapitsch, Jaesik Park, Qian-Yi Zhou, and Vladlen Koltun. Tanks and Temples: Benchmarking Large-Scale Scene Reconstruction. ACM TOG , 2017.

<a id="R021"></a>
**Source:** p.9 R021

[21] Kalin Kolev, Petri Tanskanen, Pablo Speciale, and Marc Pollefeys. Turning Mobile Phones into 3D Scanners. In CVPR , 2014.

<a id="R022"></a>
**Source:** p.9 R022

[22] P. Labatut, J.-P. Pons, and R. Keriven. Robust and Efficient Surface Reconstruction From Range Data. Computer Graphics Forum , 2009.

<a id="R023"></a>
**Source:** p.9 R023

[23] Tsung-Yi Lin, Piotr Dollár, Ross Girshick, Kaiming He, Bharath Hariharan, and Serge Belongie. Feature pyramid networks for object detection. In CVPR , 2017.

<a id="R024"></a>
**Source:** p.9 R024

[24] Chao Liu, Jinwei Gu, Kihwan Kim, Srinivasa G Narasimhan, and Jan Kautz. Neural RGB- $>$ D Sensing: Depth and uncertainty from a video camera. In CVPR , 2019.

<a id="R025"></a>
**Source:** p.9 R025

[25] Lingjie Liu, Jiatao Gu, Kyaw Zaw Lin, Tat-Seng Chua, and Christian Theobalt. Neural Sparse Voxel Fields. In NeurIPS , 2020.

<a id="R026"></a>
**Source:** p.9 R026

[26] Xiaoxiao Long, Lingjie Liu, Christian Theobalt, and Wenping Wang. Occlusion-Aware Depth Estimation with Adaptive Normal Constraints. In ECCV , 2020.

<a id="R027"></a>
**Source:** p.9 R027

[27] William E. Lorensen and Harvey E. Cline. Marching Cubes: A High Resolution 3D Surface Construction Algorithm. SIGGRAPH , 1987.

<a id="R028"></a>
**Source:** p.9 R028

[28] Xuan Luo, Jia-Bin Huang, Richard Szeliski, Kevin Matzen, and Johannes Kopf. Consistent Video Depth Estimation. ACM TOG , 2020.

<a id="R029"></a>
**Source:** p.9 R029

[29] Lars Mescheder, Michael Oechsle, Michael Niemeyer, Sebastian Nowozin, and Andreas Geiger. Occupancy Networks: Learning 3d reconstruction in function space. In CVPR , 2019.

<a id="R030"></a>
**Source:** p.9 R030

[30] Zak Murez, Tarrence van As, James Bartolozzi, Ayan Sinha, Vijay Badrinarayanan, and Andrew Rabinovich. Atlas: End-to-End 3D Scene Reconstruction from Posed Images. In ECCV , 2020.

<a id="R031"></a>
**Source:** p.9 R031

[31] R. A. Newcombe, S. Izadi, O. Hilliges, D. Molyneaux, D. Kim, A. J. Davison, P. Kohi, J. Shotton, S. Hodges, and A. Fitzgibbon. KinectFusion: Real-time dense surface mapping and tracking. In ISMAR , 2011.

<a id="R032"></a>
**Source:** p.9 R032

[32] Matthias Nießner, Michael Zollhöfer, Shahram Izadi, and Marc Stamminger. Real-Time 3D Reconstruction at Scale Using Voxel Hashing. ACM TOG , 2013.

<a id="R033"></a>
**Source:** p.9 R033

[33] Jeong Joon Park, Peter Florence, Julian Straub, Richard Newcombe, and Steven Lovegrove. DeepSDF: Learning Continuous Signed Distance Functions for Shape Representation. In CVPR , 2019.

<a id="R034"></a>
**Source:** p.9 R034

[34] Matia Pizzoli, Christian Forster, and Davide Scaramuzza. REMODE: Probabilistic, Monocular Dense Reconstruction in Real Time. In ICRA , 2014.

<a id="R035"></a>
**Source:** p.9 R035

[35] Tong Qin, Jie Pan, Shaozu Cao, and Shaojie Shen. A General Optimization-Based Framework for Local Odometry Estimation with Multiple Sensors. ArXiv , 2019.

<a id="page-10"></a>

<a id="R036"></a>
**Source:** p.10 R036

[36] Shunsuke Saito, Zeng Huang, Ryota Natsume, Shigeo Morishima, Angjoo Kanazawa, and Hao Li. PIFu: Pixel-Aligned Implicit Function for High-Resolution Clothed Human Digitization. In ICCV , 2019.

<a id="R037"></a>
**Source:** p.10 R037

[37] Johannes L. Schönberger, Enliang Zheng, Jan-Michael Frahm, and Marc Pollefeys. Pixelwise View Selection for Unstructured Multi-View Stereo. In ECCV . 2016.

<a id="R038"></a>
**Source:** p.10 R038

[38] Thomas Schops, Torsten Sattler, Christian Hane, and Marc Pollefeys. 3D Modeling on the Go: Interactive 3D Reconstruction of Large-Scale Scenes on Mobile Devices. In 3DV , 2015.

<a id="R039"></a>
**Source:** p.10 R039

[39] Jamie Shotton, Ben Glocker, Christopher Zach, Shahram Izadi, Antonio Criminisi, and Andrew Fitzgibbon. Scene Coordinate Regression Forests for Camera Relocalization in RGB-D Images. In CVPR , 2013.

<a id="R040"></a>
**Source:** p.10 R040

[40] Sungjoon Choi, Q. Zhou, and V. Koltun. Robust reconstruction of indoor scenes. In CVPR , 2015.

<a id="R041"></a>
**Source:** p.10 R041

[41] Mingxing Tan, Bo Chen, Ruoming Pang, Vijay Vasudevan, Mark Sandler, Andrew Howard, and Quoc V Le. MnasNet: Platform-aware neural architecture search for mobile. In CVPR , 2019.

<a id="R042"></a>
**Source:** p.10 R042

[42] Chengzhou Tang and Ping Tan. BA-Net: Dense Bundle Adjustment Networks. In ICLR , 2019.

<a id="R043"></a>
**Source:** p.10 R043

[43] Haotian Tang, Zhijian Liu, Shengyu Zhao, Yujun Lin, Ji Lin, Hanrui Wang, and Song Han. Searching Efficient 3D Architectures with Sparse Point-Voxel Convolution. In ECCV , 2020.

<a id="R044"></a>
**Source:** p.10 R044

[44] Zachary Teed and Jia Deng. DeepV2D: Video to Depth with Differentiable Structure from Motion. In ICLR , 2020.

<a id="R045"></a>
**Source:** p.10 R045

[45] Benjamin Ummenhofer, Huizhong Zhou, Jonas Uhrig, Nikolaus Mayer, Eddy Ilg, Alexey Dosovitskiy, and Thomas Brox. DeMoN: Depth and Motion Network for Learning Monocular Stereo. In CVPR , 2017.

<a id="R046"></a>
**Source:** p.10 R046

[46] Julien Valentin, Adarsh Kowdle, Jonathan T. Barron, Neal Wadhwa, Max Dzitsiuk, Michael Schoenberg, Vivek Verma, Ambrus Csaszar, Eric Turner, Ivan Dryanovski, Joao Afonso, Jose Pascoal, Konstantine Tsotsos, Mira Leung, Mirko Schmidt, Onur Guleryuz, Sameh Khamis, Vladimir Tankovitch, Sean Fanello, Shahram Izadi, and Christoph Rhemann. Depth from Motion for Smartphone AR. ACM TOG , 2019.

<a id="R047"></a>
**Source:** p.10 R047

[47] George Vogiatzis and Carlos Hernández. Video-Based, Real-Time Multi-View Stereo. Image and Vision Computing , 2011.

<a id="R048"></a>
**Source:** p.10 R048

[48] Kaixuan Wang and Shaojie Shen. MVDepthNet: Real-Time Multiview Depth Estimation Neural Network. In 3DV , 2018.

<a id="R049"></a>
**Source:** p.10 R049

[49] Silvan Weder, Johannes Schönberger, Marc Pollefeys, and Martin R. Oswald. RoutedFusion: Learning Real-Time Depth Map Fusion. In CVPR , 2020.

<a id="R050"></a>
**Source:** p.10 R050

[50] Silvan Weder, Johannes L. Schönberger, Marc Pollefeys, and Martin R. Oswald. NeuralFusion: Online Depth Fusion in Latent Space, 2020.

<a id="R051"></a>
**Source:** p.10 R051

[51] Xingbin Yang, L. Zhou, Hanqing Jiang, Z. Tang, Yuanbo Wang, H. Bao, and Guofeng Zhang. Mobile3DRecon: Real-time Monocular 3D Reconstruction on a Mobile Phone. IEEE TVCG , 2020.

<a id="R052"></a>
**Source:** p.10 R052

[52] Zhenfei Yang, Fei Gao, and Shaojie Shen. Real-Time Monocular Dense Mapping on Aerial Robots Using Visual-Inertial Fusion. In ICRA , 2017.

<a id="R053"></a>
**Source:** p.10 R053

[53] Yao Yao, Zixin Luo, Shiwei Li, Tian Fang, and Long Quan. MVSNet: Depth Inference for Unstructured Multi-View Stereo. In ECCV , 2018.

<a id="R054"></a>
**Source:** p.10 R054

[54] Lior Yariv, Yoni Kasten, Dror Moran, Meirav Galun, Matan Atzmon, Basri Ronen, and Yaron Lipman. Multiview Neural Surface Reconstruction by Disentangling Geometry and Appearance. In NeurIPS , 2020.

<a id="R055"></a>
**Source:** p.10 R055

[55] Zehao Yu and Shenghua Gao. Fast-MVSNet: Sparse-to-dense multi-view stereo with learned propagation and gauss-newton refinement. In CVPR , 2020.

<a id="R056"></a>
**Source:** p.10 R056

[56] Enliang Zheng, Enrique Dunn, Vladimir Jojic, and Jan-Michael Frahm. PatchMatch Based Joint View Selection and Depthmap Estimation. In CVPR , 2014.

<a id="R057"></a>
**Source:** p.10 R057

[57] Huizhong Zhou, Benjamin Ummenhofer, and Thomas Brox. DeepTAM: Deep Tracking and Mapping. In ECCV , 2018.

## 术语表

| Canonical term | 中文 | 直觉、根因、作用、删除后与失效 |
|---|---|---|
| TSDF | 截断有符号距离函数 | 每个体素记录到表面的带符号距离并截断；零交叉是表面。解决表面统一表示；用于损失/网格提取。去掉符号无法区分内外；薄结构或缺视角最易失败。 |
| occupancy score | 截断带保留分数 | 本论文的 occupancy 表示接近表面的截断带，不等同物体内部体积占据。用于稀疏化与 BCE；删除则体积成本升高，阈值过高会剪掉薄结构。 |
| FBV | 片段包围体 | 把本片段相机视锥包进局部空间，限制计算且提供边界上下文；删除后融合范围变化；远距场景与位姿误差容易使局部盒错位。 |
| unprojection | 反投影 | 利用相机模型把二维特征沿射线投到三维格点，解决多视图共同坐标；删除则没有几何对齐；位姿错或遮挡特征混入时失败。 |
| GRU fusion | 门控循环融合 | 历史特征与新特征受门控更新；解决独立估计不利用历史；替换为平均会丢失数据依赖选择，身份切换/动态场景可能错误记忆。 |
| coarse-to-fine | 由粗到细 | 先粗格点预测候选表面，再稀疏上采样细化；降低立方体计算。删除可能增成本或失细节；粗级早删薄结构不能自然补回。 |
| F-score | 精确率与召回率的调和指标 | 兼顾预测表面准确与参考表面覆盖；只看它会掩盖 visible/never-seen 的区别；隐藏区域需另做多解覆盖及反事实评价。 |

<a id="code-loss"></a>

## 代码核验与阅读诊断（不属于原文翻译）

**代码事实：** 官方 `utils.py::apply_log_transform` 使用 $\operatorname{sign}(x)\log(1+|x|)$。`models/neucon_network.py::compute_loss` 在有效 mask 上做带正类权重的 occupancy BCE，只对真值 occupancy 为真的体素算变换后 SDF L1，再加权相加。代码于 2026-12-07 抓取，SHA-256 记录在修订证据中；未运行网络。

**修正：** 旧版 E002 写成无符号 log 绝对值，丢失内外信息，已删除；旧 E003 是迁移假设，不能列为论文公式。旧版按页摘要与错误图号已被逐段对照取代，旧 S001–S010 页级 ID 退役，不再当段落定位。

**证据解释：** 表 5 支持特征空间融合、GRU 与 FBV 在所测配置下有效，但不是“门控能自动识别所有不可靠证据”的证明。11 视图下降说明聚合更多信息也可能混入无关特征。

**迁移假设（未运行）：** 对 amodal 应保留 measured/previously observed/never seen 三类来源，未来新视角只更新有几何对应的实例状态；不可见背面保留多候选。二维完整 mask 可借时间状态；隐藏外观没有直接依据；可见三维最贴近源任务；完整三维仍有不可辨识多解。

**未解决问题：** 本文没有验证动态身份切换、位姿不确定性传播、从未显露背面真值、候选覆盖或概率校准。本次未读取独立补充材料和补充视频，不能补写其内容。
