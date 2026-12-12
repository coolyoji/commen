<a id="lesson-energy"></a>
### 算一遍：三个分数怎样决定选哪种形状？

**例子身份：** 以下候选、分数、梯度和学习率均为教学假设，不是论文实验、作者超参数或代码输出。它解释上面的[E003](#E003)；原始观测损失见[E001](#E001)，上下文表示见[E002](#E002)。

**English:** Keep the same 32 measurements and compare two candidate codes, A and B. Both fit the measured values equally well. Suppose the already-weighted observation, L2 and conditional-energy contributions are as follows. With L2 alone, B wins; adding the conditional energy reverses the ranking. This is a change in preference, not new evidence proving A's hidden surface.

**中文：** 固定同一组32个测量，比较候选编码A和B。它们对已测值拟合同样好。假设观测项、L2项和条件能量项在乘过权重之后得到下表。只用L2时选B，加上条件能量后改选A。这是偏好的改变，没有新增能证明A隐藏表面正确的证据。

![独立教学图：三个已加权分数怎样改变候选排序；所有数值是假设，不是作者实验](assets/TEACH-energy.png)

**讲解：按颜色读上图。** 蓝色观测项一样长，说明这两种假设对测量同样相容；橙色L2使B更便宜；加入绿色条件能量后，B的总代价反而更高。这里用长度显示目标贡献，不是用颜色显示空间误差或可信概率。下面保留精确数值，手机上可逐列核对。

| 教学候选 | 观测项 | 已乘权重的L2项 | 已乘权重的条件能量 | 只用观测 + L2 | 三项总和 |
| --- | --- | --- | --- | --- | --- |
| A | 0.02 | 0.08 | 0.04 | 0.10 | 0.14 |
| B | 0.02 | 0.02 | 0.30 | 0.04 | 0.34 |

**讲解：为什么必须说“已乘权重”？** 原始SDF误差、编码长度和网络能量没有天然统一的数值尺度。E003里的两个权重决定如何相加。表中先统一成目标函数里的贡献，再求和；不能把毫米误差与未经缩放的网络输出直接比较。能量也可以为负，表中取正数只是便于手算，不意味着它是概率。

**讲解：这个表没有说算法枚举两个候选。** 论文实际用梯度连续调整编码。表格是把这段连续搜索中的两种可能状态拎出来比较，帮助理解“为什么相同可见误差仍会选出不同背面”。它既没有给A贴真值标签，也没有把全局L2说成没有作用。

**English:** Now isolate one scalar coordinate of the latent code, initially 0.30. Assume the three weighted derivatives are −0.20, +0.06 and +0.10. Their sum is −0.04. A gradient-descent step with learning rate 0.5 changes the coordinate to 0.32. The coordinate is part of an object description, not a spatial position measured in millimetres.

**中文：** 再单看潜在编码中的一个标量，初值为0.30。假设三项乘过权重的导数分别为−0.20、+0.06、+0.10，总和是−0.04。学习率取0.5，一步梯度下降把它改为0.32。这个数是物体描述的一部分，并非毫米单位的空间位置。

| 手算步骤 | 计算 | 应当怎样理解 |
| --- | --- | --- |
| 相加导数 | −0.20 + 0.06 + 0.10 = −0.04 | 三项同时拉动同一个编码变量 |
| 减去梯度 | 0.30 − 0.5 × (−0.04) = 0.32 | 梯度为负，所以这一维增加 |
| 暂时拿掉条件能量 | 总导数为−0.14，新值为0.37 | 只说明这一步会走得不同，不证明误差必然更大 |
| 若条件项导数变为+0.30 | 总导数为+0.16，新值为0.22 | 先验足够强时，可以压过观测项的方向 |

**讲解：一个数改变，为什么整件物体都可能改变？** 解码器在任意查询坐标读取同一个实例编码。改了编码后，必须重新查询SDF才能知道哪些表面移动；不能把“编码增加0.02”翻译成“背面长出0.02毫米”。这也解释了错误怎样传播：先验把编码推向常见形状，可能同时改变未测背面与已测附近的细节，所以要同时检查两类误差。

**English:** For an occluded chair, the transferable idea is to rank or optimize complete-shape hypotheses under the actual visible evidence. RGB-D supplies surface and ray constraints, not the arbitrary coordinate–SDF pairs assumed here. If two chairs have identical visible evidence but different rear braces, the energy can express a learned preference; only additional discriminating evidence can identify which brace belongs to this instance.

**中文：** 对被遮挡椅子，可迁移的是在真实可见证据下评价或优化完整形状假设。RGB-D提供表面与射线约束，并不直接提供这里假设的任意坐标/SDF对。若两把椅子可见证据完全相同、后方横撑不同，能量可以表达训练所得偏好；要判断当前实例到底是哪一种，仍需能够区分它们的新证据。

**读完应能回答：** 测试时改的是编码，不是网络权重；条件能量改变解的选择，不增加测量；总目标下降不等于真实隐藏误差必然下降。对应原文分工见[S028](#S028)，真实遮挡的接口改造见[三任务迁移](#guide-transfer)。
