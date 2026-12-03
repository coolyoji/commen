# DiffComplete: Diffusion-based Generative 3D Shape Completion

**来源与证据边界。** 16 页可选文本 PDF；核验摘要、§1–4、Eq. (1)–(4)、Fig. 1–6、表 1–8 与官方项目/代码入口；未运行模型。 论文事实只覆盖源任务；目标迁移部分全部是未运行研究假设。

### 1. 问题和实际重要性
源任务从带噪、带缺失的 3D range scan 恢复完整形状。第一层根因是扫描噪声与缺失让确定映射在薄结构和未见区域产生伪表面；第二层根因是未知部分本来就是多解，单一回归目标会把不同形状平均成低保真几何，而无约束生成又会牺牲与已见几何的一致性。

### 2. 相关工作为何不够
deterministic completion 擅长平均误差但会过拟合扫描噪声；GAN/自回归/扩散先验能生成多样形状，却可能把 plausible generation 当成真实恢复。DiffComplete 通过 paired scan-to-complete 训练和体素对应条件，把控制与多样性放到同一个扩散过程里。

### 3. 反向重建作者的思考路径
作者在显式多分辨率 TSDF/TUDF 体积上做扩散，不先压成单一 latent；主分支处理加噪完整形状，control branch 处理 incomplete scan，并在同一空间位置逐层聚合。多个 partial scan 则通过 occupancy mask 加权融合，减少重复证据与空占据冲突。

### 4. 核心直觉
空间对应的层级聚合让局部扫描细节可以约束局部输出，低分辨率层仍保留全局结构。occupancy-aware fusion 把“某个体素确实被观测到”与“该体素缺失”区分开。该机制可能帮助 amodal 保留可见证据，但它仍依赖训练分布和完整形状监督，不能自动证明 hidden truth。

### 5. 真实输入走完整 pipeline
输入：被遮挡的家具 RGB-D/点云与相机位姿 → 表示：partial TSDF、occupancy mask、多分辨率 feature volumes、扩散时间 embedding → 训练：噪声预测损失、paired complete target、voxel-to-voxel aggregation 和 occupancy-weighted fusion → 推理：从随机噪声逐步反演出 K 个候选，并用多视 partial scans 逐层校正 → 结果：可见区高保真、隐藏区保持候选多样性 → 失效：候选真解不在训练分布、遮挡相关缺失被错误视为随机缺失、partial scan 配准错误。

### 6. 公式、变量和优化行为
前向扩散可写为 q(x_t|x_0)=N(sqrt(alpha_bar_t)x_0,(1-alpha_bar_t)I)，网络学习 epsilon_theta(x_t,t,c)，训练 ||epsilon-epsilon_theta||²。迁移时 c 应包含 visibility-aware mask；对已测体素可增加 renderer residual，避免 diffusion prior 改写证据。删除 hierarchical aggregation 会丢局部结构；删除 occupancy fusion 会把多视角冲突平均掉。

### 7. 按“问题→实验设计→答案”解读实验
论文报告 3D-EPN known-category 平均 l1 error 0.053，相比 PatchComplete 0.088；表 2 在 ShapeNet 未见类别上报告多类 CD/IoU，表 5 显示由一个到两个条件输入时 l1 error 由 0.07 降至 0.05。作者还报告输出的 MMD/TMD/UHD 以衡量多模态、真实度和多样性。证据支持 scan completion 协议下的 accuracy/diversity trade-off，不等于真实遮挡实例的 hidden posterior coverage。

### 8. 论文真正留下的结论
源证据覆盖合成/真实 range-scan completion、已知和未见类别、单/多 partial inputs。它没有测量真实遮挡者身份、跨视角错误对应、后来观测推翻候选的能力，也没有把生成样本的可信度与真实 unseen geometry 分开标注。

### 9. 最脆弱的隐含前提
最脆弱前提是训练中的 partialness 能代表目标遮挡机制，且 complete target 与 partial input 在同一坐标系。若遮挡与形状相关，随机裁剪会教模型错误的缺失分布；若多个视角来自不同实例，occupancy fusion 会制造一个没有真实来源的混合体；若单一候选被当 truth，漂亮的补全会掩盖不可辨识多解。

### 10. 一周内可运行的最小复现实验
30 个对象×3 种缺失机制，K∈{1,4}，固定 50 个 diffusion steps；CPU 先做解析 renderer residual 和 candidate coverage，再决定是否训练。

### 11. 能挑战主张的最强反例
两把椅子有完全相同的座面与前腿，但背面分别是横梁和整板；所有当前视角都挡住背面。DiffComplete 可以生成两个合理形状，却不能从当前证据判断哪一个是真实例。另一个反例是多视输入来自相似但不同的对象，occupancy-aware fusion 可能产生混合拓扑。

### 12. 非增量后续方向与深层诊断卡
高优先但有条件：借用“多候选 + 空间条件控制 + 多 partial 融合”，必须补上 evidence/unknown 分账、候选覆盖率和新观测反证。若目标只有 visible 3D reconstruction，可先用单候选受约束扩散；若目标是 complete 3D amodal，应输出候选集合或 calibrated posterior，而不是单张最漂亮 mesh。

**ARIS ideas（均未运行）：**
1. **多候选后验而非单张补全**：步骤=保留 K 个扩散样本，用同一 renderer residual 与 measured voxels 重评分；禁止用全局视觉质量提前选一张。；假设=在可见证据相同的异背面集合上，coverage 应随 K 提升而提升，visible violation 不增。；最小实验=30 个对象、K=1/4、同 diffusion steps 与总网络调用预算。；阳性=K=4 覆盖率上升，区分视角可淘汰错误样本。；阴性=K 增大只复制同一 mode，说明采样多样性是表面现象。；无信号=可见区域已能唯一确定形状时 K 不应改变 visible 指标。；贡献=把生成式 completion 改成可证伪 posterior。；风险=候选库可能没有真解。；与原论文关系=直接延伸 DiffComplete 的 multimodal capacity。。
2. **结构相关遮挡训练**：步骤=将随机 crop 换为接触挡板、自遮挡和同类遮挡者，并把 visibility/occluder token 输入 control branch。；假设=训练缺失机制与测试机制匹配比增加 diffusion steps 更重要。；最小实验=三种缺失机制×相同模型/采样预算，报告 hidden F-score 与 calibration。；阳性=接触遮挡组改善而随机 crop baseline 不改善。；阴性=所有组相同，说明瓶颈在形状先验而非缺失模型。；无信号=无差异则扩大遮挡覆盖候选分歧区。；贡献=检验 missingness mechanism 的因果作用。；风险=合成遮挡与真实传感器噪声错配。；与原论文关系=改造 conditional input 而不改 backbone。。
3. **多视输入身份门控**：步骤=在 occupancy fusion 前加入 instance-consistency gate，只有可在共享 object frame 中解释的 partial scan 才更新条件体。；假设=门控可减少跨实例混合拓扑，同时不拒绝真实重显露。；最小实验=真同实例/相似异实例两组，比较 average fusion、occupancy fusion、gate+fusion。；阳性=异实例组 hidden topology error 降，真组 coverage 不降。；阴性=拒绝率升但真实重显露被丢掉，说明 gate 过硬。；无信号=若无差异，增加同类物体和长遮挡。；贡献=把多条件融合从几何平均变成可审计证据合并。；风险=需要可靠 pose/identity score。；与原论文关系=延伸 occupancy-aware fusion。。

## 关键图表

![Framework and conditional generation](diffcomplete-reader/assets/page-02.png)

![Quantitative results and ablations](diffcomplete-reader/assets/page-07.png)
