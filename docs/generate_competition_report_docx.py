from __future__ import annotations

from datetime import date
import json
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "策划书.docx"
FALLBACK_OUT = ROOT / "docs" / "策划书-正式修订版.docx"
FIG_DIR = ROOT / "docs" / "assets" / "report_figures"


body_chars = 0
in_body = False


def count(text: str) -> None:
    global body_chars
    if in_body:
        body_chars += len(text.replace("\n", ""))


def font(run, east="宋体", west="Times New Roman", size=12, bold=False, color="000000"):
    run.font.name = west
    run.font.size = Pt(size)
    run.bold = bold
    run.font.color.rgb = RGBColor.from_string(color)
    run._element.rPr.rFonts.set(qn("w:eastAsia"), east)


def para(doc, text: str, *, style=None, align=None, indent=True, east="宋体", size=12, bold=False):
    p = doc.add_paragraph(style=style)
    p.paragraph_format.line_spacing = 1.25
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    if indent:
        p.paragraph_format.first_line_indent = Cm(0.74)
    if align is not None:
        p.alignment = align
    r = p.add_run(text)
    font(r, east=east, size=size, bold=bold)
    count(text)
    return p


def heading(doc, text: str, level: int):
    p = doc.add_paragraph(style=f"Heading {level}")
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.25
    r = p.add_run(text)
    font(r, east="黑体", size={1: 16, 2: 14, 3: 12}.get(level, 12), bold=True, color="000000")
    count(text)
    return p


def field(paragraph, instr: str):
    run = paragraph.add_run()
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instr_text = OxmlElement("w:instrText")
    instr_text.set(qn("xml:space"), "preserve")
    instr_text.text = instr
    separate = OxmlElement("w:fldChar")
    separate.set(qn("w:fldCharType"), "separate")
    text = OxmlElement("w:t")
    text.text = "更新域后生成目录"
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._r.append(begin)
    run._r.append(instr_text)
    run._r.append(separate)
    run._r.append(text)
    run._r.append(end)


def set_update_fields(doc: Document):
    update = OxmlElement("w:updateFields")
    update.set(qn("w:val"), "true")
    doc.settings._element.append(update)


def set_cell_border(cell, **kwargs):
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    borders = tc_pr.first_child_found_in("w:tcBorders")
    if borders is None:
        borders = OxmlElement("w:tcBorders")
        tc_pr.append(borders)
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        edge_data = kwargs.get(edge)
        tag = "w:{}".format(edge)
        element = borders.find(qn(tag))
        if element is None:
            element = OxmlElement(tag)
            borders.append(element)
        if edge_data:
            for key, value in edge_data.items():
                element.set(qn(f"w:{key}"), str(value))
        else:
            element.set(qn("w:val"), "nil")


def tri_table(doc: Document, headers: list[str], rows: list[list[str]]):
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = True
    top = {"val": "single", "sz": "12", "color": "000000"}
    mid = {"val": "single", "sz": "8", "color": "000000"}
    bottom = {"val": "single", "sz": "12", "color": "000000"}
    for i, h in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(h)
        font(r, east="黑体", size=10.5, bold=True)
        count(h)
        set_cell_border(cell, top=top, bottom=mid)
    for row_i, row in enumerate(rows, start=1):
        cells = table.add_row().cells
        for col_i, value in enumerate(row):
            p = cells[col_i].paragraphs[0]
            r = p.add_run(value)
            font(r, east="宋体", size=10.5)
            count(value)
            set_cell_border(cells[col_i], bottom=bottom if row_i == len(rows) else None)
    return table


def formula(doc, name: str, text: str, explain: str):
    para(doc, f"{name}：{text}", east="Times New Roman", indent=True)
    para(doc, explain)


def code_block(doc, text: str):
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.0
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run(text)
    font(r, east="Consolas", west="Consolas", size=9)
    count(text)


def get_font(size: int, bold: bool = False):
    candidates = [
        Path("C:/Windows/Fonts/simhei.ttf") if bold else Path("C:/Windows/Fonts/simsun.ttc"),
        Path("C:/Windows/Fonts/msyhbd.ttc") if bold else Path("C:/Windows/Fonts/msyh.ttc"),
        Path("C:/Windows/Fonts/arial.ttf"),
    ]
    for path in candidates:
        if path.exists():
            return ImageFont.truetype(str(path), size=size)
    return ImageFont.load_default()


def draw_center(draw, xy, text, fnt, fill=(0, 0, 0)):
    box = draw.textbbox((0, 0), text, font=fnt)
    x = xy[0] - (box[2] - box[0]) / 2
    y = xy[1] - (box[3] - box[1]) / 2
    draw.text((x, y), text, font=fnt, fill=fill)


def draw_box(draw, box, text, fill, outline=(30, 30, 30), fnt=None):
    draw.rounded_rectangle(box, radius=14, fill=fill, outline=outline, width=2)
    lines = text.split("\n")
    fnt = fnt or get_font(22)
    total_h = sum(draw.textbbox((0, 0), line, font=fnt)[3] for line in lines) + (len(lines) - 1) * 6
    y = (box[1] + box[3] - total_h) / 2
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=fnt)
        draw.text(((box[0] + box[2] - (bbox[2] - bbox[0])) / 2, y), line, font=fnt, fill=(0, 0, 0))
        y += (bbox[3] - bbox[1]) + 6


def arrow(draw, start, end, fill=(60, 60, 60), width=4):
    draw.line([start, end], fill=fill, width=width)
    import math
    angle = math.atan2(end[1] - start[1], end[0] - start[0])
    size = 12
    p1 = (end[0] - size * math.cos(angle - 0.45), end[1] - size * math.sin(angle - 0.45))
    p2 = (end[0] - size * math.cos(angle + 0.45), end[1] - size * math.sin(angle + 0.45))
    draw.polygon([end, p1, p2], fill=fill)


def feature_coords(geom):
    if not geom:
        return []
    typ = geom.get("type")
    coords = geom.get("coordinates", [])
    if typ == "Point":
        return [coords]
    if typ == "LineString":
        return coords
    if typ == "Polygon":
        return coords[0] if coords else []
    if typ == "MultiPolygon":
        return [pt for poly in coords for ring in poly[:1] for pt in ring]
    return []


def make_figures():
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    title_font = get_font(34, True)
    h_font = get_font(24, True)
    font22 = get_font(22)
    font18 = get_font(18)
    small = get_font(16)

    # Figure 1: OSM public data coverage rendered from local GeoJSON.
    fig1 = FIG_DIR / "fig1_osm_public_data_coverage.png"
    img = Image.new("RGB", (1400, 850), "white")
    draw = ImageDraw.Draw(img)
    draw.text((40, 28), "公开地图数据覆盖区域与局部坐标原点", font=title_font, fill=(0, 0, 0))
    source = json.loads((ROOT / "my-code" / "datasets" / "processed" / "park_layout" / "_source.json").read_text(encoding="utf-8"))
    south, west, north, east = source["bbox"]
    margin_l, margin_t, margin_r, margin_b = 90, 110, 90, 95
    w, h = 1400 - margin_l - margin_r, 850 - margin_t - margin_b

    def xy(lon, lat):
        x = margin_l + (lon - west) / (east - west) * w
        y = margin_t + (north - lat) / (north - south) * h
        return (x, y)

    draw.rectangle([margin_l, margin_t, margin_l + w, margin_t + h], outline=(90, 90, 90), width=2, fill=(246, 249, 247))
    base = ROOT / "my-code" / "datasets" / "processed" / "park_layout"
    layers = [
        ("park_zone.geojson", (186, 220, 190), (126, 170, 130), "区块"),
        ("enterprise.geojson", None, (65, 105, 180), "企业"),
        ("road.geojson", None, (125, 125, 125), "道路"),
        ("facility.geojson", (237, 178, 105), (166, 100, 45), "设施"),
    ]
    for filename, fill, outline, _ in layers:
        data = json.loads((base / filename).read_text(encoding="utf-8"))
        for feat in data.get("features", []):
            geom = feat.get("geometry", {})
            coords = feature_coords(geom)
            pts = [xy(c[0], c[1]) for c in coords if isinstance(c, list) and len(c) >= 2]
            if len(pts) < 2:
                continue
            if geom.get("type") in ("Polygon", "MultiPolygon") and len(pts) > 2:
                if fill:
                    draw.polygon(pts, fill=fill, outline=outline)
                else:
                    draw.line(pts + [pts[0]], fill=outline, width=2)
            else:
                draw.line(pts, fill=outline, width=2)
    origin = source.get("map_window_origin") or source.get("origin") or {}
    ox, oy = xy(origin["originLongitude"], origin["originLatitude"])
    draw.ellipse([ox - 9, oy - 9, ox + 9, oy + 9], fill=(190, 45, 45), outline=(120, 20, 20))
    draw.text((ox + 14, oy - 18), "局部坐标原点\n118.776725E, 32.274449N", font=small, fill=(120, 20, 20))
    legend_x, legend_y = 990, 130
    legend = [("区块", (186, 220, 190)), ("企业边界", (65, 105, 180)), ("道路", (125, 125, 125)), ("设施", (237, 178, 105)), ("原点", (190, 45, 45))]
    draw.rounded_rectangle([legend_x, legend_y, 1320, legend_y + 190], radius=10, fill=(255, 255, 255), outline=(120, 120, 120))
    draw.text((legend_x + 18, legend_y + 12), "图例", font=h_font, fill=(0, 0, 0))
    for i, (name, color) in enumerate(legend):
        y0 = legend_y + 55 + i * 25
        draw.rectangle([legend_x + 22, y0, legend_x + 45, y0 + 14], fill=color, outline=(80, 80, 80))
        draw.text((legend_x + 55, y0 - 4), name, font=small, fill=(0, 0, 0))
    draw.text((40, 805), "数据：OpenStreetMap contributors，ODbL；本地图由本地 GeoJSON 重新绘制，不含在线瓦片截图。", font=small, fill=(70, 70, 70))
    img.save(fig1)

    # Figure 2: coordinate and service chain.
    fig2 = FIG_DIR / "fig2_coordinate_service_chain.png"
    img = Image.new("RGB", (1400, 780), "white")
    draw = ImageDraw.Draw(img)
    draw.text((40, 30), "CGCS2000—Web 墨卡托—算法服务空间链路", font=title_font, fill=(0, 0, 0))
    boxes = [
        ((70, 160, 330, 270), "CGCS2000\nEPSG:4490\n经纬度"),
        ((430, 160, 690, 270), "Web 墨卡托\nEPSG:3857\n平面米"),
        ((790, 160, 1050, 270), "园区局部米\nx向东 y向南\n原点锚定"),
        ((430, 410, 690, 520), "Canvas 二维\n浓度/路径/点位"),
        ((790, 410, 1050, 520), "iClient3D 三维\n白模/柱体/概率圆"),
        ((1070, 410, 1330, 520), "FastAPI 算法\n扩散/溯源/规划"),
    ]
    for b, txt in boxes:
        draw_box(draw, b, txt, (226, 238, 248), fnt=font22)
    arrow(draw, (330, 215), (430, 215))
    arrow(draw, (690, 215), (790, 215))
    arrow(draw, (920, 270), (560, 410))
    arrow(draw, (920, 270), (920, 410))
    arrow(draw, (1050, 465), (1070, 465))
    draw.text((105, 610), "关键参数：originLongitude=118.776725，originLatitude=32.274449，baseAltitude=18m，EARTH_RADIUS=6378137m", font=font18, fill=(0, 0, 0))
    draw.text((105, 655), "依据：EPSG:4490 定义、frontend/src/data/coordinate.js、algorithm/api_server.py", font=font18, fill=(70, 70, 70))
    img.save(fig2)

    # Figure 3: D* Lite workflow.
    fig3 = FIG_DIR / "fig3_dstar_lite_workflow.png"
    img = Image.new("RGB", (1400, 820), "white")
    draw = ImageDraw.Draw(img)
    draw.text((40, 30), "D* Lite 动态疏散路径规划流程", font=title_font, fill=(0, 0, 0))
    items = [
        ((70, 150, 300, 250), "道路/出口\n输入"),
        ((360, 150, 590, 250), "构建图结构\nGraph"),
        ((650, 150, 880, 250), "浓度帧生成\nDangerMask"),
        ((940, 150, 1170, 250), "blocked_nodes\nblocked_edges"),
        ((360, 390, 590, 490), "初始化 g/rhs\n目标 rhs=0"),
        ((650, 390, 880, 490), "优先队列键值\nmin(g,rhs)+h+km"),
        ((940, 390, 1170, 490), "增量搜索\n更新受影响节点"),
        ((650, 620, 880, 720), "路线输出\n距离/耗时/状态"),
    ]
    for b, txt in items:
        draw_box(draw, b, txt, (236, 244, 228), fnt=font22)
    for s, e in [((300, 200), (360, 200)), ((590, 200), (650, 200)), ((880, 200), (940, 200)), ((475, 250), (475, 390)), ((765, 250), (765, 390)), ((1055, 250), (1055, 390)), ((590, 440), (650, 440)), ((880, 440), (940, 440)), ((1055, 490), (770, 620))]:
        arrow(draw, s, e)
    draw.text((110, 760), "依据：Koenig & Likhachev, D* Lite, AAAI 2002；本项目实现见 algorithm/planning/dstar_lite.py。", font=font18, fill=(70, 70, 70))
    img.save(fig3)

    # Figure 4: deployment topology.
    fig4 = FIG_DIR / "fig4_docker_nginx_topology.png"
    img = Image.new("RGB", (1400, 820), "white")
    draw = ImageDraw.Draw(img)
    draw.text((40, 30), "Docker Compose 与 Nginx 部署拓扑", font=title_font, fill=(0, 0, 0))
    items = [
        ((80, 130, 310, 230), "浏览器\nVue 前端"),
        ((420, 130, 680, 230), "Nginx\n80/443"),
        ((800, 80, 1080, 180), "/api/\nbackend:8081"),
        ((800, 230, 1080, 330), "/algorithm-api/\nalgorithm:8000"),
        ((800, 380, 1080, 480), "YOLO 服务\n8001"),
        ((1130, 80, 1340, 180), "MySQL 8\n3306"),
        ((1130, 230, 1340, 330), "FastAPI\n扩散/溯源/规划"),
        ((1130, 380, 1340, 480), "polo.py\n图片检测"),
    ]
    fills = [(245, 240, 225), (225, 238, 248), (232, 245, 238), (232, 245, 238), (232, 245, 238), (248, 235, 235), (238, 232, 248), (238, 232, 248)]
    for (b, txt), fillc in zip(items, fills):
        draw_box(draw, b, txt, fillc, fnt=font22)
    for s, e in [((310, 180), (420, 180)), ((680, 165), (800, 130)), ((680, 180), (800, 280)), ((960, 130), (1130, 130)), ((960, 280), (1130, 280)), ((960, 430), (1130, 430)), ((940, 130), (1220, 130))]:
        arrow(draw, s, e)
    draw.text((100, 590), "安全配置：ALGORITHM_API_KEY、JWT_SECRET、数据库密码通过环境变量注入；算法服务由 Nginx 传递 X-API-Key。", font=font18, fill=(0, 0, 0))
    draw.text((100, 635), "依据：my-code/deploy/docker-compose.yml、deploy/nginx/default.conf、frontend/vite.config.ts。", font=font18, fill=(70, 70, 70))
    img.save(fig4)

    # Figure 5: overall emergency workflow.
    fig5 = FIG_DIR / "fig5_emergency_workflow.png"
    img = Image.new("RGB", (1400, 860), "white")
    draw = ImageDraw.Draw(img)
    draw.text((40, 30), "危险气体泄漏应急业务流程", font=title_font, fill=(0, 0, 0))
    boxes = [
        ((80, 135, 310, 235), "创建场景\n源点/气体/源强"),
        ((390, 135, 620, 235), "环境参数\n风速/风向/稳定度"),
        ((700, 135, 930, 235), "扩散模拟\n浓度时序帧"),
        ((1010, 135, 1240, 235), "传感器观测\n仿真采样/阈值"),
        ((1010, 370, 1240, 470), "泄漏源反演\n估计点/概率圆"),
        ((700, 370, 930, 470), "路径规划\nD* Lite 避险"),
        ((390, 370, 620, 470), "二维/三维展示\nCanvas/iClient3D"),
        ((80, 370, 310, 470), "告警与记录\n处置留痕"),
    ]
    for b, txt in boxes:
        draw_box(draw, b, txt, (232, 242, 252), fnt=font22)
    for s, e in [
        ((310, 185), (390, 185)),
        ((620, 185), (700, 185)),
        ((930, 185), (1010, 185)),
        ((1125, 235), (1125, 370)),
        ((1010, 420), (930, 420)),
        ((700, 420), (620, 420)),
        ((390, 420), (310, 420)),
    ]:
        arrow(draw, s, e)
    draw.rounded_rectangle([145, 590, 1260, 725], radius=18, fill=(248, 248, 240), outline=(145, 145, 120), width=2)
    draw.text((185, 615), "数据边界：传感器读数以 source=simulation 标注；天气数据以 source=real:qweather 标注；OSM 为空间底图与设施众包要素。", font=font18, fill=(0, 0, 0))
    draw.text((185, 660), "接口边界：扩散、溯源、规划结果由 FastAPI 实时返回，当前不持久化到 MySQL。", font=font18, fill=(0, 0, 0))
    draw.text((90, 800), "依据：docs/申报书-开发技术报告.md、algorithm/api_server.py、frontend 智慧地图与三维页面。", font=font18, fill=(70, 70, 70))
    img.save(fig5)

    # Figure 6: multi-source data flow and source tagging.
    fig6 = FIG_DIR / "fig6_multisource_data_flow.png"
    img = Image.new("RGB", (1400, 880), "white")
    draw = ImageDraw.Draw(img)
    draw.text((40, 30), "多源空间数据接入与来源标注流程", font=title_font, fill=(0, 0, 0))
    left = [
        ((70, 130, 315, 220), "天地图 WMTS\nimg_w / cia_w"),
        ((70, 270, 315, 360), "OSM / Overpass\n设施/企业/道路/区块"),
        ((70, 410, 315, 500), "和风天气 API\n风速/风向/温湿度"),
        ((70, 550, 315, 640), "GB/T 50493-2019\n规则布点"),
    ]
    for b, txt in left:
        draw_box(draw, b, txt, (245, 238, 226), fnt=font22)
    middle = [
        ((470, 160, 720, 250), "坐标统一\nEPSG:4490 + 局部米"),
        ((470, 330, 720, 420), "数据台账\nsource 字段"),
        ((470, 500, 720, 590), "后端服务\n/api/scene/*"),
    ]
    for b, txt in middle:
        draw_box(draw, b, txt, (228, 242, 232), fnt=font22)
    right = [
        ((870, 170, 1135, 260), "二维 Canvas\n点位/浓度/路径"),
        ((870, 340, 1135, 430), "三维 iClient3D\n白模/传感器/柱体"),
        ((870, 510, 1135, 600), "算法服务\n扩散/溯源/规划"),
    ]
    for b, txt in right:
        draw_box(draw, b, txt, (228, 236, 250), fnt=font22)
    for s in [(315, 175), (315, 315), (315, 455), (315, 595)]:
        arrow(draw, s, (470, 205 if s[1] < 250 else 375 if s[1] < 500 else 545))
    arrow(draw, (720, 205), (870, 215))
    arrow(draw, (720, 375), (870, 385))
    arrow(draw, (720, 545), (870, 555))
    draw.text((150, 760), "关键标注：OSM=公开众包地理要素；source=real:qweather=第三方天气；source=simulation=仿真读数。", font=font18, fill=(0, 0, 0))
    draw.text((150, 805), "依据：park_layout/_source.json、vite.config.ts、surveying-engineering-summary.md、数据库 source 字段规则。", font=font18, fill=(70, 70, 70))
    img.save(fig6)

    # Figure 7: diffusion-inversion-planning algorithm chain.
    fig7 = FIG_DIR / "fig7_algorithm_chain.png"
    img = Image.new("RGB", (1400, 920), "white")
    draw = ImageDraw.Draw(img)
    draw.text((40, 30), "扩散—溯源—规划算法链路", font=title_font, fill=(0, 0, 0))
    rows = [
        [((70, 130, 290, 220), "源项参数\n位置/源强/时长"), ((360, 130, 580, 220), "气象参数\n风速/风向/稳定度"), ((650, 130, 870, 220), "5m 网格\n障碍/道路约束"), ((940, 130, 1160, 220), "浓度场\nframes/cells")],
        [((70, 360, 290, 450), "传感器观测\n浓度/到达时间"), ((360, 360, 580, 450), "粗搜索\n50m 候选网格"), ((650, 360, 870, 450), "EKI\n100 成员"), ((940, 360, 1160, 450), "粒子滤波\n12000 粒子")],
        [((360, 610, 580, 700), "泄漏源结果\n估计点/概率圆"), ((650, 610, 870, 700), "风险掩膜\nblocked 节点/边"), ((940, 610, 1160, 700), "D* Lite\n动态路径")],
    ]
    for row in rows:
        for b, txt in row:
            draw_box(draw, b, txt, (238, 238, 250), fnt=font22)
    for s, e in [
        ((290, 175), (360, 175)), ((580, 175), (650, 175)), ((870, 175), (940, 175)),
        ((1050, 220), (180, 360)), ((290, 405), (360, 405)), ((580, 405), (650, 405)), ((870, 405), (940, 405)),
        ((1050, 450), (470, 610)), ((580, 655), (650, 655)), ((870, 655), (940, 655)),
    ]:
        arrow(draw, s, e)
    draw.text((80, 805), "验证表达：Prairie Grass 只写 Sy 横风向宽度；D6589 FAC2=0.30 写为浓度形状未通过；BTEX 500m 检查未通过。", font=font18, fill=(0, 0, 0))
    draw.text((80, 850), "依据：docs/algorithm-verification-report.md、algorithm/diffusion、algorithm/inversion、algorithm/planning。", font=font18, fill=(70, 70, 70))
    img.save(fig7)

    # Figure 8: YOLO inspection image flow.
    fig8 = FIG_DIR / "fig8_yolo_inspection_flow.png"
    img = Image.new("RGB", (1400, 820), "white")
    draw = ImageDraw.Draw(img)
    draw.text((40, 30), "巡检图片人员检测与记录入库流程", font=title_font, fill=(0, 0, 0))
    boxes = [
        ((70, 150, 295, 245), "巡检图片\nJPEG/PNG"),
        ((365, 150, 590, 245), "Java 后端\n上传/转发"),
        ((660, 150, 885, 245), "YOLO 服务\n/api/analysis/person"),
        ((955, 150, 1180, 245), "结构化结果\nbbox/confidence"),
        ((955, 420, 1180, 515), "inspect_record\n识别记录"),
        ((660, 420, 885, 515), "前端页面\n标注图/目标列表"),
        ((365, 420, 590, 515), "模型台账\nmanifest.json"),
    ]
    for b, txt in boxes:
        draw_box(draw, b, txt, (246, 236, 232), fnt=font22)
    for s, e in [((295, 198), (365, 198)), ((590, 198), (660, 198)), ((885, 198), (955, 198)), ((1065, 245), (1065, 420)), ((955, 468), (885, 468)), ((660, 468), (590, 468))]:
        arrow(draw, s, e)
    arrow(draw, (775, 245), (480, 420))
    draw.text((105, 665), "工程边界：当前模块为图片检测，不写成视频流识别；未形成带标注真实验证集的 mAP/precision/recall 报告。", font=font18, fill=(0, 0, 0))
    draw.text((105, 710), "依据：algorithm/polo.py、models/manifest.json、ImageAnalysisController.java、inspect_record 表。", font=font18, fill=(70, 70, 70))
    img.save(fig8)

    return fig1, fig2, fig3, fig4, fig5, fig6, fig7, fig8


def add_figure(doc, image_path: Path, caption: str):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    run.add_picture(str(image_path), width=Cm(14.8))
    cap = para(doc, caption, align=WD_ALIGN_PARAGRAPH.CENTER, indent=False, size=10.5)
    cap.paragraph_format.first_line_indent = None


def build():
    global in_body
    fig1, fig2, fig3, fig4, fig5, fig6, fig7, fig8 = make_figures()
    doc = Document()
    section = doc.sections[0]
    section.page_width = Cm(21)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.54)
    section.bottom_margin = Cm(2.54)
    section.left_margin = Cm(3.0)
    section.right_margin = Cm(2.7)

    for name in ["Normal", "Heading 1", "Heading 2", "Heading 3"]:
        s = doc.styles[name]
        s.font.name = "Times New Roman"
        s.font.size = Pt(12)
        s.font.color.rgb = RGBColor(0, 0, 0)
        s._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体" if name == "Normal" else "黑体")

    para(doc, "项目技术报告", align=WD_ALIGN_PARAGRAPH.CENTER, indent=False, east="黑体", size=22, bold=True)
    para(doc, "智孪安澜——融合多源感知、扩散溯源与疏散决策的化工园区数字孪生平台", align=WD_ALIGN_PARAGRAPH.CENTER, indent=False, east="黑体", size=16, bold=True)
    para(doc, "全国大学生测绘学科创新创业智能大赛·开发设计竞赛·创新开发比赛", align=WD_ALIGN_PARAGRAPH.CENTER, indent=False, size=13)
    para(doc, f"日期：{date.today().isoformat()}", align=WD_ALIGN_PARAGRAPH.CENTER, indent=False, size=12)
    doc.add_page_break()

    para(doc, "目录", align=WD_ALIGN_PARAGRAPH.CENTER, indent=False, east="黑体", size=16, bold=True)
    toc = doc.add_paragraph()
    toc.paragraph_format.space_before = Pt(0)
    toc.paragraph_format.space_after = Pt(0)
    field(toc, r'TOC \o "1-3" \h \z \u')
    doc.add_page_break()

    in_body = True
    heading(doc, "摘要", 1)
    para(doc, "本项目面向化工园区危险气体泄漏应急场景，构建由空间基准、公开地图数据、扩散模拟、泄漏源反演、动态疏散规划、图像识别和数字孪生展示组成的软件系统。系统采用 CGCS2000 大地坐标系（EPSG:4490）组织经纬度数据，以 Web 墨卡托投影（EPSG:3857）完成局部米坐标与经纬度之间的换算；前端使用 Vue3、TypeScript、Canvas 和 SuperMap iClient3D for WebGL，后端使用 Spring Boot、MyBatis 和 MySQL，算法服务使用 FastAPI、NumPy、SciPy、PyTorch 与 Ultralytics YOLO11m。")
    para(doc, "项目的演示区域基于公开地图数据覆盖的南京江北新材料科技园周边范围构建。天地图在系统中作为在线影像与注记底图，OpenStreetMap 通过 Overpass API 提供设施、企业、道路和区块等众包地理要素。该数据来源适合软件功能验证和空间分析流程展示，但不等同于园区官方测绘成果，也不等同于现场实测装置坐标。报告据此把数据来源、算法验证和工程边界写入“数据来源与适用范围”章节，正文避免使用内部审查式表述。")
    tri_table(doc, ["模块", "实现依据", "报告表述"], [
        ["空间基准", "coordinate.js 中 GEO_REFERENCE、Web 墨卡托正反投影、baseAltitude=18m", "统一坐标框架"],
        ["地图数据", "天地图 WMTS 代理、OSM/Overpass、park_layout/_source.json", "公开地图数据覆盖区域"],
        ["算法服务", "algorithm/api_server.py 暴露扩散、溯源、规划接口", "FastAPI 算法服务"],
        ["图像识别", "polo.py 与 models/manifest.json 限定 JPEG/PNG", "巡检图片人员检测"],
    ])
    add_figure(doc, fig5, "图1 危险气体泄漏应急业务流程。依据：本项目扩散模拟、源项反演、D* Lite 规划、二维/三维展示和记录入库链路。")

    heading(doc, "一、研究背景与国内外现状", 1)
    heading(doc, "1.1 研究背景", 2)
    para(doc, "化工园区应急处置的核心问题具有明显空间属性。泄漏源位置决定污染物初始释放点，风速、风向和稳定度决定浓度场扩散方向，建筑、道路和装置分布影响高风险区域与通行路径，人员撤离方案又依赖道路网络和动态风险分布。仅依靠视频监控、台账查询或静态平面图，难以把“泄漏点、浓度场、传感器、道路和人员路径”放在同一空间框架中分析。")
    para(doc, "测绘地理信息技术在该类场景中的价值不局限于底图显示。统一坐标基准解决多源数据叠加问题，地图数据采集解决园区空间对象建模问题，空间插值与扩散计算解决浓度场表达问题，路径规划解决风险约束下的网络分析问题，三维可视化解决应急态势表达问题。本项目围绕这些环节组织软件系统，使测绘技术贯穿从数据组织到决策展示的全过程。")
    heading(doc, "1.2 国内外现状", 2)
    para(doc, "气体扩散建模方面，工程应用常见方法包括高斯烟羽模型、烟团模型、数值平流扩散模型以及高保真 CFD。高斯类模型计算效率高，适合快速估计；CFD 细节表达能力强，但算力和建模成本较高；物理信息神经网络和代理模型近年来用于降低重复仿真的时间成本。源项反演方面，集合卡尔曼反演、粒子滤波和优化搜索常用于根据传感器观测估计泄漏位置与源强。路径规划方面，D* Lite 适合在环境代价发生变化时进行增量重规划。")
    para(doc, "国内化工园区数字化建设强调安全风险管控、监测报警和应急联动。GB/T 50493—2019 为可燃气体和有毒气体检测报警布点提供工程依据，CGCS2000 是国内测绘成果组织的法定坐标基准。SuperMap 等国产 GIS 平台为二维、三维地理可视化提供了工程工具。本项目在上述技术基础上，重点实现坐标基准、公开地图数据、扩散溯源算法和 Web 端数字孪生的集成。")

    heading(doc, "二、数据来源与适用范围", 1)
    heading(doc, "2.1 公开地图数据来源", 2)
    para(doc, "系统使用的园区空间对象来自 OpenStreetMap 众包数据，获取工具为 my-code/tools/fetch_park_layout_from_osm.py。该脚本通过 Overpass API 在 bbox=[32.20,118.76,32.30,118.88] 范围内抓取工业区块、企业、设施和道路，并在 my-code/datasets/processed/park_layout/_source.json 中记录数据源、许可证、要素数量和局部坐标原点。该元数据记录显示 park_zone 为 40、enterprise 为 22、facility 为 324、road 为 895，原点经纬度为 118.776725、32.274449。")
    para(doc, "天地图在本系统中的作用是影像底图和中文注记底图。前端 vite.config.ts 配置 /tianditu 代理，将 img_w、cia_w 等 WMTS 请求转发到天地图服务；系统没有把天地图写成园区专题设施数据源。正式报告采用“公开地图数据覆盖区域”这一表述，避免把 OSM 众包要素或天地图影像误写成园区官方公开数据。")
    add_figure(doc, fig1, "图2 公开地图数据覆盖区域示意图。数据来源：OpenStreetMap contributors（ODbL），由本项目本地 GeoJSON 重新绘制；不含天地图在线瓦片截图。")
    heading(doc, "2.2 数据适用范围", 2)
    para(doc, "公开地图数据可用于软件原型开发、空间分析流程展示、地图叠加、坐标换算验证和应急算法演示。其优势是来源公开、坐标可追溯、可重复抓取、便于评审复现。其限制是要素完整性、装置属性、边界精度和更新时间受众包数据质量影响，不能替代现场测绘、企业设备台账或监管部门数据。")
    para(doc, "传感器点位在项目中由规则生成并进入系统展示，读数链路以 simulation 标注仿真采样；和风天气数据以 real:qweather 标注真实第三方天气来源。该区分使平台能演示从地图对象、环境参数、浓度场到应急路径的流程，同时避免把仿真读数写成硬件实测。")
    tri_table(doc, ["数据项", "本地依据", "正式材料可写口径"], [
        ["天地图", "vite.config.ts 的 /tianditu 代理", "在线影像与注记底图"],
        ["OSM 园区要素", "park_layout/_source.json，ODbL，40/22/324/895", "公开众包地理要素"],
        ["园区原点", "coordinate.js 与 _source.json", "公开地图数据窗口局部坐标原点"],
        ["传感器读数", "sensor_reading/source 规则", "仿真采样数据"],
        ["气象数据", "environment_reading/source=real:qweather", "第三方天气 API 数据"],
    ])
    add_figure(doc, fig6, "图3 多源空间数据接入与来源标注流程。依据：park_layout/_source.json、vite.config.ts、数据库 source 字段与 /api/scene/* 接口。")

    heading(doc, "三、系统总体设计", 1)
    heading(doc, "3.1 坐标基准与空间框架", 2)
    para(doc, "系统采用 CGCS2000 大地坐标系（EPSG:4490）作为经纬度数据的表达基准，局部米坐标用于前端地图绘制、算法网格和路径规划。frontend/src/data/coordinate.js 中定义了 MAP_WIDTH_METERS=1587.2、MAP_HEIGHT_METERS=947.2、originLongitude=118.776725、originLatitude=32.274449、baseAltitude=18 和 EARTH_RADIUS=6378137。")
    para(doc, "局部米坐标与经纬度之间通过 Web 墨卡托完成正反投影。worldToGeo 将局部米坐标叠加到原点墨卡托坐标后反投影为经纬度，geoToWorld 将经纬度投影到墨卡托平面后减去原点偏移。该方法使前端 Canvas、三维场景和算法网格共享同一套空间参照。")
    formula(doc, "Web 墨卡托投影", "x=Rλ，y=R ln[tan(π/4+φ/2)]", "式中 R 为 6378137m，λ 与 φ 为经纬度弧度值；反投影用于把墨卡托平面坐标恢复为 CGCS2000 经纬度。")
    add_figure(doc, fig2, "图4 CGCS2000—Web 墨卡托—局部米坐标链路。依据：EPSG:4490 坐标系定义、frontend/src/data/coordinate.js 与 algorithm/api_server.py。")
    heading(doc, "3.2 FastAPI 算法服务架构", 2)
    para(doc, "Python 算法服务入口为 algorithm/api_server.py。该文件把扩散模拟、源项反演、粒子滤波和 D* Lite 疏散规划集成在统一 FastAPI 服务中，主要接口包括 /api/diffusion/simulate、/api/inversion/coarse-search、/api/inversion/solve、/api/inversion/particle-filter、/api/planning/evacuation 和 /api/health。服务通过 require_api_key 进行接口鉴权，生产环境由 Nginx 在 /algorithm-api/ 路径下反向代理。")
    para(doc, "系统后端使用 Spring Boot 作为业务服务层，负责用户、传感器、场景数据、巡检记录和告警信息等业务对象。前端通过 /api/ 访问 Java 后端，通过 /algorithm-api/ 访问算法服务。统一 JSON 外壳包含 code、message、data、ok、timestamp 和 requestId，便于前端显示状态和定位错误。")
    code_block(doc, "前端页面\n  ├─ /api/ → Spring Boot 后端 → MySQL\n  ├─ /algorithm-api/api/diffusion/simulate → FastAPI 扩散服务\n  ├─ /algorithm-api/api/inversion/* → FastAPI 溯源服务\n  └─ /algorithm-api/api/planning/evacuation → D* Lite 规划服务")
    heading(doc, "3.3 前端与数字孪生展示", 2)
    para(doc, "前端技术栈为 Vue3、TypeScript、Vite、Element Plus、Pinia、ECharts、Canvas 与 SuperMap iClient3D for WebGL。Canvas 承担二维智慧地图中设施、传感器、浓度格网、路径和交互图层绘制；ECharts 用于趋势统计；iClient3D 用于三维场景表达。三维白模根据 OSM 建筑轮廓和 building:levels 等标签拉伸，不写成倾斜摄影或实景三维成果。")

    heading(doc, "四、D* Lite 动态路径规划算法", 1)
    heading(doc, "4.1 算法设计", 2)
    para(doc, "路径规划模块位于 algorithm/planning/dstar_lite.py，规划器名称为 road-dstar-lite，基础行走速度常量为 1.35m/s。算法将道路对象转换为图结构，节点表示道路端点或交点，边表示可通行道路段。危险浓度区域通过 DangerMask 转换为 blockedNodeIds 和 blockedEdgeIds，规划过程对被阻断节点和边返回不可通行代价。")
    para(doc, "D* Lite 维护 gScore 与 rhsScore 两类状态。rhsScore 表示一步前瞻代价，gScore 表示当前代价估计。优先队列键值由 min(g,rhs)、启发式距离和 km 修正量组成；当起点变化或危险区域变化时，算法更新受影响节点，而不是重新构建全部搜索状态。")
    formula(doc, "D* Lite 键值", "k(s)=[min(g(s),rhs(s))+h(s_start,s)+k_m, min(g(s),rhs(s))]", "h 为节点到当前起点的启发式距离，km 为增量修正量，键值用于决定开放表中节点的处理顺序。")
    heading(doc, "4.2 工程流程", 2)
    para(doc, "规划接口接收道路、建筑出口、园区出口、浓度帧、气体类型和可选阻断掩膜。算法先解析地图比例尺，再为道路构建图结构，随后根据浓度帧生成危险掩膜。若起点或出口不在道路上，resolve_road_access 会把位置投影到可通行道路段。规划结果包括路线点列、距离、预计耗时、阻断节点数量、阻断边数量、重规划状态和推荐出口信息。")
    code_block(doc, "道路数据 → 图结构\n浓度帧 → DangerMask(blockedNodeIds, blockedEdgeIds)\n起点/出口 → 道路投影\nD* Lite 搜索 → 路径、距离、耗时、风险说明")
    add_figure(doc, fig3, "图5 D* Lite 动态疏散路径规划流程。依据：Koenig 与 Likhachev 的 D* Lite 算法论文及本项目 algorithm/planning/dstar_lite.py 实现。")
    heading(doc, "4.3 验证口径", 2)
    para(doc, "本地验证文档显示，路径规划已有离路入口/出口投影、高风险区域剔除和失败状态暴露等工程回归。该类测试可证明程序行为符合设计，但不能写成真实园区疏散演练验证。正式材料采用“构造路网与浓度场回归测试”表述，并把真实演练数据列为后续扩展。")
    add_figure(doc, fig7, "图6 扩散—溯源—规划算法链路。依据：docs/algorithm-verification-report.md 及 algorithm/diffusion、algorithm/inversion、algorithm/planning 源码。")

    heading(doc, "五、YOLO 巡检图像检测模块", 1)
    heading(doc, "5.1 模块定位", 2)
    para(doc, "YOLO 服务入口为 algorithm/polo.py，功能定位为巡检图片中的人员检测。服务加载 Ultralytics YOLO11m 权重，默认模型 ID 为 yolo11m-person-detector，模型路径由 YOLO_MODEL_PATH 指定，模型版本与输入类型记录在 models/manifest.json。该清单显示输入类型为 image/jpeg 和 image/png，任务为 patrol-image-person-detection。")
    para(doc, "服务接口为 /api/analysis/person，只接受 JPEG/PNG 图片。polo.py 中 _ALLOWED_CONTENT_TYPES 明确包含 image/jpeg、image/png、image/jpg，接口在不匹配时返回“仅支持 JPEG/PNG 图片”。推理过程使用 model.predict，限定 classes=[0] 检测 person 类，输出结构化目标、置信度、框坐标、标注图片、模型版本、配置版本和 requestId。")
    heading(doc, "5.2 工程边界", 2)
    para(doc, "当前模块可写为“巡检图片人员检测”，不能写为视频流识别。models/manifest.json 也记录了没有提交带标注的巡检车图片或视频验证集，模型版本只表示配置的检测器来源和权重版本，不构成真实识别精度报告。正式报告据此描述接口契约、版本治理和入库链路，不宣称 mAP、precision 或 recall 指标。")
    tri_table(doc, ["项目", "代码依据", "材料写法"], [
        ["输入类型", "polo.py 与 manifest.json", "JPEG/PNG 图片"],
        ["检测对象", "classes=[_PERSON_CLASS_ID]", "人员目标"],
        ["模型版本", "yolo11m-ultralytics-8.4.28-external-v1", "版本可追踪"],
        ["验证情况", "manifest notes", "未形成真实标注集精度报告"],
    ])
    add_figure(doc, fig8, "图7 巡检图片人员检测与记录入库流程。依据：algorithm/polo.py、models/manifest.json、ImageAnalysisController.java 与 inspect_record 表。")

    heading(doc, "六、Docker 与 Nginx 部署方案", 1)
    heading(doc, "6.1 容器编排", 2)
    para(doc, "部署配置位于 my-code/deploy/docker-compose.yml。Compose 文件定义 nginx、backend、algorithm、yolo 和 mysql 服务。backend 使用 deploy/backend/Dockerfile 构建 Spring Boot 服务，连接 mysql:3306；algorithm 使用 deploy/algorithm/Dockerfile 构建 FastAPI 算法服务，并映射 127.0.0.1:18080:8000；yolo 使用 Dockerfile.yolo.cpu 启动 algorithm.polo:app，映射 127.0.0.1:8001:8001；mysql 使用 mysql:8.0.42，并加载 init.sql、init_appuser.sql 和 sensor_data.sql。")
    para(doc, "Nginx 配置位于 deploy/nginx/default.conf。/api/ 路径代理到 backend:8081，/algorithm-api/ 路径先去除前缀，再代理到 algorithm:8000，同时注入 X-API-Key。前端开发环境中 vite.config.ts 也配置了算法代理与天地图代理，使本地开发与生产代理路径保持一致。")
    add_figure(doc, fig4, "图8 Docker Compose 与 Nginx 部署拓扑。依据：my-code/deploy/docker-compose.yml、deploy/nginx/default.conf 与 frontend/vite.config.ts。")
    heading(doc, "6.2 安全与配置", 2)
    para(doc, "部署变量包括 MYSQL_ROOT_PASSWORD、MYSQL_APP_PASSWORD、JWT_SECRET、ALGORITHM_API_KEY、ALGORITHM_REQUIRE_AUTH、ANALYSIS_SERVICE_URL、YOLO_MODEL_PATH、YOLO_DEVICE、YOLO_IMAGE_SIZE 和 YOLO_CONFIDENCE 等。真实密钥不写入代码仓库，生产环境通过环境变量或部署平台注入。算法服务默认启用 API Key 鉴权，Nginx 在代理层传递 X-API-Key。")
    tri_table(doc, ["服务", "端口或路径", "作用"], [
        ["nginx", "80", "前端静态文件与反向代理"],
        ["backend", "8081", "Spring Boot 业务接口"],
        ["algorithm", "8000 / 127.0.0.1:18080", "扩散、溯源、路径规划"],
        ["yolo", "8001", "巡检图片人员检测"],
        ["mysql", "3306", "业务数据库"],
    ])

    heading(doc, "七、实验与精度分析", 1)
    heading(doc, "7.1 坐标换算精度", 2)
    para(doc, "测绘工程量文档记录了原点 (0,0) 执行 worldToGeo 后再执行 geoToWorld 的往返闭合误差，结果为 1.9e-9m。该结果说明坐标换算函数在数值层面能够保持局部坐标与经纬度之间的一致性，适合支撑前端绘制、三维落点和算法网格叠加。")
    tri_table(doc, ["输入", "经纬度输出", "回算结果", "闭合误差"], [
        ["wx=0, wy=0", "118.776725°E, 32.274449°N", "x=0.0, y=0.0", "1.9e-9m"],
    ])
    heading(doc, "7.2 扩散与溯源验证", 2)
    para(doc, "算法验证报告显示，扩散模型使用 Prairie Grass 真实野外实验样本验证横风向扩散宽度 Sy，验证范围限于横风向扩散宽度，不能扩大为绝对浓度或完整事故级模型验证。D6589 弧线浓度形状指标平均 FAC2 未达到 0.5 阈值，材料中保留为浓度形状未通过。")
    para(doc, "源项反演方面，Prairie Grass/D6589 源点几何定位记录为 limited_pass_location_only，表示只覆盖风对齐坐标下的源点几何定位。BTEX SF6 源点定位 500m 检查未通过，误差记录为 894m/2290m；validate_prairie_grass_source_inversion.py 中保留失败即 sys.exit(1) 的退出机制。该机制适合在答辩中说明科研诚信，但正文不把它包装成算法通过。")
    formula(doc, "FAC2", "FAC2=count(0.5≤C_pred/C_obs≤2)/N", "FAC2 衡量预测浓度落在观测值二分之一至二倍范围内的比例，D6589 浓度形状平均 FAC2=0.30，未达到 0.5 阈值。")
    formula(doc, "FB", "FB=2(mean(C_pred)-mean(C_obs))/(mean(C_pred)+mean(C_obs))", "FB 用于描述平均偏差。")
    formula(doc, "NMSE", "NMSE=mean((C_pred-C_obs)^2)/(mean(C_pred)mean(C_obs))", "NMSE 用于归一化均方误差分析。")
    heading(doc, "7.3 功能回归与工程测试", 2)
    para(doc, "除真实公开实验数据外，仓库还包含物理不变量测试、输入契约测试、粒子滤波合成场景测试、D* Lite 构造路网测试和路径高风险剔除测试。这些测试对工程稳定性有价值，但报告中按“回归测试”处理，不作为真实世界精度验证。")
    tri_table(doc, ["验证对象", "数据性质", "当前结论", "材料口径"], [
        ["Prairie Grass Sy", "真实野外实验", "横风向宽度验证通过", "限定 Sy 宽度"],
        ["D6589 浓度形状", "真实野外实验", "FAC2=0.30 未达阈值", "浓度形状未通过"],
        ["BTEX 溯源", "真实 SF6 示踪", "500m 检查未通过", "保留失败结果"],
        ["D* Lite", "构造路网/浓度场", "回归通过", "工程回归"],
        ["YOLO", "接口与模型清单", "版本可追踪", "无真实标注集精度报告"],
    ])

    heading(doc, "八、结论", 1)
    para(doc, "本项目完成了面向化工园区危险气体泄漏场景的软件系统设计与实现路径：以 CGCS2000 和 Web 墨卡托换算建立统一空间框架，以天地图影像和 OSM 众包要素构建公开地图数据覆盖区域，以 FastAPI 提供扩散、溯源和 D* Lite 规划服务，以 YOLO11m 提供巡检图片人员检测，以 Docker Compose 和 Nginx 完成部署编排。")
    para(doc, "项目适合用于测绘学科创新开发比赛中的软件系统展示，亮点在于把坐标基准、公开地图数据、空间分析、算法服务和二维三维表达集成为一个可运行平台。提交材料中同时保留数据适用范围和实验结论边界：公开地图数据不写成现场测绘成果，仿真读数不写成硬件实测，图片检测不写成视频识别，未通过的真实实验结果不写成通过。")
    para(doc, "后续工作包括接入现场授权测绘数据或监管公开数据、补充真实硬件采集链路、扩展带标注图像数据集、开展系统压测、将算法结果按任务版本入库，并引入更多公开扩散与溯源数据集进行复核。")

    in_body = False
    heading(doc, "参考文献", 1)
    refs = [
        "[1] GB/T 50493—2019. 石油化工可燃气体和有毒气体检测报警设计标准[S]. 北京: 中国标准出版社, 2019.",
        "[2] RAISSI M, PERDIKARIS P, KARNIADAKIS G E. Physics-informed neural networks[J]. Journal of Computational Physics, 2019, 378: 686-707.",
        "[3] KOENIG S, LIKHACHEV M. D* Lite[C]//AAAI. Menlo Park, CA: AAAI Press, 2002: 476-483.",
        "[4] 万邦银, 蒯念生, 何雄元, 等. 免疫粒子群算法在修正高斯模型下的源强反演[J]. 中国安全科学学报, 2024, 34(7): 132-138.",
        "[5] 张建文, 卢世林, 冯磊磊. 基于复合形算法的危险气体泄漏溯源研究[J]. 中国安全科学学报, 2024, 34(10): 58-63.",
        "[6] OpenStreetMap contributors. OpenStreetMap data[DB/OL]. Open Database License, accessed by local Overpass scripts recorded in project repository.",
        "[7] EPSG Geodetic Parameter Dataset. EPSG:4490 China Geodetic Coordinate System 2000[DB/OL].",
        "[8] SuperMap Software Co., Ltd. SuperMap iClient3D for WebGL Documentation[EB/OL].",
    ]
    for ref in refs:
        para(doc, ref)

    heading(doc, "附录：事实复核记录", 1)
    para(doc, "1. 报告把南京江北新材料科技园相关区域表述为公开地图数据覆盖区域，未写成官方园区测绘数据。")
    para(doc, "2. 天地图仅作为影像与注记底图，未写成园区设施专题数据来源。")
    para(doc, "3. OSM/Overpass 数据按众包地理要素处理，未写成现场实测装置坐标。")
    para(doc, "4. YOLO 模块按 JPEG/PNG 图片检测描述，未写成视频流识别。")
    para(doc, "5. D* Lite、BTEX、Prairie Grass 与 D6589 的验证结论按本地文档记录书写，未把未通过结果写成通过。")

    set_update_fields(doc)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    try:
        doc.save(OUT)
        saved = OUT
    except PermissionError:
        doc.save(FALLBACK_OUT)
        saved = FALLBACK_OUT
    return body_chars, saved


if __name__ == "__main__":
    chars, saved_path = build()
    print(f"{saved_path} 正文字数：{chars}")
