"""Source-grounded, Chinese-first SimuScene companion and research manuscript."""
from __future__ import annotations
import importlib.util
import json
import os
from pathlib import Path

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('r25',HERE/'publish_dec25.py')
r=importlib.util.module_from_spec(spec)
spec.loader.exec_module(r)
ROOT=r.ROOT
DATE='2026-12-26'
WORK=ROOT/f'.work-{DATE}'
BASE='docs/md/longform/2026-12'
RD=ROOT/BASE/'simuscene-reader'
BLOCKS=[]
EQUATIONS=[]


def pair(page,location,cn,en,lesson=''):
    ident=f'S{len(BLOCKS)+1:03d}'
    BLOCKS.append(dict(id=ident,page=page,source_location=location,chinese_text=cn,english_text=en,
                       teaching_note=lesson,source_mode='independent explanatory paraphrase; not source transcription'))
    text=f'\n<a id="{ident}"></a>\n\n**原文定位：** p.{page} · {location}\n\n**中文独立释义：** {cn}\n\n**English paraphrase (not original wording):** {en}\n'
    if lesson:
        text+=f'\n**中文教学解释（我们的分析）：** {lesson}\n'
    return text


def equation(page,number,tex,note):
    note = note.replace(r'\n', '\n')
    ident=f'E{len(EQUATIONS)+1:03d}'
    EQUATIONS.append(dict(id=ident,page=page,original_number=number,equation_number=number,latex=tex,
                          confidence='high',verification='HTML MathML/alttext cross-checked with rendered PDF',explanation=note))
    return f'\n<a id="{ident}"></a>\n\n**读本公式{len(EQUATIONS)} · 原文{number}，p.{page}：**\n\n$$\n{tex}\n$$\n\n{note}\n'


def make_reader():
    t='''<a id="guide-start"></a>

# SimuScene：物体为什么会掉下去，能告诉我们哪里补错了吗？

2026-12-26精读 · 中文先行教学伴读 / English explanatory companion

**论文：** SimuScene: Simulation-Ready Compositional 3D Scene Reconstruction from a Single Image。Inhee Lee、Sangwon Baik、Sungjoo Kim、Hyeonwoo Kim、Hyunsoo Cha、Hanbyul Joo。原始出处arXiv:2606.03994；**首发2026-06-02**，本次读v2（2026-11-03），26页。论文页脚与作者README标注NeurIPS 2026，未独立核实正式出版月份，不以会议年份代替首发时间。

**先回答与你有什么关系：** 它直接研究从单张遮挡图像得到**完整物体网格及可交互三维场景**，不是只做可见表面。最值得借鉴的是“补全候选必须接受独立于外观好看的约束”，并按误差类型决定小修还是重新生成。但仿真是基于当前重建的内部探针，不是新增真实传感器；稳定、能抓取或包围盒对齐，都不等于这件物体不可见背面真的恢复对了。

**覆盖与许可：** 本读本用独立中英释义覆盖摘要、引言、相关工作定位、完整方法、关键结果、讨论与附录中的实现/评价条件，不冒充全文逐句翻译。arXiv记录标明论文CC BY 4.0；图像局部来自该v2并注明原页，裁剪与文字重排属于本读本编辑。代码README为CC BY-NC 4.0，依赖/权重另有许可，不能把论文许可当全部代码许可。未运行作者代码、训练或GPU实验。

**代码入口核验：** PDF中的`snuvclab/SimuScene2026`在2026-12-26返回404；当前`snuvclab/SimuScene`返回200，README的题名、作者和arXiv编号一致。本读本链接后者，但不将“网页能打开”当成环境已安装或结果已复现。

## 1. 从一张桌面照片开始：我们究竟知道什么
'''
    t+=pair(1,'Abstract; Figure 1',
       '单图模型可以给每件物体生成一个看起来完整的网格，但把这些网格摆到一起后，物体可能悬空、穿进桌面，或在仿真中互相弹开。SimuScene的目标不是只让输入视角好看，而是输出可单独操作、重力和接触关系合理的物体集合。',
       'A single-image model can generate apparently complete object meshes, yet their assembled scene may contain hovering, penetration, or explosive contacts. SimuScene targets separately manipulable objects with plausible gravity and contact relations, rather than only a convincing input-view rendering.',
       '贯穿教学例：显示器下半部被书堆遮住，照片只显示屏幕与部分支架。初始网格把底座补短，于是它在视觉对齐的位置上悬空。下文沿用这个假设场景说明变量变化；不是作者新增实验，也不据Figure 2猜测该显示器的真实背面。输入实际只有RGB；mask、深度、形状、支撑标签都由其他模型推断，可靠性不同。')
    t+=pair(2,'§1 Introduction',
       '只改位置的布局后处理无法修好形状本身：底座太短时，把整个显示器下移虽能接触桌面，却让屏幕偏离图像。作者因此将仿真位移反馈到形状更新，既允许小幅拉伸，也允许重采完整形状。',
       'Layout-only correction cannot repair geometry itself. Lowering a monitor with a short base may create contact while moving its screen away from the image. The paper feeds simulated displacement into geometry updates, using either a small stretch or full shape resampling.',
       '两层根因：第一层是独立物体的尺度/姿态/支撑几何不一致；第二层是单图投影本来不唯一，生成先验与物理关系没有进入同一推理闭环。这里修的是后一条推理路径，但信息缺失仍然存在。正确底座、错误桌面高度、错误姿态，都可能产生相似下落距离。')
    t+=pair(3,'§2 Related Work',
       '作者将方法放在三条路径的交汇处：多物体单图重建、物理约束场景组合、生成模型偏好优化。区别在于把场景中的支撑/穿透诊断用于遮挡物体形状重采，而不只修布局或优化孤立物体的稳定性。',
       'The method connects single-image multi-object reconstruction, physics-aware composition, and preference optimization. Its distinguishing role is to use support and penetration diagnostics inside a scene to drive occluded-object resampling, rather than only adjusting layout or optimizing isolated-object stability.',
       '这是作者相对其所引工作的贡献定位，不是我们已穷尽2026全部工作的创新证明。今天泛读Vysics与主动触觉还会帮助区分：真实交互轨迹提供新观测，SimuScene对静态照片的内部仿真不提供同等级证据。')
    t+='''## 2. 看懂总图，再逐步走通变量

<a id="F001"></a>

![原文Figure 2总流程局部，PDF第4页，裁剪并放大](assets/pipeline.png)
'''
    t+=pair(4,'Figure 2; §3.1–3.2',
       '总图左侧先从图像分开基础支撑与可移动物体；中间对齐单个物体，再按顺序进行物理诊断；右侧根据位移拉伸或重采形状；底部展示逐件放置后的最终组合。完成的物体会成为后续物体的固定碰撞体。',
       'The left of the diagram separates support structures from movable objects. The center aligns and diagnoses one object at a time; the right stretches or resamples its shape according to displacement. The bottom shows sequential composition, with completed objects becoming fixed colliders for later ones.',
       '读图顺序：先看左上RGB→深度/相机，再看左下去杂物的支撑图；沿顶部灰色循环条走中间紫色姿态、青色仿真、黄色重采区。红框/线用来强调crop与包围盒，不是误差色条。底部的i=0到i=N是处理顺序，不是多张真实观测。图证明程序连接关系，不证明生成底座就是实例真底座。')
    t+=equation(3,'Eq.(1)',r'\mathcal S=\{\mathcal M_i,s_i,\mathbf t_i,\mathbf R_i\}_{i=1}^{N}',
       r'这是**输出表示定义**，不是训练loss。$\mathcal M_i$是规范坐标下网格，$s_i>0$是各向同性尺度，$\mathbf R_i$是旋转，$\mathbf t_i$是平移，$N$是物体数。世界点由旋转、缩放、平移得到。规范网格最长AABB边归一到1，不表示现实1米；深度/尺度估计错，会使接触位置一起错。把单个网格当世界坐标会重复缩放或错位。')
    t+=pair(4,'§3.1 Decomposed Scene Initialization',
       '图像编辑器移除非基础物体，SAM3D重建桌子、架子等固定支撑。其余物体用标签模型/VLM与SAM3得到实例mask，MoGe估计深度和相机内参，再由SAM3D生成规范网格及尺度、位置、旋转。VLM还区分自由、单点悬挂、沿线悬挂三类姿态自由度。',
       'An image editor removes non-base objects, and SAM3D reconstructs fixed supports such as tables and shelves. Instance labels and masks come from labeling models/VLMs and SAM3; MoGe estimates depth and intrinsics; SAM3D generates each canonical mesh and its scale, translation, and rotation. A VLM also distinguishes free, point-anchored, and line-anchored pose constraints.',
       '输入证据→表示：RGB像素→可见mask/预测深度/网格候选/支撑标签。此阶段没有本文新增的场景训练loss；调用的是预训练模型与生成编辑先验。去杂物图揭露的是编辑器想象的桌面，非遮挡后拍到的真实照片。若桌子被补高，后续物理会要求物体错误变短或上移。')
    t+=pair(4,'§3.2 Pose Refinement Before Simulation',
       '先用mask内反投影点云对齐网格尺度与平移，再用FoundationPose细化姿态。原因是点云对齐不可靠决定旋转，而小姿态误差进入接触求解后也可能导致大位移。完成对齐的场景称为pre-simulation scene。',
       'Scale and translation are first aligned to the back-projected points inside each mask, followed by FoundationPose pose refinement. Point-cloud alignment alone does not reliably recover rotation, and small pose errors can produce large contact displacements. The aligned configuration is the pre-simulation scene.',
       '显示器例：可见屏幕点云约束屏幕的位置/尺寸，不能直接约束被书挡住的底座。对齐→姿态细化→更可靠的诊断起点；去掉它，仿真下落可能主要由姿态错而非形状错造成。Table 8替换姿态模块后大幅退化，正说明“大位移=形状错”需要此前提，而非物理定理。')
    t+='## 3. 为什么一次只放一个物体，为什么碰到就停？\n'
    t+=pair(5,'§3.3 Diagnostic Simulation',
       '物体按包围盒底部高度从低到高处理；先消除与地面、墙面及已放物体的穿透，再施加重力。诊断时只有当前物体动态，之前的物体固定。自由物体一旦首次接触就冻结；点/线悬挂物则按对应旋转自由度运动到稳定。',
       'Objects are processed bottom-first. Penetrations against the floor, walls, and already placed objects are resolved before gravity is applied. Only the current object is dynamic during diagnosis. A free object is frozen at first contact, while anchored objects settle under their rotational constraints.',
       '所有物体一起释放时，错误网格互撞会形成多源混合残差，无法知道是哪件物体的底座错。顺序冻结降低这种混淆；首次接触避免物体滚走后偏离图像太远。但代价是早放的桌子若错了，后来的正确杯子会被迫迁就，顺序不是无偏估计。')
    t+=pair(18,'Appendix A.3 penetration protocol',
       '穿透处理优先地面/墙面，再处理先前物体；按接触法线和深度移动当前物体，并留7毫米余量。超过200次仍有问题或累计移动超过0.3米的物体跳过后续重力诊断和形状修正，并保留到最终场景。仿真时间步为1/480秒，摩擦等参数固定。',
       'Penetration resolution prioritizes floor/wall contacts over earlier objects, translating the active object along contact-derived directions with a 7 mm margin. Objects still problematic after 200 iterations or more than 0.3 m cumulative translation skip gravity diagnosis and shape correction and remain in the final scene. The timestep is 1/480 s with fixed contact parameters.',
       '输入网格→凸分解碰撞体→接触法线/穿透深度约束→推开再下落→诊断位移；失效触发器是碰撞近似、错误支撑、薄结构与摩擦不匹配。跳过不代表成功修复，更不能在汇报中只统计被修好的物体。')
    t+=equation(5,'Eq.(8)',r'\rho_i=\frac{\left|\hat{\mathbf g}^{\top}\left(\Delta\mathbf t_i^{\mathrm{pen}}+\Delta\mathbf t_i^{\mathrm{grv}}\right)\right|}{\ell_i^{\mathrm{pre}}}',
       r'**推理时的诊断定义，不是学习loss。** $\hat{\mathbf g}$是单位重力方向；两个$\Delta\mathbf t$分别是消穿透与重力阶段平移；$\ell_i^{\mathrm{pre}}$是最贴近重力方向的OBB边长。取投影是只看重力轴，绝对值是只按幅度决定分支，除边长是避免同样5厘米对大柜与小杯被同等对待。\n\n**教学手算，非作者实验：** 假设显示器重力方向边长0.40米，消穿透沿重力−0.01米，下落+0.05米，合计0.04米，则$\rho_i=0.04/0.40=0.10$，走拉伸；若下落+0.09米，则$\rho_i=0.08/0.40=0.20$，走重采，阈值为0.15。若两阶段分别+0.05和−0.05米，净值为零，不能据此称每阶段都无误差。丢掉归一化会偏向重采大物体；只看该标量则会漏掉横向/旋转及隐藏内孔错误。边长趋零时该比率病态，不能把阈值当普适保证。')
    t+='## 4. 小误差怎样拉伸，为什么不能整个物体直接下移\n'
    t+=pair(6,'§3.4 Gravity-axis Stretch; Appendix A.4',
       '位移幅度低于0.15时，作者把误差视作累积小偏差，沿最接近重力的OBB轴拉伸形状，并保持反重力一侧的OBB面不动。拉伸后重新规范化网格，把规范化因子吸收到尺度，避免破坏SAM3D的坐标约定。',
       'Below a displacement ratio of 0.15, the method treats the discrepancy as a small accumulated error and stretches along the OBB axis closest to gravity while fixing the opposite face. It renormalizes the mesh afterward and absorbs the normalization into scale to preserve SAM3D conventions.',
       '这不是完整力学反演。保持顶部不动的直觉是保住图像对齐较好的可见上部，让底部接近支撑；但会同时拉长轴向细节，若真实错误在旋转或桌高，拉伸会改错对象。')
    t+=equation(6,'Eq.(9), Eq.(21), Eq.(25)',r'\begin{aligned}\eta_i&=\frac{\hat{\mathbf g}^{\top}(\Delta\mathbf t_i^{\mathrm{pen}}+\Delta\mathbf t_i^{\mathrm{grv}})}{\ell_i^{\mathrm{pre}}},\\\lambda_i&=1+\eta_i,\\\mathbf t_i^{\mathrm{str}}&=\mathbf t_i^{\mathrm{pre}}+\frac12\eta_i\ell_i^{\mathrm{pre}}\hat{\mathbf u}_i^{\mathrm{grv}}.\end{aligned}',
       r'**同一更新的三个原式，按逻辑分行；Eq.(21)在p.18，Eq.(25)在p.19。** $\eta_i$保留符号，$\lambda_i$是拉伸倍率，$\hat{\mathbf u}_i^{\mathrm{grv}}$取与重力同向的OBB轴。顶点更新原Eq.(23)只缩放该轴分量，正交分量保持；不是整体等比例缩放。\n\n**延续手算：** 上例$\eta_i=0.10$，倍率1.10，边长0.40→0.44米，中心沿该轴移动0.02米。用轴坐标原顶面−0.20、底面+0.20，缩放后±0.22再整体+0.02，顶面仍−0.20，底面变+0.24。若只放大而不改中心，顶面也会移动−0.02，破坏可见对齐。$\eta_i=0$则不改形；负值对应收缩，不能把所有位移都解释成“需要补长”。规范化只是坐标重参数化，不是物体再次物理放大。')
    t+='## 5. 大误差为什么要重采，crop怎样影响隐藏形状\n\n<a id="F002"></a>\n\n![原文Figure 5的形状比较，PDF第9页](assets/resampling.png)\n'
    t+=pair(6,'§3.4 Amodal Shape Resampling; Figure 5 p.9',
       '较大位移触发重采。作者先得到拉伸后的期望OBB，再把其底部投影加入可见mask，构造辅助crop mask，让输入裁剪覆盖预期隐藏范围。原文明确该辅助mask不是真实amodal mask。SAM3D输出新形状、尺度与旋转，位置则设到期望OBB中心。',
       'A large displacement triggers resampling. A desired stretched OBB is projected to augment the visible mask near its lower extent, producing an auxiliary crop that covers expected hidden extent. The paper explicitly states that this is not a true amodal mask. The new mesh, scale, and rotation are retained, but translation is set to the desired OBB center.',
       '按Figure 5从左到右看输入、原SAM3D、加crop但未适配模型、加crop且微调后的模型；每种结果还有aligned与side两视图。比较侧视才更易看出短底座/截断形状；不能只看输入相机的轮廓。crop只是扩大模型考虑的区域，没有拍到书堆后面。若直接把crop当完整mask标签，会把桌面和空域误当物体。')
    t+=pair(6,'Eq.(10) and subsequent translation update',
       '重采依赖原RGB、可见mask、辅助裁剪图和预测深度。新网格的规范几何变了，因此不能机械沿用旧尺度/旋转；但用期望OBB中心指定平移，仍把早期诊断的空间假设传了下去。',
       'Resampling uses the RGB image, visible mask, auxiliary crop, and predicted depth. Because canonical geometry changes, the old scale and rotation cannot simply be reused. Setting translation from the desired OBB center nevertheless propagates the earlier diagnostic spatial assumption.',
       '证据→表示→约束→行为：可见RGB/mask与内部物理范围→扩展crop条件→离线训练的完整形状先验→生成不同网格→更合理支撑。失效：OBB中心错、先验不含真实底座、物体斜放/柔软，或正确形状因错误桌高被重采掉。没有逐场景的新训练loss，也不是自动优化到真实背面。')
    t+='## 6. 模型怎样学会在新crop下补完整：训练信号从哪里来\n\n<a id="F003"></a>\n\n![原文Figure 9微调流程，PDF第19页](assets/preference-training.png)\n'
    t+=pair(19,'Appendix A.4; Figure 9',
       '训练对不是遮挡物体的真实背面扫描。遮挡完成对来自合成双物体图像，再由图像编辑器移除遮挡并补完整；两种图分别经SAM3D得到拒绝/偏好潜变量。另用完整物体及删去部分mask构造保真对，以减轻原能力退化。VLM用原图与六个渲染视图筛选偏好形状。',
       'Training pairs are not real hidden-surface scans. Occlusion-completion pairs use synthetic two-object images and image editing to remove the occluder; SAM3D latents from the occluded and completed inputs serve as rejected and preferred examples. Clean-object/mask-drop pairs preserve original behavior. A VLM filters preferred shapes using the input and six rendered views.',
       'Figure 9先看左上被书挡住的键盘与modal mask，左下是编辑后键盘及完整mask；红/蓝潜变量仅标示拒绝/偏好分支，不是误差大小。右上绿色SAM3D+LoRA可训练，右下灰色reference冻结。根因风险是编辑先验与VLM审美自强化：偏好“完整得合理”不等于这把键盘原本的隐藏布局。')
    t+=equation(6,'Eq.(11)–(12)',r'\begin{aligned}&\mathcal L_{\mathrm{FM-DPO}}(\theta)\\&\quad=\mathbb E_i\!\bigg[w_i\Big(-\log\sigma\Big(\\&\qquad-\frac{\beta}{2}(d_{\theta,i}-d_{\mathrm{ref},i})\Big)\Big)\bigg],\\&\mathcal L_{\mathrm{total}}(\theta)\\&\quad=\mathcal L_{\mathrm{FM-DPO}}(\theta)\\&\qquad+\lambda_{\mathrm{SFT}}\mathcal L_{\mathrm{SFT}}(\theta).\end{aligned}',
       r'**离线训练loss，绝不是推理时物体下落的势能。** $d_{\theta,i}$是当前模型对偏好样本与拒绝样本的flow-matching loss之差，$d_{\mathrm{ref},i}$是冻结参考的同类差；两者使用配对条件、时间与噪声。$w_i$区分配对种类，$\beta$控制偏好强度，$\sigma$是sigmoid。SFT直接减小偏好样本的flow-matching loss，防止只靠相对排序而不拟好偏好样本。\n\n**教学手算：** 取作者$\beta=500$，示意$d_\theta-d_\mathrm{ref}=-0.004$，sigmoid输入是1，$-\log\sigma(1)\approx0.313$；差为0时约0.693，说明相对参考更偏好完整样本使该项下降。若$w_i=0.1$，该项贡献约0.0313。潜变量loss差无米单位，不能读成底座误差4毫米。去掉reference改变的是相对改进基准；去SFT并不等于完全无偏好训练，去LoRA适配也不等于去crop。')
    t+=pair(7,'§4.1 Implementation; p.8 continuation; Appendix A.4',
       '训练使用13,926对：6,866遮挡完成对与7,060保真对，权重1.0/0.1；beta为500，SFT系数300。只训形状分支的LoRA，rank64、alpha128，覆盖24个块的120个线性层，5,000步，单张RTX PRO 6000 Blackwell。适配器离线训一次，测试保持固定。',
       'Training uses 13,926 pairs: 6,866 occlusion-completion and 7,060 preservation pairs, weighted 1.0/0.1, with beta 500 and SFT coefficient 300. Only shape-branch LoRA is trained: rank 64, alpha 128, 120 linear layers across 24 blocks, for 5,000 steps on one RTX PRO 6000 Blackwell. The adapter is trained once offline and fixed at test time.',
       '没有逐场景梯度微调，不等于整个系统零成本；还有多次形状生成、姿态对齐与外部API。若要复现实验，需确认合成对、筛选、基础权重及模型版本，而不仅把公式抄进代码。本文本地只读文献，没有跑这些训练。')
    t+='## 7. 最后再一起稳定：别把诊断和最终交付混为一谈\n'
    t+=pair(7,'§3.5; Appendix A.5 p.20',
       '最终组装使用修正后的物体，再做一轮顺序消穿透，随后让所有自由物体以完整6DoF共同稳定；悬挂物保持对应锚点自由度。诊断的首次接触冻结不用于这一最终稳定步骤。附录还说明过大最终位移会回退到稳定前姿态。',
       'Final composition assembles corrected objects, resolves remaining penetrations sequentially, and then jointly settles free objects with full 6DoF while preserving anchor constraints. First-contact freezing is diagnostic, not the final settling rule. The appendix also describes reverting objects with excessive final displacement.',
       '诊断是控制变量以获得可解释残差，交付是检查整场景组合后是否仍成立；两个协议目的不同。把“首次接触不再动”当“全局稳定”，会把程序冻结当物理成功。真正的评价还要再按论文统一5秒MuJoCo协议计算。')
    t+='## 8. 实验一：场景更可用了吗？分母与指标先说清\n'
    t+=pair(8,'§4.1 Datasets; Appendix B.1/B.3 pp.21–22',
       '数据包括94个真实GraspClutter6D场景、从24段ADT序列筛出的40帧静态场景（平均约26物体），以及50张合成GenWild图像。ADT要求静止、无手、足够物体和可靠GT，并非随机开放世界抽样。所有方法在5秒重力仿真后评价。',
       'Evaluation uses 94 real GraspClutter6D scenes, 40 static ADT frames selected from 24 sequences with about 26 objects per scene, and 50 synthetic GenWild images. ADT filtering requires static objects, no hands, enough objects, and available ground truth; it is not random open-world sampling. All methods are evaluated after five seconds of gravity simulation.',
       '样本单位需分清：40帧不是40个独立家庭，708物体也不是708个独立场景。真实静态场景的选择排除了移动物/手的困难，迁到UAV、视频或机器人交互时必须重验动态与身份对应。')
    t+=pair(21,'Appendix B.1 Metrics',
       'ABO给每个GT取预测中的最佳IoU，分母保留GT数；它不是身份一一匹配。fh排除穿透预测，fo还排除悬挂预测，缺少有效预测记零，最后平均两类分数。ADT的3D IoU/ABO比较共同相机坐标中的AABB，不是完整网格或隐藏表面精度。穿透阈值2毫米；稳定率分母为全部进入仿真的预测物体。',
       'ABO takes each GT object’s best predicted IoU while retaining the GT-count denominator; it is not identity matching. The fh variant excludes penetrating predictions, and fo also excludes hanging ones; missing valid predictions score zero. ADT 3D IoU/ABO compares AABBs in a common camera frame, not full meshes or hidden surfaces. Penetration uses a 2 mm threshold, and stability uses all simulated predictions as its denominator.',
       '相同包围盒的实心盒与空心框可以得到相同AABB分数；稳定率也可以偏爱宽底座。故场景可用性、输入视图一致性与隐藏形状真值至少需要三种评价。不能把表头“3D”自动翻译成恢复了真实背面。')
    t+='''
<a id="T001"></a>

**Table 1/2的可读摘录，仅GenWild三列：** ABO及ABO fh/fo越高越好；Dmean为仿真位移，越低越好。

| 路径 | ABO ↑ | ABO fh/fo ↑ | Dmean ↓ |
|---|---:|---:|---:|
| SAM3D | 0.263 | 0.218 | 0.555 |
| +姿态对齐 | 0.409 | 0.361 | 0.364 |
| +消穿透 | 0.403 | 0.372 | 0.395 |
| +重力校正 | 0.440 | 0.406 | 0.197 |
| +形状修正（完整） | 0.532 | 0.507 | 0.128 |

<a id="F004"></a>

![原文Figure 4渐进消融局部，PDF第8页](assets/progressive.png)
'''
    t+=pair(8,'Figure 4; Table 2; Table 7 p.23',
       '渐进消融问的是加一个阶段后，最终布局与稳定性怎样一起变化。GenWild完整路径的ABO fh/fo为0.507，对比SAM3D的0.218；但中间消穿透一步的ABO从0.409略降0.403，Dmean也暂时变差。真实数据同样有权衡，GraspClutter6D加形状修正后Dmean从0.234升至0.250。',
       'Progressive ablation asks how each added stage changes final alignment and stability together. GenWild ABO fh/fo rises from 0.218 for SAM3D to 0.507 for the full pipeline. However, penetration resolution temporarily lowers ABO from 0.409 to 0.403 and worsens displacement. Real-data trade-offs also occur: shape correction raises GraspClutter6D Dmean from 0.234 to 0.250.',
       '读Figure 4：先固定同一行输入，依次比较SAM3D、Align、Pen+Grv、Full，红箭头只标重采位置。渲染是仿真后状态，不能直接拿物体位置差当重建前误差。渐进实验并非所有模块的完整因子设计，+Re同时含分支形状校正，不能将全部收益只归给DPO。')
    t+='## 9. 实验二：阈值有没有证据？完整形状是否真的更准\n'
    t+=pair(9,'Table 3–4; Appendix B.2/C.2',
       'Table 3只在触发重采的实例上由VLM比较完整形状的合理性：作者方法Elo1083.4、平均成对胜率71.9%。左右顺序都查询，平局计入双方；这里未核出独立实例总数，不把71.9%称为真实隐藏形状恢复率。Table 6另用708个ADT物体，刚性ICP对齐GT后计算按GT直径归一化的ADD-S。',
       'Table 3 uses a VLM to judge plausible completion only on resampling-triggered instances: Elo 1083.4 and mean pairwise win rate 71.9%. Both presentation orders are queried and ties count for both sides. The independent instance count was not established here, so this is not a true hidden-shape recovery rate. Table 6 separately evaluates 708 ADT objects with rigid-ICP-aligned, GT-diameter-normalized ADD-S.',
       'ICP消除了部分姿态差，便于看形状，但不代表最终场景位置也准；ADD-S最近点允许对称匹配，也可能弱化局部薄结构错误。VLM偏好与独立扫描不是可互换证据。')
    t+='''
<a id="T002"></a>

**Table 6摘录：** 同一物体分别做stretch/resample，误差越低越好。

| 位移比率 | 物体数 | Stretch | Resample |
|---|---:|---:|---:|
| <0.15 | 226 | 0.0277 | 0.0281 |
| 0.15–0.30 | 108 | 0.0321 | 0.0272 |
| 0.30–1.0 | 120 | 0.0353 | 0.0306 |
| ≥1.0 | 254 | 0.1131 | 0.0421 |

<a id="T003"></a>

**Table 4摘录：** 总708物体。阈值0时重采708个、误差0.0334、重采时间318.9秒；阈值0.15时重采482个、误差0.0333、时间217.1秒；只拉伸时0个重采、误差0.0603、重采时间0。后者不是整系统零耗时。
'''
    t+=pair(23,'Table 6; Table 8; Table 9 p.24',
       '分层结果支持在该ADT子集上小位移用拉伸、大位移用重采的成本判断。上游依赖仍然强：GenWild用GoTrack替代FoundationPose时ABO fh/fo从0.507降到0.260；去掉支撑图去杂物降到0.444。旋转扰动下形状修正只能部分恢复，仍落后无扰动完整系统。',
       'The stratified results support the stretch/resample cost decision on this ADT subset. Upstream dependence remains strong: replacing FoundationPose with GoTrack reduces GenWild ABO fh/fo from 0.507 to 0.260, and removing support-image decluttering reduces it to 0.444. Shape correction only partially recovers from rotation perturbations and remains below the unperturbed full system.',
       '最脆弱前提正是“姿态已足够正确，所以大残差多半是形状”。对反例的优先测试应是先固定真形状、扰动桌高/姿态，看看是否被错误重采；比只换更强生成骨干更能检验作者诊断逻辑。')
    t+='## 10. 实验三：成本和应用证明了什么，没证明什么\n'
    t+=pair(25,'Table 11; §4.4 Applications p.10',
       'GenWild整场景平均347.7±45秒，对比预处理加SAM3D的163.5±27.3秒，约2.13倍；GPU阶段使用RTX PRO 6000 Blackwell，去杂物与姿态标签包含外部API延迟。重采平均52.4秒/场景。论文还展示角色控制和机械臂操作作为可交互场景应用。',
       'GenWild takes 347.7±45 s per scene versus 163.5±27.3 s for preprocessing plus SAM3D, about 2.13×. GPU stages use an RTX PRO 6000 Blackwell; decluttering and pose-label stages include external API latency. Resampling averages 52.4 s per scene. Character control and robot-arm examples demonstrate uses of the interactive scenes.',
       '应用展示回答场景是否能被下游系统使用，不自动回答现实机械臂成功率、sim-to-real差距或实例背面精度。本文未核到按统一真实机器人试验分母报告的成功率，故不补造。作者的约5.8分钟也不是本机耗时承诺。')
    t+=pair(10,'§5 Conclusion and limitations',
       '作者承认上游感知误差传播、刚体假设和顺序组合限制。先放置物体不会因后面物体的新矛盾而联合修订；尺度仍依赖单目深度。稳定性并不能消除完全不可见区域的形状歧义。',
       'The paper acknowledges propagated perception errors, rigid-body assumptions, and sequential-composition limitations. Earlier objects are not jointly revised when later objects reveal conflicts, and scale remains tied to monocular depth. Stability does not remove ambiguity in entirely unobserved geometry.',
       '最强反例：两个显示器具有相同可见屏幕、支撑高度与底座凸包，但背部一个有凹腔/把手、另一个没有。它们能同样稳定、同样投影、同样AABB，内部仿真无法唯一选真。把更宽更稳定的常见底座生成出来，只能称可用假设，不是这台显示器真实恢复。')
    t+='''## 11. 接到你的三条研究主线，具体改哪里

以下均为**未运行研究假设**，不是论文结果。

### A. 二维完整mask：投影物理候选，不能让crop替代真mask

目标输入：书堆挡住显示器底座的RGB与可见mask。在现有amodal候选生成之后，插入“物理可行三维候选→原相机投影→可见区域一致性筛选”。输入完整网格候选及相机/桌面假设，输出多个二维完整mask与来源标签；隐藏外观另外预测，不由稳定性推出。可见mask必须保留，未知区不能视为背景；辅助crop仅作条件，不作完整mask真值。

训练用同实例完整mask/扫描构造监督；测试约束用可见mask和独立已知支撑，不能用GT背面。若仅筛选则无新增神经训练loss；若训排序头，使用可见一致性与训练时独立完整真值排序，物理项是软可撤回约束。成本是每候选渲染/碰撞仿真，须报候选数与时间。最危险错配：图像中“接触”可能是透视重合，柔软/悬挂物不能用普通重力支撑推断。没有可靠相机/支撑就只作启发。

### B. 可见三维重建：用真实深度阻止错误形状补偿姿态

目标输入：桌面RGB-D短视频、相机位姿、同一显示器实例mask。插在点云融合与网格后处理之间：真实深度/可见面→拟合姿态与尺度；物理残差→pose/support/shape三个可能原因的诊断队列，而非直接改隐藏几何。输出已测面与候选面分层的网格。

训练/拟合用深度重投影、已观测空域与跨视角对应；只对传感器支持区加数据loss。额外成本为位姿重拟合、支撑敏感性仿真及每面来源存储。必要条件是标定、尺度、身份稳定；动态UAV视角下若身份切换或桌面深度错，物理会把对应错放大为形状错。源单图学到的MoGe深度不能当独立RGB-D测量。

### C. 完整三维amodal：把物理从裁判改为可被反证的筛选器

目标输入：两帧标定RGB-D仅见显示器正面，背部始终被柜子挡住。在完整网格生成器后，保留K个隐藏结构候选，分别测试接触与可见深度，不满足可靠观测的淘汰；物理可行但互不相同的候选保留。每面标记 measured / prior / unknown，输出候选集合与仍有歧义的区域，而非唯一“真背面”。

完整扫描只用于训练/校准/独立评测，不能作为推理证据；损失包含已测深度、自由空间、跨视角轮廓及训练期隐藏面真值，物理约束可靠性另估计。成本是K倍网格生成/仿真、多视角渲染与存储，不能免费继承单候选时间。必要条件：候选包含真实模式、正确刚体/支撑假设；最危险错配是正确隐藏凹腔不影响接触，因此所有物理评价都看不见它。

### 一周最小判别实验，不先重训大模型

用20个有独立完整扫描的刚体实例做离线重放，实例级分割训练/测试；每例固定两输入视角、8个初始候选、相同物理参数、总生成次数与时间上限。这是计划样本数，不是已运行结果。对比①直接源式单候选阈值纠正；②目标改造：来源分离+pose/support/shape干预后再筛候选；③删除物理、以等数量候选和等预算可见一致性排序；④保留物理但去来源标签。监督和可用完整扫描一致，超时/失败计入分母。

评价分开报：二维隐藏mask IoU/可见mask保持；已见表面深度与空域冲突；从未观测表面误差、孔洞/把手拓扑、真候选集合覆盖；姿态、接触、稳定性与延迟。阳性是隐藏真值与可见一致性共同改善，且不能只靠更宽底座；阴性是稳定率涨但隐藏扫描错，表明物理代理不足；无信号是八候选都不含真形、输入不提供辨别信息或扫描非同实例，不能据此声称方法成功/失败。

## 12. 三个深层idea：先检验诊断，再谈更强补全

1. **隐含前提检验：大下落到底是形状错，还是桌高/姿态错？** 步骤：固定真网格，分别只扰动相机姿态、桌面高度、底座长度，再记录位移分支与形状修正；最后用正确支撑/姿态的oracle替换作诊断上限。假设：同一rho对应多种原因，直接重采会误改正确形状。最小实验是上述20实例/8候选，同仿真/生成预算比较源阈值、三原因干预、删除归因。阳性为正确形状误改率与隐藏误差同降；阴性为只降rho不降扫描误差；无信号为干预没改变接触。贡献是残差归因诊断，风险是oracle过理想。与原文关系：挑战“姿态已修好”的前提；优先级高。
2. **反事实失败诊断：如果先放的桌子错了，后面的物体是否集体变形来迁就？** 步骤：固定RGB/候选，替换处理顺序或早期支撑网格，比较输出、接触与扫描误差；增加一次允许早期物体回退的对照。假设：冻结碰撞体产生系统偏差，且误差可沿支撑链传播。匹配对象数、迭代/生成上限；源顺序、反向/扰动顺序、允许一次回退三组。阳性是顺序敏感区与真实误差一致且回退能修复；阴性是仅布局不同不影响真值；无信号为物体互不支撑。贡献是组合偏差证据，风险是反向顺序本来不物理；不把故意坏顺序当公平竞品。关系：诊断顺序协议的边界；有条件试验。
3. **amodal/三维连接：稳定候选能否被新视角撤回？** 步骤：生成相同正面、不同背腔/把手且都稳定的候选；第三帧实际揭露争议区域；比较硬写入单网格、来源分离多候选、去新观测。假设：可撤回候选比继续优化稳定性更能识别真实背面。匹配候选数/采集/渲染与优化预算，评测隐藏扫描误差、真候选覆盖、错误淘汰与修正成本。阳性为新证据减少错误候选且不损已见表面；阴性为系统坚持最稳定错背面；无信号为新帧未见争议区或对应失效。贡献是从一次性生成转向可证伪状态估计，风险为位姿/身份错被当反证。关系：在源内部探针之外增加真实观测；有真实多视图时高优先。

以上idea未运行、未做穷尽新颖性核查，不给虚构成功概率，也不自动启动GPU。

## 13. 术语要能解释“删掉会怎样”

| 术语 | 直觉、根因与作用位置 | 删掉后的行为；最易失败处 |
|---|---|---|
| OBB / AABB | 随物体转的盒/固定坐标轴盒；前者定义拉伸方向，后者用于部分评价 | 无OBB需另定义纠正轴；盒相同但凹腔不同仍无法识别，AABB分数非网格精度 |
| diagnostic simulation | 控制其他物体以看当前物体哪里不自洽；是推理探针 | 只剩外观与布局猜测；支持/摩擦/碰撞近似错时探针也错 |
| first contact | 自由物体一碰即停，减少滚走造成混合残差 | 全程滚动把形状/姿态/动力学混在一起；接触点本身错时仍误诊 |
| pose-DoF / anchor | 告诉仿真可怎么动；修复悬挂物被当自由物下落 | 去锚点会把壁灯拉落；VLM误把桌上物体判悬挂则隐藏真支撑问题 |
| auxiliary crop mask | 扩大送入生成器的裁剪范围；缓解可见mask裁得太短 | 原模型仍可能只补可见碎片；不是真完整mask，错误范围可生成背景 |
| FM-DPO | 比较偏好/拒绝潜变量的流匹配loss相对参考的差 | 去掉失去该偏好适配；合成编辑/VLM错偏好会强化错误完整形状 |
| SFT | 直接学习偏好样本，不只改善相对排序 | 去掉仍有DPO但绝对拟合保障减弱；偏好样本本身不真则一并学错 |
| LoRA | 用少量低秩权重适配形状分支，非全模型重训 | 去掉该训练路径不等于去重采；基模型缺少真实拓扑时小适配未必补足 |
| V-HACD | 将复杂网格近似成可碰撞凸块，服务仿真 | 无近似仿真成本/接触实现不同；凹腔、薄杆被近似抹掉时稳定诊断失真 |
| identifiability 可识别性 | 不同隐藏真值能否产生相同观测；决定结论上限 | 不处理便把可用生成当真实恢复；同支撑凸包不同背腔最危险 |

## 14. 深层诊断卡与真正结论

| 层级 | 诊断 |
|---|---|
| 表面症状 | 单图网格看着像，组合后悬空、穿透或倒塌 |
| 第一层根因 | 独立网格的尺度、姿态、隐藏支撑面不一致 |
| 第二层根因 | 单图不可观测多解，外观与接触目标错配，上游深度/生成/锚点误差沿顺序传播 |
| 方法作用点 | 姿态对齐→受控仿真残差→拉伸/重采分流→完整形状偏好适配→最终组合 |
| 隐含前提 | 早期支撑/姿态够准；刚体、重力、碰撞近似合适；大残差主要来自可纠正形状 |
| 失败触发器 | 桌高错、错误锚点、透明/柔软/细杆、强位姿误差、同接触不同隐藏内腔 |
| 迁移必要条件 | 三维相机尺度与身份可靠；真实测量/先验/未知分离；独立隐藏扫描或能揭露争议的新观测 |
| 反证实验 | 固定真形只错姿态/桌高；冻结支撑顺序干预；同前视同稳定不同背腔；新视角撤回 |
| 证据边界 | 26页提取；关键图表公式原页核对；部分页未逐图视觉验收；代码可访问未运行；应用非真实恢复率；全部迁移未运行 |

**论文真正留下的结论：** 物理一致性不应只在最后做布局美容，而可以作为生成过程中的诊断约束；对大误差重新提出形状比一味挪位置更合理。但内部仿真检验的是“在这些模型和假设下能否成立”，不是“被挡住的真实实例只能长这样”。你的三维amodal研究应继承它的反馈闭环，同时补上残差归因、来源分离、多解与新观测反证。

**来源：** [arXiv记录](https://arxiv.org/abs/2606.03994) · [v2 HTML](https://arxiv.org/html/2606.03994v2) · [作者代码](https://github.com/snuvclab/SimuScene) · [研究长文](../simuscene.md) · [来源映射](source_map.json) · [提取许可说明](translation_notes.md)。
'''
    t+='\n## 公式索引\n\n'+ '\n'.join(f"- [{e['id']}](#{e['id']})：p.{e['page']}，{e['original_number']}" for e in EQUATIONS)+'\n'
    return t


def main():
    manuscript=make_reader()
    RD.mkdir(parents=True,exist_ok=True)
    assets=RD/'assets'
    assets.mkdir(exist_ok=True)
    doc=r.fitz.open(WORK/'download-cache/SimuScene-2606.03994v2.pdf')
    figures=[]
    for i,(page,box,name,caption) in enumerate([
        (4,(107,67,503,256),'pipeline.png','Figure 2 pipeline and subpanel labels'),
        (9,(107,69,340,170),'resampling.png','Figure 5 full comparison including rightmost side views'),
        (19,(107,67,505,255),'preference-training.png','Figure 9 pipeline including full loss label'),
        (8,(107,67,365,185),'progressive.png','Figure 4 images and full column labels')],1):
        doc[page-1].get_pixmap(matrix=r.fitz.Matrix(3,3),clip=r.fitz.Rect(*box)).save(assets/name)
        figures.append(dict(id=f'F{i:03d}',page=page,file=f'assets/{name}',crop_pdf_points=box,source=caption,
                            caption_block=['S004','S010','S012','S017'][i-1],
                            license='CC BY 4.0',modifications='cropped and rasterized at 3x; explanation independently written'))
    r.write(RD/'paper.md',manuscript)
    mapping=dict(paper_title='SimuScene: Simulation-Ready Compositional 3D Scene Reconstruction from a Single Image',
        arxiv='2606.03994v2',source_format='pdf-text',date=DATE,
        source_pdf_sha256=r.sha(WORK/'download-cache/SimuScene-2606.03994v2.pdf'),
        pages=[dict(page=p,block_ids=[b['id'] for b in BLOCKS if b['page']==p],
                    status='text extracted; key content independently paraphrased; not full translation',
                    visually_checked=p in [4,5,6,8,9,19,20,23,25]) for p in range(1,27)],
        blocks=BLOCKS,equations=EQUATIONS,figures=figures,bilingual_pairs=[],
        tables=[dict(id='T001',page=8,source='Table 2 selected columns'),dict(id='T002',page=23,source='Table 6'),dict(id='T003',page=9,source='Table 4 selected values')],
        glossary=[dict(term=s) for s in ['OBB','AABB','diagnostic simulation','first contact','pose-DoF','auxiliary crop mask','FM-DPO','SFT','LoRA','V-HACD','identifiability']],
        rights=dict(license='paper CC BY 4.0',mode='independent bilingual companion with attributed figure crops',full_text_translation=False,code_license='README CC BY-NC 4.0; dependencies separate'),
        omissions=['full references not reproduced','not every appendix figure reproduced','no independent count established for VLM completion comparisons','formal venue publication month unverified','code not installed or executed'])
    # Reuse the established page shell while replacing all prior-paper paths.
    dest=ROOT/'docs/html/longform/2026-12/simuscene-reader.html'
    r.previous.READER=RD/'paper.md'
    r.previous.READER_HTML=dest
    original=r.previous.build_reader_html(mapping)
    output=dest.read_text(encoding='utf-8').replace('agt-reader/','simuscene-reader/').replace('2026-12/agt.md','2026-12/simuscene.md').replace('2612.12136v1','2606.03994v2').replace('AGT · 图文双语精读','SimuScene · 图文双语精读')
    soup=r.BeautifulSoup(output,'html.parser')
    for link in soup.select('main a[href]'):
        href=link['href']
        if not href.startswith(('#','https:','http:','mailto:')):
            path,sep,fragment=href.partition('#')
            link['href']=os.path.relpath((RD/path).resolve(),dest.parent).replace(os.sep,'/')+(sep+fragment if sep else '')
    for link in list(soup.select('.source-nav a')):
        if link.get('href')=='#guide-start':
            link.decompose()
    aside=soup.select_one('.contents')
    aside.find('strong',recursive=False).decompose()
    details=soup.new_tag('details',attrs={'class':'reader-toc','open':''})
    summary=soup.new_tag('summary')
    summary.string='目录'
    details.append(summary)
    for child in list(aside.contents):
        details.append(child.extract())
    aside.append(details)
    style=soup.new_tag('style')
    style.string='.reader-toc>summary{cursor:pointer;font-weight:600;padding:8px 0}.source-nav{display:flex;flex-wrap:wrap;gap:8px}.source-nav>strong{flex-basis:100%}'
    soup.head.append(style)
    script=soup.new_tag('script')
    script.string='if(matchMedia("(max-width:900px)").matches)document.querySelector(".reader-toc").open=false;'
    soup.body.append(script)
    original['page_links']=len(soup.select('.source-nav a'))
    r.write(dest,str(soup))
    r.save(RD/'source_map.json',mapping)
    r.save(WORK/'reader-stats.json',original)
    r.write(RD/'translation_notes.md','''# SimuScene 提取与许可说明

- 读取2606.03994v2，26页可选文本PDF及官方HTML。全部26页提取为文本/页面渲染，关键视觉检查页为4、5、6、8、9、19、20、23、25；不声称每页每图都人工视觉验收。未逐句翻译参考文献，非全文复制。
- 论文arXiv链接标明CC BY 4.0；四个局部图像保留作者/论文/页码及裁剪坐标，修改为裁剪/放大/独立双语解释。代码README CC BY-NC 4.0，第三方依赖和权重另核。
- 中英块均为独立释义，中文先行，额外中文教学分析另列。英文不是原文，不使用Original标签；页码锚点与实际发布中英文本对应。
- Eq.(8)绝对值、Eq.(11)的beta/2及负号，经HTML与PDF核对。第二个更新块联列原Eq.(9)、(21)、(25)，后两式分别在18、19页。示意米数/loss数字非作者数据，推理诊断与离线训练loss严格区分。
- Table 3 VLM比较独立实例总数未核出，胜率不称恢复率。ADT 3D指标是AABB；ADD-S另经ICP且归一化，不能混称完整隐藏表面恢复。正式出版月份不明。代码可访问未安装/运行。
- 辅助crop不是真amodal mask；去杂物编辑图不是新增观测；内部仿真是模型条件下自洽信号。生成潜变量与物理长度不同单位。
- 图表局部不覆盖全论文所有定性样例；其余按原文位置查询。无OCR臆补，无GPU，无迁移实验；HTML与截图验收见当日audit。
- 2026-12-26实际HTTP核验：PDF代码地址snuvclab/SimuScene2026为404，当前snuvclab/SimuScene为200，题名/作者/arXiv号一致；保留这一入口差异，不声称已运行。
''')
    longform='''# SimuScene研究长文：物理残差如何成为完整形状的线索，又为何不能成为真值

阅读日期2026-12-26；原始出处arXiv:2606.03994，首发2026-06-02；读v2（2026-11-03）。论文及README标NeurIPS2026，正式出版月份未核。本文保留研究分析深度，与[图文双语伴读](simuscene-reader/paper.md)分别归档，不缩短旧长文。所有实验计划未运行。

## 问题、两层根因与作者的思考路径

目标是单RGB到可交互的完整物体集合，不是新视角RGB合成。第一层错误来自逐物体深度、尺度、姿态和隐藏支撑面不一致：每个物体单看合理，组合后无法同时接触、互不穿透且保住原视角。第二层是单图投影不可识别和训练目标错配：可见轮廓不决定后部/底部，而视觉逼真不惩罚碰撞模型下的错误支撑。单纯全场景下落又会把上游错误混成无法归因的动力学。

重建作者思路（我们的解释）：先将感知尽可能对齐，使残差更可归因；再控制其他物体以看当前对象哪里不自洽；最后按相对位移选择低成本连续修正还是离散重提案。其新意应读作“物理反馈进入形状生成”，不是物理自动变成真实隐藏观测。顺序冻结降低混合干扰，却将错误支撑固化；阈值有数据集成本依据，未构成正确归因定理。

## 源机制逐段与错误传播

桌面照片→去杂物编辑支撑图→SAM3D固定碰撞体，是第一条链。编辑器补出的桌面不是真遮挡后图像，错误高度将传给所有后放物体。其余RGB→标签/mask/MoGe深度相机→规范网格与尺度姿态，是第二条链。深度与形状来自学习先验，既不是独立测量也不是隐藏真值。点云尺度/平移对齐加FoundationPose减轻姿态混淆，但Table8证明其仍是强瓶颈。

顺序消穿透→单物动态/先前物固定→首次接触位移→按OBB高度归一化rho，是第三条链。它用模型条件下的接触/重力约束获得自洽残差；净投影可能发生抵消，横向与旋转错误可不显现在rho。跳过超过200次/0.3m的难例不是修好。大位移被归因形状依赖早期姿态/支撑正确这一脆弱前提。

小位移→带符号eta→轴向伸缩+保持顶面+规范化，是连续几何更新；显示器0.40m高、净下落0.04m时倍率1.10，中心下移0.02m。大位移→期望OBB投影扩crop→固定LoRA的SAM3D重采→新网格尺度旋转+期望中心，是离散提案路径。crop增加先验可用空间，不增加观测；把它当amodal真mask会诱发伪监督。最终再消穿透与全6DoF联合稳定，不能用诊断冻结代替全局检查。

## 训练、实验与证据不能混成一个故事

13,926合成潜变量偏好对来自图像编辑和mask破坏，不是同实例隐藏扫描。FM-DPO比较当前模型与参考的win–lose流匹配loss差，SFT直接拟好偏好样本；LoRA只更新形状支路，测试无逐场景梯度。合成偏好、VLM筛选和完整形状先验可能共同强化常见形状。训练预算5000步/单Blackwell，不能由低秩参数推出本机便宜。

场景对照在94真实GraspClutter、40筛选ADT帧、50合成GenWild上统一5秒仿真。GenWild有效ABO从0.218到0.507与位移下降支持可用场景，但ABO最佳匹配、GT分母与物理过滤口径必须保留。ADT 3D ABO是AABB，无法识别隐藏凹腔。渐进消融有中间退步，真实数据加形状修正也会增位移；不能称每个模块各指标单调增益。

708对象的ICP归一ADD-S分层支持0.15阈值下的成本选择：小残差拉伸/重采误差近同，大残差重采更优。VLM71.9%是条件于触发子集的合理性偏好，非隐藏恢复率；样本数未核。整场景347.7±45s对比163.5±27.3s约2.13倍，不能用阈值表的重采时间代替整场景。角色/机械臂应用表明可用性，不是现实成功率或真实背面验证。

## 哪条结论值得带走

把物理作为条件化诊断而非最终美化，确有源文证据。把诊断结果当唯一真实形状，没有信息论依据。同支撑凸包/同投影/同AABB但不同背部凹腔可同时通过所有这些检查。更有价值的后续不是只追求更高稳定率，而是检验残差来源、允许修订早期支撑，并让真实新视角推翻旧候选。

'''
    longform+=manuscript[manuscript.index('## 11. 接到你的'):manuscript.index('**来源：**')]
    r.write(BASE+'/simuscene.md',longform.rstrip()+'\n')
    print(json.dumps(original,ensure_ascii=False))


if __name__=='__main__':
    main()
