from __future__ import annotations

import json
import math
from datetime import date
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "策划书-长版技术报告-增图修订.docx"
FIG_DIR = ROOT / "docs" / "assets" / "report_figures_long"
PHONE_SCREEN_DIR = ROOT / "项目截图" / "phone"
WEB_SCREEN_DIR = ROOT / "项目截图" / "web"

body_chars = 0
in_body = False


def inc(text: str):
    global body_chars
    if in_body:
        body_chars += len(text.replace("\n", ""))


def set_font(run, east="宋体", west="Times New Roman", size=12, bold=False, color="000000"):
    run.font.name = west
    run.font.size = Pt(size)
    run.bold = bold
    run.font.color.rgb = RGBColor.from_string(color)
    run._element.rPr.rFonts.set(qn("w:eastAsia"), east)


def para(doc: Document, text: str, *, indent=True, align=None, size=12, east="宋体", bold=False):
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.25
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    if indent:
        p.paragraph_format.first_line_indent = Cm(0.74)
    if align is not None:
        p.alignment = align
    r = p.add_run(text)
    set_font(r, east=east, size=size, bold=bold)
    inc(text)
    return p


def heading(doc: Document, text: str, level: int):
    p = doc.add_paragraph(style=f"Heading {level}")
    p.paragraph_format.line_spacing = 1.25
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run(text)
    set_font(r, east="黑体", size={1: 16, 2: 14, 3: 12}.get(level, 12), bold=True, color="000000")
    inc(text)
    return p


def add_field(paragraph, instr: str):
    run = paragraph.add_run()
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instr_text = OxmlElement("w:instrText")
    instr_text.set(qn("xml:space"), "preserve")
    instr_text.text = instr
    sep = OxmlElement("w:fldChar")
    sep.set(qn("w:fldCharType"), "separate")
    text = OxmlElement("w:t")
    text.text = " "
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._r.append(begin)
    run._r.append(instr_text)
    run._r.append(sep)
    run._r.append(text)
    run._r.append(end)


def update_fields(doc: Document):
    update = OxmlElement("w:updateFields")
    update.set(qn("w:val"), "true")
    doc.settings._element.append(update)


def cell_border(cell, top=None, bottom=None):
    tc_pr = cell._tc.get_or_add_tcPr()
    borders = tc_pr.first_child_found_in("w:tcBorders")
    if borders is None:
        borders = OxmlElement("w:tcBorders")
        tc_pr.append(borders)
    for edge in ("top", "left", "right", "bottom", "insideH", "insideV"):
        el = borders.find(qn(f"w:{edge}"))
        if el is None:
            el = OxmlElement(f"w:{edge}")
            borders.append(el)
        data = top if edge == "top" else bottom if edge == "bottom" else None
        if data:
            for k, v in data.items():
                el.set(qn(f"w:{k}"), str(v))
        else:
            el.set(qn("w:val"), "nil")


def table(doc: Document, headers: list[str], rows: list[list[str]], caption: str | None = None):
    if caption:
        para(doc, caption, indent=False, align=WD_ALIGN_PARAGRAPH.CENTER, size=10.5)
    t = doc.add_table(rows=1, cols=len(headers))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    top = {"val": "single", "sz": "12", "color": "000000"}
    mid = {"val": "single", "sz": "8", "color": "000000"}
    bottom = {"val": "single", "sz": "12", "color": "000000"}
    for i, h in enumerate(headers):
        c = t.rows[0].cells[i]
        c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        p = c.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(h)
        set_font(r, east="黑体", size=10.5, bold=True)
        cell_border(c, top=top, bottom=mid)
        inc(h)
    for ri, row in enumerate(rows, start=1):
        cells = t.add_row().cells
        for i, v in enumerate(row):
            r = cells[i].paragraphs[0].add_run(v)
            set_font(r, size=10.5)
            cell_border(cells[i], bottom=bottom if ri == len(rows) else None)
            inc(v)
    return t


def formula(doc: Document, name: str, text: str, explain: str):
    para(doc, f"{name}：{text}", east="Times New Roman")
    para(doc, explain)


def font_img(size: int, bold=False):
    paths = [
        Path("C:/Windows/Fonts/simhei.ttf") if bold else Path("C:/Windows/Fonts/simsun.ttc"),
        Path("C:/Windows/Fonts/msyhbd.ttc") if bold else Path("C:/Windows/Fonts/msyh.ttc"),
        Path("C:/Windows/Fonts/arial.ttf"),
    ]
    for p in paths:
        if p.exists():
            return ImageFont.truetype(str(p), size=size)
    return ImageFont.load_default()


def draw_box(draw, box, text, fill, fnt):
    draw.rounded_rectangle(box, radius=12, fill=fill, outline=(50, 50, 50), width=2)
    lines = text.split("\n")
    heights = [draw.textbbox((0, 0), line, font=fnt)[3] - draw.textbbox((0, 0), line, font=fnt)[1] for line in lines]
    y = (box[1] + box[3] - sum(heights) - (len(lines) - 1) * 6) / 2
    for line, h in zip(lines, heights):
        b = draw.textbbox((0, 0), line, font=fnt)
        x = (box[0] + box[2] - (b[2] - b[0])) / 2
        draw.text((x, y), line, font=fnt, fill=(0, 0, 0))
        y += h + 6


def arrow(draw, start, end):
    draw.line([start, end], fill=(70, 70, 70), width=4)
    ang = math.atan2(end[1] - start[1], end[0] - start[0])
    s = 13
    p1 = (end[0] - s * math.cos(ang - 0.45), end[1] - s * math.sin(ang - 0.45))
    p2 = (end[0] - s * math.cos(ang + 0.45), end[1] - s * math.sin(ang + 0.45))
    draw.polygon([end, p1, p2], fill=(70, 70, 70))


def draw_modern_node(draw, box, text, fill, outline=(45, 55, 72), fnt=None, radius=18):
    fnt = fnt or font_img(27)
    shadow = (box[0] + 5, box[1] + 5, box[2] + 5, box[3] + 5)
    draw.rounded_rectangle(shadow, radius=radius, fill=(224, 229, 236), outline=None)
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=3)
    lines = text.split("\n")
    heights = [draw.textbbox((0, 0), line, font=fnt)[3] - draw.textbbox((0, 0), line, font=fnt)[1] for line in lines]
    y = (box[1] + box[3] - sum(heights) - (len(lines) - 1) * 8) / 2
    for line, h in zip(lines, heights):
        b = draw.textbbox((0, 0), line, font=fnt)
        x = (box[0] + box[2] - (b[2] - b[0])) / 2
        draw.text((x, y), line, font=fnt, fill=(20, 25, 35))
        y += h + 8


def draw_centered_label(draw, box, text, fnt, fill=(255, 255, 255)):
    b = draw.textbbox((0, 0), text, font=fnt)
    x = (box[0] + box[2] - (b[2] - b[0])) / 2
    y = (box[1] + box[3] - (b[3] - b[1])) / 2 - 2
    draw.text((x, y), text, font=fnt, fill=fill)


def modern_arrow(draw, start, end, color=(53, 73, 105), width=5):
    draw.line([start, end], fill=color, width=width)
    ang = math.atan2(end[1] - start[1], end[0] - start[0])
    s = 17
    p1 = (end[0] - s * math.cos(ang - 0.48), end[1] - s * math.sin(ang - 0.48))
    p2 = (end[0] - s * math.cos(ang + 0.48), end[1] - s * math.sin(ang + 0.48))
    draw.polygon([end, p1, p2], fill=color)


def curved_arrow(draw, start, control, end, color=(198, 88, 80), width=6):
    points = []
    for i in range(31):
        t = i / 30
        x = (1 - t) ** 2 * start[0] + 2 * (1 - t) * t * control[0] + t ** 2 * end[0]
        y = (1 - t) ** 2 * start[1] + 2 * (1 - t) * t * control[1] + t ** 2 * end[1]
        points.append((x, y))
    draw.line(points, fill=color, width=width, joint="curve")
    prev = points[-3]
    ang = math.atan2(end[1] - prev[1], end[0] - prev[0])
    s = 18
    p1 = (end[0] - s * math.cos(ang - 0.52), end[1] - s * math.sin(ang - 0.52))
    p2 = (end[0] - s * math.cos(ang + 0.52), end[1] - s * math.sin(ang + 0.52))
    draw.polygon([end, p1, p2], fill=color)


def redraw_coordinate_chain(path: Path):
    img = Image.new("RGB", (1500, 760), (248, 250, 252))
    d = ImageDraw.Draw(img)
    title = font_img(42, True)
    body = font_img(28)
    small = font_img(23)
    d.text((70, 52), "坐标与服务链路", font=title, fill=(18, 28, 45))
    d.rounded_rectangle((58, 120, 1442, 670), radius=28, fill=(255, 255, 255), outline=(210, 218, 228), width=2)
    d.text((105, 148), "坐标转换", font=small, fill=(92, 108, 130))
    d.text((105, 458), "服务表达", font=small, fill=(92, 108, 130))
    nodes = [
        ((135, 215, 355, 315), "CGCS2000\nEPSG:4490", (226, 238, 252)),
        ((500, 215, 720, 315), "Web 墨卡托\nEPSG:3857", (226, 238, 252)),
        ((865, 215, 1085, 315), "园区平面\nx / y", (226, 238, 252)),
        ((250, 505, 470, 605), "Canvas\n二维图层", (232, 244, 235)),
        ((640, 505, 860, 605), "iPortal\n三维大屏", (232, 244, 235)),
        ((1030, 505, 1250, 605), "FastAPI\n算法结果", (232, 244, 235)),
    ]
    for box, text, fill in nodes:
        draw_modern_node(d, box, text, fill, fnt=body)
    modern_arrow(d, (355, 265), (500, 265))
    modern_arrow(d, (720, 265), (865, 265))
    modern_arrow(d, (975, 315), (360, 505), color=(83, 103, 133))
    modern_arrow(d, (975, 315), (750, 505), color=(83, 103, 133))
    modern_arrow(d, (860, 555), (1030, 555), color=(83, 103, 133))
    d.line((112, 392, 1388, 392), fill=(226, 231, 238), width=3)
    img.save(path)


def redraw_dstar_flow(path: Path):
    img = Image.new("RGB", (1500, 820), (247, 249, 252))
    d = ImageDraw.Draw(img)
    title = font_img(42, True)
    body = font_img(27)
    num = font_img(27, True)
    d.text((70, 56), "D* Lite 动态路径规划流程", font=title, fill=(18, 28, 45))
    d.rounded_rectangle((58, 130, 1442, 695), radius=30, fill=(255, 255, 255), outline=(210, 218, 228), width=2)
    y = 290
    xs = [150, 390, 630, 870, 1110]
    steps = [
        ("01", "道路数据\n构建图网络", (230, 238, 250)),
        ("02", "浓度帧\n生成风险掩膜", (238, 244, 232)),
        ("03", "阻断节点\n阻断边", (246, 240, 228)),
        ("04", "g/rhs\n队列更新", (238, 238, 250)),
        ("05", "路径输出\n距离 / 耗时", (230, 244, 240)),
    ]
    d.line((240, y + 72, 1200, y + 72), fill=(76, 96, 132), width=7)
    for x, (n, text, fill) in zip(xs, steps):
        d.ellipse((x, y, x + 144, y + 144), fill=(38, 61, 95), outline=(38, 61, 95))
        d.text((x + 45, y + 51), n, font=num, fill=(255, 255, 255))
        draw_modern_node(d, (x - 28, y + 195, x + 172, y + 300), text, fill, fnt=body, radius=16)
    curved_arrow(d, (1085, 250), (850, 110), (648, 305), color=(198, 88, 80), width=6)
    d.text((735, 140), "风险变化后增量重规划", font=font_img(24), fill=(160, 55, 50))
    img.save(path)


def redraw_algorithm_chain(path: Path):
    img = Image.new("RGB", (1500, 860), (248, 250, 252))
    d = ImageDraw.Draw(img)
    title = font_img(42, True)
    body = font_img(27)
    d.text((70, 54), "扩散—溯源—规划算法链", font=title, fill=(18, 28, 45))
    bands = [
        (145, "扩散", (230, 238, 250), ["源项 / 气象", "扩散模型", "frames / cells"]),
        (350, "溯源", (246, 238, 232), ["传感器观测", "粗搜索", "EKI / 粒子滤波"]),
        (555, "规划", (232, 244, 235), ["风险掩膜", "D* Lite", "避险路径"]),
    ]
    for y, label, fill, items in bands:
        d.rounded_rectangle((72, y, 1428, y + 145), radius=24, fill=(255, 255, 255), outline=(210, 218, 228), width=2)
        d.rounded_rectangle((105, y + 32, 235, y + 112), radius=18, fill=(36, 58, 92), outline=(36, 58, 92))
        draw_centered_label(d, (105, y + 32, 235, y + 112), label, font_img(30, True), fill=(255, 255, 255))
        boxes = []
        for i, item in enumerate(items):
            x0 = 325 + i * 335
            box = (x0, y + 32, x0 + 220, y + 112)
            boxes.append(box)
            draw_modern_node(d, box, item, fill, fnt=body, radius=16)
        for a, b in zip(boxes, boxes[1:]):
            modern_arrow(d, (a[2], (a[1] + a[3]) // 2), (b[0], (b[1] + b[3]) // 2), width=4)
    modern_arrow(d, (1095, 257), (435, 350), color=(87, 105, 132), width=5)
    modern_arrow(d, (1095, 462), (435, 555), color=(87, 105, 132), width=5)
    img.save(path)


def redraw_particle_filter_update(path: Path):
    img = Image.new("RGB", (1500, 860), (248, 250, 252))
    d = ImageDraw.Draw(img)
    title = font_img(42, True)
    body = font_img(25)
    small = font_img(22)
    line_color = (48, 61, 82)
    node_fill = (246, 248, 251)
    decision_fill = (238, 242, 247)
    d.text((70, 54), "粒子滤波后验更新示意", font=title, fill=(18, 28, 45))
    d.rounded_rectangle((58, 125, 1442, 752), radius=24, fill=(255, 255, 255), outline=(210, 218, 228), width=2)

    top = [
        ((100, 205, 320, 305), "初始化粒子\n源点与源强", node_fill),
        ((375, 205, 595, 305), "前向扩散\n预测传感器值", node_fill),
        ((650, 205, 870, 305), "观测残差\n计算误差", node_fill),
        ((925, 205, 1145, 305), "似然权重\n按残差更新", node_fill),
        ((1200, 205, 1420, 305), "权重归一化\n后验权重", node_fill),
    ]
    for box, text, fill in top:
        draw_modern_node(d, box, text, fill, outline=line_color, fnt=body, radius=12)
    for a, b in zip(top, top[1:]):
        modern_arrow(d, (a[0][2], 255), (b[0][0], 255), color=line_color, width=4)

    decision = (585, 405, 915, 505)
    draw_modern_node(d, decision, "有效样本数 ESS\n阈值判断", decision_fill, outline=line_color, fnt=body, radius=12)
    modern_arrow(d, (1310, 305), (805, 405), color=line_color, width=4)

    resample_flag = (190, 555, 380, 635)
    resample = (425, 555, 615, 635)
    jitter = (660, 555, 850, 635)
    sufficient = (945, 555, 1135, 635)
    output = (1180, 540, 1405, 650)
    note = (170, 690, 1330, 730)
    draw_modern_node(d, resample_flag, "低于阈值", node_fill, outline=line_color, fnt=body, radius=12)
    draw_modern_node(d, resample, "系统重采样", node_fill, outline=line_color, fnt=body, radius=12)
    draw_modern_node(d, jitter, "MCMC 扰动\n校正粒子", node_fill, outline=line_color, fnt=body, radius=12)
    draw_modern_node(d, sufficient, "样本充分", node_fill, outline=line_color, fnt=body, radius=12)
    draw_modern_node(d, output, "加权统计输出\n估计源点\n概率半径", node_fill, outline=line_color, fnt=body, radius=12)
    modern_arrow(d, (585, 455), (380, 595), color=line_color, width=4)
    modern_arrow(d, (380, 595), (425, 595), color=line_color, width=4)
    modern_arrow(d, (615, 595), (660, 595), color=line_color, width=4)
    modern_arrow(d, (850, 555), (760, 505), color=line_color, width=4)
    modern_arrow(d, (915, 455), (945, 595), color=line_color, width=4)
    modern_arrow(d, (1135, 595), (1180, 595), color=line_color, width=4)
    d.rounded_rectangle(note, radius=10, fill=(246, 248, 251), outline=(210, 218, 228), width=2)
    draw_centered_label(d, note, "代码对应：权重归一化、ESS 判断、系统重采样、MCMC 更新、加权均值与协方差", small, fill=(82, 96, 116))
    img.save(path)


def make_mobile_panel(path: Path, title_text: str, items: list[tuple[str, str]]):
    img = Image.new("RGB", (1500, 940), (248, 250, 252))
    d = ImageDraw.Draw(img)
    title = font_img(42, True)
    label_font = font_img(24, True)
    d.text((70, 50), title_text, font=title, fill=(18, 28, 45))
    d.rounded_rectangle((58, 120, 1442, 870), radius=24, fill=(255, 255, 255), outline=(210, 218, 228), width=2)
    columns = [110, 570, 1030]
    for x, (label, file_name) in zip(columns, items):
        src = PHONE_SCREEN_DIR / file_name
        if not src.exists():
            continue
        shot = Image.open(src).convert("RGB")
        shot.thumbnail((310, 600), Image.LANCZOS)
        frame_w = shot.width + 34
        frame_h = shot.height + 34
        frame_x = x + (350 - frame_w) // 2
        frame_y = 170
        label_box = (x + 22, 812, x + 328, 860)
        d.rounded_rectangle((frame_x, frame_y, frame_x + frame_w, frame_y + frame_h), radius=22, fill=(246, 248, 251), outline=(48, 61, 82), width=3)
        img.paste(shot, (frame_x + 17, frame_y + 17))
        d.rounded_rectangle(label_box, radius=12, fill=(246, 248, 251), outline=(210, 218, 228), width=2)
        draw_centered_label(d, label_box, label, label_font, fill=(18, 28, 45))
    img.save(path)


def make_web_panel(path: Path, title_text: str, items: list[tuple[str, str]]):
    img = Image.new("RGB", (1500, 940), (248, 250, 252))
    d = ImageDraw.Draw(img)
    title = font_img(42, True)
    label_font = font_img(23, True)
    d.text((70, 50), title_text, font=title, fill=(18, 28, 45))
    d.rounded_rectangle((58, 120, 1442, 870), radius=24, fill=(255, 255, 255), outline=(210, 218, 228), width=2)
    cells = [
        (105, 170, 675, 420),
        (825, 170, 1395, 420),
        (105, 520, 675, 770),
        (825, 520, 1395, 770),
    ]
    for (x1, y1, x2, y2), (label, file_name) in zip(cells, items):
        src = WEB_SCREEN_DIR / file_name
        if not src.exists():
            continue
        shot = Image.open(src).convert("RGB")
        shot.thumbnail((520, 220), Image.LANCZOS)
        frame_w = shot.width + 28
        frame_h = shot.height + 28
        frame_x = x1 + (x2 - x1 - frame_w) // 2
        frame_y = y1
        d.rounded_rectangle((frame_x, frame_y, frame_x + frame_w, frame_y + frame_h), radius=12, fill=(246, 248, 251), outline=(48, 61, 82), width=3)
        img.paste(shot, (frame_x + 14, frame_y + 14))
        label_box = (x1 + 70, y2 + 18, x2 - 70, y2 + 62)
        d.rounded_rectangle(label_box, radius=10, fill=(246, 248, 251), outline=(210, 218, 228), width=2)
        draw_centered_label(d, label_box, label, label_font, fill=(18, 28, 45))
    img.save(path)


def feature_coords(geom):
    typ = geom.get("type")
    coords = geom.get("coordinates", [])
    if typ == "LineString":
        return coords
    if typ == "Polygon":
        return coords[0] if coords else []
    if typ == "MultiPolygon":
        return [pt for poly in coords for ring in poly[:1] for pt in ring]
    return []


def make_figures():
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    title = font_img(32, True)
    node = font_img(21)
    small = font_img(16)
    figs = []

    def flow(name, title_text, boxes, edges, size=(1400, 760)):
        path = FIG_DIR / name
        img = Image.new("RGB", size, "white")
        d = ImageDraw.Draw(img)
        d.text((40, 30), title_text, font=title, fill=(0, 0, 0))
        for s, e in edges:
            arrow(d, s, e)
        for item in boxes:
            if len(item) == 3:
                b, txt, fill = item
            else:
                b, txt = item
                fill = (238, 242, 247)
            draw_box(d, b, txt, fill, node)
        img.save(path)
        figs.append(path)
        return path

    flow(
        "fig1_emergency_workflow.png",
        "危险气体泄漏应急业务流程",
        [
            ((70, 150, 290, 240), "创建场景\n气体/源点", (231, 241, 252)),
            ((370, 150, 590, 240), "环境参数\n风速/风向", (231, 241, 252)),
            ((670, 150, 890, 240), "扩散模拟\n浓度场", (231, 241, 252)),
            ((970, 150, 1190, 240), "传感器观测\n浓度序列", (231, 241, 252)),
            ((970, 400, 1190, 490), "源项反演\n概率圆", (236, 244, 228)),
            ((670, 400, 890, 490), "D* Lite\n疏散路径", (236, 244, 228)),
            ((370, 400, 590, 490), "二维/三维\n态势展示", (236, 244, 228)),
            ((70, 400, 290, 490), "告警记录\n处置留痕", (236, 244, 228)),
        ],
        [((290, 195), (370, 195)), ((590, 195), (670, 195)), ((890, 195), (970, 195)), ((1080, 240), (1080, 400)), ((970, 445), (890, 445)), ((670, 445), (590, 445)), ((370, 445), (290, 445))],
    )

    # OSM coverage map.
    path = FIG_DIR / "fig2_osm_coverage.png"
    img = Image.new("RGB", (1400, 820), "white")
    d = ImageDraw.Draw(img)
    d.text((40, 30), "公开地图数据覆盖区域", font=title, fill=(0, 0, 0))
    src = json.loads((ROOT / "my-code/datasets/processed/park_layout/_source.json").read_text(encoding="utf-8"))
    south, west, north, east = src["bbox"]
    ml, mt, mw, mh = 90, 115, 1120, 610

    def xy(lon, lat):
        return (ml + (lon - west) / (east - west) * mw, mt + (north - lat) / (north - south) * mh)

    d.rectangle([ml, mt, ml + mw, mt + mh], outline=(80, 80, 80), width=2, fill=(247, 249, 247))
    base = ROOT / "my-code/datasets/processed/park_layout"
    for fname, fill, outline in [
        ("park_zone.geojson", (206, 226, 205), (116, 160, 116)),
        ("enterprise.geojson", None, (52, 96, 178)),
        ("road.geojson", None, (120, 120, 120)),
        ("facility.geojson", (235, 184, 118), (158, 96, 48)),
    ]:
        data = json.loads((base / fname).read_text(encoding="utf-8"))
        for feat in data.get("features", []):
            pts = [xy(c[0], c[1]) for c in feature_coords(feat.get("geometry", {})) if isinstance(c, list) and len(c) >= 2]
            if len(pts) > 2 and "geojson" in fname and fname != "road.geojson":
                if fill:
                    d.polygon(pts, fill=fill, outline=outline)
                else:
                    d.line(pts + [pts[0]], fill=outline, width=2)
            elif len(pts) >= 2:
                d.line(pts, fill=outline, width=2)
    origin = src["map_window_origin"]
    ox, oy = xy(origin["originLongitude"], origin["originLatitude"])
    d.ellipse([ox - 8, oy - 8, ox + 8, oy + 8], fill=(190, 40, 40))
    d.text((1025, 145), "区块\n企业\n道路\n设施\n原点", font=small, fill=(0, 0, 0))
    img.save(path)
    figs.append(path)

    flow(
        "fig3_multisource_flow.png",
        "多源数据接入流程",
        [
            ((70, 130, 285, 215), "天地图\n影像注记", (246, 240, 228)),
            ((70, 255, 285, 340), "OSM\n空间要素", (246, 240, 228)),
            ((70, 380, 285, 465), "和风天气\n环境数据", (246, 240, 228)),
            ((70, 505, 285, 590), "国标布点\n传感器", (246, 240, 228)),
            ((450, 210, 680, 300), "坐标统一\nCGCS2000", (230, 244, 232)),
            ((450, 410, 680, 500), "来源标注\nsource 字段", (230, 244, 232)),
            ((840, 210, 1070, 300), "场景服务\n/api/scene/*", (228, 238, 250)),
            ((840, 410, 1070, 500), "算法服务\n扩散溯源规划", (228, 238, 250)),
        ],
        [((285, 172), (450, 255)), ((285, 298), (450, 255)), ((285, 422), (450, 455)), ((285, 548), (450, 455)), ((680, 255), (840, 255)), ((680, 455), (840, 455))],
    )

    flow(
        "fig4_coordinate_chain.png",
        "坐标与服务链路",
        [
            ((80, 170, 300, 260), "CGCS2000\nEPSG:4490", (230, 240, 252)),
            ((420, 170, 640, 260), "Web墨卡托\nEPSG:3857", (230, 240, 252)),
            ((760, 170, 980, 260), "园区平面\nx/y", (230, 240, 252)),
            ((420, 430, 640, 520), "Canvas\n二维图层", (238, 246, 232)),
            ((760, 430, 980, 520), "iPortal\n三维大屏", (238, 246, 232)),
            ((1100, 430, 1320, 520), "FastAPI\n算法结果", (238, 246, 232)),
        ],
        [((300, 215), (420, 215)), ((640, 215), (760, 215)), ((870, 260), (530, 430)), ((870, 260), (870, 430)), ((980, 475), (1100, 475))],
    )
    redraw_coordinate_chain(FIG_DIR / "fig4_coordinate_chain.png")

    flow(
        "fig5_dstar_flow.png",
        "D* Lite 路径规划流程",
        [
            ((80, 155, 290, 240), "道路数据\n构图", (236, 244, 228)),
            ((370, 155, 580, 240), "浓度帧\n风险掩膜", (236, 244, 228)),
            ((660, 155, 870, 240), "阻断节点\n阻断边", (236, 244, 228)),
            ((950, 155, 1160, 240), "g/rhs\n队列更新", (236, 244, 228)),
            ((660, 415, 870, 500), "增量搜索\n重规划", (230, 238, 250)),
            ((950, 415, 1160, 500), "路径输出\n距离/耗时", (230, 238, 250)),
        ],
        [((290, 198), (370, 198)), ((580, 198), (660, 198)), ((870, 198), (950, 198)), ((1055, 240), (765, 415)), ((870, 458), (950, 458))],
    )
    redraw_dstar_flow(FIG_DIR / "fig5_dstar_flow.png")

    flow(
        "fig6_algorithm_chain.png",
        "扩散—溯源—规划算法链",
        [
            ((70, 140, 280, 225), "源项/气象\n输入", (238, 238, 250)),
            ((360, 140, 570, 225), "扩散模型\nframes/cells", (238, 238, 250)),
            ((650, 140, 860, 225), "传感器观测\n浓度序列", (238, 238, 250)),
            ((940, 140, 1150, 225), "粗搜索\n候选区", (238, 238, 250)),
            ((360, 405, 570, 490), "EKI\n100成员", (246, 238, 232)),
            ((650, 405, 860, 490), "粒子滤波\n12000粒子", (246, 238, 232)),
            ((940, 405, 1150, 490), "D* Lite\n避险路径", (246, 238, 232)),
        ],
        [((280, 182), (360, 182)), ((570, 182), (650, 182)), ((860, 182), (940, 182)), ((1045, 225), (465, 405)), ((570, 447), (650, 447)), ((860, 447), (940, 447))],
    )
    redraw_algorithm_chain(FIG_DIR / "fig6_algorithm_chain.png")

    flow(
        "fig7_yolo_flow.png",
        "巡检图片检测流程",
        [
            ((90, 180, 300, 265), "JPEG/PNG\n巡检图片", (246, 236, 232)),
            ((390, 180, 600, 265), "Java后端\n上传转发", (246, 236, 232)),
            ((690, 180, 900, 265), "YOLO服务\n人员检测", (246, 236, 232)),
            ((990, 180, 1200, 265), "检测结果\n框/置信度", (246, 236, 232)),
            ((690, 430, 900, 515), "前端展示\n标注图", (230, 240, 252)),
            ((990, 430, 1200, 515), "记录入库\ninspect_record", (230, 240, 252)),
        ],
        [((300, 222), (390, 222)), ((600, 222), (690, 222)), ((900, 222), (990, 222)), ((1095, 265), (1095, 430)), ((990, 472), (900, 472))],
    )

    flow(
        "fig21_yolo_architecture.png",
        "YOLO11m 巡检图片检测结构",
        [
            ((60, 170, 245, 255), "输入图片\nJPEG/PNG", (246, 236, 232)),
            ((310, 170, 495, 255), "预处理\n尺寸/归一化", (246, 240, 228)),
            ((570, 95, 800, 180), "Backbone\n特征提取", (238, 238, 250)),
            ((570, 245, 800, 330), "Neck\n多尺度融合", (238, 238, 250)),
            ((570, 395, 800, 480), "Detect Head\n候选框/类别", (238, 238, 250)),
            ((880, 170, 1065, 255), "person类筛选\nclasses=[0]", (230, 244, 232)),
            ((1130, 170, 1315, 255), "NMS\n置信度阈值", (230, 244, 232)),
            ((880, 430, 1065, 515), "标注图\nimage_base64", (230, 240, 252)),
            ((1130, 430, 1315, 515), "结构化结果\ndetections", (230, 240, 252)),
        ],
        [
            ((245, 212), (310, 212)),
            ((495, 212), (570, 137)),
            ((495, 212), (570, 287)),
            ((495, 212), (570, 437)),
            ((800, 137), (880, 212)),
            ((800, 287), (880, 212)),
            ((800, 437), (880, 212)),
            ((1065, 212), (1130, 212)),
            ((1222, 255), (973, 430)),
            ((1222, 255), (1222, 430)),
        ],
    )

    flow(
        "fig8_deploy_topology.png",
        "Docker 与 Nginx 部署拓扑",
        [
            ((90, 190, 300, 275), "浏览器\n前端页面", (245, 240, 228)),
            ((400, 190, 610, 275), "Nginx\n80/443", (230, 240, 252)),
            ((730, 110, 940, 195), "/api\nbackend", (232, 245, 238)),
            ((730, 270, 940, 355), "/algorithm-api\nFastAPI", (232, 245, 238)),
            ((730, 430, 940, 515), "YOLO\n8001", (232, 245, 238)),
            ((1050, 110, 1260, 195), "MySQL\n3306", (248, 235, 235)),
            ((1050, 270, 1260, 355), "扩散/溯源\n路径规划", (238, 232, 248)),
            ((1050, 430, 1260, 515), "图片检测\npolo.py", (238, 232, 248)),
        ],
        [((300, 232), (400, 232)), ((610, 220), (730, 152)), ((610, 232), (730, 312)), ((610, 245), (730, 472)), ((940, 152), (1050, 152)), ((940, 312), (1050, 312)), ((940, 472), (1050, 472))],
    )

    flow(
        "fig9_basemap_chain.png",
        "二维底图接入与固定场景组织",
        [
            ((80, 150, 300, 235), "页面渲染\nSmartMap"),
            ((380, 150, 600, 235), "底图配置\nWMTS/DOM"),
            ((680, 150, 900, 235), "WMTS代理\n/tianditu"),
            ((980, 150, 1200, 235), "天地图\n影像/注记"),
            ((680, 410, 900, 495), "在线底图\nCanvas绘制"),
            ((380, 410, 600, 495), "固定底图\nDOM/DEM影像"),
        ],
        [((300, 192), (380, 192)), ((600, 192), (680, 192)), ((900, 192), (980, 192)), ((790, 235), (790, 410)), ((680, 452), (600, 452)), ((490, 235), (490, 410))],
    )

    flow(
        "fig10_scene_layer_stack.png",
        "二维与三维图层叠加关系",
        [
            ((90, 140, 300, 220), "底图层\nWMTS/DOM"),
            ((390, 140, 600, 220), "空间对象\n设施/道路/企业"),
            ((690, 140, 900, 220), "监测点位\n传感器"),
            ((990, 140, 1200, 220), "算法结果\n浓度/源点/路径"),
            ((390, 390, 600, 470), "Canvas\n二维交互"),
            ((690, 390, 900, 470), "iPortal\n三维大屏"),
        ],
        [((300, 180), (390, 180)), ((600, 180), (690, 180)), ((900, 180), (990, 180)), ((495, 220), (495, 390)), ((795, 220), (795, 390))],
    )

    flow(
        "fig11_database_source_flow.png",
        "数据库表与来源标注关系",
        [
            ((80, 130, 300, 215), "sensor\n点位资产"),
            ((380, 130, 600, 215), "sensor_reading\n仿真读数"),
            ((680, 130, 900, 215), "environment\n天气数据"),
            ((980, 130, 1200, 215), "inspect_record\n图片识别"),
            ((380, 400, 600, 485), "source\nsimulation"),
            ((680, 400, 900, 485), "source\nreal:qweather"),
            ((980, 400, 1200, 485), "modelVersion\nrequestId"),
        ],
        [((490, 215), (490, 400)), ((790, 215), (790, 400)), ((1090, 215), (1090, 400)), ((300, 172), (380, 172))],
    )

    flow(
        "fig12_validation_chain.png",
        "算法验证证据链",
        [
            ((70, 150, 290, 235), "Prairie Grass\nSy宽度"),
            ((370, 150, 590, 235), "D6589\n浓度形状"),
            ((670, 150, 890, 235), "BTEX SF6\n源点定位"),
            ((970, 150, 1190, 235), "D* Lite\n构造回归"),
            ((70, 410, 290, 495), "横风宽度\n验证记录"),
            ((370, 410, 590, 495), "FAC2=0.30\n指标记录"),
            ((670, 410, 890, 495), "定位误差\n指标记录"),
            ((970, 410, 1190, 495), "规划逻辑\n回归记录"),
        ],
        [((180, 235), (180, 410)), ((480, 235), (480, 410)), ((780, 235), (780, 410)), ((1080, 235), (1080, 410))],
    )

    flow(
        "fig13_api_sequence.png",
        "核心接口调用时序",
        [
            ((70, 150, 280, 235), "用户操作\n智慧地图"),
            ((360, 150, 570, 235), "Vue前端\n参数组装"),
            ((650, 150, 860, 235), "Spring Boot\n业务转发"),
            ((940, 150, 1150, 235), "FastAPI\n算法计算"),
            ((650, 410, 860, 495), "统一信封\nrequestId"),
            ((360, 410, 570, 495), "Canvas/3D\n结果展示"),
        ],
        [((280, 192), (360, 192)), ((570, 192), (650, 192)), ((860, 192), (940, 192)), ((1045, 235), (755, 410)), ((650, 452), (570, 452))],
    )

    flow(
        "fig14_sensor_sampling.png",
        "传感器仿真采样链路",
        [
            ((80, 145, 300, 230), "GB/T 50493\n规则点位"),
            ((380, 145, 600, 230), "sensor\n点位资产"),
            ((680, 145, 900, 230), "扩散末帧\n浓度单元"),
            ((980, 145, 1200, 230), "空间采样\n读数构造"),
            ((680, 410, 900, 495), "sensor_reading\nsource"),
            ((380, 410, 600, 495), "预警页面\n趋势展示"),
        ],
        [((300, 187), (380, 187)), ((600, 187), (680, 187)), ((900, 187), (980, 187)), ((1090, 230), (790, 410)), ((680, 452), (600, 452))],
    )

    flow(
        "fig15_evacuation_state.png",
        "疏散路径状态流",
        [
            ((80, 150, 300, 235), "建筑入口\n起点"),
            ((380, 150, 600, 235), "投影路网\naccess"),
            ((680, 150, 900, 235), "风险掩膜\nblocked"),
            ((980, 150, 1200, 235), "D* Lite\n搜索"),
            ((680, 410, 900, 495), "可达\npath"),
            ((980, 410, 1200, 495), "风险阻断\nstatus"),
        ],
        [((300, 192), (380, 192)), ((600, 192), (680, 192)), ((900, 192), (980, 192)), ((1088, 235), (790, 410)), ((1088, 235), (1088, 410))],
    )

    flow(
        "fig16_demo_route.png",
        "系统展示流程",
        [
            ((70, 145, 255, 225), "首页\n态势入口"),
            ((325, 145, 510, 225), "智慧地图\n选点设参"),
            ((580, 145, 765, 225), "扩散\n浓度场"),
            ((835, 145, 1020, 225), "溯源\n概率圆"),
            ((1090, 145, 1275, 225), "规划\n避险路径"),
            ((835, 410, 1020, 490), "三维\n空间态势"),
            ((580, 410, 765, 490), "智巡\n图片检测"),
            ((325, 410, 510, 490), "部署\n服务拓扑"),
        ],
        [((255, 185), (325, 185)), ((510, 185), (580, 185)), ((765, 185), (835, 185)), ((1020, 185), (1090, 185)), ((1180, 225), (925, 410)), ((835, 450), (765, 450)), ((580, 450), (510, 450))],
    )

    # Appended at the end so existing figure indexes remain stable.
    path = FIG_DIR / "fig17_system_framework.png"
    img = Image.new("RGB", (1600, 900), "white")
    d = ImageDraw.Draw(img)
    d.text((48, 34), "系统技术框架", font=title, fill=(0, 0, 0))
    bands = [
        (110, "数据资源层", [
            ("CGCS2000\nWeb墨卡托", (230, 240, 252)),
            ("天地图代理\n本地底图", (246, 240, 228)),
            ("OSM要素\n传感器点位", (246, 240, 228)),
            ("天气/巡检\n公开验证数据", (246, 240, 228)),
        ]),
        (270, "业务服务层", [
            ("Spring Boot\n业务接口/JWT", (232, 245, 238)),
            ("MyBatis\n数据访问", (232, 245, 238)),
            ("MySQL8\n业务记录", (232, 245, 238)),
            ("文件数据\n上传/图片记录", (232, 245, 238)),
        ]),
        (430, "算法引擎层", [
            ("FastAPI\n统一算法入口", (238, 232, 248)),
            ("扩散模拟\n浓度场cells", (238, 232, 248)),
            ("源项反演\n估计点/概率圆", (238, 232, 248)),
            ("D* Lite/YOLO\n路径/图片检测", (238, 232, 248)),
        ]),
        (590, "空间展示层", [
            ("Vue3\n页面与状态", (230, 238, 250)),
            ("Canvas/ECharts\n二维态势", (230, 238, 250)),
            ("SuperMap iPortal\n三维数字大屏", (230, 238, 250)),
            ("GIS服务接口\n三维成果接入", (230, 238, 250)),
        ]),
        (750, "部署运行层", [
            ("Nginx\n静态资源/代理", (248, 235, 235)),
            ("Docker Compose\n多服务编排", (248, 235, 235)),
            ("端口治理\n8081/8000/8001", (248, 235, 235)),
            ("运行检查\n日志/健康接口", (248, 235, 235)),
        ]),
    ]
    label_w = 170
    box_w = 270
    box_h = 82
    gap = 40
    x0 = 260
    for y, label, row in bands:
        d.rounded_rectangle((42, y, 1558, y + 112), radius=16, outline=(190, 190, 190), width=2, fill=(250, 250, 250))
        draw_box(d, (70, y + 15, 70 + label_w, y + 97), label, (238, 242, 247), node)
        for idx, (txt, fill) in enumerate(row):
            x = x0 + idx * (box_w + gap)
            draw_box(d, (x, y + 15, x + box_w, y + 15 + box_h), txt, fill, node)
    for y in [222, 382, 542, 702]:
        arrow(d, (155, y), (155, y + 48))
    img.save(path)
    figs.append(path)

    flow(
        "fig18_diffusion_mechanism.png",
        "危险气体扩散物理机制",
        [
            ((70, 155, 285, 240), "泄漏源\nsourceMapPoint", (246, 238, 232)),
            ((365, 155, 580, 240), "风场条件\n风速/风向", (246, 240, 228)),
            ((660, 155, 875, 240), "高斯烟羽\n快速估算", (238, 238, 250)),
            ((955, 155, 1170, 240), "平流扩散\n浓度场", (238, 238, 250)),
            ((365, 420, 580, 505), "地图格网\n5m cells", (230, 244, 232)),
            ((660, 420, 875, 505), "风险分级\nlevel", (230, 244, 232)),
            ((955, 420, 1170, 505), "二维叠加\n热力格网", (230, 244, 232)),
        ],
        [((285, 197), (365, 197)), ((580, 197), (660, 197)), ((875, 197), (955, 197)), ((1060, 240), (470, 420)), ((580, 462), (660, 462)), ((875, 462), (955, 462))],
    )

    flow(
        "fig19_pinn_training.png",
        "PINN 代理模型训练链路",
        [
            ((80, 145, 300, 230), "输入变量\nx/y/t/风场", (230, 240, 252)),
            ((380, 145, 600, 230), "神经网络\nuθ", (238, 238, 250)),
            ((680, 145, 900, 230), "自动微分\n偏导数", (238, 238, 250)),
            ((980, 145, 1200, 230), "PDE残差\n平流扩散", (238, 238, 250)),
            ((380, 410, 600, 495), "观测残差\nLdata", (246, 238, 232)),
            ((680, 410, 900, 495), "约束条件\nLbc", (246, 238, 232)),
            ((980, 410, 1200, 495), "总损失\nL", (246, 238, 232)),
        ],
        [((300, 187), (380, 187)), ((600, 187), (680, 187)), ((900, 187), (980, 187)), ((490, 230), (490, 410)), ((790, 230), (790, 410)), ((1090, 230), (1090, 410)), ((900, 452), (980, 452))],
    )

    flow(
        "fig20_inversion_update.png",
        "源项反演更新流程",
        [
            ((70, 130, 285, 215), "传感器观测\n浓度序列", (246, 240, 228)),
            ((365, 130, 580, 215), "粗搜索\n50m候选", (246, 240, 228)),
            ((660, 130, 875, 215), "前向扩散\n预测观测", (238, 238, 250)),
            ((955, 130, 1170, 215), "残差评价\n似然权重", (238, 238, 250)),
            ((365, 405, 580, 490), "EKI更新\n100成员", (230, 244, 232)),
            ((660, 405, 875, 490), "粒子滤波\n12000粒子", (230, 244, 232)),
            ((955, 405, 1170, 490), "估计源点\n概率半径", (230, 244, 232)),
        ],
        [((285, 172), (365, 172)), ((580, 172), (660, 172)), ((875, 172), (955, 172)), ((1062, 215), (470, 405)), ((580, 447), (660, 447)), ((875, 447), (955, 447))],
    )

    redraw_particle_filter_update(FIG_DIR / "user_particle_filter_update_clean.png")

    for name in [
        "user_gaussian_plume_mechanism.png",
        "user_pinn_network_structure.png",
        "user_particle_filter_update_clean.png",
        "user_plume_centroid_height.png",
        "user_concentration_prediction_truth_clean.png",
    ]:
        path = FIG_DIR / name
        if path.exists():
            figs.append(path)

    mobile_overview = FIG_DIR / "fig22_mobile_h5_overview.png"
    make_mobile_panel(mobile_overview, "移动端 H5 核心页面", [
        ("登录与滑块校验", "登录页面.png"),
        ("移动端首页", "首页.png"),
        ("监控点位同步", "监控点位同步信息.png"),
    ])
    figs.append(mobile_overview)

    mobile_gis = FIG_DIR / "fig23_mobile_gis_emergency.png"
    make_mobile_panel(mobile_gis, "移动端 GIS 与应急页面", [
        ("GIS 缓冲区分析", "高德地图缓冲区分析.png"),
        ("巡检小车预警", "巡检小车预警页面.png"),
        ("多部门应急决策", "各部门应急决策.png"),
    ])
    figs.append(mobile_gis)

    web_overview = FIG_DIR / "fig22_web_core_pages.png"
    make_web_panel(web_overview, "网页端核心业务页面", [
        ("登录页面", "登录页面.png"),
        ("系统首页", "首页.png"),
        ("监控页面", "监控页面.png"),
        ("人员管理", "人员管理页面.png"),
    ])
    figs.append(web_overview)

    web_algorithm = FIG_DIR / "fig23_web_algorithm_pages.png"
    make_web_panel(web_algorithm, "网页端算法与巡检页面", [
        ("气体扩散模拟", "气体扩散模拟.png"),
        ("气体溯源", "气体溯源.png"),
        ("YOLO 识别", "yolo识别页面.png"),
        ("巡检小车调度", "巡检小车调度.png"),
    ])
    figs.append(web_algorithm)

    web_3d = FIG_DIR / "fig24_web_3d_pages.png"
    make_web_panel(web_3d, "网页端三维场景页面", [
        ("三维园区总览", "supermap三维园区总览.png"),
        ("三维塔罐区", "三维塔罐区总览.png"),
        ("厂房模型", "三维厂房模型.png"),
        ("设备细节", "设备细节模型1.png"),
    ])
    figs.append(web_3d)

    return figs


def fig(doc, path: Path, caption: str):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run()
    r.add_picture(str(path), width=Cm(14.7))
    para(doc, caption, indent=False, align=WD_ALIGN_PARAGRAPH.CENTER, size=10.5)
    explanation = FIG_EXPLANATIONS.get(caption.split(" ", 1)[0])
    if explanation:
        para(doc, explanation)


FIG_EXPLANATIONS = {
    "图1": "该图说明危险气体泄漏处置从风险感知开始，经过扩散研判、源项定位和路径规划，最终进入应急展示与处置执行。报告正文中关于业务闭环的叙述，均围绕这一流程展开（图1）。",
    "图2": "该图把前端、后端、算法服务、数据库和三维展示放在同一框架中，说明系统不是单一算法演示，而是由多服务协同组成的可运行平台（图2）。",
    "图3": "该图展示公开地图覆盖区内区块、企业、道路、设施和原点的空间组织，用于解释报告中 OSM/Overpass 数据、固定场景窗口和算法输入之间的关系（图3）。",
    "图4": "该图说明天地图代理、OSM 空间要素、天气环境数据和规则布点传感器如何进入坐标统一、来源标注和场景服务环节，为扩散、溯源和规划提供数据基础（图4）。",
    "图5": "该图说明系统先将 CGCS2000 经纬度转换为 Web 墨卡托，再落到园区平面坐标，并分别服务 Canvas 二维图层、iPortal 三维大屏和 FastAPI 算法结果表达（图5）。",
    "图6": "该图说明二维底图由在线 WMTS 能力和固定 DOM/DEM 场景影像共同支撑，空间对象与算法图层在同一画布中叠加，保证演示与计算链路稳定（图6）。",
    "图7": "该图解释二维智慧地图与三维数字大屏的图层分工：二维侧重交互计算和算法叠加，三维侧重宏观态势展示，两者共享同一数据台账（图7）。",
    "图8": "该图用于解释烟羽模型中源高、有效高度、风向、烟羽中心线和浓度轮廓的关系，支撑正文对高斯烟羽物理机制的说明（图8）。",
    "图9": "该图说明 PINN 代理模型把神经网络输出、偏导计算、PDE 残差、边界条件和损失函数连接起来，用于解释物理约束如何进入模型训练（图9）。",
    "图10": "该图作为浓度场对比可视化，用于说明不同气体在预测场和参考场中的空间形态差异；正文只将其作为模型输出形态展示，不把它单独作为强验证结论（图10）。",
    "图11": "该图说明粒子滤波通过带权粒子、重采样和后验更新逐步估计泄漏量或源项状态，对应代码中的权重归一化、ESS 判断和重采样思想（图11）。",
    "图12": "该图说明 D* Lite 路径规划先从道路数据构图，再把浓度帧转化为风险掩膜和阻断边，随后通过 g/rhs 队列更新完成增量重规划并输出路线（图12）。",
    "图13": "该图说明系统的核心算法不是孤立运行：扩散模型生成 frames/cells，传感器观测进入溯源，反演结果和风险掩膜再进入 D* Lite 规划（图13）。",
    "图14": "该图说明路径规划输出不仅包含路线，还包含可达状态、距离、耗时和阻断信息，使前端能够根据不同结果给出处置提示（图14）。",
    "图15": "该图说明巡检图片从前端上传后，经 Java 后端转发到 YOLO 服务，再返回检测框、置信度和标注图，最终形成巡检识别记录（图15）。",
    "图16": "该图解释 YOLO11m 图片检测模块的输入、预处理、特征提取、多尺度融合、检测头和结构化输出，支撑正文对图像识别边界的说明（图16）。",
    "图17": "该图说明扩散结果可以在传感器点位处采样，形成带 source 和 quality_status 的读数，并继续服务实时预警和源项反演（图17）。",
    "图18": "该图说明 Docker Compose 和 Nginx 将前端、后端、算法服务、YOLO 服务和 MySQL 组织为统一部署拓扑，支撑阿里云服务器上的长期运行（图18）。",
    "图19": "该图说明数据库表通过 source、quality_status、状态字段和业务外键关联数据来源，使监测、预警、巡检和仿真场景能够相互追溯（图19）。",
    "图20": "该图说明用户请求在前端、Nginx、Spring Boot、算法服务和数据库之间的调用顺序，对应正文中的统一接口入口和业务服务编排（图20）。",
    "图21": "该图说明竞赛展示可以按首页、智慧地图、扩散模拟、源项反演、路径规划和三维态势的顺序推进，形成连续演示路线（图21）。",
    "图22": "该图展示网页端登录、首页、监控和人员管理页面，说明网页端承担系统入口、运行态势、点位监控和后台管理等主界面任务（图22）。",
    "图23": "该图展示网页端扩散模拟、气体溯源、YOLO 识别和巡检小车调度页面，说明算法结果和巡检业务可以在网页端形成连续操作链路（图23）。",
    "图24": "该图展示网页端三维园区、塔罐区、厂房和设备细节页面，说明三维场景用于园区空间态势和重点设施展示（图24）。",
    "图25": "该图展示移动端登录、首页和监控点位页面，说明 H5 管理端在手机浏览器中承接状态查看、快速入口和点位信息同步任务（图25）。",
    "图26": "该图展示移动端 GIS 缓冲区分析、巡检小车预警和多部门应急决策页面，说明移动端把地图分析、现场巡检和应急协同组织到同一访问入口（图26）。",
    "图27": "该图展示不同气体羽流质心高度的差异，用于辅助说明气体密度和浮升特性会影响近地层浓度场表现（图27）。",
    "图28": "该图把公开实验数据、工程回归、接口契约和前端运行检查放入同一验证链条，说明报告中的验证不是单一指标，而是多层证据组合（图28）。",
}


FACTS = {
    "project": "智孪安澜——融合多源感知、扩散溯源与疏散决策的化工园区数字孪生平台",
    "event": "全国大学生测绘学科创新创业智能大赛·开发设计竞赛·创新开发比赛",
    "origin": "118.776725°E，32.274449°N",
    "window": "1587.2m×947.2m",
    "crs": "CGCS2000（EPSG:4490）",
    "projection": "Web 墨卡托（EPSG:3857）",
    "altitude": "1985 国家高程基准 baseAltitude=18m",
    "radius": "椭球长半轴 6378137m",
    "osm": "OSM/Overpass 公开地理要素：40 个区块、22 个企业、324 个设施、895 条道路",
    "sensors": "GB/T 50493-2019 规则布点，648 个传感器点位，读数 source=simulation",
    "stack": "Vue3、TypeScript、Vite、Element Plus、Pinia、ECharts、Canvas、SuperMap iPortal、Spring Boot 3.4、JDK21、MyBatis、MySQL8、FastAPI、NumPy、SciPy、PyTorch、Ultralytics YOLO11m",
    "domain": "https://cehui2026.lab6119.xyz",
    "icp": "赣ICP备2026014561号",
    "police": "赣公网安备36032202000112号",
}


def add_algorithm_unit(doc, title, intro, flow, feasibility, evaluation):
    heading(doc, title, 2)
    heading(doc, title.split()[0] + ".1 算法介绍", 3)
    for p in intro:
        para(doc, p)
    heading(doc, title.split()[0] + ".2 算法流程", 3)
    for p in flow:
        para(doc, p)
    heading(doc, title.split()[0] + ".3 算法可行性分析", 3)
    for p in feasibility:
        para(doc, p)
    heading(doc, title.split()[0] + ".4 算法评估", 3)
    for p in evaluation:
        para(doc, p)


def add_para_pack(doc, title, paras):
    heading(doc, title, 2)
    for p in paras:
        para(doc, p)


def add_h3_pack(doc, title, paras):
    heading(doc, title, 3)
    for p in paras:
        para(doc, p)


def add_context_deepening(doc):
    heading(doc, "1.4 化工园区应急任务链分析", 2)
    add_h3_pack(doc, "1.4.1 风险感知任务", [
        "化工园区危险气体泄漏应急处置的第一步是风险感知。固定传感器、巡检图片、气象环境数据和地图空间对象共同构成系统输入。固定传感器提供连续点位读数，巡检图片提供现场目标信息，气象数据提供风速、风向、温度和湿度条件，空间对象提供设施、道路、企业和边界范围。",
        "风险感知强调数据进入系统后的结构化组织。传感器点位需要明确坐标、气体类型和读数来源，巡检图片需要记录上传时间、模型版本和识别目标，气象数据需要记录来源和采样时间，空间对象需要记录几何类型、对象名称和风险属性。只有把这些输入组织为可追溯字段，系统才能支撑连续研判。",
        "本项目将风险感知结果统一放入空间框架。传感器点位以经纬度和地图平面位置进入场景，巡检图片结果通过业务记录进入系统，气象参数作为扩散和溯源的输入，道路和设施作为风险传播与路径规划的约束。这样，风险感知从单个告警点查看转化为可计算的空间场。",
        "风险感知任务还要求页面能够快速呈现状态。首页显示总体态势，实时预警页面显示异常和处置记录，厂区实时监控页面显示点位趋势，智慧地图显示空间位置和风险范围。多个页面围绕同一数据来源组织，使用户可以从总体状态进入具体空间场景。",
    ])
    add_h3_pack(doc, "1.4.2 空间研判任务", [
        "空间研判任务围绕泄漏源、浓度场、道路和人员撤离方向展开。化工园区泄漏事故的核心问题并非单纯判断某个传感器超限，而是判断气体从哪里释放、向哪里扩散、影响哪些道路和设施、人员应当如何撤离。",
        "扩散模拟把源项、气象和空间条件转化为浓度场。浓度场具有时间序列和空间范围两个维度，能够表达不同时间下的风险区域变化。前端把 cells 转化为热力格网和风险色带，使数值模拟结果直接变成可观察的空间态势。",
        "源项反演把传感器观测和风场条件转化为估计源点。粗搜索、集合卡尔曼反演和粒子滤波分别承担候选域定位、状态更新和后验表达。估计源点与概率圆共同展示，使排查范围与空间对象产生关联。",
        "路径规划把风险场与道路网络耦合。D* Lite 接收道路、出口、起点和风险掩膜，生成避开高风险区域的撤离路线。空间研判因此形成从风险感知到扩散模拟、从源项定位到路径规划的完整链条。",
    ])
    add_h3_pack(doc, "1.4.3 应急处置任务", [
        "应急处置任务要求系统把算法结果转化为可执行信息。扩散结果需要变成风险范围，溯源结果需要变成排查区域，路径规划结果需要变成撤离路线，巡检识别结果需要变成现场人员目标记录。",
        "本项目将处置链路组织为页面操作流程。用户进入智慧地图后选择泄漏点并设置参数，系统生成浓度场，再根据传感器观测进行溯源，最后根据风险区域计算避险路径。用户可以在同一地图窗口中连续完成核心操作。",
        "三维数字大屏承担综合态势呈现。二维智慧地图适合高频交互和算法操作，三维数字大屏适合空间环境和态势展示。二者结合后，系统既能处理算法计算，也能提供面向展示和沟通的三维空间视角。",
        "处置任务还需要业务记录支撑。预警记录、巡检记录、人员信息和传感器读数把应急过程保存为可查询数据。系统将算法结果与业务记录结合，使风险研判结果能够进入管理流程。",
    ])
    add_h3_pack(doc, "1.4.4 测绘支撑任务", [
        "测绘支撑任务体现在坐标基准、地图数据、空间对象、道路网络和图层表达中。CGCS2000 提供统一大地坐标框架，Web 墨卡托提供 Web 地图投影表达，OSM/Overpass 提供公开空间对象，天地图 WMTS 代理提供在线底图能力，固定 DOM/DEM 影像提供连续场景底图。",
        "坐标基准的作用贯穿系统。设施、道路、传感器、浓度单元、源点和路径都需要放入同一空间框架。统一坐标关系能够减少页面展示、算法计算和三维态势之间的偏差，使风险范围、道路网络和点位对象可以正确叠加。",
        "道路网络分析体现测绘空间分析价值。D* Lite 规划并非单纯表格计算，而是将道路节点、道路边、风险掩膜和出口位置共同组织为图搜索问题。道路网络成为浓度场与人员疏散之间的计算载体。",
        "图层表达把测绘数据变成可观察界面。底图层提供空间背景，设施和道路层提供园区结构，传感器层提供监测网络，算法层提供浓度、源点和路线。图层之间的叠加关系决定了用户能否快速理解风险态势。",
    ])


def add_supporting_technology_deepening(doc):
    heading(doc, "2.8 技术选型与工程适配", 2)
    add_h3_pack(doc, "2.8.1 前端技术适配", [
        "前端技术选型服务于地图交互、图层渲染和业务页面组织。Vue3 提供组件化页面结构，TypeScript 提供类型约束，Vite 提供快速开发和构建能力，Element Plus 提供表单、表格、弹窗和菜单组件，Pinia 管理登录状态和页面交互状态，ECharts 支撑趋势统计和态势图表。",
        "智慧地图页面对刷新频率和绘制灵活性要求较高，因此采用 Canvas 组织底图、空间对象、传感器、浓度格网、源点概率圆和路径折线。Canvas 图层能够直接处理算法返回的 cells、path、estimatedSource 等对象，减少复杂 DOM 节点数量，适合浓度场和风险掩膜的连续刷新。",
        "前端页面并非只承担展示任务，还承担参数组织和流程驱动。用户在智慧地图中选择泄漏点、设置气体与气象参数、触发扩散和溯源接口、查看路径结果。每一步操作都对应后端或算法服务接口，使页面成为应急研判流程的入口。",
        "前端工程还负责统一入口体验。首页、智慧地图、数字园区、实时预警、智巡检测、厂区监控和人员管理各自承担不同业务职责，通过路由和菜单形成完整系统。该结构符合开发设计竞赛对可运行软件系统的要求。",
    ])
    add_h3_pack(doc, "2.8.2 后端技术适配", [
        "后端采用 Spring Boot 3.4 与 JDK21，重点承担业务接口、权限认证、数据访问和算法服务编排。Spring Boot 的工程结构清晰，适合将控制层、服务层、Mapper 层和外部服务客户端分开组织，便于维护用户、传感器、巡检记录、预警记录和场景数据。",
        "MyBatis 用于管理数据库访问，使 SQL 与业务服务分层。sensor、sensor_reading、inspect_record、environment_reading 和用户权限表都能通过 Mapper 进入服务层，避免控制层直接处理数据库细节。数据库字段中的 source、quality_status、status 和 analysis_time 用于数据来源、质量状态、识别状态和算法耗时记录。",
        "后端作为业务编排层连接前端和算法服务。扩散、溯源、规划和 YOLO 识别由算法服务承担，后端负责鉴权、请求转发、业务记录和响应封装。该职责划分使系统能够同时保持业务管理能力和算法计算能力。",
        "统一 JSON 信封贯穿业务接口和算法接口。code、message、data、ok、timestamp 与 requestId 让前端按照统一结构处理响应，也让部署和调试能够从 requestId 追踪到具体请求。",
    ])
    add_h3_pack(doc, "2.8.3 算法技术适配", [
        "算法服务采用 FastAPI、NumPy、SciPy、PyTorch 和 Ultralytics YOLO11m。FastAPI 适合把 Python 算法封装为 HTTP 服务，NumPy 和 SciPy 支撑数值计算与优化，PyTorch 支撑深度学习相关模型，Ultralytics YOLO11m 支撑巡检图片目标检测。",
        "扩散模块采用物理基准、代理模型和条件化平流扩散组合方式。高斯烟羽与烟团模型用于快速估算，PINN 代理用于提升重复调用效率，条件化平流扩散用于把风场、源项和空间条件组织为浓度场。该组合适合在线研判场景。",
        "溯源模块采用粗搜索、集合卡尔曼反演和粒子滤波。粗搜索负责候选域收缩，集合卡尔曼反演负责根据观测更新源项估计，粒子滤波负责表达后验概率。算法输出通过 estimatedSource、confidenceRadius 和 trace 等字段进入前端。",
        "路径规划模块采用 D* Lite。算法把浓度场风险掩膜转换为阻断节点和阻断边，使路线计算能够直接响应风险范围变化。YOLO 模块采用 person 类检测，把巡检图片转换为结构化目标记录。",
    ])
    add_h3_pack(doc, "2.8.4 GIS 与三维态势适配", [
        "GIS 相关技术承担空间底座和态势表达任务。CGCS2000 提供统一大地坐标框架，Web 墨卡托提供 Web 地图投影表达，天地图 WMTS 代理提供在线影像和中文注记能力，OSM/Overpass 提供设施、企业、道路和区块等公开空间对象。",
        "二维地图采用 Canvas 图层表达，适合扩散格网、路径折线和交互选点。三维态势采用 SuperMap iPortal 数字大屏，适合展示园区空间环境、监测点位和险情态势。二维和三维分别服务于交互计算与宏观展示，二者通过统一坐标基准和场景数据保持关联。",
        "场景数据接口是 GIS 能力进入系统的关键。/api/scene/facilities、/api/scene/enterprises、/api/scene/sensors 和 /api/scene/meta 为前端图层、算法服务和三维大屏提供统一对象。接口字段覆盖几何、名称、风险等级、坐标系、原点和数据来源。",
        "测绘空间基准的价值体现在数据叠加和算法计算两个层面。底图、道路、设施、传感器、浓度单元、估计源点和路径都需要在同一坐标框架中表达。统一坐标基准保证系统能够把多源数据组织为可计算的应急场景。",
    ])
    heading(doc, "2.9 数据组织与接口规范", 2)
    add_h3_pack(doc, "2.9.1 空间数据组织", [
        "空间数据按底图、场景对象、监测点位、算法结果和三维态势五类组织。底图包括天地图 WMTS 代理能力和固定 DOM/DEM 影像，场景对象包括设施、企业、道路和区块，监测点位包括传感器位置和读数，算法结果包括浓度场、估计源点和路径，三维态势包括 iPortal 大屏中的空间场景表达。",
        "OSM/Overpass 数据进入系统后，以 GeoJSON 和接口对象两种形式使用。GeoJSON 保存几何结构，接口对象补充业务字段。设施对象关注名称、类型和风险等级，道路对象关注线形和通行关系，企业或区块对象关注范围边界。",
        "传感器点位既是空间对象，也是业务资产。sensor 表保存点位基础信息，sensor_reading 表保存时间序列读数，source 字段记录读数来源，quality_status 字段记录数据状态。点位可以显示在二维地图和三维大屏，也可以作为溯源观测输入。",
        "算法结果以空间对象形式组织。扩散 cells 是格网对象，估计源点是点对象，概率圆是范围对象，D* Lite path 是线对象。对象类型清晰后，前端图层和后端接口都能围绕统一结构处理结果。",
    ])
    add_h3_pack(doc, "2.9.2 接口字段规范", [
        "接口字段规范强调输入输出稳定。扩散接口的 gasId、sourceMapPoint、sourceRate、releaseDuration、windSpeed、windDirection、stabilityClass 和 frameCount 对应前端表单；返回的 frames、cells、level 和 concentration 对应地图渲染。",
        "溯源接口的 observations、candidateArea、windSpeed 和 windDirection 对应传感器观测和气象条件；返回的 estimatedSource、confidenceRadius、candidates、residual 和 trace 对应源点展示、概率圆和算法过程信息。",
        "规划接口的 roads、exits、start、concentrationFrame 和 blockedMask 对应道路网络、出口、起点和风险场；返回的 path、distanceMeters、estimatedTimeSeconds、status 和 recommendedExit 对应路径折线、距离、耗时和推荐出口。",
        "YOLO 接口的 multipart 文件输入对应巡检图片，返回的 detections、image_base64、modelId、modelVersion、confidenceThreshold 和 requestId 对应标注图展示、目标列表和巡检记录入库。",
    ])
    add_h3_pack(doc, "2.9.3 服务协同规范", [
        "服务协同通过 Nginx、Spring Boot、FastAPI、YOLO 和 MySQL 共同完成。Nginx 提供统一入口和代理，Spring Boot 提供业务接口和数据管理，FastAPI 提供扩散、溯源和规划算法，YOLO 提供图片检测，MySQL 保存业务记录。",
        "前端访问 /api/ 获取业务数据，访问 /algorithm-api/ 获取算法结果。后端通过配置的服务地址调用 YOLO 图片检测服务。多服务结构使每类能力都有明确职责，也便于在部署拓扑中说明系统运行方式。",
        "服务协同还体现在 requestId 和 source 字段中。requestId 贯穿请求链路，source 贯穿数据来源，modelVersion 贯穿模型记录。三类字段使前端页面、后端记录和算法响应能够相互对应。",
        "部署规范围绕环境变量、端口、健康检查和代理路径组织。Docker Compose 管理服务启动，Nginx 管理入口转发，健康检查管理运行状态。该规范保证系统能够按同一拓扑重复运行。",
    ])


def add_core_algorithm_deepening(doc):
    heading(doc, "3.12 核心算法协同机制深化", 2)
    add_h3_pack(doc, "3.12.1 扩散结果共享结构", [
        "扩散模块输出的核心对象是 frames 与 cells。frames 表示按时间推进的浓度场序列，cells 表示每一帧中的离散浓度单元，字段包括 x、y、size、concentration 和 level。该结构既服务于二维热力格网绘制，也服务于传感器采样、源项反演和 D* Lite 路径规划。系统把扩散结果设计成共享数据结构，使算法输出可以直接进入前端图层、监测采样和路径规划环节。",
        "sourceMapPoint、sourceRate、releaseDuration、windSpeed、windDirection、stabilityClass 和 frameCount 构成扩散计算的主要输入。前端在智慧地图中完成选点和参数设置后，将空间点位、气象参数、设施道路和传感器对象一起提交给算法服务。算法服务返回浓度时序后，前端根据 level 字段渲染风险色带，并把末帧风险区域传递给溯源和规划流程。",
        "这种共享结构的优势在于减少格式转换。扩散模块负责生成空间风险场，溯源模块从同一风险场和传感器观测中反推源点，规划模块从风险场中提取阻断节点和阻断边。每一类对象都带有空间位置和业务含义，使系统能够围绕同一张地图完成连续研判。",
        "在页面展示上，cells 被转换为热力格网、风险色带和传感器采样值。每个单元的 size 决定显示范围，concentration 决定颜色强弱，level 决定风险分类。该设计把数值计算结果转化为测绘空间表达，使气体扩散对道路、企业、设施和监测点位的影响能够直观呈现。",
    ])
    add_h3_pack(doc, "3.12.2 传感器采样与源项反演衔接", [
        "传感器点位由 GB/T 50493-2019 规则布点生成，系统记录点位坐标、气体类型和读数来源。扩散末帧可以在传感器位置进行空间采样，生成 source=simulation 的观测读数。该读数进入 sensor_reading 后，与页面点位状态、趋势图和源项反演输入形成对应关系。",
        "源项反演流程分为候选域搜索、集合更新和后验精化。粗搜索以 50m 步长在候选区域内快速寻找可能源区，集合卡尔曼反演以 100 成员更新源点估计，粒子滤波以 12000 粒子表达后验分布。三个阶段对应从粗到细的计算逻辑，使反演结果既具备搜索效率，也具备概率表达。",
        "confidenceRadius 是溯源结果展示的重要字段。它把传感器噪声、风场参数和反演模型带来的不确定范围转换为空间圆形区域，前端以估计源点和概率圆共同展示。该表达符合应急处置中“先圈定排查范围、再组织现场确认”的工作方式。",
        "反演结果与扩散结果之间保持坐标一致。estimatedSource.mapPoint 可直接放入智慧地图图层，候选源、残差和 trace 可作为算法过程信息展示，概率圆半径可与设施和道路叠加。这样，源项反演从数值输出转化为可用于现场排查和路线决策的空间对象。",
    ])
    add_h3_pack(doc, "3.12.3 风险格网与道路网络耦合", [
        "路径规划模块把道路数据组织为图结构，节点表示道路端点或关键连接点，边表示可通行道路段。起点和出口输入后，系统先进行道路访问点解析，将建筑入口、人员位置或出口点投影到可通行道路段上，再进入 D* Lite 搜索。",
        "风险格网进入规划模块时，会根据浓度 level 和风险阈值转换为 blockedNodeIds、blockedEdgeIds 或风险掩膜。高风险单元与道路空间相交后，对应道路节点和边进入阻断集合。规划器在搜索过程中把这些节点和边作为通行约束，从而生成避开危险区域的疏散路径。",
        "D* Lite 维护 gScore、rhsScore、openList 和 km。gScore 表示当前代价估计，rhsScore 表示一步前瞻代价，openList 根据键值进行排序。风险掩膜变化时，规划器更新受影响节点并复用已有搜索状态，使路线能够跟随扩散场变化进行增量重规划。",
        "路径结果包括 path、distanceMeters、estimatedTimeSeconds、status、blockedNodeCount、blockedEdgeCount 和 recommendedExit。前端根据 path 绘制路线折线，根据 blocked 统计显示风险阻断情况，根据 recommendedExit 展示推荐出口。路径规划因此成为浓度场与人员疏散之间的连接环节。",
    ])
    add_h3_pack(doc, "3.12.4 图像识别与巡检记录衔接", [
        "YOLO11m 巡检识别模块面向 JPEG、PNG 和 JPG 图片。前端上传巡检图片后，Java 后端通过 ANALYSIS_SERVICE_URL 转发到 YOLO 服务，YOLO 服务读取 YOLO_MODEL_PATH 指定权重并执行 person 类检测。识别结果包括 detections、image_base64、modelId、modelVersion、confidenceThreshold 和 requestId。",
        "YOLO 服务只保留 classes=[0] 的人员目标，输出目标框坐标、置信度和类别信息。前端展示标注图和目标列表，后端把识别结果写入 inspect_record。该流程把图片、识别框、模型版本和业务记录连接起来，使巡检感知进入平台数据体系。",
        "图片识别模块与固定传感器形成互补。传感器提供气体浓度或状态读数，图片识别提供巡检现场人员目标信息。两类数据分别服务于风险感知和现场确认，在应急处置流程中可以共同支撑人员撤离、巡检记录和异常事件研判。",
        "模型治理通过 models/manifest.json 和接口响应字段体现。manifest 记录模型 ID、版本、任务类型、输入类型和权重路径，接口响应记录 requestId 和模型版本。该设计让每次图片识别都能与模型配置、上传图片和巡检记录对应，便于系统复现和结果追踪。",
    ])
    add_h3_pack(doc, "3.12.5 算法接口契约", [
        "算法服务采用 FastAPI 对扩散、溯源和规划接口进行封装。扩散接口接收气体、源项、气象、地图和场景对象，返回 frames 与 cells；溯源接口接收观测读数、候选域和气象条件，返回 estimatedSource、confidenceRadius、candidates 和 trace；规划接口接收道路、出口、浓度帧和风险掩膜，返回路径、距离、耗时和阻断统计。",
        "统一 JSON 信封用于组织 code、message、data、ok、timestamp 和 requestId。前端根据统一字段判断请求状态并展示结果。requestId 贯穿前端、后端和算法服务，便于把一次操作对应到日志和接口响应。",
        "接口契约设计强调字段稳定。前端图层依赖 cells、estimatedSource、confidenceRadius、path 和 status 等字段；后端记录依赖 source、modelVersion 和 requestId 等字段；部署检查依赖健康接口和服务状态。字段稳定能降低页面、算法和数据库之间的耦合成本。",
        "接口文档和验证命令记录在 README、algorithm/README.md 与部署说明中。扩散、溯源、规划和 YOLO 服务都具备明确入口，便于开发调试、部署检查和竞赛演示。对于开发设计竞赛而言，接口契约的清晰程度直接影响软件系统的可复现性。",
    ])


def add_architecture_deepening(doc):
    heading(doc, "5.4 前端架构详细设计", 2)
    add_h3_pack(doc, "5.4.1 页面组织与路由职责", [
        "前端页面围绕登录、首页、数字园区、智慧地图、实时预警、智巡检测、厂区实时监控和人员管理展开。登录页面处理身份认证和路由进入条件，首页承担态势总览，智慧地图承担核心算法交互，数字园区承接 SuperMap iPortal 三维大屏，智巡检测处理巡检图片识别。",
        "智慧地图是系统测绘特色最集中的页面。用户在同一界面完成泄漏选点、参数设置、扩散模拟、传感器查看、源项反演和路径规划。该页面把底图、设施、道路、传感器、浓度格网、概率圆和路径折线叠加在同一空间窗口内，形成连续应急研判流程。",
        "数字园区页面以 /screen 为入口，通过 iPortal 数字大屏展示园区空间态势、监测点位和险情信息。二维智慧地图承担参数交互和算法计算，三维大屏承担宏观态势展示。两类页面之间的分工清晰，能够同时满足“算得出”和“看得懂”的展示要求。",
        "实时预警、厂区实时监控和人员管理页面补足业务管理环节。预警页面展示异常和处置状态，监控页面展示传感器目录与趋势，人员页面管理处置相关角色。算法页面与业务页面结合，使项目形成完整的软件系统。",
    ])
    add_h3_pack(doc, "5.4.2 Canvas 图层渲染结构", [
        "二维地图采用 Canvas 渲染，适合浓度格网、风险色带、路径折线和交互点位的高频绘制。底图层位于最底部，空间对象层绘制道路、设施和企业，监测层绘制传感器点位，算法层绘制浓度场、估计源点、概率圆和疏散路径，交互层响应鼠标选点和图层控制。",
        "底图由天地图 WMTS 代理能力和固定 DOM/DEM 影像共同组成。天地图影像与中文注记用于在线地图底图能力，real-park-dom.jpg 用于固定场景窗口的连续底图展示。前端通过 useSmartMapBaseCanvas 与 tiandituTile 工具组织瓦片绘制和固定影像绘制，保证智慧地图在竞赛演示中具备稳定的视觉底座。",
        "设施、道路和传感器图层来自 /api/scene/* 接口。设施和企业多边形体现园区空间对象，道路折线支撑 D* Lite 路网构建，传感器点位支撑监测采样和溯源观测。图层结构与算法输入保持一致，使页面展示和算法计算使用同一套场景数据。",
        "算法图层根据接口返回结果动态绘制。扩散 cells 被绘制为热力格网，estimatedSource 与 confidenceRadius 被绘制为源点和概率圆，D* Lite path 被绘制为路径折线。图层顺序保证底图、空间对象、风险场和路径之间层次清晰，便于用户理解风险区域对疏散路线的影响。",
    ])
    add_h3_pack(doc, "5.4.3 状态管理与交互数据", [
        "Pinia 用于管理登录状态、用户信息和页面交互状态。登录成功后，JWT 进入前端状态与请求头配置，路由守卫控制页面访问。智慧地图中的气体参数、风场参数、图层开关和算法结果由页面状态组织，便于用户连续操作。",
        "ECharts 用于首页统计、趋势曲线和监测数据展示。传感器读数以时间序列方式进入图表，预警记录以列表和统计卡片方式展示。图表承担业务态势表达，Canvas 承担空间态势表达，两者共同构成前端可视化体系。",
        "交互流程围绕“选择对象、设置参数、调用接口、渲染结果”展开。用户在地图中点击泄漏点后，前端把点位坐标写入 sourceMapPoint，再结合表单参数调用扩散接口。扩散结果返回后，页面自动更新浓度格网，并允许继续触发溯源和规划。",
        "这种交互设计使竞赛演示具备连贯性。展示流程可以从一个泄漏点开始，依次呈现浓度扩散、监测采样、源项反演、避险路径和三维态势展示，形成连续的应急研判链路。",
    ])
    heading(doc, "5.5 后端与数据库架构详细设计", 2)
    add_h3_pack(doc, "5.5.1 Spring Boot 业务编排", [
        "Spring Boot 后端位于前端页面、MySQL 数据库和 Python 算法服务之间，承担认证、业务对象、场景数据、巡检记录、传感器读数和算法调用封装。控制层负责请求入口，服务层负责业务规则，Mapper 层负责数据库访问，算法客户端负责调用 FastAPI 或 YOLO 服务。",
        "认证流程采用 JWT。用户登录后，后端生成令牌，前端在业务请求中携带令牌访问接口。人员信息、管理员信息、巡检记录和预警记录均由后端统一管理，数据库访问通过服务层和 Mapper 层完成。",
        "场景数据服务把 OSM/Overpass 输出的设施、企业、道路和传感器数据整理为接口。/api/scene/facilities、/api/scene/enterprises、/api/scene/sensors 和 /api/scene/meta 为前端地图和算法参数提供统一来源。",
        "算法调用封装把前端请求转换为算法服务需要的 JSON 结构，并把算法返回结果继续传递给前端。该设计让前端关注交互和展示，后端关注鉴权、记录和服务编排，算法服务关注计算本身。",
    ])
    add_h3_pack(doc, "5.5.2 MyBatis 与核心数据表", [
        "MyBatis 将业务对象映射到 MySQL 表。sensor 表维护监测点位资产，sensor_reading 表维护读数时间序列，inspect_record 表维护巡检图片识别记录，environment_reading 表维护环境观测数据，用户与员工表维护登录身份和处置人员信息。",
        "sensor 表中的 id、x、y、installation_height、effective_range、detection_range、priority 和 risk 支撑地图展示、点位筛选和风险表达。sensor_reading 中的 scenario_id、sensor_id、gas_type、concentration、unit、sampled_at、source 和 quality_status 记录读数来源、质量状态和浓度值。",
        "inspect_record 保存巡检图片识别结果，包括 create_time、person_count、location、status、source、image_base64 和 analysis_time。该表把上传图片、YOLO 推理结果和业务状态连接起来，使图片识别结果能够作为巡检记录保存。",
        "业务系统已部署于阿里云服务器 Docker 环境，网页端通过 https://cehui2026.lab6119.xyz 对外提供访问入口，移动端 H5 通过 https://phone.lab6119.xyz 对外提供访问入口。系统已完成 ICP 备案（赣 ICP 备 2026014561 号）和公安机关互联网信息服务备案（赣公网安备36032202000112号）。Nginx 统一承接浏览器请求，Spring Boot 后端通过 MyBatis 访问 MySQL，数据库随容器化服务长期运行。",
    ])
    table(doc, ["表名", "关键字段", "系统作用"], [
        ["user", "id、username、password、role、create_time", "登录身份、角色权限和系统访问控制"],
        ["employee", "name、department、employee_no、status、job_desc", "人员信息管理和应急处置责任对象"],
        ["gas", "id、name、detection_range、installation_height、effective_range、risk", "气体类型、检测范围、安装高度和风险参数配置"],
        ["sensor", "id、x、y、installation_height、effective_range、detection_range、priority、risk", "固定监测点位资产和地图展示基础"],
        ["sensor_layout / sensor_layout_detail", "layout_name、sensor_count、coverage_rate、sensor_id、x、y", "传感器布点方案及方案内点位明细"],
        ["simulation_scenario", "scenario_code、gas_type、leak_x、leak_y、emission_rate、wind_speed、wind_direction", "泄漏仿真场景、源项和气象参数记录"],
        ["sensor_reading", "scenario_id、sensor_id、gas_type、concentration、sampled_at、source、quality_status", "传感器连续采样读数和来源质量标注"],
        ["environment_reading", "source、wind_speed、wind_direction、temperature、humidity、pressure、observed_at", "风速、风向、温湿压等环境观测数据"],
        ["warning_history", "car_id、area_name、x、y、gas_type、gas_value、warning_time、source", "预警历史、异常区域和气体浓度记录"],
        ["inspect_record", "create_time、person_count、location、status、source、image_base64、analysis_time", "YOLO 巡检图片识别结果和算法耗时记录"],
        ["monitor_point", "name、area_name、source_type、sensor_id、camera_url、x、y、quality_status", "监测点目录、视频源绑定和点位质量状态"],
        ["patrol_car / emergency_plan", "car_id、warning、gas_type、source；name、type、description、level", "巡检小车状态与应急预案模板"],
    ], caption="表6 服务器数据库重要表设计")
    add_h3_pack(doc, "5.5.3 统一响应与服务追踪", [
        "系统接口使用统一 JSON 信封组织响应，字段包括 code、message、data、ok、timestamp 和 requestId。业务后端、算法服务和 YOLO 服务均围绕统一响应结构设计，便于前端按同一逻辑处理状态、数据和提示信息。",
        "requestId 是跨服务追踪的关键字段。一次扩散、溯源、规划或图片检测请求从前端发起后，后端和算法服务都可以在响应或日志中保留 requestId。该字段让页面展示、服务日志和数据库记录能够相互对应。",
        "统一响应结构还提升了演示稳定性。前端可以根据 ok 字段判断请求状态，根据 data 字段读取业务结果，根据 message 字段展示提示，根据 timestamp 字段记录响应时间。不同接口使用同一结构，减少了页面条件判断。",
        "对于开发设计竞赛，统一响应与追踪设计能体现软件工程完整性。它说明系统不仅有算法，还具备接口规范、状态管理、日志追踪和部署检查能力。",
    ])
    heading(doc, "5.6 算法服务与部署架构详细设计", 2)
    add_h3_pack(doc, "5.6.1 FastAPI 算法服务", [
        "FastAPI 算法服务以 algorithm/api_server.py 为入口，统一承载扩散模拟、粗搜索、解析反演、粒子滤波和 D* Lite 规划等接口。服务以 HTTP JSON 方式对外提供能力，便于 Spring Boot 后端和前端开发环境调用。",
        "扩散、溯源和规划接口虽然属于不同算法，但都围绕地图对象和空间点位组织输入输出。扩散接口返回浓度场，溯源接口返回估计源点，规划接口返回疏散路径。三类结果都具备空间含义，能够直接进入前端图层。",
        "算法服务把 Python 数值计算与 Java 业务系统解耦。NumPy、SciPy、PyTorch 和 Ultralytics 等算法依赖集中在 Python 服务中，Spring Boot 保持业务接口、数据库和权限管理职责。",
        "健康检查接口用于运行状态确认。部署检查时可以分别确认后端、算法服务、YOLO 服务和数据库状态，避免多服务系统在演示中出现链路不清的情况。",
    ])
    add_h3_pack(doc, "5.6.2 Docker Compose 与 Nginx", [
        "部署采用 Docker Compose 编排 nginx、backend、algorithm、yolo 和 mysql 服务。Nginx 提供前端静态资源和反向代理，backend 运行 Spring Boot 业务服务，algorithm 运行 FastAPI 算法服务，yolo 运行图片检测服务，mysql 保存业务数据。",
        "Nginx 将 /api/ 转发到 backend:8081，将 /algorithm-api/ 转发到 algorithm:8000，并向算法服务传递 X-API-Key。前端只访问统一入口，内部服务之间通过容器网络通信。该结构便于本地开发、服务器部署和演示环境保持一致。",
        "环境变量用于注入数据库密码、JWT_SECRET、ALGORITHM_API_KEY、YOLO_MODEL_PATH 和天地图代理 token。密钥通过部署环境管理，前端 bundle 与服务端 token 隔离。部署说明围绕环境变量、启动顺序、健康检查和代理路径组织。",
        "容器化部署的价值在于降低复现成本。评审或开发人员只需要按部署说明准备环境变量和模型权重路径，即可按同一服务拓扑启动系统。部署拓扑图展示了浏览器、Nginx、后端、算法服务、YOLO 和 MySQL 之间的调用关系。",
    ])
    add_h3_pack(doc, "5.6.3 SuperMap iPortal 三维态势入口", [
        "SuperMap iPortal 数字大屏承担三维态势入口任务。/screen 页面进入后，用户可以查看园区三维场景、监测点位和险情态势。该页面适合做宏观展示，与智慧地图中的算法交互形成分工。",
        "三维大屏的价值在于把园区空间环境、监测点位和业务态势集中呈现。二维智慧地图负责参数设置、扩散模拟、溯源计算和路径规划，三维大屏负责面向展示场景的空间态势表达。",
        "系统通过统一坐标基准和场景数据接口维护二维页面与三维大屏的关联。传感器点位、设施对象、告警对象和业务状态都围绕 CGCS2000、Web 墨卡托和场景数据接口组织。",
        "该设计符合国产 GIS 平台应用方向。项目没有把三维页面写成单独装饰页面，而是将其纳入空间态势展示链路，与前端、后端、算法服务和数据库共同构成完整平台。",
    ])


def add_implementation_deepening(doc):
    heading(doc, "6.11 智慧地图实现深化", 2)
    add_h3_pack(doc, "6.11.1 泄漏选点与参数提交", [
        "智慧地图的核心操作从泄漏选点开始。用户在地图上选择源点后，前端记录 sourceMapPoint，并与气体类型、源强、释放时间、风速、风向、稳定度和帧数一起组成扩散请求。该请求同时携带地图参数、设施、道路和传感器对象。",
        "参数提交后，前端调用 /algorithm-api/api/diffusion/simulate。算法服务根据输入生成 frames 与 cells，前端根据返回结果更新浓度格网和风险色带。用户能够在同一地图窗口中看到从源点释放到扩散覆盖的完整过程。",
        "该流程体现测绘空间选点与数值模型的结合。泄漏源点以地图场景空间对象进入模型，扩散结果以可叠加的空间风险场返回，并与道路、企业、设施和传感器共同显示。",
        "前端对参数和结果进行统一管理，使用户可以在扩散完成后继续触发源项反演和路径规划。整个操作链路从选点开始，以地图风险和疏散路线结束，符合化工园区应急处置的实际研判顺序。",
    ])
    add_h3_pack(doc, "6.11.2 扩散可视化与传感器联动", [
        "扩散结果的可视化依赖 cells 数组。每个 cell 对应一个空间单元，concentration 决定颜色强弱，level 决定风险分类，size 决定格网显示范围。Canvas 绘制时先展示底图和空间对象，再叠加浓度格网，使风险场与园区地物同步呈现。",
        "传感器点位在扩散过程中承担观测角色。系统可以根据扩散末帧在点位位置采样，形成模拟读数并写入 sensor_reading。读数进入实时预警和趋势展示后，用户可以从点位状态看到扩散风险对监测网络的影响。",
        "传感器读数也能进入源项反演。溯源模块将观测读数、风场参数和候选域作为输入，输出估计源点和概率圆。传感器因此成为连接扩散模拟和源项定位的观测节点。",
        "该联动方式强化了系统的测绘特点。底图、设施、道路、传感器、浓度场和路径都在同一空间框架下表达，算法结果以可叠加、可分析的空间对象进入业务流程。",
    ])
    add_h3_pack(doc, "6.11.3 源项反演与路径规划连续操作", [
        "扩散结果生成后，用户可以触发粗搜索、解析反演或粒子滤波。粗搜索用于快速定位候选源区，解析反演和集合卡尔曼方法用于更新估计源点，粒子滤波用于表达后验概率。前端将反演结果绘制为估计点和概率圆。",
        "反演完成后，用户可以继续触发 D* Lite 规划。规划请求包含道路、出口、起点、浓度帧和风险掩膜。算法服务根据风险区域生成阻断节点和阻断边，并在道路图上搜索避险路径。",
        "路径返回后，前端同时展示路线、风险区域、起点和推荐出口。用户可以直观看到路线绕开浓度较高区域的过程，也可以从 blockedNodeCount 和 blockedEdgeCount 理解风险场对道路网络的影响。",
        "连续操作链路把扩散、溯源和规划串成一个应急处置流程。它回答了三个关键问题：泄漏影响范围如何扩展、泄漏源可能位于何处、人员应当沿哪条路线撤离。",
    ])
    heading(doc, "6.12 业务页面实现深化", 2)
    add_h3_pack(doc, "6.12.1 首页与预警页面", [
        "首页承担平台入口和总体态势展示。页面展示监测点数量、近期告警、系统状态和地图入口，使用户进入系统后能够快速理解当前业务状态。首页与智慧地图、三维数字园区、智巡检测和实时预警页面形成导航关系。",
        "实时预警页面围绕异常记录、点位状态和处置进度组织。传感器读数进入预警列表后，用户可以查看气体类型、点位名称、读数变化和处置状态。该页面把算法或监测结果转化为业务事件。",
        "预警页面与智慧地图之间具有关联价值。地图展示风险空间范围，预警页面展示事件列表和处置状态。两类视图分别服务于空间研判和业务管理，使系统在演示中既有空间分析，也有业务闭环。",
        "首页和预警页面的存在，使项目从算法演示扩展为应急辅助平台。用户可以从总体态势进入具体场景，再回到业务记录查看处置进展。",
    ])
    add_h3_pack(doc, "6.12.2 智巡检测页面", [
        "智巡检测页面面向巡检图片上传和人员目标检测。用户上传 JPEG 或 PNG 图片后，前端将图片提交给后端，后端转发给 YOLO 服务，YOLO 服务返回标注图片和目标列表。页面展示人员数量、检测框、置信度和模型版本。",
        "该页面把视觉识别纳入应急平台。危险气体泄漏场景中，现场人员位置和巡检图片信息有助于辅助判断处置状态。YOLO 模块面向巡检图片人员检测，能够补充固定传感器之外的现场感知信息。",
        "识别结果进入 inspect_record 后，图片、目标框、模型版本和 requestId 形成业务记录。该记录可以与巡检人员、时间、点位或异常事件建立关联，使图片识别结果具有可管理性。",
        "智巡检测页面的实现体现了多源感知思想。气体读数、地图对象、气象参数和巡检图片分别代表不同数据来源，系统通过统一界面和统一记录方式把它们纳入应急处置流程。",
    ])
    add_h3_pack(doc, "6.12.3 厂区实时监控与人员管理", [
        "厂区实时监控页面围绕传感器点位展开，展示点位目录、气体类型、当前读数、状态和趋势。用户可以通过目录查看不同监测点，也可以结合地图位置理解点位与设施、道路和风险场之间的关系。",
        "人员管理页面维护管理员、员工或角色信息。危险气体泄漏应急不仅需要算法计算，还需要明确处置对象和责任人员。人员信息管理使平台具备业务组织能力。",
        "监控页面和人员页面共同支撑应急业务闭环。监控页面提供风险状态，人员页面提供组织对象，预警页面提供事件记录，智慧地图提供空间研判。四类页面协同后，系统能够覆盖从监测到处置的主要流程。",
        "这些业务页面服务于可运行软件系统，体现前端页面、后端接口、数据库记录和算法服务之间的完整协同关系。",
    ])
    heading(doc, "6.13 部署与验证实现深化", 2)
    add_h3_pack(doc, "6.13.1 启动链路与服务检查", [
        "系统启动链路包括 MySQL、FastAPI 算法服务、YOLO 服务、Spring Boot 后端、Nginx 和 Vue 前端。Docker Compose 将这些服务组织在同一部署拓扑中，Nginx 负责静态资源和反向代理，后端负责业务接口，算法服务负责计算。",
        "服务检查围绕端口、健康接口、代理路径和环境变量展开。后端运行在 8081，算法服务运行在 8000，YOLO 服务运行在 8001，MySQL 运行在 3306，Nginx 提供统一入口。健康检查和 requestId 便于定位一次请求经过的服务链路。",
        "部署文件记录了服务之间的网络关系。前端通过 /api/ 访问后端，通过 /algorithm-api/ 访问算法服务；后端通过内部 URL 调用 YOLO 服务；MySQL 通过容器网络提供数据库能力。该结构与部署拓扑图保持一致。",
        "系统通过 https://cehui2026.lab6119.xyz 提供网页端访问入口，通过 https://phone.lab6119.xyz 提供移动端 H5 访问入口，已完成 ICP 备案（赣 ICP 备 2026014561 号）和公安机关互联网信息服务备案（赣公网安备36032202000112号）。备案信息使平台具备面向公众的访问条件，用户可通过域名直接访问页面、业务接口和移动端管理界面，无需依赖本地环境。",
        "启动链路的清晰性是开发设计竞赛的重要指标。它说明项目可以从代码、配置和容器编排中复现运行，并支撑现场演示和交付检查。",
    ])
    add_h3_pack(doc, "6.13.2 验证矩阵与指标记录", [
        "验证矩阵按数据性质组织。Prairie Grass、D6589 和 BTEX 属于公开实验或示踪数据，主要用于评价扩散和溯源模型表现；构造路网、浓度场回归和接口契约属于工程验证，主要用于确认程序逻辑和服务结构。",
        "Prairie Grass 的 Sy 指标用于记录横风向扩散宽度表现，D6589 的 FAC2=0.30 用于记录浓度形状匹配情况，BTEX 的源点误差用于记录真实示踪数据下的溯源表现。不同指标对应不同评价对象，报告按数据集和指标分别呈现。",
        "D* Lite 的工程回归覆盖离路入口投影、风险区域剔除、路径重建、阻断状态和推荐出口。YOLO 的接口验证覆盖图片类型、person 类检测、标注图返回、模型版本字段和巡检记录写入。",
        "前端运行检查覆盖智慧地图、三维数字园区和图片检测页面。该类检查用于确认主要业务链路能够连贯执行，与公开实验指标和工程回归形成互补。",
    ])


def build_doc():
    global in_body
    figs = make_figures()
    fig_by_name = {p.name: p for p in figs}
    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Cm(21)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(2.54)
    sec.bottom_margin = Cm(2.54)
    sec.left_margin = Cm(3.0)
    sec.right_margin = Cm(2.7)
    for name in ["Normal", "Heading 1", "Heading 2", "Heading 3"]:
        s = doc.styles[name]
        s.font.name = "Times New Roman"
        s.font.size = Pt(12)
        s.font.color.rgb = RGBColor(0, 0, 0)
        s._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体" if name == "Normal" else "黑体")

    para(doc, "项目技术报告", align=WD_ALIGN_PARAGRAPH.CENTER, indent=False, east="黑体", size=22, bold=True)
    para(doc, FACTS["project"], align=WD_ALIGN_PARAGRAPH.CENTER, indent=False, east="黑体", size=16, bold=True)
    para(doc, FACTS["event"], align=WD_ALIGN_PARAGRAPH.CENTER, indent=False, size=13)
    para(doc, f"日期：{date.today().isoformat()}", align=WD_ALIGN_PARAGRAPH.CENTER, indent=False)
    para(doc, FACTS["domain"], align=WD_ALIGN_PARAGRAPH.CENTER, indent=False, size=11)
    para(doc, FACTS["icp"], align=WD_ALIGN_PARAGRAPH.CENTER, indent=False, size=10)
    para(doc, FACTS["police"], align=WD_ALIGN_PARAGRAPH.CENTER, indent=False, size=10)
    doc.add_page_break()
    para(doc, "目录", align=WD_ALIGN_PARAGRAPH.CENTER, indent=False, east="黑体", size=16, bold=True)
    toc = doc.add_paragraph()
    add_field(toc, r'TOC \o "1-3" \h \z \u')
    doc.add_page_break()

    in_body = True
    heading(doc, "摘要", 1)
    para(doc, f"“{FACTS['project']}”面向化工园区危险气体泄漏的监测预警、扩散研判、源项定位和疏散决策需求，构建集空间数据组织、风险推演、路径规划、巡检识别和数字孪生展示于一体的应急辅助平台。系统以 {FACTS['crs']} 组织经纬度数据，以 {FACTS['projection']} 建立 Web 地图显示、算法格网和二维图层之间的统一空间关系，场景锚点为 {FACTS['origin']}，地图窗口为 {FACTS['window']}。")
    para(doc, f"数据层面，系统由天地图影像与中文注记 WMTS 代理、本地 DOM/DEM 影像底图、OSM/Overpass 公开地理要素、GB/T 50493-2019 规则监测点位、和风天气环境数据和公开实验数据共同支撑。{FACTS['osm']}，{FACTS['sensors']}。多源数据按照底图、空间对象、监测采样、气象环境和算法验证分层组织，为泄漏场景构建、算法联调和态势展示提供连续输入。")
    para(doc, "算法层面，扩散模块采用高斯烟羽—烟团物理基准、PINN 代理与条件化平流—扩散方程混合锚点的组合方法；溯源模块采用粗搜索、集合卡尔曼反演和改进粒子滤波；路径规划采用 D* Lite 对动态风险区域进行增量重规划；巡检识别模块采用 YOLO11m 对 JPEG/PNG 巡检图片中的人员目标进行检测。系统通过 FastAPI 封装算法能力，通过 Spring Boot 与 MySQL 组织业务数据，通过 Vue3、Canvas 和 SuperMap iPortal 三维数字大屏呈现园区态势。")
    fig(doc, fig_by_name["fig1_emergency_workflow.png"], "图1 危险气体泄漏应急业务流程。")
    table(doc, ["维度", "本项目实现", "成果说明"], [
        ["空间基准", "CGCS2000、Web 墨卡托、算法格网", "统一测绘坐标框架"],
        ["地图数据", "天地图代理、本地底图、OSM/Overpass 要素", "公开地图数据覆盖区域"],
        ["算法服务", "FastAPI 扩散、溯源、规划接口", "实时算法服务"],
        ["图像识别", "YOLO11m JPEG/PNG 人员检测", "巡检图片检测模块"],
        ["部署", "Docker Compose、Nginx、MySQL8", "容器化部署方案"],
    ], caption="表1 项目核心成果概览")

    heading(doc, "一、项目概述", 1)
    add_para_pack(doc, "1.1 项目名称", [
        f"“{FACTS['project']}”围绕化工园区危险气体泄漏场景展开，将空间定位、浓度扩散、源项反演、路径规划、图像识别和三维态势展示组织为一套应急辅助平台。名称中的“智孪”对应数字孪生和智能算法，“安澜”对应风险控制与疏散决策。",
        "项目建设内容包括测绘空间基准建立、公开空间数据组织、危险气体扩散与溯源、动态疏散路径规划、巡检图片识别、业务数据管理和部署运行保障。各模块围绕“发现风险、研判风险、定位源点、规划路线、展示态势”的处置链路展开，形成从空间数据到应急决策的闭环。",
    ])
    heading(doc, "1.2 项目背景概述", 2)
    add_h3_pack(doc, "1.2.1 国家政策背景", [
        "危险化学品安全生产、应急管理能力现代化和数字基础设施建设，是本项目选题的直接政策背景。《中华人民共和国安全生产法》要求生产经营单位建立健全安全风险分级管控和隐患排查治理机制，对事故预防、风险监测和应急处置提出了制度要求。《“十四五”国家应急体系规划》强调提升风险监测预警、应急指挥、救援处置和基层应急能力，要求利用数字化、网络化、智能化手段增强重大风险防控能力。化工园区危险气体泄漏具有突发性、扩散性和连锁风险，正属于应急体系建设中需要被快速感知、快速研判、快速处置的典型场景。",
        "数字中国和数字经济相关规划为安全治理提供了技术方向。《“十四五”数字经济发展规划》提出推进产业数字化转型和公共服务数字化，数字中国建设部署强调以数据资源和数字技术支撑治理能力提升。测绘地理信息是数字化治理的重要空间底座，坐标基准、空间数据、遥感影像、三维地理场景、地理信息服务和空间分析模型共同构成“看得见、算得准、调得动”的治理基础。对化工园区而言，安全生产需要把设备、道路、监测点、气象条件、风险范围和人员疏散路径放入统一空间框架中综合分析。",
        "自然资源和应急管理领域近年均强调时空数据、空间底座和应急专题应用的融合。新型基础测绘和应急管理信息化建设的共同方向，是把现实空间对象转化为可计算、可查询、可叠加、可推演的数字空间对象。本项目以公开地图数据覆盖区域作为开发场景，围绕化工园区危险气体泄漏这一具体任务，组织测绘空间基准、公开空间对象、算法服务和可视化表达之间的衔接方法。",
    ])
    add_h3_pack(doc, "1.2.2 国内外发展现状", [
        "国外危险气体泄漏应急研究起步较早，形成了从经验模型、物理模型到数值仿真的多层次技术体系。高斯烟羽和烟团模型常用于快速估算污染物下风向扩散范围，优点是计算量小、参数结构清晰，适合应急初判；CALPUFF、FLACS 等模型可以考虑更复杂的气象、地形和障碍条件；CFD 方法能够表达建筑物周边绕流、局地湍流和复杂边界影响，但建模、网格生成和计算成本较高。近年来，物理信息神经网络、代理模型和数据同化方法被用于提升重复仿真效率，使“快速推演+在线服务”成为危险气体事故辅助决策的重要方向。",
        "源项反演和传感器网络研究主要解决“泄漏源在哪里、源强多大、何时开始释放”的问题。国际研究中常见方法包括网格搜索、贝叶斯反演、集合卡尔曼反演、粒子滤波和智能优化算法。不同方法的侧重点并不相同：网格搜索便于给出候选区域，集合卡尔曼反演适合利用集合协方差更新状态估计，粒子滤波可以用带权样本表达后验不确定性。实际应急处置中，源项反演结果通常同时包含坐标估计、不确定范围和可信区域，这与本项目在二维界面和三维大屏中显示估计源点与概率圆的设计思路一致。",
        "路径规划方面，国外机器人和应急疏散领域长期使用 Dijkstra、A*、LPA*、D* Lite 等图搜索算法。静态最短路适合路网和风险不变化的场景，但危险气体泄漏会导致不同时间、不同位置的通行风险持续变化。D* Lite 的价值在于环境代价变化后复用已有搜索结果并进行增量重规划，适合把浓度场高风险单元转化为阻断节点、阻断边或代价增量后重新计算撤离路线。本项目选择 D* Lite，是因为它能把扩散模拟的空间结果直接转化为路径规划约束。",
        "国内化工园区安全治理正从单点监管向园区级综合风险管控转变。安全生产、消防救援、生态环境、自然资源和园区管理部门均在推进监测预警、视频感知、电子地图、风险分区和应急联动。与此同时，国产 GIS、WebGIS、三维可视化、物联网平台和算法服务框架已经具备工程落地条件。现有系统中较成熟的是数据展示和业务台账，较薄弱的是把统一坐标基准、扩散模型、源项反演、动态路网规划和三维态势表达组织成连续闭环。本项目的价值正在于补足这一跨学科链路。",
    ])
    add_h3_pack(doc, "1.2.3 技术发展现状", [
        "在测绘地理信息技术层面，统一坐标基准和地图投影是多源数据叠加的前提。CGCS2000 是我国法定大地坐标系，Web 墨卡托是 Web 地图服务中广泛使用的投影表达。化工园区应急平台需要同时处理经纬度、道路网络、传感器点位、浓度格网和三维展示对象，统一坐标关系能够保证扩散结果、路径结果和三维态势展示在同一空间框架内叠加。",
        "在空间数据层面，项目数据分为公共地图底图、公开地理要素、系统监测采样、气象环境数据和算法验证数据。天地图影像与中文注记通过 WMTS 代理提供底图能力，本地 DOM/DEM 影像承担固定场景底图，OSM/Overpass 提供设施、企业、道路和区块等空间对象，传感器点位和算法结果围绕统一坐标框架组织。",
        "在算法服务层面，危险气体应急应用正在从单模型计算走向多模型协同。扩散模型负责把源项和气象条件转化为浓度场，溯源模型负责利用传感器观测反推可能泄漏源，路径规划模型负责根据浓度风险和道路网络计算撤离路线，图像识别模型负责从巡检图片中提取现场人员或目标信息。单个模型的准确性固然重要，但应急系统更需要模型之间的数据结构和坐标规则一致。本项目通过 FastAPI 封装扩散、溯源和规划接口，通过 Spring Boot 组织业务接口，通过 Vue3 前端把模型结果叠加到同一地图场景中。",
        "在三维表达层面，SuperMap iPortal 数字大屏承担园区空间态势展示任务，用于集中呈现园区三维场景、监测点位、巡检对象和险情信息。二维智慧地图负责泄漏选点、扩散推演、源项反演和路径规划等高频操作，三维大屏负责综合态势展示，两类页面共同构成“二维研判、三维展示”的业务组织。",
    ])
    add_h3_pack(doc, "1.2.4 现存问题", [
        "第一，化工园区危险源密集、装置类型复杂、道路和建筑遮挡明显，泄漏事故一旦发生，气体会在风向、地物和障碍物共同作用下快速扩散。传统台账或视频系统侧重设备记录和画面查看，对源点、风场、浓度范围、道路通行条件和人员撤离方向的综合表达不足，事故研判容易停留在告警点查看层面，缺少面向风险场的连续判断。",
        "第二，园区监测报警多以固定点位阈值为核心。传感器超限可以提示某个位置异常，但对泄漏源可能位置、扩散云团影响道路、下风向潜在风险点等问题支撑不足。稀疏点位、噪声读数和气象波动会放大源项反演的不确定性，单点报警很难支撑面向全园区的连续态势判断。",
        "第三，应急疏散往往依赖预案路线或静态最短路。危险气体泄漏具有明显的时空变化特征，同一条道路在事故早期可能可通行，随着浓度场扩展可能变为高风险区域。路径规划需要同步读取浓度场、风险掩膜和道路阻断状态，才能在动态风险场下持续给出符合应急处置需求的撤离路线。",
        "第四，算法系统落地时存在输入输出割裂。扩散模型、溯源模型、路径规划模型和巡检识别模型常被做成独立模块，结果停留在曲线、图片或孤立表格中，缺少可被前端地图直接叠加的空间结构。化工园区应急平台需要把浓度单元、估计源点、不确定范围、阻断道路、撤离路径和巡检图片识别结果转换为统一坐标下的可视化对象，才能形成可执行的处置链路。",
    ])
    add_h3_pack(doc, "1.2.5 项目目标", [
        f"项目目标是在 {FACTS['window']} 的公开地图数据窗口内，建设化工园区危险气体泄漏应急决策平台。系统以 {FACTS['crs']} 和 {FACTS['projection']} 为基础，以 {FACTS['origin']} 作为场景锚点组织二维和三维空间对象，使底图、道路、设施、传感器、浓度格网、泄漏源估计点和路径结果能够在同一空间框架中叠加。",
        f"数据目标是建立清晰的数据来源体系。系统由天地图 WMTS 代理、本地 DOM/DEM 影像、{FACTS['osm']}、{FACTS['sensors']}、气象环境数据和公开实验数据共同支撑。底图、空间对象、监测采样、气象环境和算法验证数据分层管理，保证数据进入系统后的组织方式清晰。",
        "算法目标是形成从泄漏场景输入到应急处置输出的连续计算链。扩散模块根据气体、源项和环境参数生成浓度场；溯源模块根据传感器观测输出估计源点和不确定范围；路径规划模块把高风险浓度单元转化为路网约束，使用 D* Lite 生成避险路径；YOLO 模块处理 JPEG/PNG 巡检图片中的人员目标。各模块通过 FastAPI 或后端接口提供给前端调用。",
        "工程建设围绕多服务协同展开。前端采用 Vue3、TypeScript、Vite、Element Plus、Pinia、ECharts 和 Canvas，后端采用 Spring Boot、MyBatis 和 MySQL，算法采用 FastAPI、NumPy、SciPy、PyTorch 和 Ultralytics YOLO，部署采用 Docker Compose 与 Nginx。各服务通过统一接口协同运行，使页面交互、业务数据和算法结果保持一致。",
    ])
    add_h3_pack(doc, "1.2.6 研究意义", [
        "从测绘方法看，系统把坐标基准建立、公开地图数据处理、空间对象建模、浓度场格网表达、源项空间反演、道路网络分析和三维态势展示放入同一技术链路。测绘地理信息在系统中承担空间定位、数据叠加、风险推演和路径分析的基础支撑作用。",
        "从工程实现看，系统把公开空间对象、底图影像、仿真监测链路和公开实验验证数据组织为完整开发流程，使算法、接口、页面、数据库和部署脚本之间形成可复现的工程闭环。",
        "从应急应用看，危险气体泄漏处置需要把源点、风向、浓度、道路、出口、人员和图像信息放在同一空间语境中理解。系统将扩散、溯源、路径规划和巡检识别结果汇入统一界面，有助于把“传感器超限”进一步转化为“风险范围、可能源点和撤离路径”的综合态势。",
        "从学科融合看，系统把 CGCS2000、Web 墨卡托、公开地图数据、传感器布点、D* Lite 路网规划、二维地图、三维数字大屏和容器化部署纳入同一技术体系，强调空间基准、数据来源、算法输入输出和系统运行之间的完整关系。",
    ])
    add_h3_pack(doc, "1.2.7 解决方案", [
        "针对园区风险场连续表达不足的问题，系统以 CGCS2000 经纬度和 Web 墨卡托建立统一空间底座，将底图、道路、设施、企业、传感器和算法格网放入同一坐标框架。前端二维 Canvas 高频绘制浓度格网、路径折线和监测点位，SuperMap iPortal 三维数字大屏展示园区三维态势，使风险从点状报警扩展为空间化应急场景。",
        "针对泄漏源快速定位需求，系统把传感器观测、气象参数和扩散模拟结果输入溯源模型，通过粗搜索、集合卡尔曼反演和粒子滤波逐步收敛到可能源区。输出结果包括估计源点和 confidenceRadius 等不确定性表达，前端以估计源点和概率圆展示，便于把疑似位置转化为现场排查范围。",
        "针对疏散路线受浓度场动态影响的问题，系统把扩散末帧中的高风险单元转化为阻断节点、阻断边或风险掩膜，由 D* Lite 在道路图上进行增量搜索。污染范围作为通行约束直接参与路径计算，使路线能够随风险区变化进行重规划，并在路径受阻时返回明确状态。",
        "针对模型与业务页面割裂的问题，系统采用 Vue3 前端、Spring Boot 后端、FastAPI 算法服务、YOLO 图片检测服务、MySQL 数据库、Docker Compose 和 Nginx 组成工程化闭环。Spring Boot 负责用户、传感器、巡检和业务接口，FastAPI 负责扩散、溯源和规划计算，YOLO 服务处理 JPEG/PNG 巡检图片，前端把各模块结果汇入同一应急处置界面。",
    ])
    add_para_pack(doc, "1.3 项目开发流程", [
        "项目开发流程分为需求梳理、数据准备、坐标基准实现、算法服务开发、前后端集成、三维场景接入、部署与验证七个阶段。需求梳理阶段明确业务目标和功能边界；数据准备阶段建立 OSM、本地底图、天地图代理、传感器布点和天气数据的来源台账；坐标基准阶段实现 Web 墨卡托正反投影；算法服务阶段实现扩散、溯源、规划和 YOLO 服务。",
        "系统集成阶段将 /api/scene/*、/algorithm-api/api/diffusion/simulate、/api/inversion/*、/api/planning/evacuation 等接口与前端页面连接。部署阶段使用 Docker Compose 管理后端、算法、YOLO 和 MySQL，使用 Nginx 提供静态资源和反向代理。验证阶段区分真实公开实验数据、构造回归数据和接口契约数据，避免混淆验证性质。",
    ])
    add_context_deepening(doc)

    heading(doc, "二、关键支撑技术", 1)
    para(doc, "本章介绍平台建设所依托的关键支撑技术，重点说明前端交互、后端服务、算法计算、数据管理、GIS 展示和部署运行之间的协同关系。各技术模块共同服务于化工园区危险气体泄漏处置中的空间基准统一、风险快速研判和应急决策表达。")
    fig(doc, fig_by_name["fig17_system_framework.png"], "图2 系统技术框架。")
    techs = [
        ("2.1 Spring Boot", [
            "Spring Boot 3.4 与 JDK21 构成系统业务后端。后端负责用户认证、场景数据、传感器、巡检记录、告警记录和算法服务调用等功能，是前端页面、MySQL 数据库和 Python 算法服务之间的业务编排层。",
            "在本项目中，Spring Boot 通过统一接口组织业务对象、权限状态和算法调用结果，扩散、溯源和 D* Lite 计算由 FastAPI 算法服务承担。这样的拆分使 Java 后端专注于业务一致性和接口封装，使 Python 算法模块可以独立测试、独立部署。"
        ]),
        ("2.2 MyBatis", [
            "MyBatis 用于组织 Java 后端与 MySQL 表之间的数据访问。sensor、sensor_reading、inspect_record、environment_reading 以及用户权限相关表通过 Mapper 和服务层提供读写能力，避免在控制层直接拼接数据库访问逻辑。",
            "数据表中的 source、modelVersion、requestId 等字段用于区分仿真读数、第三方天气、图像识别记录和算法请求结果。对化工园区应急系统而言，数据访问层不仅承担增删改查，还承担不同数据来源的结构化留痕。"
        ]),
        ("2.3 Vue Web 框架", [
            "前端采用 Vue3、TypeScript、Vite、Element Plus、Pinia、ECharts 和 Canvas。Vue3 组织页面和组件，Pinia 管理登录、页面状态和交互数据，ECharts 展示趋势统计，Canvas 绘制设施、传感器、浓度格网、路径和溯源结果。",
            "智慧地图页面承担扩散、溯源和疏散规划的主要交互。底图层由天地图影像与中文注记代理、本地 DOM/DEM 影像和场景对象图层共同组成，real-park-dom.jpg 用于固定园区窗口下的连续底图展示，设施、道路、传感器和算法结果在其上叠加显示。"
        ]),
        ("2.4 文件与对象数据管理", [
            "对象数据管理主要面向巡检图片、标注结果、地图静态资源和导出文件等非结构化数据。巡检图片通过 MultipartFile 上传到 Java 后端，经业务服务转发给 YOLO 服务处理，识别结果、目标框、模型版本和 requestId 写入 inspect_record 相关字段。",
            "地图静态资源、标注图片和导出文件按照业务类型归集，文件路径与业务记录同步保存。该设计把图片上传、算法识别、结果展示和记录追溯连成闭环，使非结构化数据能够进入应急处置业务链。"
        ]),
        ("2.5 D* Lite 动态路径规划技术", [
            "化工园区危险气体泄漏疏散需要把浓度场、阻断区域和道路可达性作为动态约束。D* Lite 动态路径规划技术将扩散模型输出的风险掩膜直接转化为路网约束，使路线能够随风险区变化进行增量重规划。",
            "algorithm/planning/dstar_lite.py 将道路图、起终点、扩散帧、blockedMask 和风险阈值作为输入，构造阻断节点和阻断边，再通过 g/rhs 代价和优先队列进行增量搜索。输出结果包含 isReachable、path、distanceMeters、blockedNodeCount 和 blockedEdgeCount 等字段，便于前端展示路线、距离、耗时和风险阻断信息。"
        ]),
        ("2.6 超图相关技术", [
            "SuperMap 是国产 GIS 软件生态，覆盖二维 WebGIS、三维 WebGL、GIS 服务发布和门户大屏等能力。本项目与超图相关的内容集中在 SuperMap iPortal 三维数字大屏接入和园区三维态势展示。",
            "系统三维展示以 SuperMap iPortal 数字大屏为主要入口，用于承载园区三维场景、监测点位和险情态势。二维智慧地图继续承担泄漏选点、扩散模拟、源项反演和路径规划等高频交互任务。"
        ]),
        ("2.6.1 SuperMap iPortal 三维数字大屏", [
            "SuperMap iPortal 用于建设和发布园区三维数字大屏，适合集中展示园区三维场景、监测点位、巡检对象、泄漏点和险情态势。本项目 /screen 页面接入 iPortal 大屏，使三维展示能够作为平台态势入口，与二维智慧地图、监测预警和算法结果形成互补。",
            "iPortal 三维大屏的定位是空间态势展示和业务集成入口。二维智慧地图承担浓度格网、路径规划和交互选点等高频操作，三维数字大屏承担园区空间环境和综合态势表达，两者通过统一坐标基准和业务接口保持关联。"
        ]),
        ("2.6.2 WebGIS 图层表达", [
            "智慧地图核心渲染由 Canvas 和前端图层管理完成，原因是浓度格网、风险掩膜、路径折线和交互选点需要高频刷新。底图、设施、企业、道路和传感器点位以统一坐标框架组织，使算法结果能够直接叠加到二维空间场景中。",
            "在三维侧，iPortal 数字大屏承担园区空间环境和综合态势展示；在二维侧，Canvas 图层承担泄漏模拟、溯源结果和疏散路径的动态表达。两类展示方式分别服务于宏观态势查看和交互式应急研判。"
        ]),
        ("2.6.3 SuperMap 三维态势表达", [
            "iPortal 数字大屏承担园区三维态势表达任务，重点呈现园区空间环境、重点监测点位、巡检对象、泄漏点和险情信息。三维页面以整体态势观察为主，与二维智慧地图中的算法操作形成分工。",
            "三维态势表达围绕统一坐标基准和业务接口组织。监测点、告警对象和处置资源通过同一空间框架进入大屏，使三维场景能够承接二维分析结果，形成从计算研判到空间展示的连续链路。"
        ]),
        ("2.7 Docker 与 Nginx", [
            "Docker Compose 编排 backend、algorithm、yolo、mysql 和 nginx 服务，降低多语言系统的启动复杂度。Spring Boot、FastAPI、YOLO、MySQL 和前端静态资源分别运行，但通过统一网络和环境变量连接。",
            "Nginx 负责前端静态资源、/api/ 后端代理、/algorithm-api/ 算法代理和 X-API-Key 传递。该部署方案把开发环境和生产环境的访问路径收敛到统一入口，便于部署验证、服务器发布和运行维护。"
        ]),
    ]
    for title, paras in techs:
        add_para_pack(doc, title, paras)
    table(doc, ["技术", "代码或配置位置", "作用"], [
        ["Spring Boot", "backend/", "业务接口、用户、传感器、巡检记录"],
        ["MyBatis/MySQL", "backend/src/main/java/**/mapper、application.yml", "业务数据访问与记录存储"],
        ["Vue3/Canvas", "frontend/src/views/smart_map/", "二维态势交互、浓度格网、路径显示"],
        ["FastAPI", "algorithm/api_server.py", "扩散、溯源、路径规划"],
        ["YOLO 服务", "algorithm/polo.py", "JPEG/PNG 图片人员检测"],
        ["SuperMap iPortal", "views/screen/index.vue、frontend README", "三维数字大屏接入"],
        ["三维大屏", "views/screen/index.vue", "SuperMap iPortal 态势展示"],
        ["WebGIS 图层", "Canvas 图层、场景数据接口", "二维动态态势表达"],
        ["Nginx", "deploy/nginx/default.conf", "前端与接口代理"],
    ], caption="表2 关键支撑技术与源码位置")
    add_supporting_technology_deepening(doc)

    heading(doc, "三、核心技术的设计与实现", 1)
    fig(doc, fig_by_name["fig2_osm_coverage.png"], "图3 公开地图数据覆盖区域示意图。")
    fig(doc, fig_by_name["fig3_multisource_flow.png"], "图4 多源空间数据接入流程。")
    fig(doc, fig_by_name["fig4_coordinate_chain.png"], "图5 坐标与服务链路。")
    add_algorithm_unit(
        doc,
        "3.1 基于 CGCS2000 与 Web 墨卡托的坐标基准算法",
        [
            f"系统以 {FACTS['crs']} 作为经纬度数据表达基准，以 {FACTS['projection']} 建立 Web 地图显示、算法格网和二维图层之间的转换关系。coordinate.js 中定义 originLongitude=118.776725、originLatitude=32.274449、baseAltitude=18 和 EARTH_RADIUS=6378137，用于统一场景锚点与地图尺度。",
            "道路、设施、企业、传感器、浓度单元和路径点均在同一空间框架内表达。该设计使前端 Canvas 图层、SuperMap iPortal 三维大屏和 FastAPI 算法服务能够围绕同一套坐标规则交换数据。",
        ],
        [
            "算法流程为：获取经纬度空间对象→投影到 Web 墨卡托平面→按照地图窗口与网格尺度形成算法格网→生成 Canvas 图层和三维态势对象→输出浓度、源点和路径结果。",
            "坐标链路为：CGCS2000 经纬度→Web 墨卡托平面→算法格网→Canvas 图层或三维态势对象。该链路贯穿场景数据接口、扩散服务、溯源服务和路径规划服务。",
        ],
        [
            "Web 墨卡托公式使用椭球长半轴 6378137m，适合 WebGIS 瓦片体系和小范围平面计算。项目地图窗口尺度约 1.6km×0.95km，能够满足前端绘制、网格离散和路径计算的统一表达。",
            "测绘工程量文档记录原点往返闭合误差为 1.9e-9m，说明坐标换算链路具有稳定的数值闭合性。统一空间基准也降低了底图、设施、监测点位和算法结果叠加时的错位风险。",
        ],
        [
            "评估内容包括原点往返闭合误差、100m/1000m/5000m 距离一致性、图层叠加一致性和接口字段一致性。评估对象覆盖坐标换算、地图绘制、算法输入和结果回显四个环节。",
            "OSM/Overpass 元数据记录 bbox、source_url、license、fetched_at 和 counts，可与场景接口返回数量进行核对。坐标评估和数据数量核对共同构成空间数据进入系统后的质量检查。",
        ],
    )
    formula(doc, "Web 墨卡托正投影", "x=Rλ，y=R ln[tan(π/4+φ/2)]", "式中 R=6378137m，λ 与 φ 为经纬度弧度值。")
    formula(doc, "Web 墨卡托反投影", "λ=x/R，φ=2 arctan(e^(y/R))-π/2", "反投影用于从平面米坐标恢复经纬度。")
    add_algorithm_unit(
        doc,
        "3.2 多源地理数据采集与处理",
        [
            f"系统接入的数据包括天地图影像和中文注记代理、本地 real-park-dom.jpg 底图、OSM/Overpass 设施、企业、道路、区块、GB/T 50493-2019 规则传感器点位、和风天气环境数据以及公开实验验证数据。{FACTS['osm']}，这些数量记录在 park_layout/_source.json 中。",
            "天地图相关代码承担在线影像和注记底图能力，OSM/Overpass 提供公开空间对象，和风天气提供环境读数，传感器读数采用仿真采样。各类数据按底图、场景对象、监测采样、气象环境和验证数据分层组织，支撑页面展示和算法调用。",
        ],
        [
            "OSM 数据通过 fetch_park_layout_from_osm.py 拉取，输出 park_zone.geojson、enterprise.geojson、facility.geojson、road.geojson 和 sensor.geojson。generate_real_map_assets_from_osm.py 将设施几何转换为前端可用的 realMapAssets.js 结构。",
            "前端通过 /tianditu 代理请求天地图 WMTS 瓦片，通过 realMapImage 加载 /maps/real-park-dom.jpg 固定场景底图，并通过 /api/scene/facilities、/api/scene/enterprises、/api/scene/sensors 和 /api/scene/meta 获取场景数据。算法服务接收地图参数和空间点位，返回浓度、源点和路径结果。",
        ],
        [
            "公开地图数据具备来源可追溯、覆盖面广和易于复现的特点，适合构造道路网络、设施图层、企业地块和算法场景。_source.json 统一记录 bbox、source_url、license、fetched_at 和 counts，便于报告、接口和页面之间进行数量核对。",
            "数据来源标注降低了数据误读风险。source=simulation 表示仿真采样，source=real:qweather 表示第三方天气 API，OSM 要素在元数据中记录 ODbL 许可证和获取工具。",
        ],
        [
            "数据评估主要包括要素数量核对、坐标范围核对、前端加载核对和 source 字段核对。评估结果服务于地图显示、路径网络构建、传感器点位叠加和算法接口输入检查。",
            "公开地图覆盖区支撑二维页面展示、路径网络构建、传感器点位组织和三维态势背景表达。场景接口、前端图层和算法参数围绕同一数据窗口工作，保证业务链路能够重复运行。",
        ],
    )
    fig(doc, fig_by_name["fig9_basemap_chain.png"], "图6 二维底图接入与固定场景组织。")
    add_para_pack(doc, "3.3 地理信息服务与三维表达", [
        "地理信息服务是测绘数据从文件走向系统能力的关键环节。OSM GeoJSON 经过服务发布后，可被前端页面、三维大屏和算法服务共同调用，形成面向业务的空间数据接口。",
        "facilities 接口面向设施层，重点提供设施名称、类型、风险等级和几何坐标。enterprises 接口面向企业或工业地块层，重点提供地块边界和名称。sensors 接口面向监测点位，重点提供气体类型、平面坐标、经纬度和状态。meta 接口面向坐标台账，重点提供 crs、origin、mapWindow 和 dataSources。",
        "二维 Canvas 与 SuperMap iPortal 三维数字大屏的差异在于表达重点。二维 Canvas 适合高频绘制浓度格网、路径折线、传感器交互和溯源结果；三维数字大屏适合展示园区空间环境、监测点位和综合态势。二者共享同一坐标基准和业务数据，使二维分析结果能够与三维态势展示形成对应关系。",
        "三维展示以 iPortal 大屏接入为主，承担园区三维场景、监测点位和险情态势表达。二维智慧地图承担浓度格网、源项反演和路径规划等交互任务，三维大屏承接总体态势展示。",
        "浓度场的主展示方式为二维热力格网、风险色带和路径叠加。扩散接口返回的 cells 包含 x、y、size、concentration 和 level 等字段，既能服务二维态势研判，也能作为溯源输入和 D* Lite 路径规划约束。",
        "地理信息服务还承担数据一致性检查作用。设施数量、传感器数量、坐标原点和地图窗口由 _source.json、coordinate.js 和 /api/scene/meta 共同维护，二维页面、三维大屏和算法服务据此保持同一数据台账。",
        "从测绘学科角度看，本项目的地理信息服务体现了空间数据产品化过程。它把坐标基准、地图要素、传感器点位、算法网格和三维实体变成可调用服务，使测绘成果直接参与扩散模拟、溯源反演和路径规划。",
    ])
    table(doc, ["服务", "空间对象", "关键字段", "使用场景"], [
        ["/api/scene/facilities", "设施", "geometry、type、hazard_level", "二维设施层、三维态势展示"],
        ["/api/scene/enterprises", "企业地块", "geometry、name、source", "园区空间背景"],
        ["/api/scene/sensors", "传感器", "id、x、y、detection_range、installation_height", "监测点位与观测构造"],
        ["/api/scene/meta", "坐标台账", "crs、origin、dataSources", "坐标台账与数据追溯"],
    ], caption="表3 场景地理信息服务")
    fig(doc, fig_by_name["fig10_scene_layer_stack.png"], "图7 二维与三维图层叠加关系。")

    add_algorithm_unit(
        doc,
        "3.4 物理—神经混合扩散模型",
        [
            "扩散模块采用高斯烟羽—烟团物理基准、PINN 代理与条件化平流—扩散方程混合锚点的方法。高斯模型提供物理基准和公开实验验证入口，PINN 与代理模型提高在线服务效率，条件化平流—扩散锚点约束浓度场空间分布。",
            "扩散模型的输入包括气体类型、源点坐标、释放强度、释放时长、风速、风向、稳定度、帧数、地图宽高、网格大小、设施障碍、道路和传感器。输出包括时序帧、浓度单元、风险等级和可视化所需的空间点位。",
        ],
        [
            "算法流程为：解析输入参数→校验气体和稳定度→构建地图网格→处理设施障碍和道路廊道→计算或代理预测浓度响应→生成时序帧→返回末帧 cells 给前端展示。智慧地图使用该结果进行二维浓度格网展示，并将风险区域传递给溯源和路径规划模块。",
            "在二维场景中，浓度单元可渲染为热力格网、色带或等值线。该流程使算法结果从数值数组转化为空间态势图层，既能支持风险范围识别，也能为 D* Lite 提供阻断节点、阻断边和风险掩膜。",
        ],
        [
            "高斯烟羽模型计算效率高，适合快速估计；条件化平流—扩散可融入空间障碍和边界；代理模型适合重复调用场景。三者组合适合在线研判场景中的实时展示和算法服务化。",
            "模型组合兼顾计算速度、物理可解释性和接口响应稳定性。高斯基准用于应急初判，平流—扩散锚点用于空间约束，代理模型用于提高重复调用效率，适合 Web 端实时推演。",
        ],
        [
            "公开实验验证记录包括 Prairie Grass 横风向扩散宽度 Sy、D6589 弧线浓度形状和 BTEX 浓度响应校准。评价结果以验证矩阵呈现，便于对比不同数据集下的模型表现。",
            "评价指标包括 FAC2、FB 和 NMSE。FAC2 衡量预测与观测在二倍因子范围内的比例，FB 表示平均差异，NMSE 表示归一化均方误差。多指标评价能够从命中比例、平均差异和整体误差三个角度反映扩散模型表现。",
        ],
    )
    formula(doc, "平流—扩散方程", "∂C/∂t + u∂C/∂x + v∂C/∂y = ∂/∂x(Kx∂C/∂x)+∂/∂y(Ky∂C/∂y)+S-λC", "C 为浓度，u、v 为风场速度，Kx、Ky 为扩散系数，S 为源项。")
    formula(doc, "PINN 损失", "L=L_data+λ_pde L_pde+λ_bc L_bc", "损失由数据残差、物理残差和边界残差组成。")
    fig(doc, fig_by_name["user_gaussian_plume_mechanism.png"], "图8 烟羽扩散模型物理机制。")
    fig(doc, fig_by_name["user_pinn_network_structure.png"], "图9 PINN 代理模型结构与物理残差约束。")
    fig(doc, fig_by_name["user_concentration_prediction_truth_clean.png"], "图10 扩散代理模型浓度场对比可视化。")
    add_algorithm_unit(
        doc,
        "3.5 EKI 与粒子滤波泄漏源反演模型",
        [
            "源项反演模块根据传感器浓度序列估计泄漏源位置和源强。系统采用粗搜索、集合卡尔曼反演和改进粒子滤波组合。粗搜索用于收缩候选区域，EKI 用集合统计量更新状态，粒子滤波用大量带权样本表达后验概率。",
            "反演结果以 estimatedSource.mapPoint 和 confidenceRadius 的形式返回，前端绘制泄漏源标记和概率圆。概率圆用于表达源项反演的可信范围，使处置人员能够围绕疑似源区开展排查。",
        ],
        [
            "算法流程为：构造候选源网格→对候选源执行前向扩散预测→计算观测残差和到达时间一致性→输出粗定位候选区→使用 EKI 更新源参数集合→使用粒子滤波更新权重并重采样→输出估计源点、源强和概率半径。",
            "粗搜索步长记录为 50m，EKI 集合规模记录为 100 成员，粒子滤波规模记录为 12000 粒子。重复性检查中还使用 9000 粒子和 24 轮迭代验证随机种子稳定性。",
        ],
        [
            "EKI 能在观测维度较少、前向模型可调用的情况下快速收缩源项分布；粒子滤波能表达非高斯后验和多峰可能性；到达时间约束能排除风向和传播时间明显不一致的候选点。",
            "粗搜索、EKI 和粒子滤波形成由粗到细的反演链路。粗搜索保证候选域覆盖，EKI 提供集合统计更新，粒子滤波进一步刻画后验分布，适合把稀疏监测读数转化为可视化的源区估计。",
        ],
        [
            "反演评估采用公开数据集记录、合成场景回归和随机种子重复性检查。Prairie Grass/D6589 记录 68 组源点几何定位，BTEX SF6 记录源点误差指标，合成场景用于检查粒子滤波收敛和结果稳定性。",
            "评估表按照数据集、观测类型、指标和结论组织，突出候选区收缩、源点估计、概率半径和重复性表现。该方式能够把反演算法的输入、计算过程和输出结果对应起来。",
        ],
    )
    formula(doc, "EKI 更新", "X_a=X_f+C_xy(C_yy+R)^-1(y-G(X_f))", "X_f 为预测集合，G 为前向模型，y 为观测，R 为观测误差协方差。")
    formula(doc, "粒子权重", "w_i'=w_i exp[-||y-G(x_i)||²/(2σ²)]，N_eff=1/Σw_i²", "权重更新后按有效样本数判断是否重采样。")
    fig(doc, fig_by_name["user_particle_filter_update_clean.png"], "图11 粒子滤波后验更新示意。")
    add_para_pack(doc, "3.6 扩散与溯源参数设计", [
        "扩散参数设计围绕应急研判的可解释性展开。sourceMapPoint 表示泄漏点在地图场景中的位置，sourceRate 表示释放强度，releaseDuration 表示释放持续时间，windSpeed 和 windDirection 表示风场条件，stabilityClass 表示大气稳定度，frameCount 和 frameStepSec 控制浓度场时间序列长度。每个参数都能在前端表单、算法接口和可视化结果之间建立对应关系。",
        "地图参数设计围绕格网表达展开。map.width、map.height、gridSize 和 mapMetersPerUnit 决定算法服务如何把连续空间离散为浓度单元。测绘工程量文档中核心网格为 5m，规划模块也以 5m 栅格组织风险区域。格网越细，空间表达越细致，计算量也越大；固定网格有利于保持计算过程和可视化结果稳定。",
        "溯源参数设计围绕候选域收缩和不确定性表达展开。粗搜索步长为 50m，先快速排除不可能区域；EKI 使用 100 成员，通过集合均值和协方差更新源点估计；粒子滤波使用 12000 粒子，通过权重更新和重采样表达后验概率。概率圆半径来自后验分布或协方差估计，用来表达定位不确定性。",
        "路径规划参数设计围绕通行安全展开。D* Lite 接收道路图、起点、出口和危险掩膜，危险区域通过 blockedNodeIds 和 blockedEdgeIds 进入规划器。障碍缓冲记录为 16m，高风险区域以阻断节点和阻断边形式参与搜索，突出避险路径与普通最短路的差异。",
        "YOLO 参数设计围绕部署可控性展开。YOLO_MODEL_PATH 指向模型权重，YOLO_DEVICE 控制 CPU 或 GPU，YOLO_IMAGE_SIZE 控制输入尺寸，YOLO_CONFIDENCE 控制置信度阈值。manifest.json 记录模型 ID、版本、输入类型和验证说明，使模型配置在报告和服务响应中可追踪。",
    ])
    table(doc, ["参数组", "关键字段", "本项目取值或说明", "作用"], [
        ["坐标", "originLongitude/originLatitude", "118.776725/32.274449", "场景空间锚点"],
        ["扩散", "gridSize", "5m", "浓度场离散"],
        ["溯源", "coarse step", "50m", "候选区粗搜索"],
        ["溯源", "EKI ensemble", "100 成员", "集合反演"],
        ["溯源", "particles", "12000 粒子", "后验精化"],
        ["规划", "obstacle buffer", "16m", "风险缓冲"],
        ["识别", "inputTypes", "JPEG/PNG", "巡检图片检测"],
    ], caption="表4 核心算法参数")
    add_para_pack(doc, "3.7 算法结果可视化设计", [
        "扩散结果可视化从 cells 数组开始。每个 cell 包含 x、y、size、concentration 和 level 等字段，二维 Canvas 将其绘制为热力格网，并与设施、道路、传感器和疏散路径共同叠加。三维大屏用于呈现园区总体态势和监测点位。",
        "溯源结果可视化由估计源点和概率圆组成。estimatedSource.mapPoint 决定点标记位置，confidenceRadius 决定圆形范围。该设计把反演坐标和可信范围同时展示出来，使现场排查范围、传感器观测和风场条件能够在同一张图上对应。",
        "路径结果可视化由路径折线、起点、出口和风险区域组成。前端将 D* Lite 返回的 path 点列绘制在地图上，同时保留浓度场或危险掩膜图层。路径状态由 status 字段控制，可清晰展示可通行路线、阻断区域和推荐出口。",
        "传感器结果可视化由点位、气体类型、状态和读数趋势组成。点位本身体现 GB/T 50493-2019 规则布点，读数趋势体现仿真采样或第三方数据输入。source 字段在接口数据中保留，用于支撑数据追溯。",
        "YOLO 结果可视化由标注图片和目标列表组成。标注图片显示检测框，目标列表显示类别、置信度和坐标。该模块服务于巡检图片检测链路，使现场图片能够转化为结构化巡检记录。",
    ])
    add_para_pack(doc, "3.8 实验结果评价方法", [
        "实验结果评价遵循数据性质分层原则。真实公开实验数据、构造回归数据、接口契约数据和前端运行检查分别对应模型表现、程序逻辑、服务结构和业务流程。真实公开实验数据用于讨论模型与外场观测之间的关系，构造回归数据用于验证程序逻辑，接口契约数据用于验证服务结构，前端运行检查用于确认主要业务流程能够连贯执行。",
        "Prairie Grass 的 Sy 验证用于反映横风向扩散宽度表现，D6589 的 FAC2=0.30 用于记录浓度形状匹配情况，BTEX 的源点误差用于记录真实示踪数据下的溯源表现。各项指标在验证矩阵中按数据来源和评价对象分别呈现。",
        "工程回归结果可以作为系统可靠性的支撑。例如 D* Lite 的高风险剔除测试说明路径规划会避开风险区域，YOLO 的图片类型校验说明服务接口边界清晰，统一信封说明前后端错误处理一致。",
        "验证矩阵将验证内容、数据性质、结果和成果说明放在同一表中。该写法能够展示项目验证工作，也能体现公开实验、工程回归和前端运行检查之间的对应关系。",
    ])

    fig(doc, fig_by_name["fig5_dstar_flow.png"], "图12 D* Lite 路径规划流程。")
    fig(doc, fig_by_name["fig6_algorithm_chain.png"], "图13 扩散—溯源—规划算法链。")
    add_algorithm_unit(
        doc,
        "3.9 D* Lite 动态疏散路径规划算法",
        [
            "路径规划模块位于 algorithm/planning/dstar_lite.py，规划器名称为 road-dstar-lite，基础行走速度常量为 1.35m/s。算法以道路数据构建图结构，将风险浓度区域转换为 blockedNodeIds 和 blockedEdgeIds，在搜索过程中把阻断节点和边视为不可通行。",
            "D* Lite 维护 gScore、rhsScore、openList 和 km。rhsScore 表示一步前瞻代价，gScore 表示当前代价估计，优先队列键值使用 min(g,rhs)、启发式距离和 km 修正量。当危险掩膜变化时，算法只更新受影响节点，适合动态浓度场下的增量重规划。",
        ],
        [
            "规划流程为：解析道路和出口→构建道路图→根据浓度帧生成危险掩膜→将起点和出口投影到可通行道路→初始化目标节点 rhs=0→运行 D* Lite 搜索→重建路径→返回距离、预计耗时、阻断统计和推荐出口。",
            "起点或出口偏离道路时，resolve_road_access 会将其投影到可通行道路段。路径状态由规划器统一返回，包含可达路径、阻断信息和推荐出口，便于前端稳定展示。",
        ],
        [
            "D* Lite 相比每次从头运行 A* 更适合动态环境。泄漏扩散过程中，高危区域会随时间变化，连续重建搜索会增加计算量并削弱状态连续性。D* Lite 通过复用上一次搜索状态处理变化区域，适合动态风险场下的路径重规划。",
            "规划验证使用构造路网、浓度场回归和接口契约检查，能够覆盖道路投影、风险阻断、路径重建、阻断状态和结果字段完整性。",
        ],
        [
            "验证内容包括离路入口/出口投影、高风险区域剔除、阻断状态返回和推荐出口选择。测试结果说明规划器能够读取浓度场风险掩膜，并在道路图上生成避开高风险区域的疏散路线。",
            "路径输出包括 path、distanceMeters、estimatedTimeSeconds、status、blockedNodeCount、blockedEdgeCount 和 recommendedExit。前端根据 status 展示可达路径或阻断原因，使风险区对路线选择的影响能够被直观看到。",
        ],
    )
    formula(doc, "D* Lite 键值", "k(s)=[min(g(s),rhs(s))+h(s_start,s)+k_m, min(g(s),rhs(s))]", "键值用于开放表排序，h 为启发式距离，k_m 表示起点变化累积修正。")
    fig(doc, fig_by_name["fig15_evacuation_state.png"], "图14 疏散路径状态流。")
    fig(doc, fig_by_name["fig7_yolo_flow.png"], "图15 巡检图片检测流程。")
    fig(doc, fig_by_name["fig21_yolo_architecture.png"], "图16 YOLO11m 巡检图片检测结构。")
    add_algorithm_unit(
        doc,
        "3.10 YOLO11m 巡检图片人员检测模块",
        [
            "YOLO 服务入口为 algorithm/polo.py，功能定位为巡检图片中的人员检测。服务读取 YOLO_MODEL_PATH 指定的权重文件，默认模型 ID 为 yolo11m-person-detector，模型版本信息记录在 models/manifest.json 中。",
            "接口 /api/analysis/person 接收上传图片，_ALLOWED_CONTENT_TYPES 限定 JPEG、PNG 和 JPG。推理时调用 model.predict，限定 classes=[0] 检测 person 类，输出目标框、置信度、类别、标注图片、模型版本、配置版本和 requestId。",
        ],
        [
            "业务流程为：巡检图片上传到 Java 后端→后端通过 ANALYSIS_SERVICE_URL 转发到 YOLO 服务→YOLO 服务完成推理并返回结构化结果→后端写入 inspect_record 或相关巡检记录→前端展示标注图和目标列表。",
            "模型版本治理通过 manifest.json 实现。manifest 中记录 inputTypes 为 image/jpeg 和 image/png，task 为 patrol-image-person-detection，artifactPath 为 models/yolo11m.pt。权重文件不纳入常规代码目录，部署时通过受控路径配置。",
        ],
        [
            "该模块能补充固定传感器之外的巡检感知能力，使系统具备图片识别链路。与视频流相比，图片识别更符合当前接口和模型输入类型，也便于进行结构化结果记录。",
            "图片识别链路与巡检业务记录结合后，可把上传图片、目标检测、标注图展示、模型版本和 requestId 组织为可追溯记录，适合服务现场巡检和应急处置辅助判断。",
        ],
        [
            "工程评估包括接口可用性、响应结构、模型版本字段、图片类型校验和入库链路。图片类型校验覆盖 JPEG/PNG 以外的输入场景，模型健康检查覆盖权重路径、模型加载状态和推理入口状态。",
            "评估内容包括 JPEG/PNG 输入校验、person 类检测、检测框字段完整性、标注图返回、模型版本字段和巡检记录写入。该评估能够说明图片识别模块在系统中的业务闭环。",
        ],
    )
    add_algorithm_unit(
        doc,
        "3.11 GB/T 50493-2019 监测点位布局模型",
        [
            "传感器点位依据 GB/T 50493-2019 相关规则进行布局，覆盖 CO、O2、NH3、CH4 四类气体。项目文档记录 canonical seed 为 61 点位，系统中传感器点位为 648 个，用于展示固定监测网络和构造扩散采样观测。",
            "点位坐标通过 Web 墨卡托与 CGCS2000 经纬度建立对应关系。前端和三维场景可直接使用这些点位绘制圆点、柱体或标签，并将点位读数作为溯源观测输入。",
        ],
        [
            "布点流程为：读取设施和风险对象→按气体类型和规则生成点位→计算地图位置→转换经纬度→写入 sensor 表或场景接口→仿真读数按 source=simulation 标注。",
            "传感器数据进入系统后，可参与扩散采样、异常展示和溯源观测构造。读数由仿真采样数据提供，并通过 source 字段和 quality_status 字段进行记录。",
        ],
        [
            "国标规则使点位生成具备工程依据，优于随机撒点。公开地图数据和国标规则结合，可以形成覆盖设施、道路和重点区域的监测点位布设方案。",
            "规则布点把设施类型、气体类别、风险对象和空间距离组织到同一流程中，使监测网络能够与扩散模拟、溯源反演和预警展示形成统一输入。",
        ],
        [
            "评估内容包括 seed 校验、点位数量核对、source 字段核对和前端加载状态。传感器点位、读数记录、预警页面和溯源观测共同构成监测数据链路。",
            "sensor 与 sensor_reading 两类数据分别保存点位资产和时间序列读数，便于页面展示、趋势分析、浓度采样和源项反演调用。",
        ],
    )
    fig(doc, fig_by_name["fig14_sensor_sampling.png"], "图17 传感器仿真采样链路。")
    add_core_algorithm_deepening(doc)

    heading(doc, "四、系统需求分析", 1)
    functional = [
        ("4.1.1 登录业务", "系统提供登录入口，用于区分普通展示用户与管理用户。后端基于 JWT 组织登录状态，前端根据角色控制菜单和页面入口。"),
        ("4.1.2 数字大屏展示业务", "数字大屏展示系统总体态势，包括监测点位数量、告警状态、气象参数、园区空间对象和应急模拟入口。"),
        ("4.1.3 智慧地图业务", "智慧地图是核心交互页面，承担选点、设参、扩散模拟、源项反演、路径规划和图层叠加展示。"),
        ("4.1.4 实时预警业务", "实时预警业务展示异常浓度、巡检识别和处置记录。当前读数以仿真采样为主，source 字段用于区分来源。"),
        ("4.1.5 智巡检测业务", "智巡检测业务接收巡检图片，调用 YOLO 服务进行人员检测，返回标注图和结构化目标。"),
        ("4.1.6 厂区实时监控业务", "厂区监控业务展示传感器点位、气体类型、状态和趋势，形成固定监测网络的空间化表达。"),
        ("4.1.7 人员信息管理业务", "人员信息管理用于维护系统中的人员和角色数据，为告警处置和记录归档提供基础。"),
        ("4.1.8 浓度场模拟业务", "浓度场模拟业务调用 /api/diffusion/simulate，根据源项和环境参数返回时序浓度帧。"),
        ("4.1.9 泄漏源溯源业务", "泄漏源溯源业务调用 /api/inversion/*，输出估计源点、候选区和概率半径。"),
        ("4.1.10 逃生路径规划业务", "路径规划业务调用 /api/planning/evacuation，根据道路、出口和风险掩膜返回避险路径。"),
        ("4.1.11 三维数字孪生业务", "三维业务以 SuperMap iPortal 数字大屏接入为主，用于展示园区三维场景、监测点位和险情态势。"),
        ("4.1.12 传感器监测业务", "传感器业务管理点位和读数，source=simulation 的仿真读数与 source=real:qweather 的天气数据分开记录。"),
    ]
    heading(doc, "4.1 系统功能性需求分析", 2)
    para(doc, "功能性需求围绕网页端、移动端、数据库和算法服务展开，重点描述页面入口、数据来源和输出结果之间的对应关系。")
    for title, p in functional:
        heading(doc, title, 3)
        para(doc, p)
    heading(doc, "4.2 系统非功能性需求分析", 2)
    for title, text in [
        ("4.2.1 性能需求", "扩散、溯源和规划接口按实时计算返回设计，重点保证参数校验、接口响应、结果结构和前端渲染链路稳定。"),
        ("4.2.2 易用性需求", "主要操作集中在智慧地图和三维页面，用户可通过选点、参数设置和图层切换完成应急模拟流程。"),
        ("4.2.3 安全性需求", "系统使用 JWT、X-API-Key、环境变量密钥注入和 Nginx 代理收敛接口，密钥通过环境变量隔离管理。"),
        ("4.2.4 可靠性需求", "系统围绕基础地图、传感器层、三维大屏入口和算法接口建立运行状态检查，错误信息通过统一信封和 requestId 追踪。"),
    ]:
        heading(doc, title, 3)
        para(doc, text)

    heading(doc, "五、系统总架构", 1)
    fig(doc, fig_by_name["fig8_deploy_topology.png"], "图18 Docker 与 Nginx 部署拓扑。")
    add_para_pack(doc, "5.1 系统架构设计", [
        "系统采用感知数据层、业务服务层、算法服务层、空间展示层和部署运行层组织。感知数据层包括 OSM 公开空间对象、天地图 WMTS 代理能力、本地底图、和风天气、传感器点位和巡检图片；业务服务层为 Spring Boot 与 MySQL；算法服务层为 FastAPI 和 YOLO 服务；空间展示层为 Vue3、Canvas 和 SuperMap iPortal；部署运行层为 Docker Compose 和 Nginx。",
        "这种分层结构使系统具备较清晰的职责划分。业务后端负责权限、业务表和接口封装，算法服务负责扩散、溯源、规划和识别计算，前端负责交互展示和结果叠加，各层通过 HTTP 接口和统一 JSON 信封连接。",
    ])
    add_para_pack(doc, "5.2 系统功能模块设计", [
        "前端模块包括网页端登录、首页、数字园区、智慧地图、实时预警、智巡检测、厂区实时监控、人员信息管理、移动端 H5 管理页面和 404。智慧地图和数字园区是展示测绘特色的核心页面，移动端 H5 面向手机浏览器组织状态查看、地图分析和应急协同入口。",
        "后端模块包括用户服务、场景数据服务、传感器服务、巡检识别记录、告警记录和算法调用封装。算法模块包括扩散模拟、粗搜索、解析反演、粒子滤波、D* Lite 规划、BTEX/Prairie Grass 验证和 YOLO 图片检测。",
    ])
    add_para_pack(doc, "5.3 系统数据库设计", [
        "数据库核心表包括 user、employee、gas、sensor、sensor_layout、simulation_scenario、sensor_reading、environment_reading、warning_history、inspect_record、monitor_point、patrol_car 和 emergency_plan。上述表覆盖身份权限、人员组织、气体参数、监测点位、仿真场景、连续读数、环境观测、预警历史、巡检识别和应急预案。",
        "数据库设计重点是把空间点位、业务记录和算法输入输出连接起来。sensor_reading 记录传感器读数及 source、quality_status，simulation_scenario 记录泄漏源点和气象条件，inspect_record 记录巡检图片识别结果，warning_history 记录异常气体值和区域信息。",
        "服务器部署采用 Docker 容器组织后端和数据库，网页端业务入口为 https://cehui2026.lab6119.xyz，移动端 H5 入口为 https://phone.lab6119.xyz。两个入口共用云后端业务接口，MySQL 表结构由 deploy/mysql/init.sql 统一初始化。",
    ])
    table(doc, ["表名", "主要字段", "说明"], [
        ["sensor", "id、x、y、installation_height、effective_range、detection_range", "传感器点位资产"],
        ["sensor_reading", "sensor_id、gas_type、concentration、unit、source、quality_status", "读数与来源标注"],
        ["simulation_scenario", "scenario_code、gas_type、leak_x、leak_y、wind_speed、wind_direction", "泄漏仿真场景"],
        ["warning_history", "car_id、area_name、x、y、gas_type、gas_value、warning_time", "预警历史记录"],
        ["inspect_record", "create_time、person_count、location、status、source、analysis_time", "巡检图片识别记录"],
        ["environment_reading", "wind_speed、wind_direction、temperature、humidity、pressure、source", "环境观测数据"],
        ["monitor_point", "name、area_name、sensor_id、camera_url、x、y、quality_status", "监测点目录"],
    ], caption="表5 数据库核心表设计")
    fig(doc, fig_by_name["fig11_database_source_flow.png"], "图19 数据库表与来源标注关系。")
    add_architecture_deepening(doc)

    heading(doc, "六、系统详细设计及实现", 1)
    add_para_pack(doc, "6.1 系统环境搭建", [
        "运行环境包括 Node18+、Python3.12、JDK21、MySQL8、npm、Maven、uv、Docker Compose 和 Nginx。前端构建产物由 Nginx 提供，Java 后端运行在 8081，FastAPI 算法服务运行在 8000，YOLO 服务运行在 8001，MySQL 运行在 3306。",
        "deploy/docker-compose.yml 定义 nginx、backend、algorithm、yolo 和 mysql 服务。Nginx 的 /api/ 代理到 backend:8081，/algorithm-api/ 代理到 algorithm:8000，并传递 X-API-Key。前端开发环境通过 vite.config.ts 保持类似代理路径。",
    ])
    add_para_pack(doc, "6.2 业务实现归纳", [
        "业务实现以网页端、移动端 H5、Spring Boot 后端、FastAPI 算法服务、YOLO 服务和 MySQL 数据库协同为主线。网页端承担完整管理与算法操作，移动端承担应急处理和监控点位信息查看，二者共用阿里云服务器上的同一业务后端和数据库，实现点位、预警、巡检和处置状态同步。",
    ])
    add_para_pack(doc, "6.3 非业务需求实现", [
        "安全方面，系统使用 JWT 处理业务登录，使用 X-API-Key 保护算法服务，使用环境变量注入数据库密码、JWT_SECRET 和 ALGORITHM_API_KEY。部署配置保持密钥隔离。",
        "日志追踪方面，统一 JSON 信封中的 requestId 可用于前后端和算法服务之间的追踪。YOLO 服务响应包含模型版本、配置版本和输入摘要，便于记录模型状态和请求上下文。",
        "可维护性方面，算法入口统一为 api_server.py 和 polo.py，README 和 algorithm/README.md 记录了服务入口、验证命令和运行范围，便于部署和复现。",
    ])
    add_para_pack(doc, "6.4 接口与数据结构实现", [
        "场景数据接口以 /api/scene/facilities、/api/scene/enterprises、/api/scene/sensors 和 /api/scene/meta 为核心。facilities 返回 OSM 设施 GeoJSON，enterprises 返回企业或工业地块多边形，sensors 返回传感器点位和气体类型，meta 返回坐标系、原点、数据来源和地图窗口等元信息。四类接口共同支撑二维地图、三维大屏联动和算法参数面板。",
        "扩散接口为 POST /algorithm-api/api/diffusion/simulate，输入字段包括 gasId、sourceMapPoint、sourceRate、releaseDuration、windSpeed、windDirection、stabilityClass、frameCount、map、facilities、roads 和 sensors。map 字段中包含 width、height、gridSize、mapMetersPerUnit 等计算参数，sourceMapPoint 与 Canvas 图层和三维场景共用同一空间锚点。",
        "溯源接口包括 /api/inversion/coarse-search、/api/inversion/solve 和 /api/inversion/particle-filter。coarse-search 适合在大范围内给出候选区域，solve 适合输出解析或 EKI 估计结果，particle-filter 适合对后验分布进行蒙特卡洛精化。三个接口的输出均围绕估计源点、候选源、概率半径、观测残差和算法 trace 组织。",
        "路径规划接口为 POST /api/planning/evacuation，输入包括道路、建筑入口、园区出口、浓度帧、气体类型和阻断掩膜。输出包括 path、distanceMeters、estimatedTimeSeconds、status、blockedNodeCount、blockedEdgeCount 和 recommendedExit 等字段。前端按 status 展示路线、阻断信息和推荐出口。",
        "YOLO 图片识别接口为 POST /api/analysis/person，输入为 multipart 文件，Content-Type 限定 JPEG/PNG/JPG。输出包含 detections、image_base64、detectionSchemaVersion、modelId、modelVersion、modelPath、imageWidth、imageHeight、confidenceThreshold 和 requestId。该结构便于前端显示标注图，也便于后端写入 inspect_record。",
    ])
    table(doc, ["接口", "输入重点", "输出重点", "使用页面"], [
        ["/api/scene/facilities", "OSM 设施图层", "GeoJSON Features", "智慧地图、三维场景"],
        ["/api/diffusion/simulate", "源点、气象、气体、地图", "frames、cells、level", "智慧地图、三维场景"],
        ["/api/inversion/solve", "观测、候选区、气象", "estimatedSource、confidenceRadius", "泄漏源溯源"],
        ["/api/planning/evacuation", "道路、出口、危险掩膜", "path、distance、status", "逃生路径规划"],
        ["/api/analysis/person", "JPEG/PNG 图片", "detections、annotated image", "智巡检测"],
    ], caption="表7 核心接口与页面对应关系")
    fig(doc, fig_by_name["fig13_api_sequence.png"], "图20 核心接口调用时序。")
    add_para_pack(doc, "6.5 典型业务流程实现细节", [
        "登录流程从前端表单开始，用户输入账号和密码后提交到后端认证接口。后端校验通过后返回 JWT，前端将其用于业务请求。登录成功后的页面跳转同时决定人员管理、管理员功能和普通展示功能的访问范围。该流程体现业务系统的基本权限边界。",
        "首页流程从后端和算法状态读取开始，展示总体统计、监测点位、近期告警和地图入口。首页作为系统态势入口，连接智慧地图、三维数字园区和智巡检测页面，使平台从入口层面形成完整业务组织。",
        "智慧地图流程是系统展示的主线。用户在地图中选择泄漏点，设置气体类型、源强、释放时长、风速、风向和稳定度，前端调用扩散接口生成浓度场，再用传感器观测触发溯源接口，最后将高风险区域传给路径规划接口。该流程从空间选点开始，以地图路径结束，能直接体现测绘空间分析特色。",
        "实时预警流程将读数、阈值和处置记录联系起来。读数来自仿真采样，页面展示、接口返回和数据库记录均保留 source=simulation，便于在预警列表和趋势图中追溯数据来源。",
        "智巡检测流程以巡检图片为输入，后端转发图片到 YOLO 服务，YOLO 服务返回人员目标和标注图，前端展示识别结果，后端记录模型版本和 requestId。该流程体现系统与移动巡检场景的结合，输入类型覆盖 JPEG/PNG 图片。",
        "厂区实时监控流程围绕传感器点位展开。用户查看点位目录、气体类型、当前状态和趋势信息，系统将点位坐标与地图对象叠加。该流程可以与扩散模型连接：扩散末帧可在传感器点位采样，形成模拟观测数据，再进入溯源模块。",
        "人员信息管理流程服务于应急处置组织。管理员维护人员信息和角色，告警记录可关联处置人员或责任人，使平台从算法计算扩展为业务管理系统。",
        "浓度场模拟流程的输入和输出都具备空间含义。sourceMapPoint 表示地图场景中的泄漏点，cells 中每个单元包含 x、y、size 和 concentration。前端根据这些字段绘制热力格网和风险色带，使算法返回值直接变为可视化对象。",
        "泄漏源溯源流程使用传感器观测和风场参数作为输入。粗搜索先给出候选区，EKI 或粒子滤波再输出估计源点和概率半径。概率半径在图上表现为圆形范围，用于表达源项反演的可信区域。",
        "逃生路径规划流程使用道路、出口、起点和危险掩膜作为输入。D* Lite 将高风险区域转换为阻断节点和阻断边，搜索过程中避开高风险区域。前端展示路径时同步展示风险区域，使路线选择体现浓度场约束。",
        "三维数字孪生流程以 /screen 页面接入 SuperMap iPortal 数字大屏为主。用户从平台进入数字园区后，可查看园区三维场景、监测点位和态势信息；二维智慧地图继续承担泄漏选点、扩散模拟、源项反演和路径规划等高频交互任务。",
        "传感器监测流程贯穿 sensor 和 sensor_reading 两类数据。sensor 是点位资产，sensor_reading 是时间序列读数，source 和 quality_status 用于记录读数来源和质量状态。",
    ])
    add_para_pack(doc, "6.6 系统展示流程设计", [
        "第一步展示首页和数字园区，呈现前端、后端、算法、数据库和三维场景组成的平台结构。该环节同步展示坐标基准、公开地图数据来源和主要功能入口。",
        "第二步进入智慧地图，选择泄漏源点并设置 CO 或 NH3 等气体参数。参数包括 sourceMapPoint、sourceRate、releaseDuration、windSpeed、windDirection、stabilityClass 和 frameCount。该环节展示 FastAPI 扩散接口如何接收参数并返回时序浓度场。",
        "第三步展示传感器点位和浓度场叠加。传感器点位来自 GB/T 50493-2019 规则布点，读数为仿真采样，source=simulation 用于标注数据性质。",
        "第四步触发溯源模块，展示粗搜索候选区、估计源点和概率圆。概率圆用于表达反演可信区域，验证章节通过指标表记录公开数据集下的源点误差。",
        "第五步触发 D* Lite 路径规划，展示高风险区域阻断后的避险路径。blockedNodeIds 和 blockedEdgeIds 用于表达风险区域对道路网络的影响，构造路网和浓度场回归用于验证规划逻辑。",
        "第六步进入三维数字园区。系统通过 SuperMap iPortal 数字大屏展示园区三维场景和态势信息；二维智慧地图中的扩散、溯源和规划结果作为应急研判主流程，与三维大屏形成互补。",
        "第七步进入智巡检测页面，上传 JPEG 或 PNG 图片，展示 YOLO11m 的人员目标检测结果、标注图、置信度和模型版本。",
        "第八步展示部署结构，说明 Docker Compose、Nginx、FastAPI、Spring Boot、YOLO 和 MySQL 的协同关系。该环节用于说明多服务系统的启动、代理、调用和健康检查方式。",
    ])
    fig(doc, fig_by_name["fig16_demo_route.png"], "图21 系统展示流程。")
    fig(doc, fig_by_name["fig22_web_core_pages.png"], "图22 网页端核心业务页面。")
    fig(doc, fig_by_name["fig23_web_algorithm_pages.png"], "图23 网页端算法与巡检页面。")
    fig(doc, fig_by_name["fig24_web_3d_pages.png"], "图24 网页端三维场景页面。")
    para(doc, "网页端和移动端共同运行在阿里云服务器体系中，业务接口连接同一套 Spring Boot 后端和 MySQL 数据库。监控点位、预警记录、应急预案、巡检小车和处置状态在同一数据来源下组织，使网页端管理操作与移动端查看处置保持同步。")
    para(doc, "移动端 H5 管理页面通过 https://phone.lab6119.xyz 对外访问，采用 Vue3、TypeScript、Vite6、Vant4、Pinia、Vue Router、高德地图 JS API 2.0 和 @turf/turf 组织。移动端不替代网页端后台管理，重点承担应急处理、监控点位信息查看、园区地图、预警记录、智巡小车、应急预案和多部门应急协同等手机浏览器场景。")
    para(doc, "移动端地图页包含和风实时天气、气体扩散仿真和 GIS 缓冲区分析。缓冲区分析以传感器有效半径和预警源影响半径为输入，计算覆盖范围、盲区面积和建议布点；样例数据记录 67 个传感器、14 个预警源，园区面积 75.20 公顷，去重覆盖面积 49.72 公顷，覆盖率 66%，盲区面积 25.49 公顷。")
    fig(doc, fig_by_name["fig22_mobile_h5_overview.png"], "图25 移动端 H5 核心页面。")
    fig(doc, fig_by_name["fig23_mobile_gis_emergency.png"], "图26 移动端 GIS 与应急页面。")
    add_para_pack(doc, "6.7 测试验证体系设计", [
        "测试验证体系分为四类：第一类是真实公开实验数据验证，主要包括 Prairie Grass、D6589 和 BTEX；第二类是工程回归测试，主要包括物理不变量、输入契约、粒子滤波合成场景和 D* Lite 构造路网；第三类是接口契约测试，主要包括统一 JSON 信封、YOLO 图片类型校验和算法健康检查；第四类是前端运行检查，主要包括智慧地图、三维数字园区和图片检测页面。",
        "真实公开实验数据用于说明模型与外场数据之间的关系。Prairie Grass 横风向扩散宽度 Sy、D6589 浓度形状 FAC2=0.30 和 BTEX 源点定位误差均纳入验证矩阵，形成可追溯的指标记录。",
        "工程回归测试用于说明程序行为符合设计。例如 D* Lite 测试可证明离路入口和出口能投影到可通行道路，高风险区域会被剔除，路径状态由接口明确返回；粒子滤波合成测试可证明算法在固定真值和随机种子下具有稳定行为。",
        "接口契约测试用于说明服务输出结构稳定。FastAPI 算法服务使用统一信封返回 code、message、data、ok、timestamp 和 requestId；YOLO 服务返回模型版本、配置版本、输入摘要和错误信息；后端业务接口也按统一结构向前端提供状态。该设计使系统运行过程中出现错误时可以定位到具体服务和请求。",
        "前端运行检查用于说明系统主要业务链路能够完整执行。检查内容包括地图底图加载、OSM 设施显示、传感器点位显示、扩散接口返回浓度帧、溯源接口返回估计源点、路径规划接口返回路线或阻断状态、/screen 页面打开 SuperMap iPortal 三维数字大屏、YOLO 页面处理 JPEG/PNG 图片，以及移动端 H5 登录、地图、监控点位和应急协同页面访问。",
    ])
    table(doc, ["验证类别", "验证对象", "数据性质", "成果说明"], [
        ["真实公开实验", "Prairie Grass Sy", "真实野外实验", "横风向扩散宽度验证"],
        ["真实公开实验", "D6589 浓度形状", "真实野外实验", "FAC2=0.30 指标记录"],
        ["真实公开实验", "BTEX 源点定位", "真实 SF6 示踪", "源点误差记录"],
        ["工程回归", "D* Lite", "构造路网/浓度场", "路径规划逻辑验证"],
        ["接口契约", "YOLO 服务", "上传图片", "JPEG/PNG 图片检测链路"],
        ["前端检查", "智慧地图、/screen", "运行环境", "二维流程可执行，三维大屏可打开"],
    ], caption="表8 测试验证体系")
    fig(doc, fig_by_name["user_plume_centroid_height.png"], "图27 不同气体羽流质心高度对比曲线。")
    fig(doc, fig_by_name["fig12_validation_chain.png"], "图28 算法验证证据链。")
    add_para_pack(doc, "6.8 部署运维与运行检查", [
        "部署运维首先关注服务拆分。前端静态文件由 Nginx 提供，Spring Boot 后端处理业务接口，FastAPI 算法服务处理扩散、溯源和规划，YOLO 服务处理图片检测，MySQL 保存业务数据。各服务通过 Docker Compose 统一启动，便于本地运行和服务器部署保持一致。",
        "Nginx 代理是系统部署中的关键环节。/api/ 路径转发到 backend:8081，/algorithm-api/ 路径去除前缀后转发到 algorithm:8000，同时注入 X-API-Key。前端通过统一入口访问业务后端和算法服务，天地图代理在 Vite 和 Nginx 中保持类似配置，便于开发和生产环境切换。",
        "运行检查覆盖算法服务状态、API Key 配置、YOLO 权重路径、MySQL 初始化状态、前端构建产物和天地图代理 token。检查入口包括 /api/health、YOLO 健康接口、容器健康检查、浏览器网络请求和 requestId。",
        "部署安全方面，MYSQL_ROOT_PASSWORD、MYSQL_APP_PASSWORD、JWT_SECRET、ALGORITHM_API_KEY、YOLO_MODEL_PATH 等均通过环境变量注入。项目文件不展示真实密码、token 或私钥。该做法符合代码管理规范，也符合安全系统建设对密钥隔离的基本要求。",
        "运行维护方面，系统通过健康检查、requestId、服务日志、容器状态和 Nginx 访问记录定位问题。部署说明围绕启动顺序、代理路径、环境变量和服务状态检查展开，保证多服务系统能够稳定复现。",
    ])
    add_para_pack(doc, "6.9 数据治理与质量控制", [
        "公开地图数据、仿真监测读数、第三方天气数据、公开实验数据和巡检图片识别结果分别记录来源字段。_source.json 记录 bbox、source_url、license、fetched_at 和 counts，sensor_reading 记录 source 和 quality_status，inspect_record 记录 source、status 和 analysis_time。",
        "算法验证结果按数据性质分层组织。Prairie Grass、D6589 和 BTEX 属于公开实验或示踪数据，工程回归测试属于程序行为验证，接口契约测试属于服务结构验证，前端运行检查属于业务流程验证。",
        "工程部署通过 Docker Compose、Nginx、健康检查接口和环境变量组织。前端、后端、算法服务、YOLO、MySQL 和 Nginx 之间的连接关系在部署拓扑图和配置文件中保持一致。",
        "三维展示以 SuperMap iPortal 数字大屏为主要入口，二维智慧地图负责扩散、溯源和路径规划交互。两类页面通过统一坐标基准、场景数据接口和业务状态形成对应。",
        "传感器读数、图片识别结果、算法返回值和前端图层均保留关键字段，便于从页面展示追溯到接口响应和数据记录。",
    ])
    add_para_pack(doc, "6.10 工程成果组织", [
        "代码成果包括 Vue3 前端、Spring Boot 后端、FastAPI 算法服务、YOLO 图片检测服务、MySQL 数据表、Docker Compose 编排和 Nginx 代理配置。各部分围绕统一接口和统一数据字段协同运行。",
        "算法成果包括扩散模拟、源项反演、D* Lite 动态路径规划、传感器规则布点和 YOLO11m 巡检图片人员检测。算法输入输出均可被前端地图或业务记录直接使用。",
        "可视化成果包括智慧地图、数字大屏、实时预警、智巡检测、厂区实时监控和系统展示流程。二维页面承担交互研判，三维 iPortal 大屏承担空间态势表达。",
        "文档成果包括技术报告、参考文献、验证矩阵、图表说明和部署说明。报告按照空间基准、数据来源、算法链路、系统实现和验证体系组织，便于复现系统运行流程。",
        "质量控制成果包括 source 字段、requestId、模型版本、健康检查、接口契约和验证记录。上述字段把数据、算法、页面和部署连接起来，支撑系统交付与演示。",
    ])
    add_implementation_deepening(doc)

    heading(doc, "七、总结与展望", 1)
    add_para_pack(doc, "7.1 总结", [
        "本项目完成了一个围绕化工园区危险气体泄漏应急的测绘地理信息软件系统。项目以 CGCS2000 和 Web 墨卡托换算建立统一空间框架，以 OSM 公开空间对象、天地图代理能力和固定场景 DOM/DEM 影像构建地图场景，以 FastAPI 封装扩散、溯源和路径规划算法，以 YOLO11m 提供巡检图片检测，以 Vue3、Canvas 和 SuperMap iPortal 完成二维分析与三维态势展示。",
        "与普通管理系统相比，本项目的核心特点在于测绘主线贯穿：坐标基准、公开空间数据、浓度场建模、源项反演、路径网络分析和三维态势展示均围绕同一空间框架组织。与单纯算法模块相比，本项目还完成了接口、页面、数据库、部署和验证矩阵的工程闭环。",
        "数据和验证材料采用可追溯的技术组织。OSM/Overpass 提供公开空间对象，天地图提供底图代理能力，仿真读数支撑算法采样，YOLO 服务支撑巡检图片识别，Prairie Grass、D6589 和 BTEX 用于公开数据验证。该处理方式保证系统功能、数据来源和验证结论之间保持一致。",
    ])
    add_para_pack(doc, "7.2 竞赛价值", [
        "本项目的竞赛价值体现在测绘空间基准与软件工程实现的结合。系统从 CGCS2000、Web 墨卡托和公开空间数据出发，把扩散模拟、源项反演、D* Lite 路径规划、YOLO 图片识别和 SuperMap iPortal 三维展示组织为可运行平台。",
        "项目成果能够展示测绘地理信息在化工园区危险气体泄漏应急中的作用：空间基准保证多源数据叠加，地图对象支撑风险场表达，算法服务提供推演和决策，前端页面把结果转化为可观察、可操作、可复现的应急处置流程。",
    ])
    add_para_pack(doc, "7.3 成果成熟度归纳", [
        "从软件系统角度看，项目已经形成前端、后端、算法、数据库、部署和文档协同的成果形态。前端页面承担交互展示，Spring Boot 后端承担业务接口和数据管理，FastAPI 算法服务承担扩散、溯源和规划计算，YOLO 服务承担巡检图片检测，MySQL 保存业务记录，Nginx 与 Docker Compose 组织部署入口。",
        "从测绘空间角度看，项目把 CGCS2000、Web 墨卡托、天地图 WMTS 代理、固定 DOM/DEM 影像、OSM/Overpass 空间对象、传感器点位和算法格网组织到同一空间框架。底图、设施、道路、企业、传感器、浓度场、源点和路径都可以在统一场景中表达。",
        "从算法链路角度看，项目把扩散模拟、传感器采样、源项反演和路径规划串联为连续流程。扩散模块生成浓度场，传感器点位提供观测输入，溯源模块输出估计源点和概率圆，D* Lite 根据风险掩膜生成避险路径。该链路直接对应危险气体泄漏处置中的核心问题。",
        "从业务流程角度看，项目覆盖登录、首页、智慧地图、实时预警、智巡检测、厂区实时监控、人员管理和三维数字园区等页面。算法计算结果可以进入地图图层、预警记录、巡检记录和业务展示，使平台具备从风险感知到处置辅助的完整过程。",
        "从验证组织角度看，项目采用公开实验数据、工程回归、接口契约和前端运行检查共同构成验证矩阵。Prairie Grass、D6589 和 BTEX 用于指标记录，D* Lite 构造路网和 YOLO 图片类型校验用于工程验证，前端运行检查用于确认主要业务链路。",
        "从交付组织角度看，报告、源代码、部署说明、图表和事实核查清单之间保持对应。技术报告中的接口、字段、服务、图表和数据来源均能在本地代码或文档中找到依据，使作品具备提交、复现和讲解的统一材料基础。",
    ])
    add_para_pack(doc, "7.4 创新点归纳", [
        "第一，项目把测绘空间基准作为危险气体应急系统的主线。CGCS2000、Web 墨卡托、公开空间对象和地图图层贯穿扩散、溯源、规划和展示，使测绘地理信息从底图表达进一步进入算法计算和业务决策。",
        "第二，项目把扩散结果设计为共享空间结构。frames 与 cells 同时服务于热力格网绘制、传感器采样、源项反演和路径规划，减少了算法模块之间的数据割裂，使浓度场成为系统各环节共同使用的空间对象。",
        "第三，项目把源项反演结果转化为估计源点与概率圆。该表达方式比单点坐标更适合应急排查任务，能够把传感器观测、风场条件、候选源和可信范围统一显示在地图场景中。",
        "第四，项目采用 D* Lite 处理动态风险下的疏散路线。风险掩膜进入道路网络后转换为阻断节点和阻断边，路线计算直接响应浓度场变化，使路径规划具备应急避险语义。",
        "第五，项目将 YOLO11m 巡检图片检测纳入业务闭环。图片上传、人员目标检测、标注图展示、模型版本记录和 inspect_record 入库共同构成视觉感知链路，丰富了固定传感器之外的现场信息来源。",
        "第六，项目采用 Docker Compose 与 Nginx 组织多服务部署。前端、后端、算法、YOLO 和 MySQL 通过统一入口和代理路径协同运行，使软件系统具备较强的工程复现能力。",
    ])
    in_body = False
    heading(doc, "参考文献", 1)
    refs = [
        "[1] 全国人民代表大会常务委员会. 中华人民共和国安全生产法[Z]. 2021年修正.",
        "[2] 国务院. “十四五”国家应急体系规划[Z]. 国发〔2021〕36号, 2021.",
        "[3] 国务院. “十四五”数字经济发展规划[Z]. 国发〔2021〕29号, 2021.",
        "[4] 中共中央, 国务院. 数字中国建设整体布局规划[Z]. 2023.",
        "[5] 自然资源部. 新型基础测绘与地理信息公共服务相关政策资料[EB/OL].",
        "[6] GB/T 50493—2019. 石油化工可燃气体和有毒气体检测报警设计标准[S]. 北京: 中国标准出版社, 2019.",
        "[7] RAISSI M, PERDIKARIS P, KARNIADAKIS G E. Physics-informed neural networks[J]. Journal of Computational Physics, 2019, 378: 686-707.",
        "[8] KOENIG S, LIKHACHEV M. D* Lite[C]//AAAI. Menlo Park, CA: AAAI Press, 2002: 476-483.",
        "[9] 张建文, 卢世林, 冯磊磊. 基于复合形算法的危险气体泄漏溯源研究[J]. 中国安全科学学报, 2024, 34(10): 58-63.",
        "[10] OpenStreetMap contributors. OpenStreetMap data[DB/OL]. Open Database License.",
        "[11] EPSG Geodetic Parameter Dataset. EPSG:4490 China Geodetic Coordinate System 2000[DB/OL].",
        "[12] SuperMap Software Co., Ltd. SuperMap iPortal 产品与技术资料[EB/OL].",
    ]
    for ref in refs:
        para(doc, ref)
    heading(doc, "附录：数据来源说明", 1)
    for item in [
        "公开地图数据覆盖区域来自 OSM/Overpass 元数据，_source.json 记录 bbox、source_url、license、fetched_at 和 counts。",
        "天地图相关能力为 WMTS 影像与注记代理接入，本地 real-park-dom.jpg 承担固定场景底图；设施、企业、道路等空间对象来自 OSM/Overpass。",
        "传感器读数以 source=simulation 标注仿真采样来源，和风天气以 source=real:qweather 标注第三方天气来源。",
        "YOLO 模块用于 JPEG/PNG 巡检图片人员检测，模型 ID、模型版本、输入类型和 requestId 写入识别结果。",
        "Prairie Grass、D6589、BTEX 的验证结果依据本地验证报告记录，验证矩阵按数据集、指标和结果组织。",
    ]:
        para(doc, item)

    update_fields(doc)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUT)
    return body_chars


if __name__ == "__main__":
    chars = build_doc()
    print(f"{OUT} 正文字数：{chars}")
