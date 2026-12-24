# AGT：被遮挡驾驶视频的 Amodal 4D Reconstruction

首发：2026-12-07；阅读版本：arXiv v1；正式会议日期未独立核验。

## 1. 问题和实际重要性
网络驾驶视频提供了专用车队数据之外的地域、天气和罕见事件，但相机附着遮挡破坏了“每个像素都属于世界”的重建假设。AGT把问题拆成几何恢复、跨帧观测审计和先验生成三层。

## 2. 相关工作为何不够
每场优化方法需要干净场景和准确位姿；普通前向模型会把车盖/反光写入Gaussian；逐帧inpaint先补图再重建又缺少跨帧几何约束。AGT的差异在于先修几何，再传播observability，最后只对永未观测区域生成。

## 3. 反向重建作者思路
作者先识别伪证据来源（camera-attached occluder），再问哪些遮挡像素能通过相机前进获得跨帧证据，最后把不可见区域与可见区域从训练目标中分开。

## 4. 核心直觉
masked attention阻止遮挡token污染可见token；teacher distillation让遮挡输入模仿clean-input几何；observability propagation把“mask内”细分为“别帧已看见”和“全帧未看见”；diffusion completion只填后一类。

## 5. 真实输入pipeline
四帧、mask、相机/深度预测 → token隔离 → teacher监督深度/相机/动态 → 像素反投影与跨帧投影 → `S/U`区域 → `S`上L1+LPIPS → 第一视角FLUX补洞 → 颜色/opacity写回Gaussian → 后续帧在S上保持。

## 6. 公式和优化行为
Eq.(2)是推理时attention约束；Eq.(3)是训练损失；Eq.(4)定义来源分层；Eq.(5)限制外观监督；Eq.(9)把深度一致性转成可见性判定；Eq.(10)把生成视角拟合和其余视角保持合并。最重要的区分是：这些损失改变模型的学习/写回行为，但都没有为从未观测表面创造真实测量。

## 7. 实验设计如何回答问题
Waymo测试150场景、1,303有效片段、四帧输入和12帧留出；observed/unobserved分开评估。AGT相对DGGT把full PSNR从18.52提高到22.46，把U区域PSNR从13.63提高到22.90；AGT w/o completion的U区域为19.52，说明补全主要改变U区。真实BDD100K/MM-AU无clean GT，只作定性展示。

## 8. 论文真正留下的结论
AGT证明在合成遮挡驾驶 benchmark 上，几何先行、可观测性分层和生成写回能改善novel-view synthesis与深度；它没有证明从未看见的实例背面被真实恢复。

## 9. 最脆弱前提
前向运动使U1覆盖后续未知区；相机/深度/身份对应足够准；AmodalDrive遮挡分布能代表真实野外视频；生成区域以后不会被新证据推翻。

## 10. 一周最小复现
不启动GPU的准备阶段：先复核AmodalDrive分母、Eq.(9)阈值、S/U指标脚本和source-map；若有算力，再做no-mask/full-mask/observability三路小样本对照，并记录visible、cross-view observed、never observed三类误差。

## 11. 最强反例
同一可见车头、不同隐藏后部拓扑的两个对象在所有输入帧中不可区分。任何单一生成网格都只能是候选；没有新视角或独立扫描，不能升级为真实实例形状。

## 12. 非增量后续方向
把来源标签作为三维表示的一部分，令生成先验可被后续观测回滚；在候选层保留多解，并用新视角主动选择能区分隐藏拓扑的观测。以上均为未运行研究假设。
