# Active 3D Shape Reconstruction from Vision and Touch

**来源与证据边界。** 25 页可选文本 PDF；逐页抽取并渲染前 8 页核验；覆盖摘要、方法、实验、讨论、附录与公式；未运行模型。 论文事实只覆盖源任务；目标迁移部分全部是未运行研究假设。

### 1. 问题和实际重要性
源任务从有限的 vision/touch 观测恢复完整物体表面，并主动选择下一次抓取位置。第一层根因是静态数据集把观测动作当作外生变量，模型无法学习哪些触点最有信息；第二层根因是未知表面是结构相关缺失，均匀采样会浪费预算，且重建误差和动作价值没有进入同一闭环。

### 2. 相关工作为何不够
传统触觉探索依赖大量点接触并单独估计局部不确定性；静态视觉触觉重建能融合信号，却不能决定下一次触哪里。论文把仿真器、mesh reconstruction 和 data-driven policy 串成闭环，并比较 object-specific、dataset-specific 与 DDQN 策略。

### 3. 反向重建作者的思考路径
作者先用 PyBullet/Allegro hand 产生可控的多指触觉，再以 vision/touch charts 构成初始 mesh，经过 CNN、positional/mask embeddings 与 Zero-Neighbor GCN 变形，最后把当前预测形状编码给策略网络选择下一 grasp。策略目标直接是五次动作后的 Chamfer distance，而不是触点数量。

### 4. 核心直觉
如果当前 shape belief 能定位已看见和未看见的表面，策略可以避开相机已覆盖区域，把动作预算放到最可能降低误差的区域。论文中 vision+touch 设置的策略会更多选择相机不可见区域，这个行为与“主动获取 hidden evidence”同构；但源任务的目标是平均 Chamfer，不是 amodal posterior coverage。

### 5. 真实输入走完整 pipeline
当前 RGB/深度与触觉 → mesh charts + visibility/mask embedding → reconstruction loss 与 shape-embedding policy → 预测下一 grasp/poke → 获得新触觉并更新 mesh → measured surface error 下降、隐藏区域被逐步观测；失败触发器是动作不可达、仿真接触与真实触觉错配、对象身份/姿态变化或 hidden topology 不在训练分布。

### 6. 公式、变量和优化行为
核心选择可写为 g* = argmin_{g1,...,gK} d(O, O_hat_K)，其中 g_k 是第 k 次 grasp，d 为 predicted-target surface distance。补全迁移时应把 d 拆成 observed consistency、hidden candidate coverage 与动作成本；若只优化 Chamfer，模型可能通过平滑或类别先验降低平均误差，却没有证明背面真实。

### 7. 按“问题→实验设计→答案”解读实验
论文使用 ABC CAD 数据集，过滤后 26,545 个约 500 顶点对象，分成 3 个 7,700 训练集、2,000 验证和 1,000 测试。静态重建表 1 中，touch-only TG 的一步 CD 从 9.016（先前方法）降到 8.220（本文），vision+touch V&TG 从 2.637 降到 2.486。五次动作的表 2 以初始 CD 的百分比报告，V&TG 的 Oracle/Random/Even/LEBA/NN/DDQN 等为 77.18/90.65/90.29/89.31/88.53/90.07；这些数字支持在仿真 CAD 协议下主动策略改善表面误差。作者还明确指出 mesh 外观质量、形状无关 grasp 参数和完全三维监督是限制。

### 8. 论文真正留下的结论
源证据支持：仿真触觉生成可训练 active policies；mesh reconstruction 与触觉融合有效；策略在固定动作预算下优于随机基线。源证据不支持真实机器人部署、真实遮挡者身份、候选后验 coverage、或从未显露的拓扑一定能被触觉策略恢复。

### 9. 最脆弱的隐含前提
最脆弱前提是 simulator 的接触、相机和对象分布能代表目标系统，且 complete mesh 可作为训练真值。若遮挡由形状决定，策略需要 visibility-aware belief；若触点只到达物体中心，细长物体会出现系统性采样偏差；若同一可见表面对应多个背面，降低 Chamfer 仍可能是错误的平均解。

### 10. 一周内可运行的最小复现实验
30 个双背面 CAD 物体，动作集合含 8 个相机视角与 8 个触点；比较 random、coverage、candidate-disagreement 和 oracle policy，固定 5 次动作与渲染预算。报告 visible surface error、hidden F-score、candidate coverage、动作成本和后续观测淘汰率。

### 11. 能挑战主张的最强反例
两把椅子在当前视角都显示相同座面和前腿，但一把背面是横梁、一把是整板。若所有可达触点都落在前表面，active policy 只能降低可见表面误差，不能从证据中判断真实背面。另一个反例是柔性或可动对象，触摸改变姿态，过去的 shape belief 失效。

### 12. 非增量后续方向与深层诊断卡
高优先、但只推荐作为 complete 3D amodal 的主动观测骨架。它最值得迁移的是“belief → action → new evidence → update”的闭环与触觉/视觉互补，不是直接复用 Chamfer policy。对单帧二维任务只能借用动作选择和证据预算思想；对 visible 3D 可先做主动 NBV；对完整三维必须增加候选覆盖率、校准、撤销率和 no-information refusal。

**ARIS ideas（均未运行）：**
1. **主动候选辨识策略**：步骤=将 mesh belief 替换为 K 个 amodal occupancy/SDF candidates；用 candidate render disagreement 与动作成本训练 policy，观测后重评分 candidates。；假设=在同可见面异背面集合上，disagreement policy 比 coverage policy 更快提高 hidden candidate coverage。；最小实验=30 个双背面物体、16 个动作、5 次预算、K=1/4；比较 random、coverage、disagreement、oracle。；阳性=候选被后续真实视角淘汰且 visible consistency 不下降。; 阴性=K 增加只复制同一 mode，说明策略利用的是生成先验而不是辨识信息。; 无信号=所有候选在可达动作上观测相同，系统应保持 posterior 而不是强行收缩。; 贡献=把 active touch 的动作选择改成可证伪的 amodal posterior update。; 风险=候选库不含真解或 renderer 错误会高效区分错误模式。; 与原论文关系=延伸论文的 belief-conditioned active policy。。
2. **触觉/视觉互补证据门控**：步骤=将 RGB-D 与触觉 chart 分成 observed、occluded、unknown 三态；只有能解释同一实例坐标的触觉更新 hidden candidates，视觉残差锁定 observed surface。；假设=互补传感器门控能降低遮挡边界和薄结构的错误平均。；最小实验=同一对象的视觉遮挡、触觉噪声、跨实例触点三组，比较无 gate、传感器拼接、evidence gate。；阳性=真实同实例触觉提高 hidden F-score，异实例触觉被拒绝。; 阴性=触觉增益仅来自更高采样密度而非门控，需等预算对照。; 无信号=无触点能区分候选时 posterior 不应改变。; 贡献=把多模态 fusion 从 feature concat 变成 evidence provenance。; 风险=触觉-视觉配准和身份估计成本高。; 与原论文关系=保留 vision/touch charts，改写其训练与推理约束。。
3. **仿真到真实的动作反事实审计**：步骤=训练仍在 simulator，但测试加入接触滑移、柔性、标定偏差和物体运动；把 action gain 与真实后验变化分开报告。；假设=仿真训练可迁移的部分是相对动作排序，而不是绝对 Chamfer 预测。；最小实验=四种 simulator gap、相同 policy 与动作预算，比较 predicted gain、actual hidden coverage 和 reset/abstain。；阳性=排序在小偏差下保持且 calibration 可修正。; 阴性=动作排序跨域翻转，说明 simulator policy 不能直接部署。; 无信号=真实观测对候选没有新增区分力，系统应拒答。; 贡献=把论文明确的 simulator/complete-supervision 限制转成迁移验证。; 风险=需要真实触觉硬件或高保真仿真。; 与原论文关系=针对论文 Discussion 的三项限制。。

## 关键图表

![Pipeline](../active-3d-vision-touch-reader/assets/page-01.png)

![Simulator](../active-3d-vision-touch-reader/assets/page-04.png)
