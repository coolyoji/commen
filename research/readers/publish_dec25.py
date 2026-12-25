"""Publish the source-located Dec 25 companion and six-paper research records."""
from __future__ import annotations

import hashlib
import html
import importlib.util
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT / '.work-2026-12-25'
DATE = '2026-12-25'
BASE = 'docs/md/longform/2026-12'
RD = ROOT / BASE / 'geode-reader'
sys.path.insert(0, str(ROOT / '.work-2026-12-06/pydeps'))
import fitz
import markdown
from bs4 import BeautifulSoup

spec = importlib.util.spec_from_file_location('previous_reader', ROOT / 'research/readers/finalize_dec24.py')
previous = importlib.util.module_from_spec(spec)
spec.loader.exec_module(previous)


def write(path, value):
    path = ROOT / path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(value, encoding='utf-8')


def save(path, value):
    write(path, json.dumps(value, ensure_ascii=False, indent=2) + '\n')


def read(path):
    return json.loads((ROOT / path).read_text(encoding='utf-8'))


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


BLOCKS = []
EQUATIONS = []


def pair(page, location, cn, en, lesson='', heading=None):
    ident = f'S{len(BLOCKS)+1:03d}'
    BLOCKS.append(dict(id=ident, page=page, source_location=location,
                       chinese_text=cn, english_text=en, teaching_note=lesson,
                       source_mode='independent explanatory paraphrase; not source transcription'))
    text = f'\n<a id="{ident}"></a>\n\n'
    if heading:
        text += f'### {heading}\n\n'
    text += f'**原文定位：** p.{page} · {location}\n\n**中文独立释义：** {cn}\n\n**English paraphrase (not original wording):** {en}\n'
    if lesson:
        text += f'\n**中文教学解释（我们的分析）：** {lesson}\n'
    return text


def equation(page, number, tex, note):
    ident = f'E{len(EQUATIONS)+1:03d}'
    note = note.replace(r'\n', '\n')
    EQUATIONS.append(dict(id=ident, page=page, original_number=number, latex=tex,
                          source_location=f'p.{page} {number}', confidence='high', verification='checked against rendered PDF', explanation=note))
    return f'\n<a id="{ident}"></a>\n\n**读本公式 {len(EQUATIONS)}｜原文 {number}，p.{page}：**\n\n$$\n{tex}\n$$\n\n{note}\n'


def make_reader():
    text = '''<a id="guide-start"></a>

# GEODE：先判断从哪里续接，再提议补到哪里

2026-12-25 精读 · 中文教学伴读 / English explanatory companion · 首发 2026-12-01

**论文：** Where and How Far: Geometry-Aware Completion for Amodal Segmentation。Xinyue Chen、Jiayuan Huang、Chao Wang、Chengan Che、Sophia Tsoka、Luis C. Garcia-Peraza-Herrera。arXiv:2612.01731v1，9页；会议/期刊及可运行公开代码未核实。发表年份/月此处指预印本首发2026年12月，不冒充会议日期。

**读前结论：** 这篇直接服务于你的**二维完整mask补全**。它并不输出深度、背面或三维网格；“Geometry-Aware”首先指二维轮廓的结构表示与深度模型提供的边界线索。对可见三维重建和完整三维amodal，只能迁移“局部证据约束全局候选”的设计，须另加相机、多视图对应、独立几何监督和未知区域表示。

**许可与覆盖：** 本文是独立释义和教学分析，不是原论文全文翻译。覆盖摘要、引言、动机、方法、结果、讨论、关键公式/图表及未解决问题；不复制相关工作与参考文献全文。仅摘用与方法和误差讨论直接相关的三个图像局部，保留出处。原文为arXiv非独占发布许可，未核到允许全文再版的开放许可。事实、教学解释和未运行研究假设分别标注。

## 1. 用一个输入把问题说具体
'''
    text += pair(1, 'Abstract; §1 Introduction',
        '输入是一张RGB图和目标物体的可见mask；输出是包含可见与被遮挡区域的二维完整mask。作者把两个困难拆开：整体形状需要合理，且新增区域必须从正确的可见轮廓段接出去。外观生成得像一个物体，不保证分割边界就正确。',
        'The input is an RGB image and a visible mask of the target; the output is its full 2D mask, including occluded regions. The paper separates global shape plausibility from attaching the added region to the correct visible-contour segments. A plausible generated object image does not guarantee an accurate segmentation boundary.',
        '贯穿例子：一只猫挡住浅盘的中部，输入mask只含露出的盘沿和盘底。这是对Figure 3第三行任务的教学化描述，不是额外实验。我们要补的是盘在当前相机中的投影区域，不是猫后面盘面的真实纹理，更不是盘底三维厚度。同一椭圆轮廓可来自浅盘、深碗或不同姿态的物体。')
    text += pair(2, '§1–2: motivation and related work',
        '直接监督完整mask的模型依赖完整标注；先生成完整物体图再取mask的方法能借助生成先验，但形状与颜色混在同一外观表示中。作者提出在生成过程中显式保存形状，再让最终分割回到可见边界附近的证据上。',
        'Directly supervised amodal models depend on full-mask annotations. Completion-first methods exploit generative priors but entangle shape with color in an appearance representation. The proposed approach makes shape explicit during generation and then anchors segmentation to evidence near the visible boundary.',
        '第一层为什么错：把生成图的非白色像素当物体，白色盘与白背景难分。第二层为什么：表示和输出规则把“属于物体”代理成“颜色不像背景”，任务目标错配；多采样并不会自动消除这个错配。另一类错误是物体外观完整但伸向了本应终止的边，属于局部遮挡关系没有进入输出路径。')
    text += '## 2. 从可见边界中找出真正应该延伸的部分\n'
    text += pair(3, '§3.1 Positive boundary; Figure 1 analysis',
        'positive boundary不是物体完整轮廓，也不是所有可见边缘；它是可见mask边界中邻接被遮挡目标区域的部分。训练时可由完整mask与可见mask得到；测试时完整mask未知，必须由模型预测，不能把真值边界送进系统。作者报告其平均只占可见轮廓的45%。',
        'The positive boundary is neither the full object contour nor every visible edge. It is the portion of the visible-mask boundary adjacent to the hidden target region. Full and visible masks provide this target during training; at test time it must be predicted rather than supplied as ground truth. It averages 45% of the visible contour in the reported analysis.',
        '浅盘例子里，盘沿贴猫的那一段提示“盘还在猫后延续”；盘外侧贴桌面的边则可能是真正终止。若把两者都向外延伸，会吞进桌面；若都当终止，会只留下可见碎片。两层根因是同一条2D边在外观上相似，但遮挡生成机制不同；RGB局部边缘不总能辨别前后关系。')
    text += equation(3, '§3.1 definition', r'\begin{aligned}b^+&=\partial m_v\cap\operatorname{Dilate}(m_o,4),\\m_o&=m_a\setminus m_v.\end{aligned}',
        r'**变量与性质：** $m_v$是可见mask，$m_a$是完整mask，$m_o$是隐藏区域；$\partial$取边界，4是论文使用的膨胀参数。这个式子是训练标签的构造，不是推理时可使用的观测，也不是loss。\n\n**就近手算（示意，非作者数据）：** 假设可见轮廓100个像素，其中40个落在隐藏mask膨胀带内，则这40个标positive，另60个不标positive。删去交集，100个边缘全被视作续接点；这改变的是学习目标，不会凭空增加被挡住的观测。边界标注偏一两个像素也可能改变标签，不能把这一带当精确三维接触线。')
    text += pair(3, '§3.1–3.2 boundary/extent measurements',
        '作者用距离容差2像素的Boundary F1比较线索：RGB为0.776，DA3标量深度为0.852，DA3特征为0.878。隐藏区域延伸距离的中位数11像素、90分位55像素，提示只在边界附近局部扩张仍不足以处理长距离缺失。',
        'With a 2-pixel tolerance, boundary F1 is 0.776 for RGB, 0.852 for scalar DA3 depth, and 0.878 for DA3 features. Hidden-region extent has a median of 11 pixels and a 90th percentile of 55 pixels, motivating more than a short-range boundary expansion.',
        'DA3在这里提供的是从RGB学出的几何线索，不是独立深度传感器。F1上升支持“该表示更适合预测边界”，并不说明单幅输入已经观测到隐藏盘面；11/55像素也只是所分析数据分布，不是任意分辨率上的物理长度。')
    text += '## 3. 总流程：一个全局提案加一个局部锚点\n'
    text += '''
**贯穿输入的状态账本（教学整理，不是原文表格）：** 猫挡浅盘的照片始终不变；以下“新增”多数是表示或预测，不是新观测。

| 步骤 | 浅盘例子中的输入→输出 | 监督/约束与下一步风险 |
|---|---|---|
| 编码条件 | RGB+可见碎片mask→图像/可见mask潜变量、CLIP条件 | 冻结表示；若mask把猫当盘，错误从这里分成两条支路 |
| 联合补全 | 条件+随机噪声→完整盘外观4通道+二维形状1通道 | 训练完整外观/mask；这是先验提案，可能把碗猜成盘 |
| 边界预测 | 原图+可见mask+DA3特征→续接边界概率图 | 训练边界标签；几何是学习线索，不是新增深度测量 |
| 分割解码 | 提案5通道+原图4通道+mask1+边界1→mask logits | 完整mask监督；边界与提案都错时可能一起误导 |
| 阈值/投票 | 概率>0.5取mask，3样本投票→一个完整投影 | 无测试真值loss；票数多不等于已校准的真实三维概率 |

'''
    text += '\n<a id="F001"></a>\n\n![GEODE原文Figure 2架构局部，PDF第5页](assets/architecture.png)\n'
    text += pair(5, 'Figure 2, architecture crop',
        '架构左半边联合生成完整外观和形状；右半边从输入预测positive-boundary，再把生成提案、原图表示、可见mask和边界交给分割U-Net。图中火焰代表当前训练的模块，雪花代表冻结模块；不同时期的训练不能理解成所有模块一次端到端更新。',
        'The left branch jointly generates appearance and shape. The right branch predicts a positive-boundary map and passes it, the proposal, the observed-image representation, and the visible mask to a segmentation U-Net. Flames indicate trained modules and snowflakes frozen modules; the stages are not a single end-to-end joint update.',
        '图中原始演示图不是浅盘。沿同一箭头路径，把左上的输入图x和可见mask替换成贯穿例子的浅盘照片与可见碎片：①照片和可见mask提供条件；②左下训练目标里的完整物体/mask只在训练时有；③中间两个噪声头共同生成全局候选；④右上DA3特征经边界预测器得到“从哪里续”；⑤右下解码器决定最终像素归属。若可见mask把猫耳也划进盘，错误会同时进入生成条件与边界预测，最后解码器并不保证能纠正。')
    text += '## 4. 为什么显式生成一个二维SDF，而不只生成RGB\n'
    text += pair(3, '§3.2; §4.3',
        '二值mask内部大块区域都等于1，池化后容易丢掉离轮廓还有多远；SDF用到边界的带符号距离表达形状，池化后仍可能保留连续变化。GEODE在32×32潜在网格上把4通道外观与1通道形状联合去噪，形状通道由完整mask的SDF经8倍平均池化和系数4缩放构造。',
        'A binary mask is constant over much of its interior and can lose distance-to-boundary information after pooling. An SDF encodes signed boundary distance and can retain variation. GEODE jointly denoises four appearance channels and one shape channel on a 32×32 latent grid; the shape target comes from an 8-fold average-pooled full-mask SDF scaled by four.',
        '这不是三维SDF：只有图像平面上的每个位置到2D轮廓的距离。示意两个8×8小块都完全在盘里，二值池化都给1；若它们离盘边远近不同，SDF平均值可不同。连续距离让局部噪声下的形状变化更可学习。但原文没有充分交代SDF符号、归一化与实现细节；不能据此承诺复现时某数值就代表多少毫米，或直接照搬为3D体素距离。')
    text += equation(4, '§4.3 target and diffusion definitions', r'\begin{aligned}z_0&=[z_0^x;z_0^s],\\z_0^s&=\gamma\mathcal P(\operatorname{SDF}(m_a)),\\z_t&=\sqrt{\bar\alpha_t}z_0+\sqrt{1-\bar\alpha_t}\,\epsilon,\\\gamma&=4.\end{aligned}',
        r'**这是训练噪声构造。** $\mathcal P$为平均池化，$z_0^x$是完整物体外观的VAE潜变量；$\epsilon$是高斯噪声，$\bar\alpha_t$是累计保留信号比例。推理没有完整mask输入，而是从噪声反向采样。\n\n**手算（仅一个潜在坐标的示意）：** 取$z_0=2$、$\bar\alpha_t=0.64$、$\epsilon=1$，得到$z_t=0.8\times2+0.6\times1=2.2$。若删掉噪声项，只剩1.6，就不再训练“从带噪状态恢复”的同一任务。2与2.2不是像素长度；形状缩放4也不是把物体放大4倍。')
    text += pair(4, '§4.3 shape-conditioned appearance; Eq.(1)',
        '共享U-Net先给出特征，形状头预测形状噪声，并生成FiLM缩放与偏移来调制外观头。形状先参与计算、再引导外观，但两者仍处于同一联合扩散状态；“disentangled”指潜在通道与输出头分开，不是证明统计独立。',
        'A shared U-Net produces features. The shape branch predicts shape noise and FiLM scale/shift parameters that modulate the appearance branch. Shape is computed first but both remain in one joint diffusion state. Here, disentanglement means separate latent channels and heads, not proven statistical independence.',
        '浅盘形状候选若更接近实心椭圆，外观分支就沿这份结构画盘面；若形状错成环，调制也可能稳定地传播这个错。因果链是输入条件→共享特征/形状表示→形状噪声监督→调制外观去噪→更形状一致的提案→错误形状同样会影响RGB。')
    text += equation(4, 'Eq.(1)', r'\begin{aligned}h_s&=H_s(h_t),\\\hat\epsilon_s&=W_s(h_s),\\(a_f,b_f)&=W_f(h_s),\\\hat\epsilon_r&=H_r\big((1+a_f)\odot h_t+b_f\big).\end{aligned}',
        r'**变量/行为：** $h_t$是共享特征，$H_s,W_s$是形状支路，$W_f$给出逐特征的缩放残差与偏移，$H_r$输出外观噪声。它不是给mask乘一个固定权重。\n\n**就近手算（教学标量）：** $h_t=2,a_f=0.5,b_f=-1$，调制后$(1+0.5)\times2-1=2$；若$h_t=4$则结果5。设$a_f=b_f=0$时恢复原共享特征，删除了这条形状→外观的信息路径，但未删除独立形状头。两种删法的实验不能混为一谈。')
    text += pair(4, '§4.3 self-conditioning and inference',
        '训练时以0.5概率把单步估计的干净形状作为停止梯度的self-conditioning反馈给U-Net；推理联合采样外观和形状。形状结果是供后续解码器使用的提案，不直接作为最终mask。论文使用8步DDIM、3个样本再多数投票。',
        'During training, a detached one-step clean-shape estimate is fed back as self-conditioning with probability 0.5. Inference jointly samples appearance and shape. The shape proposal is not the final mask. The reported inference uses eight DDIM steps, three samples, and majority voting.',
        '停止梯度意味着不沿反馈估计再反传，并不使形状无误；连续步骤可维持一致的错。3次采样也不构成未知区多解的校准：若三次都受同一盘形先验支配，多数票只会更稳定地选中同一候选。8×3是去噪轨迹步数口径，不等于24张独立传感器图像。')
    text += '## 5. 从哪里接：DA3特征和边界预测器\n'
    text += equation(4, 'Eq.(2)', r'\begin{aligned}\hat b^+&=P_+(x,m_v,g)\in[0,1]^{H\times W},\\g&=\Phi_{\mathrm{geo}}(x).\end{aligned}',
        r'**性质：** $\Phi_{\mathrm{geo}}$是冻结DA3编码器；$P_+$是以边界标签监督的预测器。这是推理映射定义；其监督仍来自训练完整mask。概率0.8表示模型输出，不等于已核实80%的隐藏形状正确。')
    text += pair(4, '§4.4; §4.5 boundary training',
        '边界预测器用原图、可见mask和冻结DA3特征，在可见轮廓窄带中以class-balanced BCE与soft Dice学习。训练后冻结。最终分割时用的是预测边界而非真值边界，所以整条系统仍受边界误判限制。',
        'The boundary predictor uses the image, visible mask, and frozen DA3 features, trained with class-balanced BCE and soft Dice in a narrow band around the visible contour. It is then frozen. Segmentation uses its predicted boundary, not ground truth, so boundary errors remain a system limitation.',
        '为什么窄带有意义：问题是哪些可见边“继续向后”，而非对全图每个位置重新猜一个物体。为什么仍会失效：猫与盘颜色接近、细盘沿被mask漏掉、透明反光导致单目几何错，都会把错误续接点送入解码器。BCE的类别平衡缓解大量负像素压倒正像素，但不能让错误标注变真。')
    text += '## 6. 最后输出不是SDF阈值：11通道解码器\n'
    text += equation(4, 'Eq.(3) and mask threshold', r'\begin{aligned}u_0=[&U(\hat z_0^x);U(\hat z_0^s);\\&U(z_v^x);m_v;\hat b^+],\\p_a={}&D_{\mathrm{seg}}(u_0),\\\hat m_a={}&\mathbb I[\sigma(p_a)>0.5].\end{aligned}',
        r'**逐项数通道：** 提案外观4 + 提案形状1 + 原图外观4 + 可见mask1 + 预测边界1 = 11。$U$是双线性上采样对齐分辨率；$p_a$是logit，$\sigma$后再以0.5取mask。上采样不会补回新的细节观测。\n\n**手算（输出层示意）：** 某像素logit为0.4，$\sigma(0.4)\approx0.599>0.5$，输出1；logit为−0.4则约0.401，输出0。这里不是将“距离大于0”直接当最终mask。把形状通道删掉后依然可输出mask，但决策少了一份显式轮廓提案。')
    text += pair(4, '§4.4 decoder rationale',
        '提案回答整体可能长什么样；原图外观保存生成未必忠实复制的可见证据；可见mask标记已知目标区域；positive-boundary标记应向隐藏区延伸的位置。解码器联合这些信息直接预测mask，而不是对生成RGB的白色背景做简单阈值分割。',
        'The proposal supplies global plausibility; the observed-image latent preserves evidence that generation may not reproduce faithfully; the visible mask identifies the known object region; and the positive boundary marks where it should extend. A learned decoder combines them rather than thresholding a generated white background.',
        '浅盘的白盘面即使接近白背景，解码器还可使用形状和原图证据，绕开颜色代理错误。但这不是硬约束系统：原文的输入拼接并没有数学保证可见mask一定被包含，也没有保证生成与几何线索冲突时总优先服从证据。应专门测量可见区域被误删、边界冲突、先验覆盖证据三类错误。')
    text += '## 7. 两阶段训练究竟优化什么\n'
    text += equation(5, 'Eq.(4)', r'\begin{aligned}\mathcal L_{\mathrm{comp}}={}&\mathcal L_{\mathrm{rgb}}+\lambda_s\mathcal L_{\mathrm{shape}}\\&+\lambda_a\bar\alpha_t\mathcal L_{\mathrm{aux}},\\\lambda_s={}&1,\quad\lambda_a=0.5,\\\mathcal L_{\mathrm{aux}}={}&\mathcal L_{\mathrm{Dice}}(\hat m_s,m_a)\\&+0.5\mathcal L_{\mathrm{BCE}}(\hat m_s,m_a).\end{aligned}',
        r'**来源与作用：** RGB与shape项是噪声预测MSE；辅助项从预测干净形状映射到图像空间并与完整mask比较，约束形状含义。$\bar\alpha_t$在高噪声时减小不可靠形状估计的影响。SDF符号/归一化与sigmoid的实现细节不足，不补造。\n\n**手算（损失示意）：** 设RGB项0.2、shape项0.3、aux项0.4。$\bar\alpha_t=0.8$时总损失$0.2+0.3+0.5\times0.8\times0.4=0.66$；高噪声取0.1则0.52。删去噪声权重、直接给0.5系数，总值恒为0.70，高噪声不可靠辅助监督也一样强。这里只比较目标权重，不是实际训练结果。')
    text += equation(5, 'Eq.(5)', r'\begin{aligned}\mathcal L_{\mathrm{seg}}={}&\mathcal L_{\mathrm{BCE}}^w(p_a,m_a)\\&+\lambda_d\mathcal L_{\mathrm{Dice}}(\sigma(p_a),m_a),\\\lambda_d={}&1.\end{aligned}',
        r'**训练而非推理拟合：** 分割阶段冻结completion与边界模块，仅更新分割解码器。$w$表示加权BCE，不能从未写出的实现推定每个权值。Dice约束整体重叠，BCE处理逐像素分类；移除Dice并非移除整个形状支路。推理不拿测试完整mask反复优化这个loss。')
    text += pair(5, '§4.5; §5.1 setup',
        '完成模型先在837K合成遮挡/完整物体对上训练10个epoch；full GEODE另外用COCO-A训练边界和解码器，解码器训练25个epoch。COCO-A的5000图像按2500/1250/1250划分；BSDS-A测试200图、KINS 7517图。论文训练配置是2张A100、有效batch 128。',
        'Completion is trained on 837K synthetic occluded/full-object pairs for ten epochs. Full GEODE additionally trains the boundary predictor and decoder on COCO-A; decoder training lasts 25 epochs. COCO-A has 5000 images split 2500/1250/1250; BSDS-A tests on 200 images and KINS on 7517. The reported training uses two A100 GPUs and effective batch size 128.',
        '不要把合成预训练、COCO-A有标签适配和完全zero-shot混成一种预算。GEODE-Comp不做COCO-A适配，仍用生成RGB非白阈值取mask；full GEODE加了解码器与边界监督。因此full比Comp高，包含表示、监督和输出路径的共同变化，不是凭一个SDF就解释全部提升。本地未运行训练或推理，未启动GPU。')
    text += '## 8. 读实验：先问哪个问题，再看哪一组对照\n'
    text += pair(6, '§5.1 metrics; Table 1',
        '论文的amodal IoU把数据集交并集累计后相除；invisible IoU只在去掉可见区域后的mask上计算。可见区域大时完整mask分数可能掩盖隐藏区错误，因此两项应一起读，且不能自动把这里的mIoU解释成逐实例IoU算术平均。',
        'The reported amodal IoU aggregates intersections and unions across the dataset. Invisible IoU evaluates masks with the visible region removed. A large visible region can conceal hidden-region errors in the full-mask score, so both matter; the label mIoU here should not automatically be read as an arithmetic mean of per-instance IoUs.',
        '教学例：可见90像素、隐藏10像素；完全不补隐藏也可能得到90/100=0.9的整体IoU，却是0的隐藏区IoU。这个分母效应不是网络突然学会补全。与3D任务连接时也要分别报已观测与从未观测表面，不能只给全场景平均Chamfer。')
    text += '''
<a id="T001"></a>

**Table 1文字摘录，p.6；每格为 amodal / invisible IoU（%，越高越好）。只摘录三个机制相关行，不是全排行榜。**

| 方法/监督条件 | COCO-A | BSDS-A | KINS |
|---|---:|---:|---:|
| pix2gestalt，completion-first | 81.75 / 52.22 | 82.42 / 55.97 | 74.08 / 22.62 |
| GEODE-Comp，无COCO-A适配 | 83.93 / 54.98 | 84.24 / 56.08 | 75.91 / 37.37 |
| GEODE，COCO-A监督适配 | 91.99 / 73.40 | 89.50 / 68.86 | 88.77 / 49.70 |

'''
    text += pair(6, 'Table 1; §5.2',
        '问题一是显式形状能否帮助completion-first输出：GEODE-Comp与pix2gestalt更接近这个比较。问题二是有COCO-A监督的full模型能否进一步提高：COCO-A隐藏IoU达到73.40。跨数据集仍有边界：KINS中SDAmodal的amodal IoU为91.61，SAMBA的invisible IoU为50.71，都高于GEODE对应项，不能写成所有场景均最好。',
        'For completion-first output, GEODE-Comp versus pix2gestalt is the closer shape-representation comparison. The supervised full model reaches 73.40 invisible IoU on COCO-A. Generalization remains limited: on KINS, SDAmodal has 91.61 amodal IoU and SAMBA 50.71 invisible IoU, above the corresponding GEODE scores. It is not best on every dataset and metric.',
        '表格支持原文条件下的性能差异，不证明真实世界未知拓扑，也不把监督较多的full系统归因为单一新模块。代码尚未核实可运行，独立种子重复和端到端延迟也未在本地验证。')
    text += '''
<a id="T002"></a>

**Table 2关键消融摘录，p.6，COCO-A，amodal / invisible IoU（%）：**

| 配置 | 结果 | 实际新增/删除功能 |
|---|---:|---|
| baseline | 81.75 / 52.22 | 原completion-first路径 |
| + SDF | 83.93 / 54.98 | 形状通道及其相关训练路径 |
| + decoder | 85.03 / 57.68 | 学习分割输出，不再只靠RGB阈值 |
| + SDF + decoder | 86.29 / 59.19 | 全局形状提案与学习解码结合 |
| + predicted boundary（full） | 91.99 / 73.40 | 局部续接边界指导 |

'''
    text += pair(6, 'Table 2; §5.3 ablation',
        '在SDF+decoder上再加边界，隐藏IoU从59.19升到73.40，即14.21个百分点；这不是相对提升14.21%。无completion的变体为85.92/67.03，仍明显有能力，说明局部输入并不弱。预测边界替代raw DA3特征的差值是amodal +0.40、invisible +2.91个百分点。',
        'Adding boundary guidance to SDF plus decoder raises invisible IoU from 59.19 to 73.40, or 14.21 percentage points, not 14.21 percent relative improvement. The no-completion variant scores 85.92/67.03, showing strong local inputs. Predicted boundary versus raw DA3 features gives +0.40 amodal and +2.91 invisible percentage points.',
        '能回答的是局部边界路径在这些训练条件下很有用；不能回答“DA3一定理解真实三维遮挡”或“全局生成不可替代”。无completion同时去掉了生成外观与生成形状这份提案，不是只删掉FiLM。若要更强机制结论，还要匹配特征维度、参数量、边界监督和训练预算，并报告重复方差。')
    text += '## 9. 带着问题看图，而不是只看Ours列\n\n<a id="F002"></a>\n\n![原文Figure 3第三行，猫遮挡浅盘的completion-first比较，PDF第7页](assets/plate-comparison.png)\n'
    text += pair(7, 'Figure 3 third-row crop',
        '从左到右看输入、可见mask、pix2gestalt外观及mask、GEODE外观及mask、GT完整mask。盘沿可见，但中部被猫遮住；基线的mask像一个环，作者方法更接近实心盘的投影。图同时展示外观与mask，避免把好看的RGB误当正确边界。',
        'Read left to right: input, visible mask, pix2gestalt appearance and mask, GEODE appearance and mask, then the full-mask ground truth. The rim is visible while the cat hides the center. The baseline mask resembles a ring, while the proposed result is closer to the filled projection. Appearance and mask are both shown, so visual plausibility is not mistaken for boundary accuracy.',
        '黑白mask中白是目标、黑是背景；RGB图的白色背景不能照此直接解释。先对比两列外观，再对比相邻mask，最后对GT；这说明该例中颜色取mask存在危险，不是证明所有白物体都会失败。图没有独立扫描，也没有显示猫后盘的真实厚度。')
    text += '\n<a id="F003"></a>\n\n![原文Figure 4第三行，完整投影横向延伸的COCO-A样例比较，PDF第7页](assets/thin-object-comparison.png)\n'
    text += pair(7, 'Figure 4 third-row crop',
        '这行比较输入、可见mask、SDAmodal、SAMBA、GEODE和GT，该行目标的完整投影横向延伸；这里不据小图判定物体类别。半透明叠加表示预测的完整区域，不是深度误差或置信度热图。不同方法的扩张范围明显不同，适合观察“从哪里续接”与“续多远”是否同时合理。',
        'This row compares input, visible mask, SDAmodal, SAMBA, GEODE, and ground truth. The target\'s full projection extends horizontally; its object class is not inferred from this small crop. Transparent overlays show predicted full regions, not depth error or confidence. The different extents help inspect whether attachment and continuation length are both plausible.',
        '这仍是作者选择的定性样例，不是失败率统计。最强反例应另构造：两件物体可见部分与遮挡边界完全一致，却有不同隐藏长度或内孔。局部锚点再准确也无法区分这两个真解，生成只能选择先验；图里的GT不能变成测试时可用信息。')
    text += '## 10. 对你的三项任务，具体怎么接，哪里不能接\n'
    text += pair(7, 'Conclusion/limitations; following plans are our hypotheses',
        '作者结论是全局形状提案与局部positive-boundary互补；作者也指出特定数据集监督会削弱跨域迁移，并把视频扩展列为未来工作。本文没有完成三维重建或三维amodal验证。下面的三项方案是我们的未运行迁移计划，不是作者结果。',
        'The paper concludes that global shape proposals and local positive-boundary guidance are complementary. It acknowledges dataset-specific supervision can reduce transfer and leaves video extension for future work. It does not validate 3D reconstruction or 3D amodal completion. The next three plans are our unrun transfer hypotheses, not reported results.')
    text += '''
### A. 二维完整mask：直接相关；隐藏外观仍需另验

**目标输入与插入点：** 猫挡浅盘的RGB + 可见mask；在既有amodal生成器输出到mask的接口插入二维形状通道及positive-boundary解码器。输出完整mask，同时保留生成候选与边界概率，不把投票mask当校准概率。

**训练与成本：** 合成完整/遮挡mask监督SDF、完整mask监督decoder，真实遮挡标注校准局部边界；观察输入mask误差时应另做噪声训练。成本增加形状支路、DA3特征、decoder与3条去噪轨迹；本地未测显存/延迟，不能承诺低成本。隐藏外观须另报颜色/纹理真值，不用mask IoU代替。

**必要条件及反例：** 完整mask一致、遮挡拓扑和类别先验接近训练域；透明物、孔洞、细杆和截断出画会破坏“边界后应续接”的简单解释。同一可见盘沿配不同隐藏把手时，仅图像不可辨。

### B. 可见三维重建：只转移证据门控，不把2D SDF升格成3D

**目标输入与位置：** 有标定相机的RGB-D短视频中被箱子挡住的椅子。在深度融合前，把各视角的可见mask/边界与深度一致性、实例身份一起作为射线资格判断；输出经独立深度支持的点/面和未确认区域，而非把GEODE补全mask内每点都造深度。

**监督、损失与成本：** 真实深度重投影、跨视角对应和已知自由空间约束；边界是软提示，不覆盖传感器测量。多一份DA3/边界推理及投影检查，存每点来源。跨帧物体变形、身份切换或位姿漂移会把错误2D对应放大为重复面；未知区不得当自由空间删掉。

### C. 完整三维amodal：只借“提案+锚点”，还缺可识别性

**目标输入与位置：** 两张带位姿RGB-D只见椅子正面，背撑始终被柜子挡住。三维SDF/occupancy生成器先给多个背撑候选，再用可见深度、自由空间、跨视角轮廓和可验证接触筛选；表面token标 measured / prior / unknown。2D边界只约束各视图投影，不能指定唯一背面。

**训练、损失与成本：** 同实例完整扫描监督隐藏表面，外加可见深度/空域/重投影约束；保留多候选并校准集合覆盖。成本为三维生成、体积/网格存储、多视角渲染，远高于多一个2D通道。最危险错配是把学习几何当传感器几何、把孔洞填平、把相同前视下不同背撑全部压成常见模板。缺独立扫描时只能称合理生成，不能称真实恢复。

### 同预算的最小判别实验（未运行）

一周先做小型离线诊断，不承诺一周复现837K预训练。选有完整扫描且有真实遮挡的实例，固定对象划分、相机数、参数/训练步数、候选数、生成预算及边界标注预算。对照：①直接使用现有生成提案/源路径；②目标改造：边界+来源门控；③删除边界但保留同维替代特征与参数；④边界监督相同但不做来源区分。2D报可见/隐藏IoU与边界F1；可见3D报深度/空域冲突；完整3D报从未观测表面误差、候选覆盖、校准和成本。

阳性：在真实结构相关遮挡而非只随机挖洞上，隐藏指标提高且可见误差不增；阴性：只整体IoU/外观更好、隐藏几何不变或更差，说明先验和指标代理主导；无信号：所有视角未提供区分真背撑的证据、真候选不在候选集、扫描不同实例，均不可据此宣称模块有效或无效。额外oracle边界只作诊断上限，不能混入正式推理成绩。

## 11. 三个有判别力的后续idea（均未运行）

1. **检验隐含前提：边界信息究竟来自几何，还是COCO-A类别记忆？** 固定图像/mask，分别打乱DA3特征的空间位置、只换类别外观、保留轮廓换遮挡物；匹配参数与训练步数，对比边界F1、隐藏IoU和边界oracle上限。假设：若空间几何确有作用，打乱几何应比保持几何换纹理更伤性能。阳性支持空间证据路径；阴性提示类别/纹理代理；无信号可能因解码器完全忽略该支路。贡献是验证机制而非再堆模块；风险是编辑改变了真实遮挡关系，需人工核查。与原文关系：挑战boundary线索的解释。
2. **反事实失败诊断：相同可见输入、不同隐藏拓扑。** 成对渲染前视完全相同但有/无背撑的椅子，扫遮挡率和边界预测质量，比较单mask、3样本投票与多候选集合。假设：无新证据时系统应暴露多解，不应靠多数票假装确定。阳性是集合覆盖而非单猜提高；阴性是自信错选常见背撑；无信号是渲染泄露区分线索或候选均缺真解。贡献是分离合理性与可识别性；风险是合成对不代表自然分布。与原文关系：补足其单输出/投票证据边界。
3. **连接三维：边界候选可被新视角撤回吗？** 用前两帧生成背撑候选，第三帧真实揭示背面；在相同相机和渲染预算下比较硬写入、软先验和可撤回来源标签。假设：可撤回提案减少错误几何在融合中的自强化。记录新证据冲突、修正步数、可见表面保持和隐藏扫描误差。阳性为冲突和真值误差一起下降；阴性是外观变好但几何未改；无信号是第三帧仍没见到争议区域。贡献是将2D提案/锚点推广为可修订3D状态；风险是身份/位姿错被误当反证。与原文关系：非增量地改变一次性补全为可证伪状态估计。

## 12. 术语：理解它改变了哪一条信息路径

| 术语 | 直觉、根因与作用 | 删掉后的行为与最危险场景 |
|---|---|---|
| amodal mask | 当前视图下含隐藏区域的物体投影；解决可见mask截断，不等于3D表面 | 只输出可见碎片；标注本身不唯一时须保留边界 |
| positive boundary | 可见轮廓里需要继续的一段；在表示/解码中标记续接位置 | 无法区分遮挡边与真实边；透明、反光、出画截断尤其危险 |
| 2D SDF | 到2D轮廓的带符号距离；缓解池化后二值饱和，在loss中学习结构 | 形状又主要藏在颜色里；孔洞/细杆在32×32瓶颈可消失；不是3D距离 |
| FiLM | 用形状特征调整外观特征的缩放/偏移；让几何提案影响RGB去噪 | 失去该形状→外观路径；错形状也能被一致传播 |
| self-conditioning / detach | 把上一步估计作为提示但不经反馈反传；减轻步骤间不一致 | 去掉后需重新估计形状；有偏初始估计可能被重复强化 |
| DDIM | 从噪声走少量反向步骤的采样方式；不是额外相机测量 | 更换步数会改预算与提案质量；少步误差和多采样相关性须测 |
| BCE / Dice | 逐像素分类与区域重叠的互补监督；分别影响边界/整体 | 去一项会改优化而非删除整个模块；小隐藏区域仍可能被总指标淹没 |
| identifiability 可识别性 | 多个隐藏结构是否会产生同一观测；属于信息限制，不是优化没收敛 | 不处理就把先验选择冒充恢复；相同正面不同背撑是反例 |

## 13. 深层诊断卡与最终边界

| 层级 | 诊断 |
|---|---|
| 表面症状 | 完整外观像物体，mask却成环、吞背景或续接太短 |
| 第一层根因 | 颜色取mask与形状目标错配；局部边界不知道哪段被遮挡 |
| 第二层根因 | 表示把形状藏于RGB，池化丢距离；单视图对隐藏结构存在不可观测多解，训练/测试遮挡机制不一致 |
| 方法作用点 | 联合外观/2D SDF提案、形状调制、局部边界监督、11通道学习解码 |
| 隐含前提 | 完整mask/边界标注可信；DA3线索在目标域仍有用；训练先验包含真形状模式 |
| 失败触发器 | 细杆与内孔、透明反光、输入mask错、未知类别、出画截断、相同可见输入的不同隐藏结构 |
| 迁移必要条件 | 明确2D/3D变量差异；可靠相机/对应；独立扫描；已测量/先验/未知分离；匹配候选与计算预算 |
| 反证实验 | 空间打乱几何特征、同观测不同背撑、新视角推翻旧候选；隐藏指标与可见指标分开 |
| 证据边界 | 9页主文和关键图表公式已核；补充材料未取得；代码/正式发表未核；未本地复现，三维迁移全为研究假设 |

**真正留下的结论：** 对二维amodal，把“整体像什么”与“应从哪段可见边继续”放进不同但可交互的信息路径，有原文实验支持。它没有绕过隐藏区域的不可识别性，也没有把二维mask补全变成真实三维恢复。这正是值得迁移、也必须限制迁移的地方。

**出处：** [arXiv记录](https://arxiv.org/abs/2612.01731) · [v1 HTML](https://arxiv.org/html/2612.01731v1) · [研究长文](../geode.md) · [来源映射](source_map.json) · [提取与许可说明](translation_notes.md)。
'''
    text += '\n## 公式索引\n\n| 读本锚点 | 原文位置 |\n|---|---|\n'
    text += '\n'.join(f"| [{e['id']}](#{e['id']}) | p.{e['page']} {e['original_number']} |" for e in EQUATIONS) + '\n'
    text = text.replace('删去交集，100个边缘全被视作续接点', '若不区分positive而把整条可见轮廓作为续接标签，100个边缘就全被视作续接点')
    return text


def crop_assets():
    assets = RD / 'assets'
    assets.mkdir(parents=True, exist_ok=True)
    doc = fitz.open(WORK / 'download-cache/GEODE-2612.01731v1.pdf')
    # Coordinates are in PDF points, checked on full-page renders.
    crops = [(5, (52, 52, 560, 256), 'architecture.png'),
             (7, (57, 162, 555, 210), 'plate-comparison.png'),
             (7, (57, 389.5, 554, 450.5), 'thin-object-comparison.png')]
    figures = []
    for index, (p, box, name) in enumerate(crops, 1):
        doc[p-1].get_pixmap(matrix=fitz.Matrix(3, 3), clip=fitz.Rect(*box)).save(assets / name)
        figures.append(dict(id=f'F{index:03d}', page=p, file=f'assets/{name}', crop_pdf_points=box,
                            caption_block=['S005', 'S015', 'S016'][index-1],
                            source='Figure 2 architecture only' if index==1 else f'Figure {index+1} third row only',
                            use='limited figure excerpt for close methodological criticism, not full-article republication'))
    return figures


def render_reader(md, mapping):
    previous.READER = RD / 'paper.md'
    previous.READER_HTML = ROOT / 'docs/html/longform/2026-12/geode-reader.html'
    stats = previous.build_reader_html(mapping)
    output = previous.READER_HTML.read_text(encoding='utf-8')
    output = output.replace('agt-reader/', 'geode-reader/').replace('2026-12/agt.md', '2026-12/geode.md')
    output = output.replace('2612.12136v1', '2612.01731v1').replace('AGT · 图文双语精读', 'GEODE · 图文双语精读')
    soup = BeautifulSoup(output, 'html.parser')
    for link in soup.select('main a[href]'):
        href = link['href']
        if not href.startswith(('#','https:','http:','mailto:')):
            path, sep, fragment = href.partition('#')
            target = (RD / path).resolve()
            link['href'] = os.path.relpath(target, previous.READER_HTML.parent).replace(os.sep,'/') + (sep+fragment if sep else '')
    for link in list(soup.select('.source-nav a')):
        if link.get('href') == '#guide-start':
            link.decompose()
    aside = soup.select_one('.contents')
    aside.find('strong', recursive=False).decompose()
    details = soup.new_tag('details', attrs={'class': 'reader-toc', 'open': ''})
    summary = soup.new_tag('summary')
    summary.string = '目录'
    details.append(summary)
    for child in list(aside.contents):
        details.append(child.extract())
    aside.append(details)
    style = soup.new_tag('style')
    style.string = '.reader-toc>summary{cursor:pointer;font-weight:600;padding:8px 0}.source-nav{display:flex;flex-wrap:wrap;gap:8px}.source-nav>strong{flex-basis:100%}'
    soup.head.append(style)
    script = soup.new_tag('script')
    script.string = 'if(matchMedia("(max-width:900px)").matches)document.querySelector(".reader-toc").open=false;'
    soup.body.append(script)
    stats['page_links'] = len(soup.select('.source-nav a'))
    write(previous.READER_HTML, str(soup))
    return stats


if __name__ == '__main__':
    manuscript = make_reader()
    figures = crop_assets()
    write(RD / 'paper.md', manuscript)
    mapping = dict(paper_title='Where and How Far: Geometry-Aware Completion for Amodal Segmentation',
                   arxiv='2612.01731v1', source_format='pdf-text', date=DATE,
                   source_pdf_sha256=sha(WORK / 'download-cache/GEODE-2612.01731v1.pdf'),
                   pages=[dict(page=p, block_ids=[b['id'] for b in BLOCKS if b['page']==p],
                               status='read; references not reproduced' if p>=8 else 'read; independent companion coverage') for p in range(1,10)],
                   blocks=BLOCKS, equations=EQUATIONS, figures=figures, bilingual_pairs=[],
                   tables=[dict(id='T001',page=6,source='Table 1 selected three rows and six metric columns'), dict(id='T002',page=6,source='Table 2 selected mechanism ablations')],
                   glossary=[dict(term=x) for x in ['amodal mask','positive boundary','2D SDF','FiLM','self-conditioning','DDIM','BCE','Dice','identifiability']],
                   rights=dict(mode='independent commentary with limited attributed visual excerpts', full_text_translation=False,
                               original_source_units_preserved=False, source_text_reproduced=False,
                               license='arXiv nonexclusive; no full republication permission verified'),
                   omissions=['full related-work text','full references pp8-9','full figures 1,3,4','supplement unavailable','code not verified runnable'])
    stats = render_reader(manuscript, mapping)
    save(RD / 'source_map.json', mapping)
    save(WORK / 'reader-stats.json', stats)
    write(RD / 'translation_notes.md', '''# GEODE 提取、释义与许可说明

- 来源为arXiv:2612.01731v1的9页可选文本PDF；与HTML、逐页渲染交叉读取。p.8–9为参考文献，未逐条翻译；主文不按句复制，而按论证路径独立讲解。
- 原文未核到允许全文再版的CC许可；这里不是完整翻译，不使用“Original”标签误称英文原文。中英都是独立释义，中文教学解释另列。图注并入与图相邻的中英来源块。
- 仅三个相关图像局部：p.5 Figure 2架构、p.7 Figure 3第三行、p.7 Figure 4第三行。裁剪坐标记入source_map；上下文、原页与省略范围可追溯。数表为有条件/单位的文字摘录，未复制全表。
- 公式为教学所需关键定义与原式；按读本E001起编号，另记原式编号。公式从PDF核对，长式按逻辑分行；非正式原式的噪声/目标定义注明章节。示意计算明确非作者实验。
- 补充材料未取得；SDF符号/归一化与具体实现细节未充分说明，不臆补。无OCR缺页；没有把未取得补充材料当已读。
- 2D SDF不是3D SDF；DA3特征不是独立传感器观测；GEODE-Comp与full GEODE监督不同；mIoU按作者数据集聚合口径读。源码、模型运行、重复种子、实际显存/延迟未核。
- 所有任务改造、反事实与idea未运行；无GPU。source_map保存发布中英块的实际文本，额外教学说明仍标明为我们的解释。
''')
    print(json.dumps(stats, ensure_ascii=False))
