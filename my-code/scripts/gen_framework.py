# -*- coding: utf-8 -*-
"""生成系统整体框架图：体现页面层、平台层、算法层、数据层及算法与页面的关系。"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from matplotlib import font_manager

# 中文字体
for f in ["Microsoft YaHei", "SimHei", "Microsoft YaHei UI"]:
    try:
        font_manager.findfont(f, fallback_to_default=False)
        plt.rcParams["font.sans-serif"] = [f]
        break
    except Exception:
        continue
plt.rcParams["axes.unicode_minus"] = False

fig, ax = plt.subplots(figsize=(13, 9.2), dpi=200)
ax.set_xlim(0, 100)
ax.set_ylim(0, 100)
ax.axis("off")

# 配色方案
C_PAGE = "#3B6FB6"      # 页面层 蓝
C_PLAT = "#2E8B57"      # 平台层 绿
C_ALGO = "#C75B12"      # 算法层 橙
C_DATA = "#6C3FA0"      # 数据层 紫
C_BG   = {"page":"#E8F0FB","plat":"#E6F4EA","algo":"#FDEFE2","data":"#EFE8F7"}

def layer_band(y, h, title, color):
    ax.add_patch(FancyBboxPatch((2, y), 96, h, boxstyle="round,pad=0.3,rounding_size=1.2",
                 fc="white", ec=color, lw=2.2))
    ax.text(4.5, y+h-2.2, title, fontsize=12.5, fontweight="bold", color=color, va="top")

def box(x, y, w, h, text, color, fc, fs=10, sub=None):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.2,rounding_size=0.6",
                 fc=fc, ec=color, lw=1.6))
    ax.text(x+w/2, y+h/2+ (1.1 if sub else 0), text, ha="center", va="center",
            fontsize=fs, fontweight="bold", color=color)
    if sub:
        ax.text(x+w/2, y+h/2-1.4, sub, ha="center", va="center", fontsize=7.5, color="#555")

# ===== 标题 =====
ax.text(50, 97.5, "智孪安澜  整体框架", ha="center", va="top",
        fontsize=16, fontweight="bold", color="#1a1a1a")

# ===== 页面展示层 (顶) =====
y1, h1 = 80, 13
layer_band(y1, h1, "页面展示层", C_PAGE)
pages = [
    ("数字园区\n三维大屏", "SuperMap 1:1"),
    ("智慧地图", "扩散·溯源·逃生"),
    ("实时预警\n智巡监测", "阈值·告警"),
    ("厂区图像\n巡检", "YOLO11m"),
    ("首页\n人员管理", "态势·权限"),
]
pw = 17.5; gap = (96-5*pw)/6
for i,(t,s) in enumerate(pages):
    box(2+gap*(i+1)+pw*i, y1+1.5, pw, 9, t, C_PAGE, C_BG["page"], fs=9.5, sub=s)

# ===== 平台服务层 =====
y2, h2 = 60, 13
layer_band(y2, h2, "平台服务层", C_PLAT)
plats = [
    ("Vue3 前端", "ECharts·Canvas"),
    ("Spring Boot 后端", "JDK21·JWT·鉴权"),
    ("FastAPI 算法服务", "统一JSON·requestId"),
    ("Nginx 反向代理", "路由·密钥注入"),
]
pw2 = 22; gap2 = (96-4*pw2)/5
for i,(t,s) in enumerate(plats):
    box(2+gap2*(i+1)+pw2*i, y2+1.5, pw2, 9, t, C_PLAT, C_BG["plat"], fs=9.5, sub=s)

# ===== 算法引擎层 =====
y3, h3 = 38, 14
layer_band(y3, h3, "算法引擎层", C_ALGO)
algos = [
    ("扩散仿真", "PINN代理·条件化平流\n物理锚点0.97+神经0.03", "高斯烟羽基准"),
    ("泄漏溯源", "EKI + 粒子滤波\n12000粒子·95%可信区间", "前向算子G一致"),
    ("逃生规划", "D* Lite 动态重规划\n高危区直接阻断", "不降权·安全语义"),
    ("图像识别", "YOLO11m\n人员检测·置信度0.35", "图像(非视频)"),
]
aw = 22.5; agap = (96-4*aw)/5
for i,(t,s,tag) in enumerate(algos):
    x = 2+agap*(i+1)+aw*i
    ax.add_patch(FancyBboxPatch((x, y3+1.2), aw, 11, boxstyle="round,pad=0.2,rounding_size=0.6",
                 fc=C_BG["algo"], ec=C_ALGO, lw=1.8))
    ax.text(x+aw/2, y3+10.3, t, ha="center", va="center", fontsize=10.5, fontweight="bold", color=C_ALGO)
    ax.text(x+aw/2, y3+6.4, s, ha="center", va="center", fontsize=7.8, color="#444")
    ax.text(x+aw/2, y3+2.6, tag, ha="center", va="center", fontsize=7.2, color=C_ALGO, style="italic")

# ===== 数据支撑层 =====
y4, h4 = 18, 12
layer_band(y4, h4, "数据支撑层", C_DATA)
datas = [
    ("MySQL 8.0", "14张业务表·utf8mb4"),
    ("监测读数", "sensor_reading·来源标注"),
    ("仿真场景", "simulation_scenario"),
    ("预警/识别", "warning_history·inspect_record"),
]
dw = 22; dgap = (96-4*dw)/5
for i,(t,s) in enumerate(datas):
    box(2+dgap*(i+1)+dw*i, y4+1.2, dw, 9, t, C_DATA, C_BG["data"], fs=9.5, sub=s)

# ===== 层间箭头 (数据流向) =====
def arrow(x, y1_, y2_, color="#666"):
    ax.add_patch(FancyArrowPatch((x, y1_), (x, y2_), arrowstyle="-|>", mutation_scale=16,
                 color=color, lw=1.8))

# 页面 -> 平台
for x in [18, 38, 58, 78]:
    arrow(x, y1, y2+0.3)
# 平台 -> 算法 (请求下发)
for x in [22, 42, 62, 82]:
    arrow(x, y2, y3+0.3, C_ALGO)
# 算法 -> 平台 (结果回传) 虚线
for x in [30, 50, 70]:
    ax.add_patch(FancyArrowPatch((x, y3+0.3), (x, y2), arrowstyle="-|>", mutation_scale=14,
                 color="#2E8B57", lw=1.4, linestyle="--"))
# 算法 -> 数据 / 平台 -> 数据
arrow(20, y3, y4+0.3, C_DATA)
arrow(80, y2, y4+0.3, C_DATA)

# 左侧流向标注
ax.text(1.0, (y1+y2)/2, "请求", fontsize=8, color="#888", rotation=90, va="center")
ax.text(1.0, (y2+y3)/2, "调用", fontsize=8, color=C_ALGO, rotation=90, va="center")
ax.text(1.0, (y3+y4)/2, "读写", fontsize=8, color=C_DATA, rotation=90, va="center")

# 底部说明
ax.text(50, 3.2, "数据流：页面发起请求 → 平台层路由分发 → 算法层执行扩散/溯源/规划/识别 → 结果回传并持久化至数据层",
        ha="center", va="center", fontsize=9, color="#555", style="italic")

plt.tight_layout()
out = r"E:\Migrated_From_C\Users\colorful\Desktop\localhost\系统整体框架图.png"
plt.savefig(out, dpi=200, bbox_inches="tight", facecolor="white")
print("OK ->", out)
