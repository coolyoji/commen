<a id="lesson-nullspace"></a>
### 算一遍：分数为零，为什么背面仍可能全错？

**例子身份：** 以下是两维线性教学问题，不是论文弱透镜实验，也不是已经验证的三维系统。它直接展开上面的[E006](#E006)，帮助分清“测到的误差”和“希望恢复的误差”。

**English:** Let the two signal coordinates describe a visible front feature and a hidden rear feature. The sensor reads only the first coordinate, so its operator is the row vector (1, 0), with one measurement. The truth is (1, 1). A completion of (1, 0) has a perfectly correct measured front and a completely wrong hidden feature.

**中文：** 让信号的两维分别表示正面可见特征和背面隐藏特征。传感器只读取第一维，因此算子是行向量(1, 0)，测量维数为1。真值是(1, 1)，补全结果是(1, 0)。它的实测正面完全正确，隐藏特征却完全错误。

![独立教学图：正面误差对应竖带，背面方向仍不受约束；非弱透镜实验图](assets/TEACH-nullspace.png)

**讲解：先读轴，再看两个点。** 横轴是传感器看到的正面分量，纵轴是看不到的背面分量。红色预测点与蓝色真值点左右位置相同，因此观测分数无法区分；绿色竖带限制左右宽度，不限制上下延伸。图窗顶部和底部只是绘图裁切，不是隐藏分量的置信边界。

| 要比较什么 | 逐步计算 | 结论范围 |
| --- | --- | --- |
| 完整信号之差 | (1, 1) − (1, 0) = (0, 1) | 错误全部在背面 |
| 算子看到的差 | (1, 0) · (0, 1) = 0 | 测量完全看不到这次错误 |
| E006投影分数 | 0² / 1 = 0 | 只说明投影一致 |
| 未归一化完整平方误差 | 0² + 1² = 1 | 隐藏错误真实存在；这不是E006在量的对象 |
| 另一个预测(1.1, 1) | 投影分数0.01，完整平方误差0.01 | 按投影打分，反而比隐藏全错的预测更差 |

**讲解：为什么会出现这种“倒过来的排名”？** 分数是为某个评价目标定义的。E006先把错误投影到测量空间，再求平方；被投影消掉的方向没有进入最终数字。问题不在于小数点不够精确，也不是bootstrap次数太少，而是目标函数根本不检查那一维。这就是零空间在当前例子里的含义。

**English:** Suppose the set uses a threshold of 0.04 on this score. Its first coordinate must differ from the reconstructed front by less than 0.2; the second coordinate is unrestricted by this score. Multiplying the threshold by four enlarges the first-coordinate radius to 0.4, but still adds no restriction on the hidden coordinate.

**中文：** 假设集合把这个分数的阈值设为0.04，候选第一维与重建正面的距离就须小于0.2；第二维仍不受这个分数限制。把阈值乘以4，第一维允许半径增至0.4，依然没有增加任何背面约束。

**讲解：阈值乘4，半径为什么只乘2？** 分数里是平方距离，所以半径要开平方。这里示意每图自助分位数为0.04，乘数从1变成4时，阈值由0.04变为0.16。扩大集合改变“允许多大测量误差”，不移动中心重建，也不会让隐藏横撑突然变得已知。作者并非声称集合是逐像素小方框；这个两维例子只是把投影分数对应的几何形状摊开。

**English:** A second, genuinely independent observation of the rear feature changes the operator: it now reads both coordinates. The wrong completion then receives a squared-error score of 0.5 after division by the new measurement dimension of two. Re-running the same model on synthetic perturbations does not itself supply this second observation.

**中文：** 若真正新增一次独立背面观测，算子就会改变，开始读取两维。此时错误补全的平方误差除以新的测量维数2，得到0.5。围绕同一模型反复加入合成扰动，本身没有提供这次新的背面观测。

**讲解：分母也变了，不能只横比0与0.5。** 第一次任务的观测维数是1，第二次为2，两者检查的信息不同。这个对照要证明的是原来不可观测的差异现在能被检查，而非报告某个算法的性能提高或下降。真实RGB-D遮挡还涉及非线性可见性、位姿和对应，不能把这个线性手算当成源SURE保证已迁移成功。

**读完应能回答：** SSCB怎样估计和校准投影误差，与完整隐藏结构是否真实，是两件不同的事。论文自己对这一边界的陈述见[S025](#S025)；SURE的归一化疑点保留在[E007](#E007)旁，不用本例替作者修正。
