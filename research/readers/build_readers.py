"""Build revised readers while preserving their source text and research essays."""

import argparse
import hashlib
import html
import json
import os
from pathlib import Path
import re
import sys
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / ".work-2026-12-06/pydeps"))
import markdown
from bs4 import BeautifulSoup
import pymupdf as fitz
from teaching_figures import generate as generate_teaching_figures

SLUGS = [
    "observation-conditioned-latent-energy",
    "omnilatent",
    "sscb",
    "amodalmate",
]
DATE = os.environ.get("READER_REVISION_DATE", "2026-12-15")
MONTH = ROOT / "docs/md/longform/2026-12"
OUTPUT = ROOT / "docs/html/longform/2026-12"
WORK = ROOT / f".work-{DATE}-reader"
MARKER = "<!-- teaching-guide:start -->"
END = "<!-- teaching-guide:end -->"
PDFS = {
    "observation-conditioned-latent-energy": ".work-2026-12-06/download-cache/Observation-Conditioned-Latent-Energy-Priors-2609.03694v1.pdf",
    "omnilatent": ".work-2026-12-07/download-cache/OmniLatent-2611.09055v1.pdf",
    "sscb": ".work-2026-12-08/download-cache/SSCB-2605.18655v1.pdf",
    "amodalmate": ".work-2026-12-09/download-cache/AmodalMate-2612.10420v1.pdf",
}
REVISION_FOCUS = {
    "observation-conditioned-latent-energy": "条件梯度匹配的负号与手算更新、两种错配的不同作用、训练和测试边界",
    "omnilatent": "整体外表面与完整部件内部几何的区别、位置锚和自由容量、监督来源及两种几何指标",
    "sscb": "两层覆盖概率、零失败的二项风险上界、SURE分数与尾部事件的区别及真实遮挡的评分盲区",
    "amodalmate": "同样本分母、消融实际关闭功能、碰撞与正确就位的区别、连续指标共同完成子集限制",
}
# PDF coordinates, not pixels; retain the complete parent figures in each reader.
CROPS = {
    "observation-conditioned-latent-energy": [
        ("F001-inference", "F001", [364.09, 116, 480, 294], "guide-figures"),
    ],
    "omnilatent": [
        ("F002-vae", "F002", [50, 76, 412, 283], "guide-input"),
        ("F002-generation", "F002", [413, 76, 562, 283], "guide-input"),
    ],
    "amodalmate": [
        ("F002-localize", "F002", [58, 164, 171, 275], "guide-start"),
        ("F002-edit", "F002", [171, 164, 274, 275], "guide-start"),
        ("F002-pose", "F002", [274, 164, 382, 275], "guide-start"),
        ("F002-verify", "F002", [382, 164, 500, 275], "guide-start"),
    ],
}

CSS = """
*{box-sizing:border-box}html{scroll-behavior:smooth;scroll-padding-top:90px}
body{margin:0;color:#202826;background:#fff;font:17px/1.9 "Microsoft YaHei",system-ui,sans-serif;letter-spacing:0}
a{color:#096a70;text-underline-offset:3px}a:hover{color:#104e52}button{font:inherit;cursor:pointer}
.topbar{position:sticky;top:0;z-index:10;background:#fff;border-bottom:1px solid #d7dfdc}
.topbar-inner{max-width:1450px;margin:auto;padding:11px 24px;display:flex;gap:18px;align-items:center;justify-content:space-between}
.topbar-links{display:flex;gap:20px;font-size:14px}.language-switch{display:flex;border:1px solid #b6c5c0;border-radius:4px;overflow:hidden;flex-shrink:0}
.language-switch button{padding:5px 13px;border:0;background:#fff;font-size:14px;color:#354541}
.language-switch button[aria-pressed="true"]{background:#135c58;color:#fff}
.layout{max-width:1450px;margin:auto;display:grid;grid-template-columns:205px minmax(0,1fr);gap:36px;padding:28px 24px 80px}
.contents{position:sticky;top:89px;align-self:start;max-height:calc(100vh - 110px);overflow:auto;font-size:14px;padding-right:10px}
.contents strong{display:block;margin:12px 0;color:#5b6863;font-size:13px}.contents a{display:block;color:#59645f;text-decoration:none;border-left:2px solid transparent;padding:6px 0 6px 11px;line-height:1.6}
.contents summary{display:none}
.contents a.active{color:#096a70;border-color:#096a70;background:#f1f8f5}.contents .source-nav{border-top:1px solid #dde6e1;margin-top:18px;padding-top:8px}
main{min-width:0;max-width:1160px;overflow-wrap:anywhere}h1{font-size:30px;line-height:1.5;font-weight:700;margin:0 0 14px}
.reader-intro{font-size:18px;line-height:1.85;color:#36574a;margin:14px 0 18px}
.provenance{border-bottom:1px solid #dce6df;padding:8px 0 16px;margin-bottom:28px;font-size:15px}
.provenance summary{cursor:pointer;color:#596d62;font-size:14px}.provenance[open] summary{margin-bottom:18px}
h2{font-size:25px;line-height:1.55;margin:58px 0 22px;padding-top:20px;border-top:1px solid #c8d7d0}
h3{font-size:21px;line-height:1.6;margin:36px 0 16px}p{margin:16px 0}li{margin:12px 0}strong{font-weight:700}
.source{font-size:13px;line-height:1.65;color:#64736c;margin:6px 0 18px}
.bilingual{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,1fr);gap:28px;border-top:1px solid #dce6df;border-bottom:1px solid #dce6df;margin:22px 0;padding:18px 0}
.bilingual p{margin:0;font-size:16px;line-height:1.9;min-width:0}.bilingual .english{color:#485e54;font-family:Georgia,"Times New Roman",serif;font-size:17px}
.language-label{display:block;font:12px/1.5 system-ui,sans-serif;color:#687a71;margin-bottom:9px}
.chinese-only .bilingual{grid-template-columns:minmax(0,1fr)}.chinese-only .english{display:none}
.explanation{border-left:3px solid #ba7051;padding-left:16px;margin-top:24px}
.worked-example{margin:36px 0;padding:12px 0 24px;border-top:2px solid #4c8780;border-bottom:1px solid #b9d2cd}
.worked-example h3{margin-top:12px;color:#155a56}.worked-example .bilingual{gap:24px}
.worked-example>p{max-width:100%}.worked-example table{font-variant-numeric:tabular-nums}
.nearby-lesson{margin:32px 0;padding:16px 0 22px;border-top:2px solid #a46d50;border-bottom:1px solid #dbc7b9}
.nearby-lesson h3{margin-top:12px}.nearby-lesson .bilingual{border-color:#e1d6cb}
main>p,main>ol,main>ul{max-width:900px}
figure:has(img[data-detail]){max-width:660px;margin:26px 0}
figure{margin:28px 0 20px;background:#fff}figure img{display:block;max-width:100%;height:auto;margin:0 auto;cursor:zoom-in;border:1px solid #e2e8e4}
figcaption{font-size:13px;line-height:1.65;color:#64746a;padding:8px 0}
.table-scroll{overflow-x:auto;max-width:100%;margin:22px 0 28px;border-top:2px solid #638c7a;border-bottom:1px solid #cbd8d0}
table{width:100%;border-collapse:collapse;font-size:15px;line-height:1.8}th,td{padding:11px 14px;border-bottom:1px solid #dce5df;text-align:left;vertical-align:top;min-width:120px}
th{background:#edf5ef;color:#304c3d;font-weight:600}tbody tr:nth-child(even){background:#f8faf8}
.math{max-width:100%;overflow-x:auto;padding:10px 0}mjx-container{max-width:100%;overflow-x:auto;overflow-y:hidden}mjx-container:not([display="true"]){display:inline-block;vertical-align:middle}
dialog{width:96vw;max-width:1600px;max-height:94vh;padding:52px 16px 16px;border:1px solid #b8c4be;border-radius:4px;overflow:auto;background:#fff}
dialog::backdrop{background:#15201cd9}dialog img{display:block;max-width:100%;width:auto;height:auto;margin:auto;cursor:zoom-in}
dialog.native img{max-width:none;margin:0;cursor:zoom-out}dialog .close{position:sticky;float:right;right:0;top:0;margin-top:-43px;background:#fff;border:1px solid #91a296;border-radius:4px;width:38px;height:38px;font-size:25px;line-height:1}
dialog .zoom-size{position:sticky;float:left;left:0;top:0;margin-top:-43px;background:#fff;border:1px solid #91a296;border-radius:4px;width:38px;height:38px;font-size:23px}
dialog .image-caption{font-size:14px;line-height:1.6;margin-top:14px}body.zoom-open{overflow:hidden}
:focus-visible{outline:3px solid #dc9863;outline-offset:4px}pre{overflow:auto}
@media(max-width:1100px){.layout{grid-template-columns:165px minmax(0,1fr);gap:22px}.bilingual{gap:20px}.bilingual .english{font-size:16px}}
@media(max-width:820px){.layout{display:block;padding:20px 20px 60px}.contents{position:static;max-height:none;border-bottom:1px solid #d6e2da;padding-bottom:12px;margin-bottom:22px}
.contents summary{display:list-item;cursor:pointer;color:#096a70;font-size:14px;padding:2px 0}.contents .toc-body{display:grid;grid-template-columns:1fr 1fr;gap:2px 12px}
.contents strong{grid-column:1/-1}.contents .source-nav{grid-column:1/-1;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:4px}.contents .source-nav strong{grid-column:1/-1}
.bilingual{grid-template-columns:minmax(0,1fr);gap:18px}.bilingual .english{border-top:1px dashed #cfdbd3;padding-top:16px}h1{font-size:27px}h2{font-size:23px}h3{font-size:20px}}
@media(max-width:460px){body{font-size:16px}.topbar-inner{padding:10px 14px;gap:10px}.topbar-links{gap:10px;font-size:12px}.topbar-links a:nth-child(3){display:none}
.language-switch button{font-size:12px;padding:5px 9px}.layout{padding:18px 16px 50px}h1{font-size:25px}h2{font-size:22px}h3{font-size:19px}.contents{font-size:13px}
.bilingual p{font-size:16px}th,td{min-width:125px;padding:9px 11px}.explanation{padding-left:12px}dialog{width:98vw}}
@media print{.topbar,.contents,dialog{display:none}.layout{display:block;padding:0}h2{break-after:avoid}figure,.bilingual{break-inside:avoid}a{color:inherit}.table-scroll{overflow:visible}}
"""

SCRIPT = """
const modes=document.querySelectorAll('[data-mode]');
const tocPanel=document.querySelector('.contents details');
const narrow=matchMedia('(max-width:820px)');
const setToc=()=>{tocPanel.open=!narrow.matches;};
setToc();narrow.addEventListener('change',setToc);
for(const button of modes)button.addEventListener('click',()=>{
  document.body.classList.toggle('chinese-only',button.dataset.mode==='chinese');
  for(const sibling of modes)sibling.setAttribute('aria-pressed',String(sibling===button));
});
const dialog=document.querySelector('#image-dialog');let opener=null;
const resize=()=>{dialog.classList.toggle('native');dialog.querySelector('.zoom-size').setAttribute('aria-pressed',String(dialog.classList.contains('native')));};
dialog.querySelector('.zoom-size').addEventListener('click',resize);
dialog.querySelector('img').addEventListener('click',resize);
for(const image of document.querySelectorAll('figure img')){
  image.tabIndex=0;image.setAttribute('role','button');image.setAttribute('aria-label',image.alt+'，放大');
  const open=()=>{opener=image;dialog.classList.remove('native');dialog.querySelector('.zoom-size').setAttribute('aria-pressed','false');
    const zoom=dialog.querySelector('img');zoom.src=image.src;zoom.alt=image.alt;dialog.querySelector('.image-caption').textContent=image.alt;
    dialog.showModal();document.body.classList.add('zoom-open');};
  image.addEventListener('click',open);
  image.addEventListener('keydown',event=>{if(event.key==='Enter'||event.key===' '){event.preventDefault();open();}});
}
dialog.querySelector('.close').addEventListener('click',()=>dialog.close());
dialog.addEventListener('click',event=>{if(event.target===dialog)dialog.close();});
dialog.addEventListener('close',()=>{document.body.classList.remove('zoom-open');opener?.focus({preventScroll:true});});
const links=[...document.querySelectorAll('.contents a[href]')];
for(const link of links)link.addEventListener('click',()=>{if(narrow.matches)tocPanel.open=false;});
const observer=new IntersectionObserver(entries=>{for(const entry of entries){if(entry.isIntersecting)for(const link of links)link.classList.toggle('active',link.hash==='#'+entry.target.id);}}, {rootMargin:'-80px 0px -65% 0px'});
for(const link of links){const node=document.getElementById(link.hash.slice(1));if(node)observer.observe(node);}
"""


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def initial_snapshot():
    WORK.mkdir(exist_ok=True)
    baseline = WORK / "baseline.json"
    if baseline.exists():
        return json.loads(baseline.read_text(encoding="utf-8"))
    result = {}
    for slug in SLUGS:
        folder = MONTH / f"{slug}-reader"
        source = (folder / "paper.md").read_text(encoding="utf-8")
        source_map = json.loads((folder / "source_map.json").read_text(encoding="utf-8"))
        (WORK / f"{slug}-original.md").write_text(source, encoding="utf-8")
        result[slug] = {
            "research_longform_sha256": sha(MONTH / f"{slug}.md"),
            "reader_sha256": sha(folder / "paper.md"),
            "source_map_sha256": sha(folder / "source_map.json"),
            "source_block_ids": [block["id"] for block in source_map["blocks"]],
            "source_text_hash": hashlib.sha256(json.dumps(
                [(b["id"], b.get("original_text"), b.get("translation"))
                 for b in source_map["blocks"]], ensure_ascii=False).encode()).hexdigest(),
        }
    save_json(baseline, result)
    return result


def insert_guide(source, guide):
    if MARKER in source:
        return source.split(MARKER)[0] + MARKER + "\n\n" + guide + "\n\n" + END + source.split(END, 1)[1]
    match = re.search(r"^## (?:页码与章节索引|页码索引|阅读目录)", source, re.M)
    if not match:
        raise ValueError("Reader has no index")
    return source[:match.start()] + MARKER + "\n\n" + guide + "\n\n" + END + "\n\n" + source[match.start():]


def insert_worked_example(source, example, slug):
    start = "<!-- worked-example:start -->"
    end = "<!-- worked-example:end -->"
    block = start + "\n\n" + example.strip() + "\n\n" + end + "\n\n"
    if start in source:
        return source.split(start, 1)[0] + block + source.split(end, 1)[1].lstrip("\n")
    following = {
        "observation-conditioned-latent-energy": '<a id="S028"></a>',
        "omnilatent": '<a id="S050"></a>',
        "sscb": '<a id="S035"></a>',
        "amodalmate": '<a id="page-5"></a>',
    }[slug]
    assert source.count(following) == 1, (slug, following)
    return source.replace(following, block + following, 1)


def linebreak_equations(source, slug):
    if slug == "observation-conditioned-latent-energy":
        layouts = {
            "E001": r"""\begin{aligned}
\min_{\mathbf z}\;&\mathcal L_{\mathrm{obs}}(\mathbf z;f_\theta,\mathcal O^\star),\\
\mathcal L_{\mathrm{obs}}&(\mathbf z;f_\theta,\mathcal O^\star)\\
&=\frac1m\sum_{j=1}^m
  \ell_{\mathrm{SDF}}\!\left(f_\theta(\mathbf x_j,\mathbf z),s_j\right).
\end{aligned}""",
            "E003": r"""\begin{aligned}
\min_{\mathbf z}\;&\mathcal L_{\mathrm{obs}}(\mathbf z;f_\theta,\mathcal O^\star)\\
&+\lambda_2R_2(\mathbf z)\\
&+\lambda_C E_\phi\!\left(
  \tilde{\mathbf z}(\mathbf z),\mathbf c_\psi(\mathcal O^\star)\right).
\end{aligned}""",
            "E004": r"""\begin{aligned}
\mathcal L_{\mathrm{CEM}}={}&
\mathbb E\Bigl[\frac1d\\
&\left\|\nabla_{\tilde z_t}E_\phi(\tilde z_t,c_i)
+(\tilde z_i-\tilde z_0)\right\|_2^2\Bigr].
\end{aligned}""",
            "E005": r"""\begin{aligned}
\mathcal L_{\mathrm{rank}}={}&
\mathbb E_{i,k}\Bigl[
\operatorname{softplus}\bigl(\\
&E_\phi(\tilde z_i,c_i)+m_{\mathrm{rank}}\\
&\qquad-E_\phi(\tilde z_k,c_i)\bigr)\Bigr]\\
+{}&\mathbb E_{i,k}\Bigl[
\operatorname{softplus}\bigl(\\
&E_\phi(\tilde z_i,c_i)+m_{\mathrm{rank}}\\
&\qquad-E_\phi(\tilde z_i,c_k)\bigr)\Bigr].
\end{aligned}""",
            "E007": r"""\begin{aligned}
\mathcal L_{\mathrm{neg}}={}&
\mathbb E\Bigl[\operatorname{softplus}\bigl(\\
&\bar E_{\mathrm{pos}}+m_{\mathrm{neg}}\\
&\qquad-E_\phi(\tilde z^{-},c_i)\bigr)\Bigr].
\end{aligned}""",
            "E008": r"""\begin{aligned}
\mathcal L_{\mathrm{energy}}={}&
\alpha_{\mathrm{CEM}}\mathcal L_{\mathrm{CEM}}\\
&+\alpha_{\mathrm{rank}}\mathcal L_{\mathrm{rank}}\\
&+\alpha_{\mathrm{neg}}\mathcal L_{\mathrm{neg}}\\
&+\alpha_{\mathrm{scale}}\\
&\quad\mathbb E_{(\tilde z,c)\in\mathcal B_{\mathrm{energy}}}
\left[E_\phi(\tilde z,c)^2\right].
\end{aligned}""",
        }
    elif slug == "omnilatent":
        layouts = {"E001": r"""\begin{aligned}
\mathcal L_{vae}={}&\lambda_{kl}\mathcal L_{KL}
+\lambda_{sdf}\mathcal L_{sdf}\\
&+\lambda_{def}\mathcal L_{def}\\
&+\lambda_{app}\mathcal L_{app}
+\lambda_{part}\mathcal L_{part}.
\end{aligned}""",
                   "E002": r"""\begin{aligned}
\mathcal L_{flow}={}&\mathbb E_{t,z_0,z_1}\\
&\left\|v_\theta(z_t,t,\mathbf c)-(z_1-z_0)\right\|^2,
\end{aligned}"""}
    elif slug == "sscb":
        layouts = {
            "E002": r"""\begin{aligned}
\gamma&=\mathbf F^{-1}\mathbf D\mathbf F\kappa+\epsilon,\\
\text{where}\quad
\mathbf D&=\frac{k_x^2-k_y^2+2ik_xk_y}{k_x^2+k_y^2}.
\end{aligned}""",
            "E004": r"""\begin{aligned}
\widehat R^+(\mathcal C_{\lambda;\alpha}(\hat x))={}&\\
\sup\Bigl\{R:\;&P\Bigl(\mathrm{Binom}(N_C,R)\\
&\leq\lceil N_C\widehat R(
\mathcal C_{\lambda;\alpha}(\hat x))\rceil\Bigr)\\
&\geq\delta\Bigr\},
\end{aligned}""",
            "E005": r"""\begin{aligned}
s_{\mathbf M}(x^\star,\hat x(y))
&=\frac1m\|x^\star-\hat x(y)\|_{\mathbf M}^2\\
&=\frac1m(x^\star-\hat x(y))^\top\\
&\qquad\mathbf M(x^\star-\hat x(y)),
\end{aligned}""",
            "E007": r"""\begin{aligned}
\text{SURE}(y)={}&
\frac1m\|y-\mathbf A\hat x(y)\|_2^2\\
&-\text{tr}(\Sigma)\\
&+\frac2m\text{tr}\left(
\Sigma\frac{\partial}{\partial y}\mathbf A\hat x(y)\right).
\end{aligned}""",
            "E008": r"""\begin{aligned}
s_{\mathbf P}(x^\star,\hat x(y))
&=\frac1m\|\mathbf P x^\star-\mathbf P\hat x(y)\|_2^2\\
&=\frac1m\|\mathbf A^\dagger\mathbf A x^\star\\
&\qquad-\mathbf A^\dagger\mathbf A\hat x(y)\|_2^2,
\end{aligned}""",
            "E009": r"""\begin{aligned}
\text{SURE}(y)={}&
\frac1m\|\mathbf A^\dagger(\mathbf A\hat x(y)-y)\|_2^2\\
&-\frac1m\text{tr}\left(
(\mathbf A^\dagger)^\top\mathbf A^\dagger\Sigma\right)\\
&+\frac2m\text{tr}\Bigl(\Sigma\frac{\partial}{\partial y}\\
&\qquad\bigl((\mathbf A^\dagger)^\top
\mathbf A^\dagger\mathbf A\hat x(y)\bigr)\Bigr).
\end{aligned}""",
        }
    else:
        layouts = {}
    for eid, latex in layouts.items():
        pattern = r'(<a id="' + eid + r'"></a>[\s\S]*?\$\$\n)[\s\S]*?(\n\$\$)'
        source, count = re.subn(pattern, lambda m: m[1] + latex + m[2], source, count=1)
        assert count == 1, (slug, eid)
    return source


def render(source, slug, source_map):
    md_path = MONTH / f"{slug}-reader/paper.md"
    output = OUTPUT / f"{slug}-reader.html"
    held = []

    def stash(match):
        held.append(match[0])
        return f"READERMATHTOKEN{len(held)-1}END"

    safe = re.sub(r"\$\$[\s\S]*?\$\$|(?<!\\)\$[^\n$]+?(?<!\\)\$", stash, source)
    body = markdown.markdown(safe, extensions=["tables", "fenced_code", "attr_list"])
    for index, formula in enumerate(held):
        escaped = html.escape(formula)
        if formula.startswith("$$"):
            escaped = '<div class="math">' + escaped + "</div>"
        body = body.replace(f"READERMATHTOKEN{index}END", escaped)
    soup = BeautifulSoup(body, "html.parser")
    for tag in soup.find_all(["a", "img"]):
        attr = "src" if tag.name == "img" else "href"
        value = tag.get(attr, "")
        if not value or value.startswith(("#", "https:", "http:", "mailto:", "data:")):
            continue
        path, sep, fragment = value.partition("#")
        target = (md_path.parent / unquote(path)).resolve()
        if target.parent == MONTH and target.suffix == ".md":
            candidate = OUTPUT / (target.stem + ".html")
            if candidate.exists():
                target = candidate
        tag[attr] = Path(os.path.relpath(target, output.parent)).as_posix() + (sep + fragment if sep else "")

    h1 = soup.find("h1")
    if h1:
        details = soup.new_tag("details", attrs={"class": "provenance"})
        summary = soup.new_tag("summary")
        summary.string = "原文、作者、许可与版本说明"
        details.append(summary)
        sibling = h1.next_sibling
        while sibling and str(sibling).strip() not in ("teaching-guide:start", "<!-- teaching-guide:start -->"):
            following = sibling.next_sibling
            details.append(sibling.extract())
            sibling = following
        h1.insert_after(details)
        intro = soup.new_tag("p", attrs={"class": "reader-intro"})
        intro.string = {
            "amodalbox": "从同步图像和稀疏LiDAR出发，跟着一个被遮挡实例走过资产生成、跨模态对齐、时序处理和包围盒标注；重点分清生成先验与真实几何证据。",
            "observation-conditioned-latent-energy": "从32个坐标/SDF测量补出三维形状：先理解观测如何约束解，再看条件先验怎样选择隐藏几何。",
            "omnilatent": "从单图生成带部件的三维资产；重点分清生成几何与给定完整几何的部件补全。",
            "sscb": "给已有重建器加上误差集合：先跟含噪观测走一遍，再核对它能保证什么。",
            "amodalmate": "从隐藏接口的尺寸错误，理解生成、几何修复、试装与回退怎样串起来。",
        }[slug]
        h1.insert_after(intro)

    for table in list(soup.find_all("table")):
        table.wrap(soup.new_tag("div", attrs={"class": "table-scroll", "tabindex": "0", "role": "region", "aria-label": "数据表格"}))

    pair_labels = {
        "English:": ("中文：", "EN · 教学释义", "中文 · 对应释义"),
        "English caption paraphrase:": ("中文图注释义：", "EN · 图注释义", "中文 · 对应图注"),
        "Original:": ("中文:", "EN · ORIGINAL", "中文 · 对应翻译"),
    }
    for paragraph in list(soup.find_all("p")):
        if paragraph.find_parent(class_="bilingual"):
            continue
        strong = paragraph.find("strong", recursive=False)
        if not strong:
            continue
        label = strong.get_text()
        if label in pair_labels:
            expected, en_label, zh_label = pair_labels[label]
            chinese = paragraph.find_next_sibling("p")
            if not chinese or not chinese.get_text().startswith(expected):
                raise ValueError(f"Unpaired {slug}: {paragraph.get_text()[:100]}")
            pair = soup.new_tag("div", attrs={"class": "bilingual"})
            paragraph.insert_before(pair)
            for item, cls, marker_text in [(chinese, "chinese", zh_label), (paragraph, "english", en_label)]:
                item["class"] = cls
                item.find("strong", recursive=False).decompose()
                marker = soup.new_tag("span", attrs={"class": "language-label"})
                marker.string = marker_text
                item.insert(0, marker)
                pair.append(item.extract())
        elif label in ("Source:", "出处："):
            paragraph["class"] = "source"
        elif label.startswith(("讲解", "阅读注释")):
            paragraph["class"] = "explanation"

    for image in list(soup.find_all("img")):
        parent = image.parent
        figure = soup.new_tag("figure")
        if parent.name == "p" and len(parent.find_all("img")) == 1:
            parent.replace_with(figure)
        else:
            image.insert_before(figure)
        image["loading"] = "lazy"
        if re.search(r"F002-(localize|edit|pose|verify|vae|generation)\.png$", image.get("src", "")):
            image["data-detail"] = "true"
        figure.append(image.extract())
        caption = soup.new_tag("figcaption")
        caption.string = image.get("alt", "")
        figure.append(caption)

    start = soup.find(string=lambda text: text and str(text).strip() == "worked-example:start")
    end = soup.find(string=lambda text: text and str(text).strip() == "worked-example:end")
    if start and end:
        section = soup.new_tag("section", attrs={"class": "worked-example", "aria-label": "带数值的教学推演"})
        start.insert_before(section)
        node = start.next_sibling
        while node is not end:
            following = node.next_sibling
            section.append(node.extract())
            node = following
        start.extract()
        end.extract()

    for start in list(soup.find_all(string=lambda text: text and str(text).strip() == "nearby-lesson:start")):
        end = start.find_next(string=lambda text: text and str(text).strip() == "nearby-lesson:end")
        if end is None:
            raise ValueError(f"Unclosed nearby lesson: {slug}")
        section = soup.new_tag("section", attrs={"class": "nearby-lesson", "aria-label": "正文难点讲解"})
        start.insert_before(section)
        node = start.next_sibling
        while node is not end:
            following = node.next_sibling
            section.append(node.extract())
            node = following
        start.extract()
        end.extract()

    guides = []
    for heading in soup.find_all("h2"):
        preceding = heading.find_previous_sibling()
        if preceding and preceding.name == "p":
            anchor = preceding.find("a", id=re.compile("^guide-"))
        elif preceding and preceding.name == "a":
            anchor = preceding if preceding.get("id", "").startswith("guide-") else None
        else:
            anchor = None
        if anchor:
            guides.append((anchor["id"], heading.get_text().split("：", 1)[-1]))
    if not guides:
        raise ValueError(f"No guide navigation for {slug}")
    if slug == "amodalmate":
        guides += [("problem", "问题与根因"), ("pipeline", "完整输入"),
                   ("generation", "候选与尺度"), ("repair", "修复与验收"),
                   ("experiments", "实验与对照"), ("transfer", "任务迁移与idea")]
    elif slug != "amodalbox":
        guides.append(("source-reading", "完整逐段对照"))
    lesson_id = {
        "amodalbox": "lesson-alignment",
        "observation-conditioned-latent-energy": "lesson-energy",
        "omnilatent": "lesson-flow",
        "sscb": "lesson-nullspace",
        "amodalmate": "lesson-geometry-pose",
    }[slug]
    guides.insert(1, (lesson_id, "带数值算一遍"))
    for section in soup.select("section.nearby-lesson"):
        anchor = section.find("a", id=True)
        heading = section.find("h3")
        if anchor and heading:
            guides.append((anchor["id"], heading.get_text()))

    title = source_map["paper"]["title"]
    arxiv_url = source_map["paper"].get("source_url") or source_map["paper"]["source_path"].replace("/pdf/", "/html/")
    essay = OUTPUT / f"{slug}.html"
    if slug == "amodalbox" and not essay.exists():
        reader_path = Path(os.path.relpath(md_path, output.parent)).as_posix()
        companion_link = f'<a href="{reader_path}">Markdown读本</a>'
    else:
        companion_link = f'<a href="{slug}.html">研究长文</a>'
    header = (
        '<div class="topbar"><div class="topbar-inner"><div class="topbar-links">'
        '<a href="../../../index.html">文献归档</a>'
        f'{companion_link}'
        f'<a href="{html.escape(arxiv_url)}">原论文</a></div>'
        '<div class="language-switch" role="group" aria-label="阅读语言">'
        '<button data-mode="both" aria-pressed="true">中英对照</button>'
        '<button data-mode="chinese" aria-pressed="false">中文</button></div></div></div>'
    )
    aside = ('<aside class="contents" aria-label="阅读目录"><details open>'
             '<summary>阅读目录与原文页码</summary><div class="toc-body">'
             f'<strong>图文精读 · 修订 {DATE}</strong>')
    aside += "".join(f'<a href="#{anchor}">{html.escape(name)}</a>' for anchor, name in guides)
    pages = (source_map["paper"].get("page_count")
             or source_map["paper"].get("pages") or len(source_map["pages"]))
    aside += '<div class="source-nav"><strong>按原PDF核对</strong>'
    if slug == "amodalbox":
        aside += "".join(
            f'<a href="{html.escape(arxiv_url)}#page={i}">PDF p.{i}</a>'
            for i in range(1, pages + 1))
    elif slug != "amodalmate":
        aside += "".join(f'<a href="#P{i:02}">p.{i}</a>' for i in range(1, pages + 1))
    else:
        aside += "".join(f'<a href="#page-{i}">p.{i}</a>' for i in range(1, pages + 1))
    aside += "</div></div></details></aside>"
    dialog = ('<dialog id="image-dialog" aria-label="图表放大">'
              '<button class="close" aria-label="关闭图表" title="关闭">×</button>'
              '<button class="zoom-size" aria-label="切换原始尺寸" title="原始尺寸 / 适合窗口" aria-pressed="false">⊕</button>'
              '<img alt=""><p class="image-caption"></p></dialog>')
    if slug == "amodalbox":
        dialog = ('<dialog id="image-dialog" aria-label="图表放大">'
                  '<div class="zoom-toolbar">'
                  '<button class="zoom-size" aria-label="切换原始尺寸" title="原始尺寸 / 适合窗口" aria-pressed="false">⊕</button>'
                  '<button class="close" aria-label="关闭图表" title="关闭">×</button></div>'
                  '<div class="zoom-content" tabindex="0" role="region" aria-label="放大图表">'
                  '<img alt=""><p class="image-caption"></p></div></dialog>')
    config = r'MathJax={tex:{inlineMath:[["$","$"]],displayMath:[["$$","$$"]],macros:{mathds:["\\mathbb{#1}",1]}}};'
    reader_css = CSS
    if slug == "amodalbox":
        reader_css += '''
mjx-container:not([display="true"]){max-width:none;overflow:visible}
dialog{padding:0;overflow:hidden}dialog[open]{display:flex;flex-direction:column}
.zoom-toolbar{display:flex;justify-content:space-between;flex-shrink:0;padding:10px 16px;border-bottom:1px solid #cbd8d0;background:white}
dialog .zoom-toolbar button{position:static;float:none;margin:0}
.zoom-content{overflow:auto;min-height:0;padding:16px;overscroll-behavior:contain}
'''
    output.write_text(
        '<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        f'<title>{html.escape(title)} · 图文双语精读</title><style>{reader_css}</style>'
        f'<script>{config}</script><script defer src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-chtml.js"></script>'
        f'</head><body>{header}<div class="layout">{aside}<main>{soup}</main></div>{dialog}'
        f"<script>{SCRIPT}</script></body></html>", encoding="utf-8")
    return {"bilingual_pairs": len(soup.select(".bilingual")),
            "images": len(soup.select("figure img")), "tables": len(soup.select("table"))}


def build():
    baseline = initial_snapshot()
    teaching_images = generate_teaching_figures(MONTH)
    results = {}
    for slug in SLUGS:
        folder = MONTH / f"{slug}-reader"
        md_path = folder / "paper.md"
        source_map = json.loads((folder / "source_map.json").read_text(encoding="utf-8"))
        previous_revision = source_map.get("teaching_revision", {})
        if previous_revision and previous_revision.get("date") != DATE:
            history = source_map.setdefault("teaching_revision_history", [])
            if previous_revision not in history:
                history.append(previous_revision.copy())
        assert sha(ROOT / PDFS[slug]) == source_map["paper"]["sha256"]
        with fitz.open(ROOT / PDFS[slug]) as document:
            for crop_id, parent_id, bbox, placement in CROPS.get(slug, []):
                parent = next(f for f in source_map["figures"] if f["id"] == parent_id)
                assert fitz.Rect(parent["bbox"]).contains(fitz.Rect(bbox)), crop_id
                document[parent["page"] - 1].get_pixmap(
                    matrix=fitz.Matrix(5, 5), clip=fitz.Rect(bbox), alpha=False
                ).save(folder / f"assets/{crop_id}.png")
                existing = next((f for f in source_map["figures"] if f["id"] == crop_id), None)
                if existing is None:
                    existing = {
                        "id": crop_id, "page": parent["page"], "bbox": bbox,
                        "image_path": f"assets/{crop_id}.png", "parent_figure": parent_id,
                        "placement_hint": placement,
                        "crop_status": "New source-PDF detail; visual inspection recorded separately in the current revision audit",
                        "original_caption_reproduced": False,
                    }
                    source_map["figures"].append(existing)
                elif crop_id != "F001-inference":
                    existing["bbox"] = bbox
        current_source = md_path.read_text(encoding="utf-8")
        guide_path = folder / "guide.md"
        embedded_guide = source_map.get("teaching_revision", {}).get("guide") == "paper.md#guide-start"
        if guide_path.exists() and not embedded_guide:
            guide = guide_path.read_text(encoding="utf-8")
            guide_reference = "guide.md"
        else:
            assert MARKER in current_source and END in current_source, slug
            guide = current_source.split(MARKER, 1)[1].split(END, 1)[0].strip()
            guide_reference = "paper.md#guide-start"
        example = (folder / "worked_example.md").read_text(encoding="utf-8")
        source = insert_guide(current_source, guide)
        source = linebreak_equations(source, slug)
        source = insert_worked_example(source, example, slug)
        md_path.write_text(source, encoding="utf-8")
        source_map["paper"]["reader_revision_date"] = DATE
        source_map["paper"]["reader_revision_reason"] = REVISION_FOCUS[slug]
        source_map["teaching_blocks"] = [
            {"id": anchor, "type": "teaching_explanation",
             "source_refs": list(dict.fromkeys(re.findall(r"\]\(#([SEFCT]\d+)\)", section))),
             "markdown": section.strip(),
             "evidence_status": "Source-grounded interpretation; target adaptations and experiments are explicitly unrun hypotheses"}
            for anchor, section in re.findall(
                r'<a id="(guide-[^"]+)"></a>([\s\S]*?)(?=<a id="guide-|<a id="source-reading"|$)', guide)
        ]
        source_map["teaching_revision"] = {
            "date": DATE, "guide": guide_reference,
            "original_source_units_preserved": True, "source_pdf_reused": True,
            "new_experiments": False, "new_metadata_verification": False,
            "source_longform_preserved_sha256": baseline[slug]["research_longform_sha256"],
        }
        source_map["nearby_teaching_blocks"] = [
            {
                "id": re.search(r'<a id="([^"]+)">', section)[1],
                "type": "editorial_teaching_explanation",
                "revision_date": DATE,
                "source_refs": list(dict.fromkeys(re.findall(r"\]\(#([SEFCT]\d+)\)", section))),
                "markdown": section.strip(),
                "evidence_status": "Source-grounded interpretation; numerical examples explicitly hypothetical; target experiments not run",
            }
            for section in re.findall(
                r"<!-- nearby-lesson:start -->([\s\S]*?)<!-- nearby-lesson:end -->", source
            )
        ]
        source_map["worked_example"] = {
            "date": source_map.get("worked_example", {}).get("date", DATE),
            "file": "worked_example.md",
            "anchor": re.search(r'<a id="([^"]+)">', example)[1],
            "source_refs": list(dict.fromkeys(re.findall(r"\]\(#([SEFCT]\d+)\)", example))),
            "status": "Independent teaching example; invented values explicitly labelled; not author results or executed model output",
            "new_experiments": False,
        }
        source_map["teaching_figures"] = [{
            "id": teaching_images[slug].stem,
            "image_path": f"assets/{teaching_images[slug].name}",
            "placement": source_map["worked_example"]["anchor"],
            "source_refs": source_map["worked_example"]["source_refs"],
            "creator": "Independent explanatory illustration for this reader",
            "evidence_status": "Hypothetical numbers and simplified geometry; not a source-paper figure, author experiment or model output",
            "sha256": sha(teaching_images[slug]),
        }]
        for equation in source_map.get("equations", []):
            match = re.search(r'<a id="' + re.escape(equation["id"]) + r'"></a>[\s\S]*?\$\$([\s\S]*?)\$\$', source)
            if match:
                equation["reader_latex"] = match[1].strip()
                equation["reader_layout_note"] = "Canonical source latex retained; display may use equivalent line breaks for phones."
        save_json(folder / "source_map.json", source_map)
        notes = folder / "translation_notes.md"
        previous_notes = notes.read_text(encoding="utf-8")
        revision_heading = f"## {DATE} 正文难点解释与图文核验"
        if revision_heading not in previous_notes:
            notes.write_text(
                previous_notes.rstrip() + "\n\n" + revision_heading +
                f"\n\n本次实际补充：{REVISION_FOCUS[slug]}。"
                "新增解释就近放在相关原式、图或实验表之后，并增加目录入口，"
                "原有数值推演和图像继续保留。English与中文逐段对应，额外中文讲解另列；"
                "示意数字不是作者数据或已运行实验。"
                "中英模式桌面中文在左，手机中文在前，英文逐段对应；保留纯中文选项。"
                "保留原有对照、来源单元、图表、书目与独立研究长文。"
                "复用本地已核源PDF/HTML，没有新核发表元数据、重访代码、重导Zotero或运行模型。"
                "所有新目标方案和最小实验均未运行。"
                "长公式仅做等价断行，source_map保留canonical latex；SSCB式7归一化疑点未改。"
                f"桌面/手机截图及交互的本次实际结果见research/audit/{DATE}-reader-revision.json，"
                "不得把历史核验当本次新验证。\n", encoding="utf-8")
        assert sha(MONTH / f"{slug}.md") == baseline[slug]["research_longform_sha256"]
        current_hash = hashlib.sha256(json.dumps(
            [(b["id"], b.get("original_text"), b.get("translation"))
             for b in source_map["blocks"]], ensure_ascii=False).encode()).hexdigest()
        assert current_hash == baseline[slug]["source_text_hash"], slug
        results[slug] = render(source, slug, source_map)
        results[slug]["guide_characters"] = len(guide)
        results[slug]["worked_example_characters"] = len(example)
        results[slug]["research_longform_unchanged"] = True
    save_json(WORK / "build-results.json", results)
    print(json.dumps(results, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--build", action="store_true", required=True)
    parser.parse_args()
    build()
