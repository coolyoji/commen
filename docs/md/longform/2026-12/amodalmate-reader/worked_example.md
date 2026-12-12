<a id="lesson-geometry-pose"></a>
### 算一遍：为什么摆正、扩孔和整体缩放不能混为一谈？

**例子身份：** 延续4 mm轴、3 mm孔的教学支架。下列尺寸、公差和计算均为假设，不是作者案例、工程装配建议或新实验结果。原式[E003](#E003)只讨论刚体位姿；允许改几何的边界由[E002](#E002)另行约束。

**English:** A rigid transform rotates and translates every point together. It preserves the distance between any pair of points. Two opposite points on a 3 mm circular bore therefore remain 3 mm apart after any rigid pose change. Searching more poses cannot turn this bore into one that admits a 4 mm shaft.

**中文：** 刚体变换把所有点一起旋转和平移，任意两点间距保持不变。因此，3 mm圆孔上相对的两点，无论怎样改变刚体位姿，间距仍是3 mm。多搜几个姿态，不能把这个孔变成能容纳4 mm轴的孔。

![独立教学图：同轴3 mm孔与4 mm轴的冲突，以及假设4.2 mm孔；不是作者尺寸或工程公差建议](assets/TEACH-assembly.png)

**讲解：按截面读，不要把红色当碰撞概率。** 灰色表示支架材料，绿色圆边是孔壁，蓝色圆边是轴。左图红色环带是轴会占据的支架材料，因此即使同轴仍有冲突；右图扩大孔壁后出现空白间隙。右图只消除了这个理想截面的尺寸冲突，还没有验证三维插入路径与正确就位。

**讲解：这句话能推到哪里？** 它说明的是刚性、已标定、无形变的几何条件。若零件会弹性变形、尺度尚未校准或配合方式不同，问题条件已经改变，不能仍用这一个直径判断全部装配行为。本文把目标当作可编辑实体，几何编辑与刚体摆放因此需要分开。

| 操作 | 在教学支架上实际改了什么 | 能否解决当前错误 |
| --- | --- | --- |
| 平移到同轴 | 孔中心位置改变，孔径仍3 mm | 解决偏心，解决不了孔太窄 |
| 绕轴旋转 | 整个零件朝向改变，孔径仍3 mm | 可能解决方向，解决不了尺寸 |
| 整体放大1.4倍 | 孔变4.2 mm；原本30 mm的可见正面变42 mm | 能扩大孔，却可能破坏已观测主体 |
| 在允许区域内局部扩孔 | 示例把孔变4.2 mm，保留区域外主体 | 可消除这个直径冲突，但还须检查孔轴、深度与就位 |
| 把目标移到很远处 | 两件不相交 | 没有发生正确装配，不能以“零碰撞”验收 |

**English:** For concentric ideal cylinders, the shaft radius is 2 mm and the original bore radius is 1.5 mm. Their cross-sectional material conflict has area pi times (4 minus 2.25), approximately 5.50 square millimetres. This explains why the conflict persists after axis alignment; it is not a reported intersection-volume metric.

**中文：** 对同轴理想圆柱，轴半径为2 mm，原孔半径为1.5 mm。截面上的材料冲突面积为π乘以(4−2.25)，约5.50平方毫米。这个计算解释了轴线对齐后为什么仍有冲突，它不是论文报告的相交体积指标。

**讲解：面积不是体积，更不是成功率。** 上述计算还没有乘接触长度，也没有考虑倒角、间隙、肩部和装入路径。把例子改成4.2 mm孔，只是人为给出0.2 mm直径间隙，便于区别“改尺寸”与“改位置”；论文没有要求所有4 mm轴都配4.2 mm孔。可靠的系统仍应从当前配件、配合要求和实体量测获得参数。

**English:** Even a local edit needs two checks. First, compare the executed solid outside the permitted region with the original solid. Second, render the edited object in the input camera and check the visible evidence. A three-dimensional edit region is not automatically identical to the image's occluded pixels.

**中文：** 即使只做局部编辑，也要两项检查。首先比较执行后的实体与原实体在允许区域外是否相同；其次把编辑后物体渲染回输入相机，检查可见证据。三维编辑区域并不自动等于图像中的遮挡像素。

**讲解：与你的三维amodal联系最具体的地方。** 目标不是让整个候选任意变化直到“某处能插上”，而是把外部几何约束加到证据不足的局部，同时保护可信观测。相同配件可能适配两种不同背面支架；二者都能通过装配，仍不能确定当前实例背面是哪一种。这里借用的是局部可检验约束与错误回退，完整实例恢复还需独立真值或新视角。

**读完应能回答：** 尺度、局部几何、位姿分别改变什么；为什么无碰撞不等于正确就位；为什么能装上仍不等于隐藏表面真实。作者指标的分母与对齐方式继续见[实验部分](#experiments)。
