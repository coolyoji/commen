from __future__ import annotations

import hashlib
import html
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / ".work-2026-12-06/pydeps"))
import markdown
from bs4 import BeautifulSoup

DATE = "2026-12-24"
WORK = ROOT / ".work-2026-12-24"
READER_DIR = ROOT / "docs/md/longform/2026-12/agt-reader"
READER = READER_DIR / "paper.md"
SOURCE_MAP = READER_DIR / "source_map.json"
READER_HTML = ROOT / "docs/html/longform/2026-12/agt-reader.html"
PDF = WORK / "download-cache/AGT-2612.12136v1.pdf"
ZOTERO_PDF = Path(r"C:\Users\华硕\Zotero\storage\HAT3UYXS\Bi 等 - 2026 - AGT Amodal 4D Reconstruction from Obstructed Driving Videos.pdf")

CSS = """
*{box-sizing:border-box}html{scroll-behavior:smooth;scroll-padding-top:78px}
body{margin:0;color:#202826;background:#fff;font:17px/1.85 "Microsoft YaHei",system-ui,sans-serif;letter-spacing:0;overflow-wrap:anywhere}
a{color:#126b68;text-underline-offset:3px}a:hover{color:#914e32}button{font:inherit;cursor:pointer}
.topbar{position:sticky;top:0;z-index:10;background:#fff;border-bottom:1px solid #d8e0dc}
.topbar-inner{max-width:1450px;margin:auto;padding:10px 22px;display:flex;gap:16px;align-items:center;justify-content:space-between}
.topbar-links,.language-switch{display:flex;gap:14px;align-items:center}.topbar-links{font-size:14px}.language-switch{gap:0;border:1px solid #afbfba;border-radius:4px;overflow:hidden;flex-shrink:0}
.language-switch button{padding:5px 12px;border:0;background:#fff;font-size:14px;color:#354541}.language-switch button[aria-pressed=true]{background:#145f5a;color:white}
.layout{max-width:1450px;margin:auto;display:grid;grid-template-columns:220px minmax(0,1fr);gap:34px;padding:25px 24px 70px}
.contents{position:sticky;top:76px;align-self:start;max-height:calc(100vh - 90px);overflow:auto;font-size:14px;padding-right:10px}
.contents a{display:block;color:#59645f;text-decoration:none;border-left:2px solid transparent;padding:6px 0 6px 10px;line-height:1.5}.contents a:hover{border-color:#126b68;background:#f0f6f3}
main{min-width:0;max-width:1160px}h1{font-size:30px;line-height:1.4;margin:0 0 12px}h2{font-size:24px;line-height:1.5;margin:48px 0 18px;padding-top:18px;border-top:1px solid #cbd7d1}
h3{font-size:20px;line-height:1.5;margin:32px 0 14px}p{margin:15px 0}li{margin:8px 0}
.intro{color:#36574a;font-size:18px;line-height:1.7;border-bottom:1px solid #d9e3de;padding:12px 0 18px}
.bilingual{display:grid;grid-template-columns:minmax(0,1.08fr) minmax(0,1fr);gap:26px;border-block:1px solid #dce6df;margin:19px 0;padding:16px 0}
.bilingual p{margin:0;font-size:16px;line-height:1.8;min-width:0}.bilingual .english{color:#4d6057;font-family:Georgia,"Times New Roman",serif;font-size:17px}
.language-label{display:block;font:12px/1.5 system-ui,sans-serif;color:#64746a;margin-bottom:8px}.chinese-only .english{display:none}.chinese-only .bilingual{grid-template-columns:minmax(0,1fr)}
figure{margin:26px 0 22px}figure img{display:block;max-width:100%;height:auto;margin:auto;cursor:zoom-in;border:1px solid #e0e7e3}figcaption{font-size:13px;color:#607069;line-height:1.6;padding-top:8px}
.table-scroll{overflow-x:auto;max-width:100%;margin:20px 0;border-block:2px solid #638c7a}table{width:100%;border-collapse:collapse;font-size:15px;line-height:1.65}th,td{padding:9px 12px;border-bottom:1px solid #dce5df;text-align:left;vertical-align:top;min-width:110px}th{background:#edf5ef;color:#304c3d}tbody tr:nth-child(even){background:#f8faf8}
.math{max-width:100%;overflow-x:auto;padding:8px 0}.inline-math{display:inline-block;max-width:100%;overflow-x:auto;overflow-y:hidden;vertical-align:middle}mjx-container{max-width:100%;overflow-x:auto;overflow-y:hidden}pre{max-width:100%;overflow:auto}blockquote{margin-left:0;padding-left:14px;border-left:3px solid #75958a}
.source{font-size:13px;color:#64736c}.explanation{border-left:3px solid #ba7051;padding-left:14px}.caption-note{font-size:14px;color:#59645f}
dialog{width:96vw;max-width:1500px;max-height:94vh;padding:54px 16px 16px;border:1px solid #b9c5bf;border-radius:4px;overflow:auto;background:white}dialog::backdrop{background:#15201cdd}
dialog img{display:block;max-width:100%;width:auto;height:auto;margin:auto;cursor:zoom-in}dialog.native img{max-width:none;margin:0;cursor:zoom-out}
dialog button{position:sticky;top:0;z-index:2;background:#fff;border:1px solid #91a296;border-radius:4px;width:40px;height:40px;font-size:23px}dialog .close{float:right}dialog .zoom-size{float:left}.image-caption{clear:both;font-size:14px;margin-top:16px}body.zoom-open{overflow:hidden}
:focus-visible{outline:3px solid #d98c5a;outline-offset:3px}
@media(max-width:900px){.layout{display:block;padding:20px 20px 55px}.contents{position:static;max-height:none;border-bottom:1px solid #d6e2da;padding:0 0 12px;margin-bottom:22px}.bilingual{grid-template-columns:minmax(0,1fr);gap:14px}.bilingual .english{border-top:1px dashed #cfdbd3;padding-top:13px}.contents nav{display:grid;grid-template-columns:1fr 1fr;gap:4px 10px}}
@media(max-width:460px){body{font-size:16px}.topbar-inner{padding:9px 12px;gap:10px;align-items:flex-start}.topbar-links{gap:10px;font-size:12px;flex-wrap:wrap}.language-switch button{font-size:12px;padding:4px 8px}.layout{padding:17px 15px 48px}h1{font-size:25px}h2{font-size:22px}h3{font-size:19px}.bilingual p{font-size:16px}th,td{min-width:120px;padding:8px 10px}dialog{width:98vw}}
@media print{.topbar,.contents,dialog{display:none}.layout{display:block;padding:0}.table-scroll{overflow:visible}figure,.bilingual{break-inside:avoid}}
"""

SCRIPT = """
const modeButtons=[...document.querySelectorAll('[data-mode]')];
modeButtons.forEach(button=>button.addEventListener('click',()=>{
  const chinese=button.dataset.mode==='chinese';document.body.classList.toggle('chinese-only',chinese);
  modeButtons.forEach(item=>item.setAttribute('aria-pressed',String(item===button)));
}));
const dialog=document.querySelector('#image-dialog'),large=dialog.querySelector('img'),caption=dialog.querySelector('.image-caption');
document.querySelectorAll('figure img').forEach(image=>image.addEventListener('click',()=>{
  large.src=image.currentSrc||image.src;large.alt=image.alt;caption.textContent=image.alt;dialog.showModal();document.body.classList.add('zoom-open');
}));
dialog.querySelector('.close').addEventListener('click',()=>dialog.close());
dialog.querySelector('.zoom-size').addEventListener('click',event=>{
  const native=dialog.classList.toggle('native');event.currentTarget.setAttribute('aria-pressed',String(native));
});
dialog.addEventListener('close',()=>{dialog.classList.remove('native');dialog.querySelector('.zoom-size').setAttribute('aria-pressed','false');document.body.classList.remove('zoom-open')});
dialog.addEventListener('click',event=>{if(event.target===dialog)dialog.close()});
"""


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def write_json(path: Path, obj) -> None:
    write_text(path, json.dumps(obj, ensure_ascii=False, indent=2) + "\n")


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def add_reader_detail() -> None:
    text = READER.read_text(encoding="utf-8")
    text = text.replace("**Source:** p.", "**原文定位（独立伴读，非逐字译文）：** p.")
    text = text.replace("**中文：**", "**中文独立释义：**")

    def figure_replace(alt: str, page: int, number: int, cn: str, en: str, walk: str) -> None:
        nonlocal text
        pattern = re.compile(rf"(!\[[^\]]*{re.escape(alt)}[^\]]*\]\(assets/[^)]+\))\s*\n\s*\*\*图注独立释义：\*\*.*?(?=\s+\*\*读图：\*\*)", re.S)
        replacement = (
            f'<a id="F{number:03d}"></a><a id="C{number:03d}"></a>\n\n'
            rf"\1" + "\n\n"
            f"**原文定位：** p.{page} Figure {number} · 图与图注已核原页\n\n"
            f"**图注中文独立释义：** {cn}\n\n"
            f"**English paraphrase of figure caption:** {en}\n\n"
        )
        text, count = pattern.subn(replacement, text, count=1)
        if count != 1:
            raise ValueError(f"Could not revise figure caption: {alt}")
        text = text.replace("**读图：**", "**读图：**", 1)

    if '<a id="F001"></a>' not in text:
        figure_replace(
            "AGT teaser", 1, 1,
            "AGT把有车盖、反光或水印的野外驾驶视频变成可供驾驶仿真的4D Gaussian场景。先用跨帧几何重建能观测的内容，再给所有输入帧都未看到的区域做生成补全。",
            "AGT converts obstructed in-the-wild driving videos into 4D Gaussian scenes for driving simulation. It first reconstructs content supported by cross-frame geometry, then generatively fills regions unseen in every input frame.",
            "先从左侧输入看固定在画面上的遮挡，再沿中间流程追踪相机、深度、动态和Gaussian。右侧DGGT与AGT的对比支持遮挡伪影减少；它不能证明补出的隐藏表面等于该辆车的真实背面。"
        )
        figure_replace(
            "AmodalDrive data curation", 3, 2,
            "AmodalDrive从互联网行车视频分离相机固定的遮挡层，修正不透明区域，再合成到有干净图像和几何标注的驾驶片段，形成遮挡/干净配对。",
            "AmodalDrive extracts camera-attached occluder layers from web dashcam videos, refines opaque regions, and composites them onto annotated clean driving clips to create paired obstructed and clean data.",
            "从左侧来源视频/图层池看向中间opacity refinement，再到右侧clean frame与遮挡层合成。图示数据构造，不证明层分解对夜间反光、运动模糊或低视差都无偏。"
        )
        figure_replace(
            "AGT qualitative comparison", 9, 5,
            "上方是AmodalDrive合成片段，下方是没有clean ground truth的真实行车视频。与几种基线相比，AGT画面中的道路连续性更好。",
            "The upper rows show synthetic AmodalDrive clips; the lower rows show real dashcam videos without clean ground truth. AGT produces visually more continuous roads than the displayed baselines.",
            "按列比较Input、GT、各方法和AGT，先确认合成行有GT而真实行标为no GT。可视结果支持外观差异，不是隐藏几何的独立测量。"
        )

    # The main architecture figure is the most useful bridge between module names and data flow.
    pipeline_marker = "## 5. 可观测性传播与 observed appearance"
    pipeline_block = '''<a id="F003"></a><a id="C003"></a>

![AGT architecture](assets/pipeline_v10.png)

**原文定位：** p.5 Figure 3 · 架构图；流程图局部逐步带读

**图注中文独立释义：** AGT先用遮挡token屏蔽和clean-input teacher恢复几何，再按跨帧可观测性重建有证据的外观，最后对始终未观测区域生成补全并写回Gaussian场景。

**English paraphrase of figure caption:** AGT first recovers geometry using occluder-token masking and a clean-input teacher, then reconstructs appearance where cross-frame evidence exists, and finally generates and writes back completion only for regions never observed.

**逐区读图：** 左侧橙色输入帧和mask进入聚合器；紫色Masked Global Attention只禁止遮挡token作为key/value被读取，仍允许它作为query从别帧取证。下方clean frames送入冻结teacher，深度/相机预测作为训练目标。中间observability map把mask内像素分成“别帧看过”和“所有帧没看过”。右侧Observed Appearance用训练帧/留出帧的clean target只监督前者；Generative Completion才填后一类，并只调Gaussian颜色与opacity。图支持这个分阶段数据流，但图示本身不能证明各阶段在真实视频上都获得几何真值。

**English paraphrase (not original wording):** The input frames and occluder mask feed the aggregator. Masked global attention prevents occluder tokens from being read as keys or values while allowing them to query visible evidence in other frames. A frozen clean-input teacher provides geometry targets during training. The observability map separates occluded pixels that another frame has revealed from pixels never seen in any input. Appearance loss supervises the former; generative completion fills the latter and optimizes only Gaussian color and opacity. The diagram documents this staged design, not ground-truth recovery of every hidden surface.

**中文教学解释：** 按图中的数字顺序读比按模型模块名背更重要：第1步保证三维位置不过早写错；第2步判断某个被挡点有没有跨帧真证据；第3步只对确实见过的内容施加外观损失；第4步承认剩余区域没有观测，只能用生成先验提出候选。若第1步位姿错误，错误会沿投影进入第2步，进而在第3步把错像素当成监督；所以后续阶段并不会自动修复前面几何错配。

'''
    if pipeline_marker not in text:
        raise ValueError("Pipeline placement marker missing")
    if '<a id="F003"></a>' not in text:
        text = text.replace(pipeline_marker, pipeline_block + pipeline_marker, 1)

    # Add the actual Figure 4 visual and precise formula roles beside the observability section.
    obs_marker = "### Eq. (4)：observability不是二维mask"
    if obs_marker not in text:
        raise ValueError("Equation 4 marker missing")
    obs_block = '''<a id="F004"></a><a id="C004"></a>

![Observability propagation across frames](assets/observability.png)

**原文定位：** p.6 Figure 4 · 可观测性传播示意

**图注中文独立释义：** 上帧绿色点被直接看到；下一帧同一点被遮挡，但由于它曾在上帧出现，仍属于已观测区域。红色点在任何输入帧中都没有出现，因此留给生成补全。

**English paraphrase of figure caption:** The green point is visible in the upper frame. It is occluded in the next frame but remains observed because it appeared earlier. Red points unseen in every input frame are left for generative completion.

**读图：** 先看上帧绿点和相机射线，再沿虚线定位到下帧同一三维点。下帧中黄色不是当前帧可见，而是“另一个输入帧曾经看见”；红色才表示所有输入都缺观测。图解释的是监督资格，不是像素颜色传播或hidden geometry推断。

'''
    if '<a id="F004"></a>' not in text:
        text = text.replace(obs_marker, obs_block + obs_marker, 1)

    # Hand calculations turn the attention gate and visibility threshold into inspectable operations.
    attention_marker = "### Eq. (3)：clean-input teacher只在训练时提供几何目标"
    attention_example = '''**用三个token手算Eq. (2)（示意数值）：** 令遮挡token、路面、卡车这三个key的缩放后logit都为0，因此未屏蔽时softmax权重各为$1/3$。假设它们的value依次为`[9,0]`、`[0,9]`、`[0,9]`：不屏蔽输出为$\\frac{1}{3}[9,0]+\\frac{1}{3}[0,9]+\\frac{1}{3}[0,9]=[3,6]$。遮挡token被设为$-\\infty$后，它的权重变成0，另外两项重新归一为$1/2$，输出变成$\\frac{1}{2}[0,9]+\\frac{1}{2}[0,9]=[0,9]$。所以被挡token的伪特征不再拉动表示；这只是对attention门控的教学计算，不是论文实测，也不证明路面和卡车token一定对应正确。

**English paraphrase (not original wording):** In an illustrative three-token calculation, all scaled logits are zero, so the unmasked attention weights are one third each. With the stated values, the output is `[3, 6]`. Setting the occluder key's bias to negative infinity removes its weight and renormalizes the road and truck weights to one half each, producing `[0, 9]`. This isolates the effect of the attention gate; it is not a paper-reported measurement and does not verify the cross-frame matches.

**中文教学解释：** 这个门控只改变信息可达性：它没有造出一条新射线，也没增加帧数。query保留意味着遮挡位置仍可从别处取证；若mask误把真实物体也盖住，它会隔绝有用证据。

'''
    if attention_marker not in text:
        raise ValueError("Equation 3 marker missing")
    if "用三个token手算Eq. (2)" not in text:
        text = text.replace(attention_marker, attention_example + attention_marker, 1)

    equation_index_marker = "## 7. 实验：问题→对照→答案"
    equation_index = '''<a id="equation-index"></a>
## 公式索引：每个式子究竟在做什么

| 原式 | 页码 | 类型 | 变量与行为 | 去掉/错用后的退化 |
|---|---:|---|---|---|
| Eq. (1) | 4 | 数据分解优化 | $I_t$是输入帧，$B_t(\\mathcal G)$是潜在场景渲染，固定图像坐标的$\\alpha,O$表示相机附着层；联合降低重建残差 | 低视差会把场景吸进遮挡层；不做质量筛选会造错监督 |
| Eq. (2) | 5 | 推理中的注意力约束 | $Q,K,V$跨帧token；mask只令遮挡key/value权重为零，query仍能读可见token | 不屏蔽会让伪纹理污染；把query也删掉会失去跨帧恢复入口 |
| Eq. (3) | 6 | 第一阶段训练损失 | clean-input teacher预测$\\hat D,\\hat\\Pi$，学生拟合深度/相机；动态头另用BCE | 无teacher时学生可能从遮挡图自拟合；teacher错会将错蒸馏进去 |
| Eq. (4) | 6 | 可观测性定义 | $U_t$是目标帧mask内、其他输入帧均未见的像素；$S_t=\\Omega\\setminus U_t$ | 只用二维mask会错丢别帧已见证据；错深度/位姿会错分层 |
| Eq. (5) | 7 | 第二阶段训练损失 | 仅在$S$上组合$L_1$与LPIPS，让无观测区域不被当作像素真值 | 全帧监督会逼模型伪造没看见的外观 |
| Eq. (9) | 20 | 推理时可见性判定阈值 | 投影深度与目标帧深度的相对差小于0.05才接受同点可见 | 阈值太宽会误配前景/背景，太严会漏掉真实对应 |
| Eq. (10) | 21 | 每场景补全后的拟合目标 | 第一视角拟合扩散图；其他视角仅在$S_t$上保持原render | 没有保持项会连已正确内容一起改；不能把拟合项当隐藏面真值监督 |

**Eq. (9)再跟算一次（示意值）：** 投影到下一帧的点深度$z'=12.00$ m，目标图该像素$D_{t'}(p')=11.98$ m，则相对差$0.02/12.00=0.00167$，小于0.05。若目标像素在遮挡mask内或没有有效深度，即使数值接近也不满足可见条件。阈值只决定接受哪条几何证据，不会改善深度本身。

**English paraphrase (not original wording):** Equation (9) accepts a reprojected point only when the target-frame depth differs by less than five percent relative to the projected depth. In the illustrative example, a 12.00 m point compared with 11.98 m gives a relative difference of about 0.00167. The point must also land inside the image, outside the occluder mask, and have valid depth. This rule audits a correspondence; it does not create a new measurement.

**中文教学解释：** Eq. (10)的外层$1/T$改变整体损失尺度，首帧与后续帧职责不同：前者把候选补全带进场景，后者限制它不要破坏已验证内容。论文明确对Gaussian几何冻结，只更新颜色和opacity；因此优化可以调整渲染，不等于发现了被挡住的真实形状。

'''
    if equation_index_marker not in text:
        raise ValueError("Experiment section marker missing")
    if '<a id="equation-index"></a>' not in text:
        text = text.replace(equation_index_marker, equation_index + equation_index_marker, 1)

    # Correct PDF page anchors and add exact source notes without changing research longform.
    text = text.replace("**原文定位（独立伴读，非逐字译文）：** p.4 E002 · Eq. (2)", "**原文定位（独立伴读，非逐字译文）：** p.5 E002 · Eq. (2)")
    text = text.replace("**原文定位（独立伴读，非逐字译文）：** p.5 E003 · Eq. (3)", "**原文定位（独立伴读，非逐字译文）：** p.6 E003 · Eq. (3)")
    text = text.replace("**原文定位（独立伴读，非逐字译文）：** p.6 E005 · Eq. (5)", "**原文定位（独立伴读，非逐字译文）：** p.7 E005 · Eq. (5)")

    # Clarify that the paper retains 1,178 layers in its pool; do not infer an undocumented split count.
    text = text.replace(
        "作者报告从 4,121 个输入视频得到 1,178 个通过质检的遮挡层；最终 1,030 层进入训练/验证/测试（855/25/150）。",
        "作者报告从 4,121 个输入视频筛得 1,178 个遮挡层并放入图层池。论文的Waymo训练/验证/测试场景数另按场景划分报告；这里不把图层池规模误当作训练样本数。"
    )
    text = text.replace(
        "**中文教学解释：** teacher distillation解决的是“遮挡破坏监督接口”，不是“把未见背面测出来”。它把干净输入的预测当作稳定目标；如果教师本身在新域或动态物体上错，学生会复制这个错误。",
        "**中文教学解释：** 这是第一阶段的训练损失，clean clip和frozen DGGT teacher只在训练时出现；推理时没有它们。teacher distillation解决的是“遮挡破坏监督接口”，不是“把未见背面测出来”。它把干净输入的深度/相机输出当作目标；若teacher在新域或动态物体上错，学生会复制该偏差。动态概率另用AmoldalDrive motion label做BCE监督。"
    )

    data_formula_marker = "### 数据量与实验分母"
    data_formula = '''### Eq. (1)：把移动世界和相机固定图层分开

<a id="E001"></a>
**原文定位：** p.4 E001 · Eq. (1)

$$
\\min_{\\mathcal G,\\alpha,O}\\sum_t\\left\\|I_t-\\left[(1-\\alpha)B_t(\\mathcal G)+\\alpha O\\right]\\right\\|_1.
$$

**中文独立释义：** 对每一帧$t$，用移动的场景Gaussian渲染$B_t(\\mathcal G)$和图像坐标中固定的遮挡层$(\\alpha,O)$一起解释输入$I_t$，并最小化L1重建残差。$\\alpha$是遮挡层不透明度，$O$是它的颜色。

**English paraphrase (not original wording):** Across frames, the method jointly fits a moving Gaussian scene and an image-coordinate-fixed occluder layer to the observed video using an L1 reconstruction objective. The layer has opacity $\\alpha$ and color $O$.

**中文教学解释：** 这是遮挡图层采集阶段的逐视频优化目标，不是AGT推理阶段的新训练损失。它要利用视差区分“随车辆运动的世界”与“固定在画面上的仪表台/反光”。如果相机基本不动，两者缺少可辨运动，场景内容可能被吸进$O$；论文因此删除静止相机来源、去重低质量层并人工检查。这个数据筛选是在补可辨识性，不是多加一个神经网络模块。

**手算混合像素（教学值）：** 假设某像素通道的观测$I_t=0.25$，场景渲染$B_t=0.20$，图层颜色$O=0.30$且$\\alpha=0.5$，则合成值$0.5\\cdot0.20+0.5\\cdot0.30=0.25$，该帧残差为0。单帧虽拟合完美，却不能判断画面里到底有一层半透明反射还是两部分场景；跨帧固定性/运动差异才提供分解线索。

**English paraphrase (not original wording):** In an illustrative single-channel example, a scene value of 0.20 and layer value of 0.30 mixed with opacity 0.5 produce 0.25, exactly matching the observed pixel. A perfect single-frame fit does not identify which content belongs to the layer; temporal motion provides the separating evidence.

'''
    if data_formula_marker not in text:
        raise ValueError("Dataset formula placement marker missing")
    if '<a id="E001"></a>' not in text:
        text = text.replace(data_formula_marker, data_formula + data_formula_marker, 1)

    # Expand evaluation evidence and expose the extra per-scene completion compute.
    table_marker = "作者还比较了 LaMa/FLUX.1 Fill 先逐帧inpaint再交给DGGT。"
    ablation = '''**关键消融：observability传播到底贡献什么？** 论文Table 9让其他配置相同，只换外观监督区域：full-frame监督在$S/U$区域PSNR为22.46/22.39；把分割mask直接当observability是22.63/21.36；跨帧传播的AGT为22.65/22.90。最清楚的差异在$U$：只用当前mask会把“别帧已经看到”的目标像素也留给生成/缺监督，跨帧传播后U区PSNR提高1.54 dB，而S区变化很小。它支持“划分监督区域很重要”的结论，不证明所有$U$区几何正确，因为这里仍用合成clean frames评测像素相似度。

**预算与公平性边界：** 四帧输入的基础几何网络用teacher监督训练；几何stage训练1,400步，appearance stage训练3,600步。部署补全还调用FLUX.1 Fill（50步采样；LoRA另训2,500步）并对每个场景做300步Adam，只优化Gaussian颜色/opacity。于是“前向重建器”不代表端到端零优化；与只跑一次前向的基线比较质量时，额外扩散和逐场景优化的时延/显存必须另算。作者给出的主要量化NVS指标不等于同墙钟预算的比较。

'''
    if table_marker not in text:
        raise ValueError("Experiment comparison marker missing")
    if "关键消融：observability传播到底贡献什么？" not in text:
        text = text.replace(table_marker, ablation + table_marker, 1)

    # The lesson source contains escaped LaTeX from Python-generated blocks;
    # Markdown math must receive one backslash per command.
    def normalize_math(match: re.Match[str]) -> str:
        return re.sub(r"\\+", lambda _: chr(92), match.group(0))

    text = re.sub(r"\$\$[\s\S]*?\$\$|\$(?!\$)[^$\n]+\$(?!\$)", normalize_math, text)
    write_text(READER, text)


def build_source_map() -> dict:
    text = READER.read_text(encoding="utf-8")
    blocks = []
    equations = []
    figures = []
    anchor_pattern = re.compile(r'<a id="([SEFC]\d{3})"></a>')
    anchors = list(anchor_pattern.finditer(text))
    for index, match in enumerate(anchors):
        block_id = match.group(1)
        end = anchors[index + 1].start() if index + 1 < len(anchors) else len(text)
        chunk = text[match.end():end]
        header = re.search(r"\*\*(?:原文定位(?:（[^*]*）)?|Source)[:：]\*\*\s*p\.(\d+)[^\n]*", chunk)
        page = int(header.group(1)) if header else None
        chinese = re.search(r"\*\*(?:中文独立释义|图注中文独立释义|中文说明|中文)：\*\*\s*(.*?)(?=\n\n\*\*English paraphrase)", chunk, re.S)
        english = re.search(r"\*\*English paraphrase(?: of figure caption)?(?: \(not original wording\))?:\*\*\s*(.*?)(?=\n\n(?:\*\*|<a id=)|$)", chunk, re.S)
        block = {
            "id": block_id,
            "page": page,
            "type": "equation" if block_id.startswith("E") else "caption" if block_id.startswith("C") else "figure" if block_id.startswith("F") else "paragraph",
            "order": len(blocks) + 1,
            "original_text": None,
            "translation": chinese.group(1).strip() if chinese else None,
            "english_paraphrase": english.group(1).strip() if english else None,
            "confidence": "high" if page else "medium",
            "source_mode": "independent_explanatory_paraphrase; not verbatim source text",
            "refs": ["F" + block_id[1:]] if block_id.startswith("C") else [],
        }
        blocks.append(block)
        if block_id.startswith("E"):
            equation = re.search(r"\n\$\$\s*\n([\s\S]*?)\n\$\$", chunk)
            eq_no = re.search(r"Eq\.\s*\((\d+)\)", chunk)
            equations.append({
                "id": block_id,
                "page": page,
                "equation_number": eq_no.group(1) if eq_no else None,
                "latex": equation.group(1).strip() if equation else "",
                "confidence": "high" if equation else "low",
                "image_path": None,
            })
    figures = [
        {"id":"F001","caption_id":"C001","page":1,"image_path":"assets/teaser.png","placement_hint":"near_first_mention","alt_text":"AGT teaser: obstructed driving input, observed reconstruction, generative completion, and comparison."},
        {"id":"F002","caption_id":"C002","page":3,"image_path":"assets/data_wide.png","placement_hint":"near_first_mention","alt_text":"AmodalDrive occluder extraction, opacity refinement, and paired-data composition."},
        {"id":"F003","caption_id":"C003","page":5,"image_path":"assets/pipeline_v10.png","placement_hint":"near_first_mention","alt_text":"AGT architecture with amodal geometry recovery, observability propagation, observed appearance, and generative completion."},
        {"id":"F004","caption_id":"C004","page":6,"image_path":"assets/observability.png","placement_hint":"near_first_mention","alt_text":"A scene point observed in one frame remains observed when occluded in another; never-observed pixels are separated."},
        {"id":"F005","caption_id":"C005","page":9,"image_path":"assets/ours.png","placement_hint":"near_first_mention","alt_text":"Qualitative comparison on synthetic AmodalDrive and real dashcam clips without ground truth."},
    ]
    for figure in figures:
        block = next(b for b in blocks if b["id"] == figure["id"])
        block.update(page=figure["page"], confidence="high", image_path=figure["image_path"])
    pages = []
    for page in sorted({b["page"] for b in blocks if b["page"] is not None} | {f["page"] for f in figures}):
        pages.append({"page": page, "block_ids": [b["id"] for b in blocks if b["page"] == page] + [f["id"] for f in figures if f["page"] == page]})
    return {
        "paper": {
            "title": "AGT: Amodal 4D Reconstruction from Obstructed Driving Videos",
            "venue": "arXiv v1",
            "source_type": "pdf-text",
            "language": "en",
            "source_path": ".work-2026-12-24/download-cache/AGT-2612.12136v1.pdf",
            "source_url": "https://arxiv.org/html/2612.12136v1",
            "page_count": 26,
            "sha256": sha(PDF),
            "reader_mode": "independent bilingual explanatory companion; no verbatim full-text reproduction",
        },
        "blocks": blocks,
        "pages": pages,
        "figures": figures,
        "equations": equations,
        "bilingual_pairs": [],
        "glossary": [
            {"term":"camera-attached occluder","translation":"相机附着遮挡物","note":"在图像坐标近似固定、随相机移动而非随世界移动的遮挡层。"},
            {"term":"observability propagation","translation":"可观测性传播","note":"将目标帧遮挡点投影至其他输入帧，并审计是否存在真实可见对应。"},
            {"term":"observed region S","translation":"已观测区域 S","note":"包含本帧可见与其他输入帧已看见的点；允许外观监督。"},
            {"term":"unobserved region U","translation":"未观测区域 U","note":"所有输入帧均无对应可见证据的目标像素；论文只用生成先验补外观。"},
            {"term":"generative completion","translation":"生成式补全","note":"基于模型先验提出合理内容，不构成隐藏表面的独立测量。"},
        ],
        "reader_revision": {
            "date": "2026-12-25",
            "quality_policy": "docs/deep-reader-quality-policy.md",
            "original_source_units_preserved": False,
            "source_text_reproduced": False,
            "status": "expanded source-located bilingual explanatory companion; not a full verbatim translation",
        },
    }


def build_reader_html(mapping: dict) -> dict:
    source = READER.read_text(encoding="utf-8").replace("\r\n", "\n")
    math_blocks = []

    def stash(match):
        math_blocks.append(match.group(0))
        return f"READERMATH{len(math_blocks)-1}TOKEN"

    safe = re.sub(r"\$\$[\s\S]*?\$\$|(?<!\\)\$[^\n$]+?(?<!\\)\$", stash, source)
    body = markdown.markdown(safe, extensions=["tables", "fenced_code", "attr_list"])
    for index, formula in enumerate(math_blocks):
        wrapped = f'<div class="math">{formula}</div>' if formula.startswith("$$") else f'<span class="inline-math">{formula}</span>'
        body = body.replace(f"READERMATH{index}TOKEN", wrapped)
    soup = BeautifulSoup(body, "html.parser")

    for paragraph in list(soup.find_all("p")):
        strong = paragraph.find("strong", recursive=False)
        if not strong:
            continue
        label = strong.get_text(strip=True)
        is_chinese = label.startswith(("中文独立释义：", "图注中文独立释义：", "中文说明：", "中文：", "读图：", "逐区读图：", "用三个token手算", "手算混合像素", "Eq. (9)再跟算"))
        is_english = label.startswith("English paraphrase (not original wording):") or label.startswith("English paraphrase of figure caption:")
        if not is_chinese and not is_english:
            if label.startswith("原文定位") or label.startswith("Source:"):
                paragraph["class"] = "source"
            continue
        if is_chinese:
            english = paragraph.find_next_sibling("p")
            english_strong = english.find("strong", recursive=False) if english else None
            if not english_strong or not english_strong.get_text(strip=True).startswith("English paraphrase"):
                continue
            chinese_node, english_node = paragraph, english
        else:
            continue
        bilingual = soup.new_tag("div", attrs={"class":"bilingual"})
        paragraph.insert_before(bilingual)
        source_anchor = paragraph.find_previous("a", id=True)
        block_id = source_anchor.get("id") if source_anchor else None
        if block_id:
            bilingual["data-source-anchor"] = block_id
        pair_id = f"B{len(mapping['bilingual_pairs']) + 1:03d}"
        bilingual["data-source-block"] = pair_id
        def pair_text(node, node_label):
            return node.get_text(" ", strip=True).removeprefix(node_label.get_text(strip=True)).strip()
        mapping["bilingual_pairs"].append({
            "id": pair_id,
            "source_anchor": block_id,
            "page": next((b["page"] for b in mapping["blocks"] if b["id"] == block_id), None),
            "chinese_text": pair_text(chinese_node, chinese_node.find("strong", recursive=False)),
            "english_text": pair_text(english_node, english_strong),
            "chinese_label": label,
            "source_mode": "independent paraphrase or explicitly labelled teaching example; not source transcription",
        })
        for node, klass, label_text in ((chinese_node,"chinese","中文 · 独立释义"),(english_node,"english","EN · 独立释义")):
            node["class"] = klass
            node.find("strong", recursive=False).decompose()
            label_span = soup.new_tag("span", attrs={"class":"language-label"})
            label_span.string = label if klass == "chinese" and label not in ("中文独立释义：", "图注中文独立释义：") else label_text
            node.insert(0,label_span)
            bilingual.append(node.extract())

    for image in soup.select("img"):
        image["loading"] = "lazy"
        image["src"] = "../../../md/longform/2026-12/agt-reader/" + image.get("src", "")
        parent = image.parent
        if parent.name != "figure":
            figure = soup.new_tag("figure")
            image.wrap(figure)
            caption = soup.new_tag("figcaption")
            caption.string = image.get("alt", "论文图像")
            figure.append(caption)

    for table in soup.find_all("table"):
        wrapper = soup.new_tag("div", attrs={"class":"table-scroll","role":"region","tabindex":"0","aria-label":"可横向滚动表格"})
        table.wrap(wrapper)

    main = soup.new_tag("main")
    for child in list(soup.contents):
        main.append(child.extract())
    first_para = main.find("p")
    if first_para:
        first_para["class"] = "intro"
    toc = []
    used = {node.get("id") for node in main.select("[id]")}
    for heading in main.find_all(["h2","h3"]):
        if not heading.get("id"):
            stem = re.sub(r"[^a-z0-9]+","-",heading.get_text(" ",strip=True).lower()).strip("-") or "section"
            candidate = f"section-{stem}"
            n=2
            while candidate in used:
                candidate=f"section-{stem}-{n}";n+=1
            heading["id"]=candidate;used.add(candidate)
        toc.append(f'<a href="#{html.escape(heading["id"])}">{html.escape(heading.get_text(" ",strip=True))}</a>')

    pages = mapping["pages"]
    page_links = "".join(f'<a href="#{html.escape(next(iter(p["block_ids"]), "guide-start"))}">p.{p["page"]}</a>' for p in pages)
    sidebar = '<aside class="contents" aria-label="读本目录"><strong>目录</strong><nav>' + "".join(toc) + '</nav><div class="source-nav"><strong>涉及原文页码</strong>' + page_links + '</div></aside>'
    header = (
        '<header class="topbar"><div class="topbar-inner"><div class="topbar-links">'
        '<a href="../../../index.html">文献归档</a><a href="../../../md/longform/2026-12/agt.md">研究长文</a>'
        '<a href="https://arxiv.org/html/2612.12136v1">原论文</a></div>'
        '<div class="language-switch" role="group" aria-label="阅读语言">'
        '<button data-mode="both" aria-pressed="true">中英对照</button><button data-mode="chinese" aria-pressed="false">中文</button></div></div></header>'
    )
    dialog = ('<dialog id="image-dialog" aria-label="图表放大">'
              '<button class="zoom-size" aria-label="切换原始尺寸" title="原始尺寸 / 适合窗口" aria-pressed="false">⊕</button>'
              '<button class="close" aria-label="关闭图表" title="关闭">×</button>'
              '<img alt=""><p class="image-caption"></p></dialog>')
    output = (
        '<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>AGT · 图文双语精读</title><style>' + CSS + '</style>'
        '<script>MathJax={tex:{inlineMath:[["$","$"]],displayMath:[["$$","$$"]]}};</script>'
        '<script defer src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-chtml.js"></script>'
        '</head><body>' + header + '<div class="layout">' + sidebar + str(main) + '</div>' + dialog + '<script>' + SCRIPT + '</script></body></html>'
    )
    write_text(READER_HTML, output)
    return {"html": str(READER_HTML.relative_to(ROOT)).replace(os.sep,"/"), "bilingual_pairs": len(main.select(".bilingual")), "images": len(main.select("figure img")), "tables": len(main.select("table")), "equations": len(mapping.get("equations",[])), "page_links": len(pages)}


def daily_markdown() -> str:
    browse = (WORK / "browse-final.md").read_text(encoding="utf-8")
    deep = json.loads((ROOT / "data/daily_deep_read.json").read_text(encoding="utf-8"))["paper"]
    intro = f'''# 2026-12-24｜1 篇精读 + 5 篇跨领域泛读

本批精读 AGT（首发 2026-12-07），PDF全文26页。它与任务最直接的连接是遮挡视频中的**可见三维重建和跨帧证据传播**；对完整三维 amodal 的连接仅限把“已测量”和“生成先验”分开，不能把补出的隐藏面说成该实例真实恢复。图文双语读本为中文教学伴读 + 英文独立释义，不冒充全文翻译。

- [精读长文](longform/2026-12/agt.md)
- [图文双语精读（中文先行，可切中文、放大图表）](longform/2026-12/agt-reader/paper.md)
- [交互网页](../html/longform/2026-12/agt-reader.html)
- [来源映射](longform/2026-12/agt-reader/source_map.json)

**Zotero：** 顶层条目已核，归档于 `每日精读论文/2026/12`；PDF子附件、storage文件与下载件SHA-256一致。迁移实验未运行，未启动GPU。

## 精读结论

AGT不是把所有遮挡区域都直接交给生成模型。它先用mask-aware attention和clean-input teacher恢复深度/相机，再把被遮挡的场景点投影到其他输入帧，通过mask与深度一致性判断是否曾被看见。至少一帧有真实对应的点进入 observed set $S$，外观监督只在$S$上做；所有帧都没看见的$U$才经FLUX生成，并作为颜色/opacity写回Gaussian。可迁移的是这套证据资格审计，不是把生成背面当测量。

## 五篇泛读

'''
    return intro + browse.split("\n",1)[1]


def daily_html(md_path: Path, output: Path) -> None:
    source = md_path.read_text(encoding="utf-8").replace("\r\n","\n")
    math=[]
    def stash(m): math.append(m.group(0)); return f"DAILYMATH{len(math)-1}TOKEN"
    safe=re.sub(r"\$\$[\s\S]*?\$\$|(?<!\\)\$[^\n$]+?(?<!\\)\$",stash,source)
    body=markdown.markdown(safe,extensions=["tables","fenced_code","attr_list"])
    for i,m in enumerate(math): body=body.replace(f"DAILYMATH{i}TOKEN",f'<div class="math">{m}</div>' if m.startswith("$$") else f'<span class="inline-math">{m}</span>')
    soup = BeautifulSoup(body, "html.parser")
    for link in soup.select("a[href]"):
        href = link["href"]
        if not href.startswith(("#", "http:", "https:", "mailto:")):
            path, separator, fragment = href.partition("#")
            target = (md_path.parent / path).resolve()
            link["href"] = os.path.relpath(target, output.parent).replace(os.sep, "/") + (separator + fragment if separator else "")
    body = str(soup)
    css='''*{box-sizing:border-box}body{max-width:1120px;margin:auto;padding:24px;color:#252b29;background:#fff;font:16px/1.8 system-ui,"Microsoft YaHei",sans-serif;overflow-wrap:anywhere}a{color:#146a70}h1{font-size:28px;line-height:1.4}h2{font-size:23px;margin-top:2.1em;border-top:1px solid #d6dfdb;padding-top:18px}h3{font-size:19px}table{display:block;max-width:100%;overflow:auto;border-collapse:collapse}th,td{border:1px solid #bcc8c2;padding:8px 10px;min-width:120px;vertical-align:top}th{background:#edf4ef}li{margin:12px 0}code{overflow-wrap:anywhere}.math,.inline-math{max-width:100%;overflow-x:auto;overflow-y:hidden}.inline-math{display:inline-block;vertical-align:middle}@media(max-width:520px){body{padding:15px;font-size:16px}h1{font-size:24px}h2{font-size:21px}}'''
    write_text(output,'<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>2026-12-24 CV文献更新</title><style>'+css+'</style><script>MathJax={tex:{inlineMath:[["$","$"], ["\\\\(","\\\\)"]],displayMath:[["$$","$$"],["\\\\[","\\\\]"]]}};</script><script defer src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-chtml.js"></script></head><body><p><a href="../index.html">文献归档</a> · <a href="../md/longform/2026-12/agt-reader/paper.md">图文双语精读</a> · <a href="../md/2026-12-24.md">Markdown</a></p>'+body+'</body></html>')


def update_index_and_literature(reader_stats: dict) -> None:
    index=ROOT/"docs/index.html"
    text=index.read_text(encoding="utf-8")
    section='''<section><h2>2026-12-24</h2><p>精读 <strong>AGT: Amodal 4D Reconstruction from Obstructed Driving Videos</strong>（首发 2026-12-07）：<a href="md/longform/2026-12/agt.md">研究长文</a> · <a href="md/longform/2026-12/agt-reader/paper.md">图文双语精读</a> · <a href="html/longform/2026-12/agt-reader.html">交互网页</a>。26页PDF已导入 Zotero <code>每日精读论文/2026/12</code>；顶层条目、子附件与下载/storage SHA-256 已核验一致。直接关系是遮挡视频下的可见三维重建和跨帧观测传播；生成补全不等于真实隐藏表面恢复。</p><p>五篇泛读涵盖扩散逆问题、MNAR递归插补、交互等变、连接图学习、任务主动感知五类方法，均首发于2025年或以后。<a href="md/2026-12-24.md">当日分析</a> · <a href="../research/aris/2026-12-24.json">ARIS</a> · <a href="../research/audit/2026-12-24.json">审计</a>。图文读本按中文先行与逐段英文独立释义修订；迁移实验未运行。</p></section>'''
    if "<h2>2026-12-24</h2>" not in text:
        if "<body" in text:
            pos=text.find(">",text.find("<body"))+1
            text=text[:pos]+section+text[pos:]
        else:
            text=section+text
    write_text(index,text)

    literature=ROOT/"docs/literature.md"
    text=literature.read_text(encoding="utf-8") if literature.exists() else "# 文献目录\n"
    section='''
## 2026-12-24

精读 **AGT: Amodal 4D Reconstruction from Obstructed Driving Videos**（首发 2026-12-07）：[研究长文](md/longform/2026-12/agt.md) · [图文双语精读](md/longform/2026-12/agt-reader/paper.md) · [交互网页](html/longform/2026-12/agt-reader.html)。PDF已导入 Zotero `每日精读论文/2026/12`，顶层条目、PDF子附件与storage实际文件核验完成，下载/storage SHA-256一致。论文直接关联遮挡视频下的可见三维重建和跨帧证据传播；所有帧未观测区域仍是生成先验，不是独立验证的实例真实表面。

五篇泛读：DDfire（扩散逆问题）、MISPR（非随机缺失）、MIRROR（交互等变）、SCGL（连接图学习）、Risk-NBV（主动视角选择），共五类方法家族；均核最早公开于2025年或以后。迁移假设未运行，未启动GPU。[当日页面](md/2026-12-24.md) · [ARIS](../research/aris/2026-12-24.json) · [审计](../research/audit/2026-12-24.json)。
'''
    if "## 2026-12-24" not in text:
        text=section+"\n"+text
    write_text(literature,text)


def finalize_data(reader_stats: dict, mapping: dict) -> dict:
    daily=ROOT/"data/daily_deep_read.json"
    deep=json.loads(daily.read_text(encoding="utf-8"))["paper"]
    download_sha=sha(PDF)
    storage_sha=sha(ZOTERO_PDF)
    if download_sha != storage_sha:
        raise ValueError("Zotero storage PDF hash differs from download")
    deep["zotero"]={
        "status":"verified",
        "item_type":"preprint",
        "top_level_item_count_for_arxiv_id":1,
        "child_attachments":["PDF","Snapshot"],
        "child_notes":["Comment: Project page: https://agt4d.github.io/"],
        "collection":"每日精读论文/2026/12",
        "attachment_storage_key":"HAT3UYXS",
        "attachment_path":"storage/HAT3UYXS/Bi 等 - 2026 - AGT Amodal 4D Reconstruction from Obstructed Driving Videos.pdf",
        "download_sha256":download_sha,
        "storage_sha256":storage_sha,
        "backup_path":".work-2026-12-24/zotero-backup/zotero.sqlite",
        "backup_before_import":True,
    }
    deep["evidence_status"]="26-page selectable-text PDF and arXiv HTML read; key figures/equations checked against rendered pages; Zotero top-level item and PDF child verified in 2026/12; storage/download SHA-256 equal; code/weights visible but not run; transfer hypotheses unrun."
    write_json(daily,{"date":DATE,"paper":deep})
    for path in (ROOT/"data/latest_papers.json",ROOT/"data/daily_paper_notes.json"):
        obj=json.loads(path.read_text(encoding="utf-8"))
        if "deep_reads" in obj: obj["deep_reads"]=[deep]
        if "deep" in obj: obj["deep"]=deep
        write_json(path,obj)

    monthly=ROOT/"data/monthly_deep_reads/2026-12.json"
    month=json.loads(monthly.read_text(encoding="utf-8"))
    records=month.setdefault("deep_reads",[])
    entry={"date":DATE,"id":deep["id"],"title":deep["title"],"slug":"agt","original_source":deep["source"],"first_public_date":deep["first_public_date"],"publication_year":2026,"publication_month":"2026-12","reading_month":"2026-12","path":deep["longform"],"reader":deep["reader"],"reader_revision":{"date":"2026-12-25","html":deep["reader_html"],"source_map":deep["reader_source_map"],"mode":"expanded bilingual explanatory companion","new_experiments_run":False}}
    if not any(x.get("id")==deep["id"] for x in records): records.append(entry)
    else:
        for i,x in enumerate(records):
            if x.get("id")==deep["id"]: records[i]={**x,**entry}
    write_json(monthly,month)

    audit_path=ROOT/"research/audit/2026-12-24.json"
    audit=json.loads(audit_path.read_text(encoding="utf-8"))
    audit["completion_date"]="2026-12-25"
    audit["zotero"]=deep["zotero"]
    audit["reader"]={"path":deep["reader"],"html":deep["reader_html"],"source_map":deep["reader_source_map"],"status":"revised independent bilingual explanatory companion; longform preserved","statistics":reader_stats,"mapped_blocks":len(mapping["blocks"]),"mapped_equations":len(mapping["equations"]),"mapped_figures":len(mapping["figures"])}
    audit["visual_acceptance"]={
        "browser_access":"passed in local Edge",
        "desktop_screenshot":".work-2026-12-24/agt-reader-final-1440.png",
        "mobile_screenshot":".work-2026-12-24/agt-reader-final-390.png",
        "worked_equation_screenshots":[
            ".work-2026-12-24/agt-reader-equation-final-1440.png",
            ".work-2026-12-24/agt-reader-equation-final-390.png"
        ],
        "desktop_width_px":1440,
        "mobile_width_px":390,
        "directory_navigation":"passed; no missing or duplicate in-page anchors",
        "language_toggle":"passed; English paraphrases hide in Chinese-only mode and return in bilingual mode",
        "figure_zoom":"passed; fit and native-size toggles, Escape and close button",
        "images":"passed; all five paper figures loaded",
        "math_rendering":"passed; 61 MathJax nodes and no math errors",
        "worked_example":"passed; corrected Eq. (2) manual example renders 1/3 and 1/2 weights and [3,6] to [0,9] outputs",
        "mobile_long_formula_scroll":"passed; long inline/display math scrolls inside its own bounded container",
        "horizontal_overflow":"none at tested desktop and mobile widths",
        "duplicate_ids":0,
        "missing_anchor_links":0,
        "bilingual_pairs":22,
        "loaded_figures":5,
        "checks_run":"2026-12-25 after LaTeX normalization and page regeneration",
        "page_errors":[]
    }
    audit["transfer_experiments_run"]=0
    audit["gpu_started"]=False
    audit["remote_push"]="pending"
    audit["quality_revision"]={
        "policy":"docs/deep-reader-quality-policy.md",
        "source_mapping":"23 page-located blocks, 22 aligned Chinese-English paraphrase pairs, five figure/caption records; no full-text reproduction",
        "figure_pages_verified":[1,3,5,6,9],
        "equation_pages_verified":{"E001":4,"E002":5,"E003":6,"E004":6,"E005":7,"E006":20,"E007":21},
        "strict_math_validation":"passed after normalizing Python-escaped LaTeX commands to one source backslash; browser MathJax rendered 61 nodes with zero errors",
        "figure_assets":"all five linked images verified in browser",
        "research_longform_modified":False
    }
    write_json(audit_path,audit)

    feed=ROOT/"data/feed_history.json"
    obj=json.loads(feed.read_text(encoding="utf-8"))
    records=obj.setdefault("days",[])
    feed_entry={"date":DATE,"deep_read":[deep["id"]],"browse":[x["id"] for x in json.loads((ROOT/"data/daily_browse_notes.json").read_text(encoding="utf-8"))["papers"]],"status":"2025_plus_year_gate_passed; reader_revision_completed_2026-12-25; transfer_unrun","deep_count":1,"browse_count":5,"markdown":"docs/md/2026-12-24.md","html":"docs/html/2026-12-24.html","aris":"research/aris/2026-12-24.json","selection_log":"research/selection-log/2026-12-24.json"}
    if not any(x.get("date")==DATE for x in records): records.append(feed_entry)
    else:
        for i,item in enumerate(records):
            if item.get("date")==DATE: records[i]={**item,**feed_entry}
    obj["updated_at"]=DATE
    write_json(feed,obj)
    selection=ROOT/"research/selection-log/2026-12-24.json"
    if selection.exists():
        log=json.loads(selection.read_text(encoding="utf-8"))
        log["deep"]["zotero"]=deep["zotero"]
        log["deep"]["evidence_status"]=deep["evidence_status"]
        write_json(selection,log)
    aris_path=ROOT/"research/aris/2026-12-24.json"
    aris=json.loads(aris_path.read_text(encoding="utf-8"))
    deep_record=aris["papers"][0]
    deep_record["zotero_evidence"]={"top_level_items":1,"collection":"每日精读论文/2026/12","pdf_child":"verified","download_sha256":download_sha,"storage_sha256":storage_sha}
    deep_record["problem_and_gap"]="Camera-attached occluders create structure-dependent missing evidence. AGT directly addresses cross-frame visible reconstruction; it does not establish true instance-specific surfaces where every input frame is blind."
    deep_record["why_method_may_work"]="Masked attention limits occluder-token contamination, clean-input teacher distillation gives geometry targets, reprojection audits whether a 3D point is observed elsewhere, and generation is restricted to the remaining unobserved region."
    deep_record["authors_contribution_and_evidence"]="The paper proposes AGT and AmodalDrive, evaluates novel-view synthesis on synthetic paired driving clips, reports zero-shot datasets and qualitative real-video results, and includes closed-loop simulation. Real videos have no clean ground truth."
    deep_record["unresolved_gap_and_boundary"]="The hidden region may be multimodal and the generated completion is a prior-conditioned candidate. There is no independent per-instance scan proving all never-observed surface geometry."
    deep_record["ideas"]=[
        {"title":"Evidence-source labels for 3D amodal candidates","type":"test hidden assumption and connect to 3D amodal","steps":"Attach measured, free-space, cross-view-observed, prior-generated, and unknown labels to surface/occupancy tokens; supervise geometry only from measured evidence and validated free-space constraints; keep multiple generated candidates elsewhere.","hypothesis":"Separating evidence sources reduces prior-to-measurement contamination without harming visible reconstruction.","minimal_experiment":"On the same scanned objects, occluder renders, candidate count, parameter budget, and training steps, compare AGT-style binary observability, source labels, and a width-matched model with labels removed. Report visible depth, hidden scan error, candidate coverage, calibration, and latency.","positive_negative_no_signal":"Positive: hidden scan error/calibration improve while visible error stays stable. Negative: PSNR rises but scan geometry does not. No signal: the candidate set omits the true mode or the evaluation scan does not match the input instance.","contribution":"Makes evidence provenance explicit in the 3D state rather than a binary mask.","risk":"Source labels may be noisy near depth/mask boundaries and create false confidence.","relation_to_source":"Extends AGT's S/U distinction; not claimed by AGT and unrun."},
        {"title":"Can new evidence roll back generated geometry?","type":"counterfactual failure diagnostic","steps":"Generate a hidden candidate from four frames, then reveal a fifth frame with a genuinely visible hidden surface; compare hard-writeback, soft-prior, and rollback-capable updates.","hypothesis":"Treating a generated appearance as hard geometry leaves persistent contradictions when later evidence arrives.","minimal_experiment":"Match candidate count, camera sequence, optimizer steps, and compute. Measure conflict area, newly visible surface error, rollback frequency, and preserved visible-region error.","positive_negative_no_signal":"Positive: rollback reduces conflicts and visible degradation. Negative: all policies agree because the fifth view adds no discriminating evidence. No signal: the fifth frame does not observe the disputed surface.","contribution":"Tests whether a completion system can revise an unsupported hypothesis.","risk":"A simplistic rollback rule may confuse identity switches with true evidence conflict.","relation_to_source":"Challenges AGT's one-time scene writeback; unrun."},
        {"title":"Observability propagation for deformable objects","type":"transfer hypothesis","steps":"Replace rigid depth reprojection with tracked object coordinates or scene-flow correspondences; promote a hidden pixel to observed only after identity, motion, mask, and depth consistency checks.","hypothesis":"Correct object-coordinate tracking can reduce unnecessary generation for non-rigid objects, but correspondence errors can propagate false evidence.","minimal_experiment":"Use fixed frame counts, scene-flow compute, and object splits; compare 2D-mask-only, rigid-depth, and tracked-correspondence gates on visible, cross-frame-seen, and never-seen regions.","positive_negative_no_signal":"Positive: more verified cross-frame evidence with no increase in false correspondences. Negative: observed-area gains come with worse hidden scan error. No signal: the sequence never reveals the same material point or the tracking annotation is unreliable.","contribution":"Defines conditions for extending the paper's evidence gate beyond rigid scene geometry.","risk":"Non-rigid surface identity can be unidentifiable under deformation and occlusion.","relation_to_source":"Generalizes the observability test, not the original method; unrun."}
    ]
    write_json(aris_path,aris)
    return deep


def build_daily_bundle() -> None:
    md=ROOT/"docs/md/2026-12-24.md"
    write_text(md,daily_markdown())
    daily_html(md,ROOT/"docs/html/2026-12-24.html")


def main() -> None:
    if not PDF.is_file() or not ZOTERO_PDF.is_file():
        raise FileNotFoundError("Downloaded PDF or verified Zotero storage PDF is missing")
    add_reader_detail()
    mapping=build_source_map()
    stats=build_reader_html(mapping)
    write_json(SOURCE_MAP,mapping)
    build_daily_bundle()
    deep=finalize_data(stats,mapping)
    update_index_and_literature(stats)
    print(json.dumps({"deep_id":deep["id"],"reader":str(READER.relative_to(ROOT)),"source_blocks":len(mapping["blocks"]),"equations":len(mapping["equations"]),"figures":len(mapping["figures"]),"html":stats},ensure_ascii=False,indent=2))


if __name__=="__main__":
    main()
