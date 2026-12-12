<a id="lesson-flow"></a>
### 算一遍：训练速度，为什么最后会得到网格和部件？

**例子身份：** 以下把多维latent缩成一个标量，数值均为教学假设。它解释[E002](#E002)，不是作者的真实latent、积分步长或生成结果。先把“学会往哪里走”与“走完后怎样解码”分开。

![独立教学图：上方计算flow训练速度，下方区分latent、SDF表面与属性；数值是假设](assets/TEACH-flow.png)

**讲解：不要跨过中间那条分隔线。** 上方终点是训练时已知资产的编码，训练才能写出速度监督。下方是已经生成编码后的解码路径，并非把上方某个标量直接当成物体坐标。图中三个箭头分别表示表示空间中的运动、空间查询和属性查询，不能互相替换。

**English:** During training, take a noise coordinate of −2 and the corresponding training-asset coordinate of +2. At time 0.25 their interpolation is −1, and the target velocity is +4. If the network predicts +3, the scalar squared error is 1. Training updates network weights to reduce this velocity error; it does not change the training asset into a different ground truth.

**中文：** 训练时，取噪声编码的一维为−2，对应训练资产编码的一维为+2。时间为0.25时，插值得到−1，目标速度是+4。若网络预测+3，这一维的平方误差为1。训练更新网络权重以减小速度误差，并不把训练资产改造成另一份真值。

| 这一步在算什么 | 教学计算 | 变量来自哪里 |
| --- | --- | --- |
| 起点与终点 | $z_0=-2$，$z_1=2$ | 起点采样自噪声；终点来自训练资产的编码 |
| 中间状态 | $z_t=0.25\times2+0.75\times(-2)=-1$ | 在两端之间构造训练输入 |
| 正确方向与速度 | $z_1-z_0=4$ | 已知两端，因此训练监督可直接构造 |
| 一维平方误差 | $(3-4)^2=1$ | 预测偏小，训练应让此类状态的预测接近4 |

**讲解：测试时没有那个“+2”终点。** 新椅子的完整真实编码不可得。测试只能从噪声出发，让已经学好的网络读取当前状态、时间、图像和可选mask条件，反复预测下一步方向。假设某一步预测速度3、步长0.1，那么欧拉示意更新把当前−1改为−0.7。这个一步手算不等于论文的完整积分器；真实速度还会随状态和时间改变。

**English:** Once the latent has been generated, an SDF decoder answers spatial queries. In a one-dimensional illustration, an SDF value of −0.02 at one endpoint and +0.03 at the other places a linearly interpolated zero 40% along the segment. That zero locates a surface crossing; it does not yet specify colour, part identity or an internal contact surface.

**中文：** 生成latent后，SDF解码器开始回答空间查询。用一维示意：一端SDF为−0.02，另一端为+0.03，线性插值的零点就在这条线段的40%处。这个零点定位表面穿越位置，还没有给出颜色、部件身份或内部接触面。

**讲解：40%从哪里来？** 两端数值相差0.05，从−0.02走到零需要增加0.02，因此比例为0.02/0.05。这里的数字按示意采用同一归一化单位；不是毫米，也不是完整Marching Cubes算法的实现说明。三维中需要在许多查询位置提取表面，再按论文的级联路径查询其他属性。[S042](#S042)明确了这个次序。

| 接下来查询什么 | 从同一latent得到的输出 | 它仍然没有回答什么 |
| --- | --- | --- |
| 表面位置附近的形变 | 局部顶点偏移，细化几何 | 偏移不自动验证隐藏表面真实 |
| 表面相关位置的外观 | RGB / albedo属性 | 生成的背面颜色不是已拍到的颜色 |
| 表面相关位置的部件ID | 例如二进制000011（十进制3） | 编号3不天然表示“椅腿”，也不自动跨物体对应 |
| 后续非模态部件模型 | 完整几何条件下的部件几何 | 基础表面ID本身没有补出全部内部界面 |

**English:** The shared latent keeps the attribute queries attached to a common generated asset. It can reduce disagreement between geometry and labels. However, if a rear brace is absent from the generated geometry, a clean surface label on the remaining chair does not demonstrate recovery of that brace.

**中文：** 共享latent让各属性查询依托同一个生成资产，可以减少几何与标签之间的不一致。但如果生成几何根本没有后方横撑，剩余椅子上的标签再干净，也不能说明横撑被恢复了。

**讲解：两个RoPE别混用。** [S052](#S052)的CA-RoPE区分图像、mask等条件的类型与位置；[补全图F004](#F004)里的表面位置锚则区分有空间依据的观测token与不预先绑定位置的补全容量。它们出现在不同接口，不能概括成“加一个RoPE就能补背面”。真实遮挡改造必须另外处理缺失部件入口、相机对应与实测/先验来源。

**读完应能回答：** Flow损失训练生成速度；SDF查询得到表面；属性头在共同表示上赋属性；非模态部件补全另有完整几何条件。与你任务的具体改造与反例见[三任务迁移](#guide-transfer)。
