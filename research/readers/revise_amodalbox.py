"""Render the AmodalBox reader without rebuilding the other readers."""

import hashlib
import json
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / ".work-2026-12-16/pydeps"))
import build_readers as builder
from PIL import Image, ImageDraw
from teaching_figures import font


DATE = "2026-12-18"
ROOT = builder.ROOT
FOLDER = builder.MONTH / "amodalbox-reader"
ASSETS = FOLDER / "assets"
INK = "#202826"
MUTED = "#52665f"
MEASURED = "#126e70"
PRIOR = "#a35c34"
ERROR = "#af3543"


def canvas(title):
    image = Image.new("RGB", (720, 1080), "white")
    draw = ImageDraw.Draw(image)
    draw.text((32, 22), title, fill=INK, font=font(30))
    draw.text((32, 76), "独立教学示意 / Invented numbers", fill=MUTED, font=font(23))
    draw.line((32, 122, 688, 122), fill="#c6d3ce", width=2)
    return image, draw


def text(draw, y, rows, colour=INK, size=27):
    for row in rows:
        draw.text((40, y), row, fill=colour, font=font(size))
        assert draw.textlength(row, font=font(size)) <= 640, row
        y += 43


def down(draw, y):
    draw.line((350, y, 350, y + 30), fill=MUTED, width=3)
    draw.polygon(((350, y + 38), (343, y + 26), (357, y + 26)), fill=MUTED)


def lifting():
    image, draw = canvas("一个像素对应，怎样成为三维点对？")
    text(draw, 148, ["① 实测 LiDAR / real camera", "(X, Y, Z) = (1, 0.5, 5) m"], MEASURED)
    text(draw, 245, ["fx = fy = 100 px; cx = cy = 100 px"], size=25)
    down(draw, 296)
    text(draw, 345, ["② 投影 / project", "u = 100 × 1 / 5 + 100 = 120 px", "v = 100 × 0.5 / 5 + 100 = 110 px"], MEASURED, 25)
    down(draw, 482)
    text(draw, 533, ["③ 匹配 + 渲染深度 / match + depth", "W(120, 110) = (140, 120) px", "D(140, 120) = 4 canonical units"], PRIOR, 25)
    down(draw, 670)
    text(draw, 720, ["④ 反投影 / unproject", "X = (140 − 100) / 100 × 4 = 1.6", "Y = (120 − 100) / 100 × 4 = 0.8", "Z = 4; asset point = (1.6, 0.8, 4)"], PRIOR, 25)
    draw.line((32, 925, 688, 925), fill="#c6d3ce", width=2)
    text(draw, 949, ["青绿 = 实测米制点；赭色 = 生成资产。", "渲染深度没有增加一次真实测量。"], size=25)
    return image


def propagation():
    image, draw = canvas("固定尺度，不等于固定正确尺寸")
    text(draw, 145, ["① 锚点 / anchor: estimate s, yaw, t", "asset p1 = (1, 0), p2 = (0, 1)", "real q1 = (10, 7), q2 = (8, 5) m"], MEASURED, 25)
    text(draw, 290, ["s = √8 / √2 = 2 m / canonical unit", "yaw = 90°; t = (10, 5) m"], size=25)
    down(draw, 394)
    text(draw, 445, ["② 下一帧 / next: keep s = 2", "yaw = 0°; t = (11, 6) m", "p1 → (13, 6) m; p2 → (11, 8) m"], MEASURED, 25)
    text(draw, 588, ["2-unit asset length: 2 × 2 = 4 m", "尺度不变；位置和朝向仍可变化。"], size=25)
    draw.line((32, 701, 688, 701), fill="#c6d3ce", width=2)
    text(draw, 727, ["③ 反例 / counterexample", "wrong anchor scale = 1.8", "fixed length = 1.8 × 2 = 3.6 m", "length error persists: −0.4 m"], ERROR, 25)
    text(draw, 932, ["平移和旋转不能修复尺度错误。", "尺寸抖动小，也可能一直偏小。"], size=25)
    return image


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    source = (FOLDER / "paper.md").read_text(encoding="utf-8")
    mapping_path = FOLDER / "source_map.json"
    mapping = json.loads(mapping_path.read_text(encoding="utf-8"))
    pdf = ROOT / mapping["paper"]["source_path"]
    assert sha(pdf) == mapping["paper"]["sha256"]
    ASSETS.mkdir(exist_ok=True)
    lifting().save(ASSETS / "TEACH-lifting.png")
    propagation().save(ASSETS / "TEACH-scale-propagation.png")
    equation_folder = ASSETS / "equations"
    equation_folder.mkdir(exist_ok=True)
    with builder.fitz.open(pdf) as document:
        document[5].get_pixmap(
            matrix=builder.fitz.Matrix(3, 3), clip=builder.fitz.Rect(102, 382, 515, 549),
            alpha=False,
        ).save(equation_folder / "E005.png")

    # Preserve canonical source notation separately from the reader's mobile layout.
    for equation in mapping["equations"]:
        match = re.search(
            r'<a id="' + re.escape(equation["id"]) + r'"></a>([\s\S]*?)(?=<a id="[SE]\d|<!-- nearby-lesson:start -->|$)',
            source,
        )
        equation["reader_latex"] = re.findall(r"\$\$([\s\S]*?)\$\$", match[1])
        equation["reader_layout_note"] = (
            "E005 uses explicitly defined residual shorthand; original equations 9-11 are displayed as a source-PDF crop. "
            "Other displays use equivalent line breaks. Teaching calculations are separately labelled."
        )
    e002 = next(item for item in mapping["equations"] if item["id"] == "E002")
    e002["latex"] = e002["reader_latex"][0].strip()
    e005 = next(item for item in mapping["equations"] if item["id"] == "E005")
    e005.update({
        "image_path": "assets/equations/E005.png", "bbox": [102, 382, 515, 549],
        "source_visual_rechecked": DATE,
        "rho_definition": "Robust penalty induced by the RANSAC inlier criterion (source p.6); no analytic implementation invented.",
        "source_equation_11": r"\mathbf p^{partial}_{\tau,j}\approx s^\star R_{yaw}(\theta_\tau)\mathbf p^{amodal}_{\tau,j}+\mathbf t_\tau",
    })
    mapping["blocks"] = [item for item in mapping["blocks"] if item.get("type") != "equation"]
    for equation in mapping["equations"]:
        mapping["blocks"].append({**equation, "type": "equation", "order": len(mapping["blocks"]) + 1})

    mapping["nearby_teaching_blocks"] = []
    for section in re.findall(r"<!-- nearby-lesson:start -->([\s\S]*?)<!-- nearby-lesson:end -->", source):
        anchor = re.search(r'<a id="([^"]+)"', section)[1]
        mapping["nearby_teaching_blocks"].append({
            "id": anchor, "revision_date": DATE, "markdown": section.strip(),
            "source_refs": ["E002", "F003"] if anchor == "lesson-lifting" else ["E005", "F003"],
            "evidence_status": "Independent numerical teaching example; all values hypothetical, no author experiments or model execution.",
        })
    mapping["teaching_figures"] = [
        {"id": name, "image_path": f"assets/{name}.png", "placement": anchor,
         "source_refs": refs, "sha256": sha(ASSETS / f"{name}.png"),
         "creator": "Independent editorial teaching illustration",
         "evidence_status": "Invented numbers, simplified geometry; not a source-paper figure or measured result."}
        for name, anchor, refs in [
            ("TEACH-lifting", "lesson-lifting", ["E002", "F003"]),
            ("TEACH-scale-propagation", "lesson-scale-propagation", ["E005", "F003"]),
        ]
    ]
    mapping["paper"]["reader_revision_date"] = DATE
    mapping["revision"] = {
        "date": DATE, "scope": "AmodalBox reader only; expand geometric teaching and repair reader navigation.",
        "source_pdf_sha256_rechecked": True,
        "source_equation_pages_visually_rechecked": [5, 6],
        "historical_figure_table_checks_not_rerun": True,
        "new_publication_or_code_verification": False,
        "zotero_reimport": False, "gpu_or_author_experiments": False,
        "audit": f"research/audit/{DATE}-reader-revision.json",
        "page_navigation": "PDF page links open the source PDF; internal links address actual reader sections.",
    }
    mapping["glossary"] += [item for item in [
        {"term": "unprojection", "translation": "反投影", "note": "由像素、光轴深度及相机几何恢复该坐标系中的三维点；渲染深度仍是先验。"},
        {"term": "canonical unit", "translation": "规范坐标单位", "note": "生成资产局部长度单位；经尺度s转换后才与米制LiDAR比较。"},
    ] if item["term"] not in {entry["term"] for entry in mapping["glossary"]}]
    builder.save_json(mapping_path, mapping)
    builder.DATE = DATE
    result = builder.render(source, "amodalbox", mapping)
    result.update({"pdf_sha256": sha(pdf), "markdown_sha256": sha(FOLDER / "paper.md")})
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
