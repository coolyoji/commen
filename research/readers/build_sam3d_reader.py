"""Build the source-mapped, bilingual SAM 3D reader and tight PDF crops."""
from pathlib import Path
import hashlib
import html
import json
import re
import sys
import ast
import os
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / '.work-2026-12-06/pydeps'))
sys.path.insert(0, str(ROOT / 'research/readers'))
import pymupdf as fitz
import markdown
from bs4 import BeautifulSoup

builder_tree=ast.parse((ROOT/'research/readers/build_readers.py').read_text(encoding='utf-8'))
builder_constants={node.targets[0].id:ast.literal_eval(node.value) for node in builder_tree.body
    if isinstance(node,ast.Assign) and len(node.targets)==1 and isinstance(node.targets[0],ast.Name)
    and node.targets[0].id in {'CSS','SCRIPT'} and isinstance(node.value,ast.Constant)}
CSS,SCRIPT=builder_constants['CSS'],builder_constants['SCRIPT']

FOLDER = ROOT / 'docs/md/longform/2026-12/sam-3d-reader'
ASSETS = FOLDER / 'assets'
PDF = ROOT / '.work-2026-12-21/download-cache/SAM-3D-2511.16624v2.pdf'
HTML = ROOT / 'docs/html/longform/2026-12/sam-3d-reader.html'
ASSETS.mkdir(parents=True, exist_ok=True)
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()

def crop(document, page, box, name):
    rect = fitz.Rect(box)
    pix = document[page - 1].get_pixmap(matrix=fitz.Matrix(4, 4), clip=rect, alpha=False)
    target = ASSETS / name
    pix.save(target)
    return target

def line_page(text):
    nums = [int(x) for x in re.findall(r'\bp\.?\s*(\d+)\b', text)]
    if not nums:
        nums = [int(x) for x in re.findall(r'\bpp?\.?\s*(\d+)', text)]
    return nums[0] if nums else None

def save_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

with fitz.open(PDF) as document:
    assets = {
        'F002': crop(document, 3, [94.4, 63.8, 517.6, 237.2], 'F002-architecture.png'),
        'F004': crop(document, 5, [70.9, 63.8, 541.1, 181.7], 'F004-stages.png'),
        'F006': crop(document, 8, [82.6, 63.8, 529.4, 310.7], 'F006-comparison.png'),
        'E002-E003': crop(document, 32, [150, 59, 555, 222], 'E002-003-dpo.png'),
        'E004': crop(document, 32, [65, 458, 555, 523], 'E004-shortcut.png'),
    }
    assert all(p.stat().st_size > 12000 for p in assets.values())

paper_path = FOLDER / 'paper.md'
source = paper_path.read_text(encoding='utf-8').replace('\r\n', '\n')
if '本次阅读：** 2026-12-21' not in source:
    source = source.replace('**本次阅读：** 2026-12-18', '**本次阅读：** 2026-12-21')
source = source.replace('**English:**', '**English paraphrase:**')
# Preserve the original objective and its interpolation definitions in one
# numbered display block, using line breaks only to make the source readable.
if '\\begin{aligned}' not in source:
    source, count = re.subn(
        r'\$\$\n([\s\S]*?)\n\$\$\n\n(?:<a id="E\d{3}"></a>\n)?\$\$\n([\s\S]*?)\n\$\$',
        lambda m: '$$\n\\begin{aligned}\n' + m.group(1).rstrip() + r'\\' + '\n'
                  + m.group(2).lstrip() + '\n\\end{aligned}\n$$',
        source, count=1)
    assert count == 1

# Give every bilingual teaching pair and source object a stable anchor.
lines = [line for line in source.splitlines()
         if not re.fullmatch(r'<a id="(?:S\d{3}|C\d{3}|F\d{3}|T\d{3}|E\d{3})"></a>', line)]
blocks, pages, out = [], {}, []
current_source = ''
counter = caption_counter = 0
for i, line in enumerate(lines):
    if line.startswith('**Source:**'):
        current_source = line
        if line.startswith('**Source:** PDF p. 32, Appendix C.3'):
            out.extend(['<a id="E002"></a>', '<a id="E003"></a>'])
            blocks.extend([
                {'id':'E002','page':32,'type':'equation_crop','printed_equation':'(2)',
                 'image_path':'assets/E002-003-dpo.png','confidence':'medium','source_pointer':'Appendix C.3, Eq. (2)'},
                {'id':'E003','page':32,'type':'equation_crop','printed_equation':'(3)',
                 'image_path':'assets/E002-003-dpo.png','confidence':'medium','source_pointer':'Appendix C.3, Eq. (3)'},
            ])
            pages.setdefault(32, []).extend(['E002','E003'])
        elif line.startswith('**Source:** PDF p. 32, Appendix C.4'):
            out.append('<a id="E004"></a>')
            blocks.append({'id':'E004','page':32,'type':'equation_crop','printed_equation':'(4)',
                'image_path':'assets/E004-shortcut.png','confidence':'high','source_pointer':'Appendix C.4, Eq. (4)'})
            pages.setdefault(32, []).append('E004')
        out.append(line)
    elif line.startswith('**English paraphrase:**'):
        counter += 1
        sid = f'S{counter:03d}'
        en = line[len('**English paraphrase:**'):].strip()
        zh = lines[i+2][len('**中文：**'):].strip() if i+2 < len(lines) and lines[i+2].startswith('**中文：**') else ''
        page = line_page(current_source)
        out.extend([f'<a id="{sid}"></a>',line])
        blocks.append({'id':sid,'page':page,'type':'editorial_paraphrase','order':counter,
            'english_paraphrase':en,'translation':zh,'confidence':'high','source_pointer':current_source,
            'evidence_status':'Independent source-grounded paraphrase; not original paper text'})
        if page: pages.setdefault(page, []).append(sid)
    elif line.startswith('**English caption paraphrase:**'):
        caption_counter += 1
        cid = f'C{caption_counter:03d}'
        en = line[len('**English caption paraphrase:**'):].strip()
        zhline = lines[i+2] if i+2 < len(lines) else ''
        zh = zhline[len('**中文图注释义：**'):].strip() if zhline.startswith('**中文图注释义：**') else ''
        page = line_page(current_source)
        out.extend([f'<a id="{cid}"></a>',line])
        blocks.append({'id':cid,'page':page,'type':'caption_paraphrase','order':caption_counter,
            'english_paraphrase':en,'translation':zh,'confidence':'high','source_pointer':current_source,
            'evidence_status':'Caption paraphrase; figure itself is the cited source crop'})
        if page: pages.setdefault(page, []).append(cid)
    elif line.startswith('### 图 2：'):
        out.extend(['<a id="F002"></a>', line])
    elif line.startswith('### 图 4：'):
        out.extend(['<a id="F004"></a>', line])
    elif line.startswith('## 代表图：'):
        out.extend(['<a id="F006"></a>', line])
    elif line.startswith('### 表 2：'):
        out.extend(['<a id="T002"></a>', line])
    elif line.startswith('### 表 4：'):
        out.extend(['<a id="T004"></a>', line])
    elif line == '$$' and sum(v == '$$' for v in lines[:i]) % 2 == 0:
        eid = 'E001'
        end = lines.index('$$', i + 1)
        out.extend([f'<a id="{eid}"></a>', line])
        blocks.append({'id':eid,'page':31,'type':'equation','equation_number':'1' if eid=='E001' else None,
            'latex':'\n'.join(lines[i+1:end]), 'confidence':'high',
            'source_pointer':'Appendix C.2, Eq. (1), interpolation and velocity definitions'})
        pages.setdefault(31, []).append(eid)
    else:
        out.append(line)
source = '\n'.join(out) + '\n'
paper_path.write_text(source, encoding='utf-8')

figures = [
    {'id':'F002','page':3,'caption_id':'C001','image_path':'assets/F002-architecture.png','bbox':[94.4,63.8,517.6,237.2],
     'placement_hint':'near_first_mention','placed_after':'S002','alt_text':'原论文图2：SAM 3D Geometry粗形状/布局分支与Texture & Refinement细化分支。'},
    {'id':'F004','page':5,'caption_id':'C002','image_path':'assets/F004-stages.png','bbox':[70.9,63.8,541.1,181.7],
     'placement_hint':'near_first_mention','placed_after':'S003','alt_text':'原论文图4：合成预训练、render-paste、真实数据对齐、偏好优化与模型参与标注的数据引擎。'},
    {'id':'F006','page':8,'caption_id':'C003','image_path':'assets/F006-comparison.png','bbox':[82.6,63.8,529.4,310.7],
     'placement_hint':'near_first_mention','placed_after':'S005','alt_text':'原论文图6：SA-3DAO定性比较；最右列是艺术家创建的参照形状。'},
]
mapping = {
    'paper':{'title':'SAM 3D: 3Dfy Anything in Images','venue':None,'source_type':'pdf',
        'language':'en','source_url':'https://arxiv.org/html/2511.16624v2',
        'source_path':'.work-2026-12-21/download-cache/SAM-3D-2511.16624v2.pdf',
        'sha256':sha(PDF),'page_count':44,'first_public_date':'2025-11-20',
        'reading_version':'arXiv v2, 2026-06-02','venue_date':None},
    'blocks':blocks,
    'pages':[{'page':i,'block_ids':pages.get(i,[])} for i in range(1,45)],
    'figures':figures,
    'tables':[{'id':'T002','page':10,'image_path':None,'markdown_table_in_reader':True,
        'source_pointer':'Table 2, SA-3DAO geometry columns; shape metric protocol in Appendix D.3.1'},
        {'id':'T004','page':12,'image_path':None,'markdown_table_in_reader':True,
        'source_pointer':'Table 4, cumulative stage comparison; not a factorial single-component ablation'}],
    'equations':[{'id':'E001','page':31,'equation_number':'1','confidence':'high','image_path':None,
        'source_pointer':'Appendix C.2, Eq. (1), interpolation and velocity definitions'},
        {'id':'E002','page':32,'equation_number':'(2)','confidence':'medium','image_path':'assets/E002-003-dpo.png',
        'source_pointer':'Appendix C.3; paired source crop contains Eqs. (2)-(3)'},
        {'id':'E003','page':32,'equation_number':'(3)','confidence':'medium','image_path':'assets/E002-003-dpo.png',
        'source_pointer':'Appendix C.3; paired source crop contains Eqs. (2)-(3)'},
        {'id':'E004','page':32,'equation_number':'4','confidence':'high','image_path':'assets/E004-shortcut.png',
        'source_pointer':'Appendix C.4, shortcut-model distillation'}],
    'glossary':[
        {'term':'Amodal completion','translation':'非模态补全','note':'推断被遮挡区域；完整输出不等于该实例隐藏面已被测量。'},
        {'term':'Conditional Flow Matching','translation':'条件流匹配','note':'训练条件生成速度场；不是单个测试网格的像素拟合或新观测。'},
        {'term':'MITL','translation':'model-in-the-loop，模型参与标注','note':'模型生成候选供人选择和回流；候选未覆盖真值时无法选择出真值。'},
        {'term':'DPO','translation':'Direct Preference Optimization，直接偏好优化','note':'学习候选偏好排序，不等于隐藏几何真值监督。'},
        {'term':'Point map','translation':'点图','note':'传感器点图与单目模型估计需区分证据等级。'},
        {'term':'ICP alignment','translation':'ICP对齐','note':'归一化/对齐后指标不能支持绝对场景尺度准确度。'}],
    'reader_scope':{'mode':'independent Chinese-English explanatory companion','full_original_reproduction':False,
        'omitted_material':'Bibliography pages 15-21 are not translated. Appendices A-B, C, D and E are discussed by source pointer rather than republished in full.',
        'source_anchors_added':True,'new_experiments':False}}
save_json(FOLDER/'source_map.json', mapping)

notes = '''# 提取与核验说明

- 来源是可选文本层PDF（44页）；逐页检查文本长度无空白页，未对可选文本做OCR。
- 全文图文按论文页码核对；关键源图保留第3页Fig.2、第5页Fig.4、第8页Fig.6的紧裁剪，图注单独排版；Eqs. (2)-(3)和Eq. (4)保留第32页公式裁剪。裁剪像素4x放大，非整页截图。
- E001按第31页原式核验；E002/003采样下标密集，保留源裁剪并只按作者变量定义解释，不做低置信度重排；E004按原裁剪核验。
- 读本是独立中英伴读与教学解释，不是论文全文译本。arXiv登记的是作者授予arXiv的永久、非独占分发许可，不等同于允许整篇转载或翻译；英文段落是有出处的独立释义，和中文逐段对应。“教学解释”是另外的分析。参考文献页不翻译；附录A-B/C/D/E用源页指针和必要论证说明。
- 论文事实、对作者设计的解释和未运行的非模态迁移建议已分开标记。未下载或运行模型权重，未训练GPU模型。
- 图2/4/6就近放置，表2/4按Markdown数值重录并保留方向与评测限制；桌面和移动显示、图像放大关闭、数学与目录需通过单独的浏览器验证脚本后方可记录为已核。
- 首发日期依据arXiv页面v1提交历史（2025-11-20）；本次读v2（2026-06-02）。正式venue日期未核实。
'''
(FOLDER/'translation_notes.md').write_text(notes,encoding='utf-8')

# A restrained responsive HTML layer; Markdown remains the primary reader.
held = []
def stash(match):
    held.append(match[0])
    return f'READERMATHTOKEN{len(held)-1}END'
safe = re.sub(r'\$\$[\s\S]*?\$\$|(?<!\\)\$[^\n$]+?(?<!\\)\$', stash, source)
body = markdown.markdown(safe, extensions=['tables','fenced_code','attr_list'])
for index, formula in enumerate(held):
    escaped = html.escape(formula)
    if formula.startswith('$$'):
        escaped = '<div class="math">' + escaped + '</div>'
    body = body.replace(f'READERMATHTOKEN{index}END', escaped)
soup = BeautifulSoup(body,'html.parser')
for tag in soup.find_all(['a','img']):
    attr = 'src' if tag.name == 'img' else 'href'
    value = tag.get(attr,'')
    if not value or value.startswith(('#','https:','http:','mailto:','data:')):
        continue
    relative, sep, fragment = value.partition('#')
    target = (FOLDER / unquote(relative)).resolve()
    if target == (FOLDER.parent / 'sam-3d.md').resolve():
        target = HTML.parent / 'sam-3d.html'
    tag[attr] = Path(os.path.relpath(target, HTML.parent)).as_posix() + (sep + fragment if sep else '')
for p in list(soup.find_all('p')):
    strong=p.find('strong',recursive=False)
    if not strong: continue
    label=strong.get_text()
    if label=='English paraphrase:':
        zh=p.find_next_sibling('p')
        if zh and zh.find('strong',recursive=False) and zh.find('strong',recursive=False).get_text()=='中文：':
            pair=soup.new_tag('div',attrs={'class':'bilingual'})
            p.insert_before(pair)
            for node,cls,tag in [(zh,'chinese','中文 · 对应释义'),(p,'english','EN · 独立释义')]:
                node['class']=cls
                node.find('strong',recursive=False).decompose()
                label_node=soup.new_tag('span',attrs={'class':'language-label'});label_node.string=tag
                node.insert(0,label_node);pair.append(node.extract())
    elif label=='English caption paraphrase:':
        zh=p.find_next_sibling('p')
        if zh and zh.find('strong',recursive=False) and zh.find('strong',recursive=False).get_text()=='中文图注释义：':
            pair=soup.new_tag('div',attrs={'class':'bilingual caption-pair'});p.insert_before(pair)
            for node,cls,tag in [(zh,'chinese','中文 · 对应图注'),(p,'english','EN · 图注释义')]:
                node['class']=cls;node.find('strong',recursive=False).decompose()
                label_node=soup.new_tag('span',attrs={'class':'language-label'});label_node.string=tag
                node.insert(0,label_node);pair.append(node.extract())
    elif label=='Source:': p['class']='source'
    elif label.startswith(('教学解释','读图教学')): p['class']='explanation'

for image in list(soup.find_all('img')):
    figure=soup.new_tag('figure')
    if image.parent.name=='p' and len(image.parent.find_all('img'))==1: image.parent.replace_with(figure)
    else: image.insert_before(figure)
    image['loading']='lazy';image['data-detail']='true';figure.append(image.extract())
    caption=soup.new_tag('figcaption');caption.string=image.get('alt','');figure.append(caption)
for table in list(soup.find_all('table')):
    table.wrap(soup.new_tag('div',attrs={'class':'table-scroll','tabindex':'0','role':'region','aria-label':'可横向滚动的论文数据表'}))

for idx,h in enumerate(soup.find_all(['h2','h3'])):
    if not h.get('id'): h['id']=f'section-{idx+1}'
h1=soup.find('h1')
headers=[('文献归档','../../../index.html'),('研究长文','sam-3d.html'),('原论文','https://arxiv.org/abs/2511.16624')]
top='<div class="topbar"><div class="topbar-inner"><div class="topbar-links">'+''.join(f'<a href="{href}">{name}</a>' for name,href in headers)+'</div><div class="language-switch" role="group" aria-label="阅读语言"><button data-mode="both" aria-pressed="true">中英对照</button><button data-mode="chinese" aria-pressed="false">中文</button></div></div></div>'
toc='<aside class="contents" aria-label="阅读目录"><details open><summary>目录与原文页码</summary><div class="toc-body"><strong>精读导航</strong>'
toc+=''.join(f'<a href="#{h["id"]}">{html.escape(h.get_text(" ",strip=True))}</a>' for h in soup.find_all(['h2','h3']))
toc+='<div class="source-nav"><strong>PDF原页</strong>'+''.join(f'<a href="https://arxiv.org/pdf/2511.16624v2#page={i}">p.{i}</a>' for i in range(1,45))+'</div></div></details></aside>'
dialog='<dialog id="image-dialog" aria-label="图表放大"><div class="zoom-toolbar"><button class="zoom-size" aria-label="切换原始尺寸" title="原始尺寸 / 适合窗口" aria-pressed="false">⊕</button><button class="close" aria-label="关闭图表" title="关闭">×</button></div><div class="zoom-content"><img alt=""><p class="image-caption"></p></div></dialog>'
CSS += '''
dialog{padding:0;overflow:hidden}dialog[open]{display:flex;flex-direction:column}
.zoom-toolbar{display:flex;justify-content:space-between;flex-shrink:0;padding:10px 16px;border-bottom:1px solid #cbd8d0;background:white}
dialog .zoom-toolbar button{position:static;float:none;margin:0}
.zoom-content{overflow:auto;min-height:0;padding:16px;overscroll-behavior:contain}
main,main li,main p,main td{min-width:0}mjx-container[display="true"]{font-size:100%!important}
@media(max-width:820px){.topbar-inner{width:100%;flex-wrap:wrap;justify-content:flex-start}.topbar-links{flex:1 1 100%;flex-wrap:wrap}.language-switch{margin-left:auto}}
@media(max-width:460px){.topbar-inner{display:block;padding:8px 14px}.topbar-links{width:100%;flex-wrap:wrap}.language-switch{width:max-content;margin:8px 0 0 auto}}
'''
config=r'MathJax={tex:{inlineMath:[["$","$"], ["\\(","\\)"]],displayMath:[["$$","$$"],["\\[","\\]"]]},options:{skipHtmlTags:["script","noscript","style","textarea","pre","code"]}};'
HTML.parent.mkdir(parents=True,exist_ok=True)
HTML.write_text('<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
    '<title>SAM 3D · 图文双语精读</title><style>'+CSS+'</style><script>'+config+'</script>'
    '<script defer src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-chtml.js"></script></head><body>'+top+
    '<div class="layout">'+toc+'<main>'+str(soup)+'</main></div>'+dialog+'<script>'+SCRIPT+'</script></body></html>',encoding='utf-8')

print(json.dumps({'paper':str(paper_path),'html':str(HTML),'source_blocks':len(blocks),'figures':len(figures),
    'equations':len(mapping['equations']),'assets':{k:{'path':v.relative_to(ROOT).as_posix(),'bytes':v.stat().st_size,'sha256':sha(v)} for k,v in assets.items()}},ensure_ascii=False,indent=2))
