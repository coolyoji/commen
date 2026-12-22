"""Render the source-grounded CODA companion as a responsive local HTML reader."""

from pathlib import Path
import html
import json
import os
import re
import sys
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / ".work-2026-12-06/pydeps"))
import markdown
from bs4 import BeautifulSoup

FOLDER = ROOT / "docs/md/longform/2026-12/coda-reader"
MARKDOWN = FOLDER / "paper.md"
SOURCE_MAP = FOLDER / "source_map.json"
OUTPUT = ROOT / "docs/html/longform/2026-12/coda-reader.html"

CSS = """
*{box-sizing:border-box}html{scroll-behavior:smooth;scroll-padding-top:82px}
body{margin:0;color:#202826;background:#fff;font:17px/1.85 "Microsoft YaHei",system-ui,sans-serif;letter-spacing:0;overflow-wrap:anywhere}
a{color:#126b68;text-underline-offset:3px}a:hover{color:#914e32}button{font:inherit;cursor:pointer}
.topbar{position:sticky;top:0;z-index:10;background:#fff;border-bottom:1px solid #d8e0dc}
.topbar-inner{max-width:1450px;margin:auto;padding:10px 22px;display:flex;gap:16px;align-items:center;justify-content:space-between}
.topbar-links{display:flex;gap:20px;font-size:14px}.language-switch{display:flex;border:1px solid #afbfba;border-radius:4px;overflow:hidden;flex-shrink:0}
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
.math{max-width:100%;overflow-x:auto;padding:8px 0}mjx-container{max-width:100%;overflow-x:auto;overflow-y:hidden}pre{max-width:100%;overflow:auto}blockquote{margin-left:0;padding-left:14px;border-left:3px solid #75958a}
dialog{width:96vw;max-width:1500px;max-height:94vh;padding:54px 16px 16px;border:1px solid #b9c5bf;border-radius:4px;overflow:auto;background:white}dialog::backdrop{background:#15201cdd}
dialog img{display:block;max-width:100%;width:auto;height:auto;margin:auto;cursor:zoom-in}dialog.native img{max-width:none;margin:0;cursor:zoom-out}
dialog button{position:sticky;top:0;z-index:2;background:#fff;border:1px solid #91a296;border-radius:4px;width:40px;height:40px;font-size:23px}dialog .close{float:right}dialog .zoom-size{float:left}.image-caption{clear:both;font-size:14px;margin-top:16px}body.zoom-open{overflow:hidden}
:focus-visible{outline:3px solid #d98c5a;outline-offset:3px}
@media(max-width:900px){.layout{display:block;padding:20px 20px 55px}.contents{position:static;max-height:none;border-bottom:1px solid #d6e2da;padding:0 0 12px;margin-bottom:22px}.bilingual{grid-template-columns:minmax(0,1fr);gap:14px}.bilingual .english{border-top:1px dashed #cfdbd3;padding-top:13px}.contents nav{display:grid;grid-template-columns:1fr 1fr;gap:4px 10px}}
@media(max-width:460px){body{font-size:16px}.topbar-inner{padding:9px 12px;gap:10px}.topbar-links{gap:10px;font-size:12px}.language-switch button{font-size:12px;padding:4px 8px}.layout{padding:17px 15px 48px}h1{font-size:25px}h2{font-size:22px}h3{font-size:19px}.bilingual p{font-size:16px}th,td{min-width:120px;padding:8px 10px}dialog{width:98vw}}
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


def render():
    source = MARKDOWN.read_text(encoding="utf-8").replace("\r\n", "\n")
    mapping = json.loads(SOURCE_MAP.read_text(encoding="utf-8"))
    math_blocks = []

    def stash(match):
        math_blocks.append(match.group(0))
        return f"READERMATH{len(math_blocks) - 1}TOKEN"

    safe = re.sub(r"\$\$[\s\S]*?\$\$|(?<!\\)\$[^\n$]+?(?<!\\)\$", stash, source)
    body = markdown.markdown(safe, extensions=["tables", "fenced_code", "attr_list"])
    for index, formula in enumerate(math_blocks):
        wrapped = f'<div class="math">{formula}</div>' if formula.startswith("$$") else formula
        body = body.replace(f"READERMATH{index}TOKEN", wrapped)
    soup = BeautifulSoup(body, "html.parser")
    source_blocks = {item["id"]: item for item in mapping["blocks"]}
    caption_ids = {item["id"]: item["caption_id"]
                   for key in ("figures", "tables") for item in mapping.get(key, [])}

    for tag in soup.find_all(["a", "img"]):
        attr = "src" if tag.name == "img" else "href"
        value = tag.get(attr, "")
        if not value or value.startswith(("#", "https:", "http:", "mailto:", "data:")):
            continue
        relative, sep, fragment = value.partition("#")
        target = (FOLDER / unquote(relative)).resolve()
        tag[attr] = Path(os.path.relpath(target, OUTPUT.parent)).as_posix() + (sep + fragment if sep else "")

    for paragraph in list(soup.find_all("p")):
        strong = paragraph.find("strong", recursive=False)
        if not strong:
            continue
        label = strong.get_text(strip=True)
        if label.startswith("English paraphrase (not original wording):"):
            chinese_label = "中文释义："
            en_label = "EN · 独立英文释义"
        elif label.startswith("English paraphrase of table caption:"):
            chinese_label = "中文表注："
            en_label = "EN · 表注独立释义"
        elif label.startswith("English paraphrase of caption:"):
            chinese_label = "中文图注："
            en_label = "EN · 图注独立释义"
        else:
            continue
        translated = paragraph.find_next_sibling("p")
        translated_strong = translated.find("strong", recursive=False) if translated else None
        if not translated_strong or translated_strong.get_text(strip=True) != chinese_label:
            continue
        pair = soup.new_tag("div", attrs={"class": "bilingual"})
        paragraph.insert_before(pair)
        anchor = paragraph.find_previous("a", id=True)
        block_id = anchor.get("id") if anchor else None
        block_id = caption_ids.get(block_id, block_id)
        if block_id in source_blocks:
            pair["data-source-block"] = block_id
        for node, class_name, language in ((translated, "chinese", "中文 · 对应释义"), (paragraph, "english", en_label)):
            node["class"] = class_name
            node.find("strong", recursive=False).decompose()
            if block_id in source_blocks:
                field = "translation" if class_name == "chinese" else "english_paraphrase"
                source_blocks[block_id][field] = node.get_text(" ", strip=True)
            label_node = soup.new_tag("span", attrs={"class": "language-label"})
            label_node.string = language
            node.insert(0, label_node)
            pair.append(node.extract())

    SOURCE_MAP.write_text(json.dumps(mapping, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    for table in soup.find_all("table"):
        wrapper = soup.new_tag("div", attrs={"class": "table-scroll", "role": "region", "tabindex": "0", "aria-label": "可横向滚动表格"})
        table.wrap(wrapper)
    for image in soup.select("img"):
        image["loading"] = "lazy"
        parent = image.parent
        if parent.name != "figure":
            figure = soup.new_tag("figure")
            image.wrap(figure)
            caption_node = soup.new_tag("figcaption")
            caption_node.string = image.get("alt", "论文原图裁剪")
            figure.append(caption_node)

    for anchor in list(soup.select("a[id]")):
        original_id = anchor.get("id", "")
        if re.fullmatch(r"[SEFTC]\d{3}", original_id):
            alias = soup.new_tag("span", attrs={"id": original_id.lower(), "aria-hidden": "true"})
            anchor.insert_before(alias)

    main = soup.new_tag("main")
    for child in list(soup.contents):
        main.append(child.extract())
    first_para = main.find("p")
    if first_para:
        first_para["class"] = "intro"

    toc = []
    used_ids = {node["id"] for node in main.select("[id]")}
    for heading in main.find_all(["h2", "h3"]):
        if not heading.get("id"):
            clean = re.sub(r"[^a-z0-9]+", "-", heading.get_text(" ", strip=True).lower()).strip("-")
            base = f"section-{clean or 'heading'}"
            candidate = base
            suffix = 2
            while candidate in used_ids:
                candidate = f"{base}-{suffix}"
                suffix += 1
            heading["id"] = candidate
            used_ids.add(candidate)
        toc.append(f'<a href="#{html.escape(heading["id"])}">{html.escape(heading.get_text(" ", strip=True))}</a>')
    contents = ('<aside class="contents" aria-label="读本目录"><strong>目录</strong><nav>'
                + "".join(toc)
                + '</nav><div class="source-nav"><strong>原文 PDF 页</strong>')
    for page in mapping["pages"]:
        block_id = next(iter(page["block_ids"]), None)
        if block_id:
            contents += f'<a href="#{html.escape(block_id)}">p.{page["page"]}</a>'
        else:
            contents += f'<a href="https://arxiv.org/pdf/2609.25654v1#page={page["page"]}">p.{page["page"]} ↗</a>'
    contents += '</div></aside>'
    header = (
        '<header class="topbar"><div class="topbar-inner"><div class="topbar-links">'
        '<a href="../../../index.html">文献归档</a>'
        '<a href="../../../md/longform/2026-12/coda.md">研究长文</a>'
        '<a href="https://arxiv.org/html/2609.25654v1">原论文</a></div>'
        '<div class="language-switch" role="group" aria-label="阅读语言">'
        '<button data-mode="both" aria-pressed="true">中英对照</button>'
        '<button data-mode="chinese" aria-pressed="false">中文</button></div></div></header>'
    )
    dialog = ('<dialog id="image-dialog" aria-label="图表放大">'
              '<button class="zoom-size" aria-label="切换原始尺寸" title="原始尺寸 / 适合窗口" aria-pressed="false">⊕</button>'
              '<button class="close" aria-label="关闭图表" title="关闭">×</button>'
              '<img alt=""><p class="image-caption"></p></dialog>')
    pages = mapping["paper"]["page_count"]
    html_text = (
        '<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>CODA · 图文中英精读</title><style>' + CSS + '</style>'
        '<script>MathJax={tex:{inlineMath:[["$","$"]],displayMath:[["$$","$$"]]}};</script>'
        '<script defer src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-chtml.js"></script>'
        '</head><body>' + header + '<div class="layout">' + contents + str(main) + '</div>' + dialog +
        '<script>' + SCRIPT + '</script></body></html>'
    )
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(html_text, encoding="utf-8")
    return {"html": str(OUTPUT.relative_to(ROOT)), "bilingual_pairs": len(main.select(".bilingual")),
            "images": len(main.select("figure img")), "tables": len(main.select("table")),
            "equation_ids": len(mapping.get("equations", [])), "pdf_page_links": len(mapping.get("pages", []))}


if __name__ == "__main__":
    print(json.dumps(render(), ensure_ascii=False, indent=2))
