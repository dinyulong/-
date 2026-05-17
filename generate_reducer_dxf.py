#!/usr/bin/env python3
"""
生成一级圆柱齿轮减速器装配图 DXF 文件
典型课程设计参数，可在 main() 中修改关键尺寸
"""

import math
from datetime import datetime


class DXFBuilder:
    """DXF R12 文本格式构建器，兼容主流 CAD 软件"""

    def __init__(self):
        self.entities = []
        self.layers = {}
        self._next_handle = 1

    def _h(self):
        h = str(self._next_handle)
        self._next_handle += 1
        return h

    # ─── 图层 ────────────────────────────────────────
    def add_layer(self, name, color=7, linetype="CONTINUOUS"):
        self.layers[name] = {"color": color, "linetype": linetype}

    # ─── 图元构建 ────────────────────────────────────
    def _ent(self, etype, pairs):
        """pairs: [(code, value), ...]，code 为整数，value 为字符串/数字"""
        lines = ["  0", f"  {etype}"]
        for code, val in pairs:
            lines.append(f"  {code}")
            if isinstance(val, float):
                lines.append(f"  {val:.4f}")
            elif isinstance(val, int):
                lines.append(f"  {val}")
            else:
                lines.append(f"  {val}")
        lines.append(f"  5")
        lines.append(f"  {self._h()}")
        self.entities.append("\n".join(lines))

    def line(self, x1, y1, x2, y2, layer="0"):
        self._ent("LINE", [
            (8, layer), (10, x1), (20, y1), (30, 0.0),
            (11, x2), (21, y2), (31, 0.0),
        ])

    def circle(self, cx, cy, r, layer="0"):
        self._ent("CIRCLE", [(8, layer), (10, cx), (20, cy), (30, 0.0), (40, r)])

    def arc(self, cx, cy, r, a1, a2, layer="0"):
        self._ent("ARC", [
            (8, layer), (10, cx), (20, cy), (30, 0.0),
            (40, r), (50, a1), (51, a2),
        ])

    def text(self, x, y, h, s, layer="0", rot=0):
        self._ent("TEXT", [
            (8, layer), (10, x), (20, y), (30, 0.0),
            (40, h), (1, s), (50, rot),
        ])

    def dim_linear(self, x1, y1, x2, y2, tx, ty, layer="DIM"):
        """简化线性标注：画标注线 + 文字"""
        self.line(x1, y1, x2, y2, layer)
        dx = x2 - x1
        dy = y2 - y1
        d = math.hypot(dx, dy)
        self.text(tx, ty, 3.5, f"{d:.0f}", layer)

    def rect(self, x1, y1, x2, y2, layer="0"):
        self.line(x1, y1, x2, y1, layer)
        self.line(x2, y1, x2, y2, layer)
        self.line(x2, y2, x1, y2, layer)
        self.line(x1, y2, x1, y1, layer)

    def hatch_line(self, x, y, w, h, spacing=4, layer="HATCH"):
        """画剖面线（45° 斜线）"""
        import math
        n = int(abs(h) / spacing) + 1
        for i in range(-n, n + 1):
            xi = x + i * spacing
            # clip to rectangle
            lx1 = max(x, xi)
            lx2 = min(x + w, xi + h)
            if lx2 > lx1:
                ly1 = y + (lx1 - xi)
                ly2 = y + (lx2 - xi)
                self.line(lx1, ly1, lx2, ly2, layer)

    # ─── DXF 输出 ────────────────────────────────────
    def build(self):
        """返回完整 DXF 文本"""
        parts = []

        # --------- HEADER ----------
        parts.append("  0\nSECTION\n  2\nHEADER\n  9\n$ACADVER\n  1\nAC1009\n  0\nENDSEC")

        # --------- TABLES ----------
        parts.append("  0\nSECTION\n  2\nTABLES")

        # LTYPE
        parts.append("  0\nTABLE\n  2\nLTYPE\n 70\n1\n  0\nLTYPE\n  2\nCONTINUOUS\n 70\n0\n  3\nSolid line\n 72\n65\n 73\n0\n 40\n0.0\n  0\nENDTAB")

        # LAYER
        layers_def = "\n".join(
            f"  0\nLAYER\n  2\n{name}\n 70\n0\n 62\n{info['color']}\n  6\n{info['linetype']}"
            for name, info in self.layers.items()
        )
        parts.append(f"  0\nTABLE\n  2\nLAYER\n 70\n{len(self.layers)}\n{layers_def}\n  0\nENDTAB")

        # STYLE
        parts.append("  0\nTABLE\n  2\nSTYLE\n 70\n1\n  0\nSTYLE\n  2\nSTANDARD\n 70\n0\n 40\n0.0\n 41\n1.0\n 50\n0.0\n  0\nENDTAB")

        # VPORT (minimal)
        parts.append("  0\nTABLE\n  2\nVPORT\n 70\n0\n  0\nENDTAB")

        parts.append("  0\nENDSEC")

        # --------- BLOCKS ----------
        parts.append("  0\nSECTION\n  2\nBLOCKS\n  0\nENDSEC")

        # --------- ENTITIES ----------
        parts.append("  0\nSECTION\n  2\nENTITIES")
        parts.extend(self.entities)
        parts.append("  0\nENDSEC")

        # --------- EOF ----------
        parts.append("  0\nEOF")

        return "\n".join(parts)


# ═══════════════════════════════════════════════════════
#  减速器参数（可按课程资料修改）
# ═══════════════════════════════════════════════════════

class ReducerParams:
    """一级圆柱齿轮减速器参数"""
    # 齿轮
    z1 = 20          # 小齿轮齿数
    z2 = 80          # 大齿轮齿数
    m = 3.0          # 模数 (mm)
    b = 60           # 齿宽 (mm)

    # 轴径
    ds1 = 25.0       # 高速轴直径 (mm)
    ds2 = 40.0       # 低速轴直径 (mm)

    # 箱体
    wall = 8         # 壁厚
    floor = 15       # 底板厚
    base_h = 180     # 箱座高度（中心到箱底）

    # 轴承间距
    bearing_span = 180

    # 轴承
    brg_w1 = 18      # 高速轴轴承宽度
    brg_d1 = 52      # 高速轴轴承外径
    brg_w2 = 23      # 低速轴轴承宽度
    brg_d2 = 80      # 低速轴轴承外径

    @property
    def d1(self): return self.z1 * self.m  # 小齿轮分度圆

    @property
    def d2(self): return self.z2 * self.m  # 大齿轮分度圆

    @property
    def da1(self): return self.d1 + 2 * self.m  # 小齿轮齿顶圆

    @property
    def da2(self): return self.d2 + 2 * self.m  # 大齿轮齿顶圆

    @property
    def a(self): return (self.d1 + self.d2) / 2  # 中心距

    @property
    def total_w(self): return self.bearing_span + 2 * 80  # 箱体总宽

    @property
    def total_h(self): return self.base_h + max(self.da2 / 2, self.da1 / 2) + 60


# ═══════════════════════════════════════════════════════
#  绘制函数
# ═══════════════════════════════════════════════════════

def draw_front_view(dxf, p, ox, oy):
    """
    主视图（全剖视）：展示齿轮啮合、轴系、箱体
    ox, oy = 齿轮中心点坐标（两齿轮啮合中心）
    """
    # 齿轮中心
    o1x = ox + p.a / 2       # 小齿轮中心（右侧，输出轴在下）
    o1y = oy
    o2x = ox - p.a / 2       # 大齿轮中心（左侧）
    o2y = oy

    # ── 箱体轮廓 ──
    half_w = p.total_w / 2
    bottom = oy - p.base_h
    top = oy + max(p.da2, p.da1) / 2 + 50
    wall = p.wall

    # 箱座
    dxf.rect(o2x - p.bearing_span / 2 - 40, bottom, o1x + p.bearing_span / 2 + 40, oy + 2, "HOUSING")
    dxf.rect(o2x - p.bearing_span / 2 - 40, bottom, o2x - p.bearing_span / 2 - 15, oy + 2, "HOUSING")  # 左法兰
    dxf.rect(o1x + p.bearing_span / 2 + 15, bottom, o1x + p.bearing_span / 2 + 40, oy + 2, "HOUSING")  # 右法兰

    # 底板
    dxf.rect(o2x - p.bearing_span / 2 - 55, bottom - p.floor, o1x + p.bearing_span / 2 + 55, bottom, "HOUSING")

    # 箱盖
    dxf.rect(o2x - p.bearing_span / 2 - 40, oy + 2, o1x + p.bearing_span / 2 + 40, top, "HOUSING")

    # 剖切线（箱体）
    dxf.hatch_line(o2x - p.bearing_span / 2 - 40, bottom, p.bearing_span + 80, oy + 2 - bottom, 5, "HATCH")
    dxf.hatch_line(o2x - p.bearing_span / 2 - 40, oy + 2, p.bearing_span + 80, top - oy - 2, 5, "HATCH")
    dxf.hatch_line(o2x - p.bearing_span / 2 - 55, bottom - p.floor, p.bearing_span + 110, p.floor, 5, "HATCH")

    # ── 齿轮 ──
    # 大齿轮（从动轮）—— 分度圆、齿顶圆
    dxf.circle(o2x, o2y, p.d2 / 2, "CENTER")
    dxf.circle(o2x, o2y, p.da2 / 2, "GEAR")
    # 齿轮轮廓（齿顶）
    dxf.rect(o2x - p.b / 2, o2y - p.da2 / 2, o2x + p.b / 2, o2y + p.da2 / 2, "GEAR")

    # 小齿轮（主动轮）
    dxf.circle(o1x, o1y, p.d1 / 2, "CENTER")
    dxf.circle(o1x, o1y, p.da1 / 2, "GEAR")
    dxf.rect(o1x - p.b / 2, o1y - p.da1 / 2, o1x + p.b / 2, o1y + p.da1 / 2, "GEAR")

    # 啮合线标记
    dxf.line(o2x - p.b / 2 - 5, oy, o2x + p.b / 2 + 5, oy, "CENTER")

    # ── 轴 ──
    # 高速轴（输入，连接小齿轮，伸出箱体）
    shaft1_r = p.ds1 / 2
    shaft1_extend = 60
    dxf.rect(o1x - p.bearing_span / 2 - shaft1_extend, o1y - shaft1_r,
             o1x + p.bearing_span / 2 + shaft1_extend, o1y + shaft1_r, "SHAFT")
    # 轴段台阶（定位齿轮处）
    dxf.rect(o1x - p.b / 2 - 5, o1y - shaft1_r - 3, o1x + p.b / 2 + 5, o1y + shaft1_r + 3, "SHAFT")

    # 低速轴（输出，连接大齿轮）
    shaft2_r = p.ds2 / 2
    shaft2_extend = 60
    dxf.rect(o2x - p.bearing_span / 2 - shaft2_extend, o2y - shaft2_r,
             o2x + p.bearing_span / 2 + shaft2_extend, o2y + shaft2_r, "SHAFT")
    dxf.rect(o2x - p.b / 2 - 5, o2y - shaft2_r - 3, o2x + p.b / 2 + 5, o2y + shaft2_r + 3, "SHAFT")

    # ── 轴承 ──
    # 高速轴左右轴承
    brg1_r = p.brg_d1 / 2
    for sign in [-1, 1]:
        bx = o1x + sign * (p.bearing_span / 2)
        dxf.rect(bx - p.brg_w1 / 2, o1y - brg1_r, bx + p.brg_w1 / 2, o1y + brg1_r, "BEARING")
        dxf.rect(bx - p.brg_w1 / 2, o1y - shaft1_r, bx + p.brg_w1 / 2, o1y + shaft1_r, "BEARING")
        dxf.hatch_line(bx - p.brg_w1 / 2, o1y - brg1_r, p.brg_w1, brg1_r - shaft1_r, 3, "HATCH")
        dxf.hatch_line(bx - p.brg_w1 / 2, o1y + shaft1_r, p.brg_w1, brg1_r - shaft1_r, 3, "HATCH")

    # 低速轴左右轴承
    brg2_r = p.brg_d2 / 2
    for sign in [-1, 1]:
        bx = o2x + sign * (p.bearing_span / 2)
        dxf.rect(bx - p.brg_w2 / 2, o2y - brg2_r, bx + p.brg_w2 / 2, o2y + brg2_r, "BEARING")
        dxf.rect(bx - p.brg_w2 / 2, o2y - shaft2_r, bx + p.brg_w2 / 2, o2y + shaft2_r, "BEARING")
        dxf.hatch_line(bx - p.brg_w2 / 2, o2y - brg2_r, p.brg_w2, brg2_r - shaft2_r, 3, "HATCH")
        dxf.hatch_line(bx - p.brg_w2 / 2, o2y + shaft2_r, p.brg_w2, brg2_r - shaft2_r, 3, "HATCH")

    # ── 密封 ──
    seal_w = 10
    for sign in [-1, 1]:
        sx = o1x + sign * (p.bearing_span / 2 + shaft1_extend / 2)
        dxf.rect(sx - seal_w / 2, o1y - shaft1_r - 2, sx + seal_w / 2, o1y + shaft1_r + 2, "SEAL")
        dxf.hatch_line(sx - seal_w / 2, o1y + shaft1_r, seal_w, 2, 2.5, "HATCH")
        sx2 = o2x + sign * (p.bearing_span / 2 + shaft2_extend / 2)
        dxf.rect(sx2 - seal_w / 2, o2y - shaft2_r - 2, sx2 + seal_w / 2, o2y + shaft2_r + 2, "SEAL")
        dxf.hatch_line(sx2 - seal_w / 2, o2y + shaft2_r, seal_w, 2, 2.5, "HATCH")

    # ── 螺栓 ──
    bolt_r = 5
    for sign in [-1, 1]:
        for bx_sign in [-0.45, 0.45]:
            bx = o1x + bx_sign * p.bearing_span
            dxf.circle(bx, oy + sign * 35, bolt_r, "BOLT")
            dxf.line(bx, bottom, bx, top, "BOLT")  # 螺栓中心线

    # ── 定位销 ──
    pin_r = 3
    for sign in [-1, 1]:
        px = ox + sign * p.a * 0.3
        dxf.circle(px, oy + 28, pin_r, "PIN")

    # ── 油标 ──
    oil_x = o1x + p.bearing_span / 2 + 30
    oil_y = oy - 30
    dxf.rect(oil_x - 8, oil_y - 8, oil_x + 8, oil_y + 8, "OIL")
    dxf.circle(oil_x, oil_y, 6, "OIL")
    dxf.text(oil_x, oil_y - 15, 3.5, "油标", "TEXT")

    # ── 通气器 ──
    vent_x = ox
    vent_y = top
    dxf.rect(vent_x - 5, vent_y, vent_x + 5, vent_y + 20, "VENT")
    dxf.circle(vent_x, vent_y + 22, 6, "VENT")
    dxf.text(vent_x + 10, vent_y + 10, 3.5, "通气器", "TEXT")

    # ── 放油螺塞 ──
    drain_x = o2x - p.bearing_span / 2 - 30
    drain_y = bottom
    dxf.rect(drain_x - 6, drain_y - 12, drain_x + 6, drain_y, "OIL")
    dxf.text(drain_x - 20, drain_y - 18, 3.5, "放油螺塞", "TEXT")

    # ── 中心线 ──
    # 轴中心线
    for cx, cy in [(o1x, o1y), (o2x, o2y)]:
        dxf.line(cx - p.bearing_span / 2 - 70, cy, cx + p.bearing_span / 2 + 70, cy, "CENTER")

    # ── 标注 ──
    # 中心距
    dxf.text(o2x + (o1x - o2x) / 2, oy + 80, 3.5, f"中心距 a={p.a:.0f}", "DIM")
    dxf.line(o2x, oy + 70, o2x, oy + 76, "DIM")
    dxf.line(o1x, oy + 70, o1x, oy + 76, "DIM")
    dxf.line(o2x, oy + 73, o1x, oy + 73, "DIM")

    # 总高
    dxf.line(o1x + p.bearing_span / 2 + 50, bottom - p.floor, o1x + p.bearing_span / 2 + 55, bottom - p.floor, "DIM")
    dxf.line(o1x + p.bearing_span / 2 + 50, top + 22, o1x + p.bearing_span / 2 + 55, top + 22, "DIM")
    dxf.line(o1x + p.bearing_span / 2 + 52, top + 22, o1x + p.bearing_span / 2 + 52, bottom - p.floor, "DIM")
    dxf.text(o1x + p.bearing_span / 2 + 56, (top + bottom) / 2, 3.5, f"总高 {top - bottom + p.floor:.0f}", "DIM")

    # 总宽
    total_width = p.bearing_span + 160
    dxf.line(o2x - p.bearing_span / 2 - 55, bottom - p.floor - 10, o2x - p.bearing_span / 2 - 55, bottom - p.floor - 16, "DIM")
    dxf.line(o1x + p.bearing_span / 2 + 55, bottom - p.floor - 10, o1x + p.bearing_span / 2 + 55, bottom - p.floor - 16, "DIM")
    dxf.line(o2x - p.bearing_span / 2 - 55, bottom - p.floor - 13, o1x + p.bearing_span / 2 + 55, bottom - p.floor - 13, "DIM")
    mid_w = (o2x - p.bearing_span / 2 - 55 + o1x + p.bearing_span / 2 + 55) / 2
    dxf.text(mid_w - 15, bottom - p.floor - 20, 3.5, f"总宽 {total_width:.0f}", "DIM")

    return o1x, o2x, top, bottom, half_w


def draw_top_view(dxf, p, ox, oy, top_view_y):
    """
    俯视图：展示箱体外形、轴承座、螺栓分布
    top_view_y = 俯视图中心 y 坐标（放在主视图下方）
    """
    # 箱体轮廓
    half_w = p.total_w / 2
    half_l = p.bearing_span / 2 + 55

    dxf.rect(ox - half_l, top_view_y - half_w, ox + half_l, top_view_y + half_w, "HOUSING")

    # 轴承座凸台
    boss_r1 = p.brg_d1 / 2 + 15
    boss_r2 = p.brg_d2 / 2 + 15
    # 高速轴轴承座
    for sign in [-1, 1]:
        bx = ox + p.a / 2 + sign * (p.bearing_span / 2)
        dxf.rect(bx - boss_r1, top_view_y - boss_r1, bx + boss_r1, top_view_y + boss_r1, "BEARING")
    # 低速轴轴承座
    for sign in [-1, 1]:
        bx = ox - p.a / 2 + sign * (p.bearing_span / 2)
        dxf.rect(bx - boss_r2, top_view_y - boss_r2, bx + boss_r2, top_view_y + boss_r2, "BEARING")

    # 轴中心线
    for cy in [ox + p.a / 2, ox - p.a / 2]:
        dxf.line(cy, top_view_y - half_w - 20, cy, top_view_y + half_w + 20, "CENTER")

    # 螺栓孔（6 个，均布在箱体法兰上）
    bolt_r = 5
    for bx in [ox - p.bearing_span * 0.4, ox, ox + p.bearing_span * 0.4]:
        for sign in [-1, 1]:
            dxf.circle(bx, top_view_y + sign * (half_l - 15), bolt_r, "BOLT")

    # 定位销
    dxf.circle(ox - p.bearing_span * 0.3, top_view_y + half_l - 25, 3, "PIN")
    dxf.circle(ox + p.bearing_span * 0.3, top_view_y + half_l - 25, 3, "PIN")

    # 标注
    dxf.text(ox + half_l - 40, top_view_y - half_w - 10, 3.5, f"总长 {half_l*2:.0f}", "DIM")
    dxf.text(ox + half_l + 10, top_view_y, 3.5, f"总宽 {half_w*2:.0f}", "DIM")


def draw_title_block(dxf, x, y):
    """标题栏 & 明细栏"""
    w, h = 180, 56
    dxf.rect(x, y, x + w, y + h, "TITLE")
    # 内部分隔
    for lx in [x + 12, x + 62, x + 72, x + 82, x + 92, x + 117, x + 142]:
        dxf.line(lx, y, lx, y + h, "TITLE")
    for ly in [y + 7, y + 14, y + 21, y + 28, y + 35, y + 42, y + 49]:
        dxf.line(x, ly, x + w, ly, "TITLE")

    # 标题栏文字
    dxf.text(x + 2, y + 40, 3, "减速器", "TEXT")
    dxf.text(x + 2, y + 33, 3, "装配图", "TEXT")
    dxf.text(x + 65, y + 40, 3, "比例 1:2", "TEXT")
    dxf.text(x + 85, y + 40, 3, "图号 001", "TEXT")
    dxf.text(x + 120, y + 40, 3, f"{datetime.now().strftime('%Y-%m')}", "TEXT")

    # 明细栏（标题栏上方）
    bom_h = 7
    bom_rows = [
        ("8", "通气器", "1", "Q235A"),
        ("7", "放油螺塞", "1", "Q235A"),
        ("6", "油标", "1", ""),
        ("5", "轴承 30205", "4", "GB/T297"),
        ("4", "大齿轮", "1", "45#"),
        ("3", "小齿轮（轴齿轮）", "1", "40Cr"),
        ("2", "箱盖", "1", "HT200"),
        ("1", "箱座", "1", "HT200"),
    ]
    bom_y = y + h
    dxf.rect(x, bom_y, x + w, bom_y + len(bom_rows) * bom_h, "TITLE")
    # BOM 列分隔
    for lx in [x + 10, x + 40, x + 110, x + 130, x + 155]:
        dxf.line(lx, bom_y, lx, bom_y + len(bom_rows) * bom_h, "TITLE")
    dxf.text(x + 2, bom_y + len(bom_rows) * bom_h - 4, 3, "序号", "TEXT")
    dxf.text(x + 12, bom_y + len(bom_rows) * bom_h - 4, 3, "名称", "TEXT")
    dxf.text(x + 112, bom_y + len(bom_rows) * bom_h - 4, 3, "数量", "TEXT")
    dxf.text(x + 132, bom_y + len(bom_rows) * bom_h - 4, 3, "材料/标准", "TEXT")

    for i, (no, name, qty, mat) in enumerate(bom_rows):
        ry = bom_y + i * bom_h
        dxf.line(x, ry, x + w, ry, "TITLE")
        dxf.text(x + 2, ry + 2, 3, no, "TEXT")
        dxf.text(x + 12, ry + 2, 3, name, "TEXT")
        dxf.text(x + 112, ry + 2, 3, qty, "TEXT")
        dxf.text(x + 132, ry + 2, 3, mat, "TEXT")


# ═══════════════════════════════════════════════════════
#  主程序
# ═══════════════════════════════════════════════════════

def main():
    p = ReducerParams()

    # 创建 DXF
    dxf = DXFBuilder()

    # 图层定义
    dxf.add_layer("0", 7)
    dxf.add_layer("HOUSING", 7)     # 白色 - 箱体
    dxf.add_layer("CENTER", 1)      # 红色 - 中心线
    dxf.add_layer("GEAR", 3)        # 绿色 - 齿轮
    dxf.add_layer("SHAFT", 4)       # 青色 - 轴
    dxf.add_layer("BEARING", 6)     # 品红 - 轴承
    dxf.add_layer("BOLT", 5)        # 蓝色 - 螺栓
    dxf.add_layer("PIN", 5)         # 蓝色 - 销
    dxf.add_layer("SEAL", 8)        # 灰色 - 密封
    dxf.add_layer("OIL", 7)         # 白色 - 油标/油塞
    dxf.add_layer("VENT", 7)        # 白色 - 通气器
    dxf.add_layer("HATCH", 9)       # 浅灰 - 剖切线
    dxf.add_layer("DIM", 2)         # 黄色 - 标注
    dxf.add_layer("TEXT", 7)        # 白色 - 文字
    dxf.add_layer("TITLE", 7)       # 白色 - 标题栏

    # ── 主视图（上半部分）──
    ox = 0  # 视图原点 x
    oy = 0  # 齿轮中心 y
    draw_front_view(dxf, p, ox, oy)

    # ── 俯视图（主视图下方）──
    top_view_y = oy - p.base_h - p.floor - 120
    draw_top_view(dxf, p, ox, oy, top_view_y)

    # ── 标题栏 & 明细栏 ──
    title_x = ox + p.bearing_span / 2 + 100
    title_y = top_view_y - 100
    draw_title_block(dxf, title_x, title_y)

    # ── 技术要求 ──
    tech_x = ox - p.bearing_span / 2 - 55
    tech_y = top_view_y - 80
    dxf.text(tech_x, tech_y + 30, 3.5, "技术要求：", "TEXT")
    dxf.text(tech_x, tech_y + 23, 3.5, "1. 齿轮精度等级 8-7-7", "TEXT")
    dxf.text(tech_x, tech_y + 16, 3.5, "2. 装配后齿轮接触斑点按 GB/T10095", "TEXT")
    dxf.text(tech_x, tech_y + 9, 3.5, "3. 箱体用煤油做渗漏试验", "TEXT")
    dxf.text(tech_x, tech_y + 2, 3.5, "4. 所有未注圆角 R5", "TEXT")

    # 输出
    output = dxf.build()
    filepath = "c:/Users/Legion/OneDrive/文档/myweb/减速器装配图.dxf"
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(output)

    print(f"DXF 文件已生成: {filepath}")
    print(f"文件大小: {len(output)} 字符")
    print(f"实体数量: {len(dxf.entities)}")
    print()
    print("减速器参数:")
    print(f"  小齿轮: z1={p.z1}, d1={p.d1:.1f}mm, da1={p.da1:.1f}mm")
    print(f"  大齿轮: z2={p.z2}, d2={p.d2:.1f}mm, da2={p.da2:.1f}mm")
    print(f"  模数: m={p.m}mm, 齿宽: b={p.b}mm, 中心距: a={p.a:.1f}mm")
    print(f"  高速轴径: {p.ds1}mm, 低速轴径: {p.ds2}mm")
    print()
    print("使用方法: 用 AutoCAD 打开 减速器装配图.dxf 即可")


if __name__ == "__main__":
    main()
