"""Render explicitly hypothetical teaching figures, separate from source figures."""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


FONT = Path("C:/Windows/Fonts/msyh.ttc")
W, H = 1440, 880
INK = "#243731"
MUTED = "#52665f"
GREEN = "#147b75"
GOLD = "#bc7424"
RED = "#bd4b4b"
BLUE = "#3b72b5"


def font(size):
    return ImageFont.truetype(str(FONT), size)


def canvas(title, subtitle):
    image = Image.new("RGB", (W, H), "white")
    draw = ImageDraw.Draw(image)
    draw.text((56, 28), title, fill=INK, font=font(36))
    draw.text((56, 86), subtitle, fill=MUTED, font=font(24))
    draw.line((56, 136, W - 56, 136), fill="#c4d9d1", width=2)
    draw.text((56, 826), "独立教学示意 · 所有数值为假设 · 不是作者实验或模型输出",
              fill=MUTED, font=font(23))
    return image, draw


def lines(draw, x, y, text, size=27, fill=INK, spacing=14):
    for line in text.split("\n"):
        draw.text((x, y), line, fill=fill, font=font(size))
        y += size + spacing


def arrow(draw, start, end, fill=GREEN, width=5):
    draw.line((*start, *end), fill=fill, width=width)
    x, y = end
    draw.polygon([(x, y), (x - 15, y - 9), (x - 15, y + 9)], fill=fill)


def energy():
    image, draw = canvas("相同观测误差，为什么选择会改变？",
                         "三个色块表示已经乘过权重的目标贡献；色块长度使用同一尺度。")
    scale, x0 = 2300, 240
    labels = [("观测项", BLUE), ("L2项", GOLD), ("条件能量", GREEN)]
    for index, (label, colour) in enumerate(labels):
        x = 70 + index * 300
        draw.rectangle((x, 167, x + 24, 191), fill=colour)
        draw.text((x + 38, 159), label, fill=INK, font=font(25))
    for y, label, parts in [(258, "候选 A", (.02, .08, .04)),
                             (420, "候选 B", (.02, .02, .30))]:
        draw.text((65, y + 17), label, fill=INK, font=font(29))
        cursor = x0
        for value, (_, colour) in zip(parts, labels):
            right = cursor + value * scale
            draw.rectangle((cursor, y, right, y + 76), fill=colour)
            cursor = right
        draw.text((cursor + 22, y + 19), f"合计 {sum(parts):.2f}", fill=INK, font=font(29))
        for index, (value, (term, colour)) in enumerate(zip(parts, labels)):
            draw.text((x0 + index * 240, y + 87), f"{term} {value:.2f}",
                      fill=colour, font=font(24))
    lines(draw, 70, 638, "只比较观测 + L2：A = 0.10，B = 0.04 → 偏好 B\n"
          "加入条件能量：A = 0.14，B = 0.34 → 偏好 A\n"
          "改变的是解的偏好；图里没有测量或证明 A 的隐藏表面。", size=28)
    return image


def flow():
    image, draw = canvas("先生成 latent，再用 latent 查询表面与属性",
                         "上半幅解释训练监督；下半幅解释生成后解码。二者不是同一个操作。")
    for x, label, value in [(80, "噪声起点 z0", "−2"),
                             (550, "中间状态 zt", "−1"),
                             (1110, "训练终点 z1", "+2")]:
        draw.text((x, 185), label, fill=MUTED, font=font(27))
        draw.text((x + 24, 243), value, fill=GREEN, font=font(50))
    arrow(draw, (270, 278), (510, 278))
    arrow(draw, (780, 278), (1060, 278))
    lines(draw, 80, 350, "t = 0.25；目标速度 z1 − z0 = 4\n预测速度为 3 → 此维平方误差为 (3 − 4)² = 1",
          size=29)
    draw.line((56, 466, W - 56, 466), fill="#c4d9d1", width=2)
    lines(draw, 80, 510, "生成完成的 latent\n并不直接是三角网格", size=29)
    arrow(draw, (422, 566), (520, 566))
    lines(draw, 548, 510, "坐标查询 → SDF\n零水平集 → 表面", size=29)
    arrow(draw, (893, 566), (980, 566))
    lines(draw, 1010, 510, "同一表示再查询\n形变 / 颜色 / ID", size=29)
    lines(draw, 80, 680, "训练知道终点；测试不知道新物体的完整真值。\n"
          "生成部件标签与表面协调，仍不证明隐藏几何真实。", size=28)
    return image


def nullspace():
    image, draw = canvas("只测正面：误差集合可以很窄，背面仍完全未知",
                         "两维线性教学例：A = (1, 0)，中心重建为 (1, 0)。")
    left, top, width, height = 160, 200, 700, 480
    px = lambda x: left + x / 1.7 * width
    py = lambda y: top + height - y / 1.4 * height
    draw.rectangle((px(.8), top, px(1.2), top + height), fill="#e2f3ee")
    for value in [.8, 1.2]:
        draw.line((px(value), top, px(value), top + height), fill=GREEN, width=3)
    draw.line((left, top + height, left + width + 22, top + height), fill=INK, width=3)
    draw.line((left, top + height, left, top - 30), fill=INK, width=3)
    for value in [0, .8, 1, 1.2]:
        x = px(value)
        draw.line((x, top + height, x, top + height + 8), fill=INK, width=2)
        draw.text((x - 16, top + height + 16), str(value), fill=MUTED, font=font(23))
    draw.text((100, 155), "背面分量", fill=INK, font=font(27))
    draw.text((570, 747), "正面分量", fill=INK, font=font(27))
    for x, y, colour, label in [(1, 0, RED, "预测 (1, 0)"),
                                 (1, 1, BLUE, "真值 (1, 1)")]:
        draw.ellipse((px(x) - 10, py(y) - 10, px(x) + 10, py(y) + 10), fill=colour)
        draw.text((px(x) + 24, py(y) - 36), label, fill=colour, font=font(26))
    lines(draw, 940, 235, "绿色竖带：\n正面允许误差 < 0.2\n对应分数 < 0.04", size=27, fill=GREEN)
    lines(draw, 940, 420, "背面不进入分数。\n竖带上下仍可延伸，\n图窗不是集合边界。", size=27)
    lines(draw, 940, 606, "预测与真值投影相同，\n完整信号却不同。", size=27, fill=RED)
    return image


def assembly():
    image, draw = canvas("孔径错误和位姿错误，要用不同操作修复",
                         "同轴理想截面示意；灰色是支架材料，蓝色是轴，红色是材料冲突。")
    radius_scale = 62
    for cx, bore, title in [(370, 1.5, "原孔径 3 mm"), (1070, 2.1, "教学修复孔径 4.2 mm")]:
        cy = 410
        draw.rectangle((cx - 215, cy - 215, cx + 215, cy + 215), fill="#e5e9e7")
        shaft = 2 * radius_scale
        radius = bore * radius_scale
        if bore < 2:
            draw.ellipse((cx - shaft, cy - shaft, cx + shaft, cy + shaft), fill="#e9a3a3")
            draw.ellipse((cx - radius, cy - radius, cx + radius, cy + radius), fill="#d6e6fb")
        else:
            draw.ellipse((cx - radius, cy - radius, cx + radius, cy + radius), fill="white")
            draw.ellipse((cx - shaft, cy - shaft, cx + shaft, cy + shaft), fill="#d6e6fb")
        draw.ellipse((cx - radius, cy - radius, cx + radius, cy + radius), outline=GREEN, width=4)
        draw.ellipse((cx - shaft, cy - shaft, cx + shaft, cy + shaft), outline=BLUE, width=3)
        draw.text((cx - 190, 658), title, fill=INK, font=font(29))
    arrow(draw, (610, 410), (826, 410))
    draw.text((633, 343), "局部扩孔", fill=GREEN, font=font(29))
    draw.text((633, 439), "不是移动", fill=MUTED, font=font(25))
    lines(draw, 80, 738, "轴直径均为 4 mm。0.2 mm直径间隙为教学假设；还需检查深度、轴线和可见面。", size=27)
    return image


def generate(month):
    renderers = {
        "observation-conditioned-latent-energy": (energy, "TEACH-energy.png"),
        "omnilatent": (flow, "TEACH-flow.png"),
        "sscb": (nullspace, "TEACH-nullspace.png"),
        "amodalmate": (assembly, "TEACH-assembly.png"),
    }
    paths = {}
    for slug, (renderer, name) in renderers.items():
        path = month / f"{slug}-reader/assets/{name}"
        renderer().save(path)
        paths[slug] = path
    return paths
