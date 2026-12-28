import cairocffi as cairo, math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geom_008 import *
# 완성 모습: 3D펜으로 그려 떼어 낸 평면 펭귄 큰 것·작은 것 (코드로 그림, AI 이미지 생성 아님)
W, H = 1200, 1200
OUT = sys.argv[1]
NAVY = (0.25, 0.32, 0.52); NAVY_L = (0.13, 0.17, 0.32)
WHT = (0.97, 0.98, 1.0); WHT_L = (0.78, 0.82, 0.9)
ORG = (1.0, 0.62, 0.25); ORG_L = (0.85, 0.42, 0.1)

def path(c, P, close=True):
    c.move_to(*P[0]); [c.line_to(*p) for p in P[1:]]
    if close: c.close_path()

def fil_fill(c, P, col, line, step=13, lw=9, hole=None, holes=None):
    holes = holes or ([hole] if hole else [])
    c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    path(c, P)
    for hh in holes: path(c, hh)
    c.set_source_rgb(*col); c.fill_preserve(); c.save(); c.clip()
    xs = [p[0] for p in P]; ys = [p[1] for p in P]
    c.set_line_width(step*0.55); c.set_line_cap(cairo.LINE_CAP_ROUND)
    y = min(ys)
    while y < max(ys) + step:
        c.move_to(min(xs) - 10, y); c.line_to(max(xs) + 10, y + step*0.4)
        c.set_source_rgba(1, 1, 1, 0.3); c.stroke()
        c.move_to(min(xs) - 10, y + step*0.5); c.line_to(max(xs) + 10, y + step*0.9)
        c.set_source_rgba(*[v*0.9 for v in col], 0.5); c.stroke()
        y += step
    c.restore()
    for Q in ([P] + holes):
        path(c, Q); c.set_line_join(cairo.LINE_JOIN_ROUND)
        c.set_source_rgb(*line); c.set_line_width(lw); c.stroke_preserve()
        c.set_source_rgba(1, 1, 1, 0.35); c.set_line_width(lw/3); c.stroke()

def dot(c, x, y, r, col):
    c.set_source_rgb(*[v*0.8 for v in col]); c.arc(x, y + 2, r, 0, 2*math.pi); c.fill()
    c.set_source_rgb(*col); c.arc(x, y, r, 0, 2*math.pi); c.fill()
    c.set_source_rgba(1, 1, 1, 0.6); c.arc(x - r*0.3, y - r*0.3, r*0.3, 0, 2*math.pi); c.fill()

def peng(c, ox, oy, s):
    T = lambda P: scaled(P, s, ox, oy)
    c.save(); c.translate(16*s/6, 20*s/6)
    path(c, T(BODY)); c.set_source_rgba(0.2, 0.3, 0.45, 0.13); c.fill(); c.restore()
    fil_fill(c, T(BODY), NAVY, NAVY_L, 13*s/6.4, 9*s/6.4, T(BELLY))
    fil_fill(c, T(BELLY), WHT, WHT_L, 13*s/6.4, 8*s/6.4, holes=[T(E) for E in EYE_RINGS])
    for (x, y) in EYES: dot(c, ox + x*s, oy + y*s, EYE_R*s*1.05, NAVY)
    for P in ORANGE: fil_fill(c, T(P), ORG, ORG_L, 11*s/6.4, 8*s/6.4)

s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(s)
g = cairo.LinearGradient(0, 0, 0, H)
g.add_color_stop_rgb(0, 0.95, 0.97, 1.0); g.add_color_stop_rgb(1, 0.99, 0.95, 0.92)
c.set_source(g); c.paint()
peng(c, 390, 150, 7.6)
peng(c, 982, 560, 4.4)
c.select_font_face("Noto Sans CJK KR", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
c.set_font_size(40); c.set_source_rgb(0.2, 0.2, 0.22)
t = "완성 모습 · 한 장으로 그린 큰·작은 펭귄"
c.move_to(W/2 - c.text_extents(t)[4]/2, 1110); c.show_text(t)
c.select_font_face("Noto Sans CJK KR", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
c.set_font_size(28); c.set_source_rgb(0.45, 0.45, 0.5)
t = "높이 약 10.7cm · 오마주 3D펜 무료 도안 No.008 · homagelab.kr"
c.move_to(W/2 - c.text_extents(t)[4]/2, 1158); c.show_text(t)
s.write_to_png(OUT)
