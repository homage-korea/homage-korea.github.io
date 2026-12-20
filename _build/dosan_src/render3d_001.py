import cairocffi as cairo, math, sys
# 끼워서 세운 트리(A·B 십자)를 3/4 각도에서 본 그림
W, H = 1200, 1200
OUT = sys.argv[1]
TREE = [(0,0),(18,32),(9,32),(30,66),(18,66),(42,100),(7,100),(7,120),(-7,120),(-7,100),
        (-42,100),(-18,66),(-30,66),(-9,32),(-18,32)]
ELEV = math.radians(18)
S = 7.0
CX, BASEY = 600, 1010

def proj(u, v, phi):
    # u: 가로(판 위 좌표 mm), v: 위로부터 거리(mm, 0=꼭대기). 판은 세로축 기준 phi만큼 회전
    x = u * math.cos(phi); z = u * math.sin(phi)
    h = 120 - v
    sx = CX + x * S
    sy = BASEY - h * S * math.cos(ELEV) + z * S * math.sin(ELEV)
    return sx, sy, z

def half(poly, side):
    # 트리 다각형을 중심선 기준 한쪽(side=+1 오른쪽, -1 왼쪽)만 잘라 냄
    out = []
    n = len(poly)
    for i in range(n):
        a, b = poly[i], poly[(i+1) % n]
        ina, inb = a[0]*side >= 0, b[0]*side >= 0
        if ina: out.append(a)
        if ina != inb:
            t = a[0] / (a[0] - b[0])
            out.append((0, a[1] + t * (b[1] - a[1])))
    return out

def draw_panel(c, pts, phi, fill, line, alpha):
    P = [proj(u, v, phi) for u, v in pts]
    c.move_to(P[0][0], P[0][1])
    for p in P[1:]: c.line_to(p[0], p[1])
    c.close_path()
    c.set_source_rgba(*fill, alpha); c.fill_preserve()
    c.set_source_rgba(*line, 1); c.set_line_width(5); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()
    # 받침선·장식(앞쪽 판만 진하게)
    c.set_line_width(3); c.set_source_rgba(*line, 0.7)
    for (a, b) in [((-9,32),(9,32)), ((-18,66),(18,66)), ((-12,48),(14,40)), ((-24,86),(26,76))]:
        seg = [(a[0], a[1]), (b[0], b[1])]
        # 이 반쪽에 속하는 부분만
        us = [s[0] for s in pts]
        lo, hi = min(us), max(us)
        def clip(pt):
            return (max(lo, min(hi, pt[0])), pt[1] + (b[1]-a[1]) * (max(lo, min(hi, pt[0])) - pt[0]) / (b[0]-a[0]))
        p0, p1 = clip(seg[0]), clip(seg[1])
        if abs(p0[0]-p1[0]) < 0.5: continue
        q0, q1 = proj(*p0, phi), proj(*p1, phi)
        c.move_to(q0[0], q0[1]); c.line_to(q1[0], q1[1]); c.stroke()
    lo = min(p[0] for p in pts); hi = max(p[0] for p in pts)
    for (x, y) in [(-8,44),(10,52),(-20,80),(12,84),(24,90),(-30,94),(-6,27)]:
        if lo <= x <= hi:
            q = proj(x, y, phi)
            c.set_source_rgba(0.88, 0.2, 0.25, 1); c.arc(q[0], q[1], 13, 0, 2*math.pi); c.fill()
            c.set_source_rgba(1, 1, 1, 0.6); c.arc(q[0]-4, q[1]-4, 4, 0, 2*math.pi); c.fill()

s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
c = cairo.Context(s)
g = cairo.LinearGradient(0, 0, 0, H)
g.add_color_stop_rgb(0, 0.98, 0.97, 0.94); g.add_color_stop_rgb(1, 0.93, 0.91, 0.86)
c.set_source(g); c.paint()
# 그림자
c.save(); c.translate(CX, BASEY + 6); c.scale(1, 0.32)
rg = cairo.RadialGradient(0, 0, 10, 0, 0, 330)
rg.add_color_stop_rgba(0, 0, 0, 0, 0.22); rg.add_color_stop_rgba(1, 0, 0, 0, 0)
c.set_source(rg); c.arc(0, 0, 330, 0, 2*math.pi); c.fill(); c.restore()

GREEN = (0.18, 0.62, 0.38); DARK = (0.08, 0.36, 0.2)
A, B = math.radians(35), math.radians(-55)
panels = []
for phi in (A, B):
    for side in (1, -1):
        pts = half(TREE, side)
        depth = proj(side * 30, 60, phi)[2]
        panels.append((depth, pts, phi))
panels.sort(key=lambda p: -p[0])   # 먼 것(z 큰 것)부터
for d, pts, phi in panels:
    shade = 0.78 if d > 0 else 0.95
    draw_panel(c, pts, phi, tuple(k * shade for k in GREEN), DARK, 0.92)
# 줄기 색
# 별
sx, sy, _ = proj(0, 0, 0)
cy = sy - 70
c.set_source_rgb(0.98, 0.78, 0.15)
for i in range(10):
    a = -math.pi/2 + i * math.pi/5; r = 75 if i % 2 == 0 else 32
    (c.move_to if i == 0 else c.line_to)(sx + r*math.cos(a), cy + r*math.sin(a))
c.close_path(); c.fill_preserve(); c.set_source_rgb(0.75, 0.5, 0.05); c.set_line_width(4); c.stroke()
# 글
c.select_font_face("Noto Sans CJK KR", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
c.set_font_size(40); c.set_source_rgb(0.2, 0.2, 0.22)
t = "완성 모습 · A·B를 끼워 세운 입체 트리"
c.move_to(CX - c.text_extents(t)[4]/2, 1110); c.show_text(t)
c.select_font_face("Noto Sans CJK KR", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
c.set_font_size(28); c.set_source_rgb(0.45, 0.45, 0.5)
t = "높이 약 12cm · 오마주 3D펜 무료 도안 No.001 · homagelab.kr"
c.move_to(CX - c.text_extents(t)[4]/2, 1158); c.show_text(t)
s.write_to_png(OUT)
