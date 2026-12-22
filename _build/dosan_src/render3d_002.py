import cairocffi as cairo, math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geom_002 import *
# 완성 모습: 3D펜으로 그려 떼어 낸 평면 눈사람 + 눈꽃 2개 (코드로 그림, AI 이미지 생성 아님)
W, H = 1200, 1200
OUT = sys.argv[1]
S = 6.6; OX, OY = 560, 110
SNOW = (0.95, 0.97, 1.0); SNOW_L = (0.62, 0.74, 0.92)
NAVY = (0.27, 0.33, 0.58); RED = (0.9, 0.3, 0.36); ORANGE = (1, 0.58, 0.22); ICE = (0.55, 0.78, 1.0)

def T(P, ox=OX, oy=OY, s=S): return [(ox + x*s, oy + y*s) for x, y in P]
def path(c, P, close=True):
    c.move_to(*P[0]); [c.line_to(*p) for p in P[1:]]
    if close: c.close_path()

def fil_fill(c, P, col, line, step=13):
    path(c, P); c.set_source_rgb(*col); c.fill_preserve(); c.save(); c.clip()
    xs = [p[0] for p in P]; ys = [p[1] for p in P]
    c.set_line_width(step*0.55); c.set_line_cap(cairo.LINE_CAP_ROUND)
    y = min(ys); k = 0
    while y < max(ys) + step:
        c.move_to(min(xs) - 10, y); c.line_to(max(xs) + 10, y + step*0.4)
        c.set_source_rgba(1, 1, 1, 0.35); c.stroke()
        c.move_to(min(xs) - 10, y + step*0.5); c.line_to(max(xs) + 10, y + step*0.9)
        c.set_source_rgba(*[v*0.9 for v in col], 0.5); c.stroke()
        y += step; k += 1
    c.restore()
    path(c, P); c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.set_source_rgb(*line); c.set_line_width(9); c.stroke_preserve()
    c.set_source_rgba(1, 1, 1, 0.35); c.set_line_width(3); c.stroke()

def dot(c, x, y, r, col):
    c.set_source_rgb(*[v*0.8 for v in col]); c.arc(x, y + 2, r, 0, 2*math.pi); c.fill()
    c.set_source_rgb(*col); c.arc(x, y, r, 0, 2*math.pi); c.fill()
    c.set_source_rgba(1, 1, 1, 0.6); c.arc(x - r*0.3, y - r*0.3, r*0.3, 0, 2*math.pi); c.fill()

s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(s)
g = cairo.LinearGradient(0, 0, 0, H)
g.add_color_stop_rgb(0, 0.95, 0.97, 1.0); g.add_color_stop_rgb(1, 0.89, 0.92, 0.97)
c.set_source(g); c.paint()
# 그림자(살짝 뜬 느낌)
c.save(); c.translate(18, 22); path(c, T(outline())); c.set_source_rgba(0.2, 0.3, 0.5, 0.13); c.fill(); c.restore()
fil_fill(c, T(outline()), SNOW, SNOW_L)
fil_fill(c, T(HAT), NAVY, (0.16, 0.2, 0.4))
c.set_source_rgb(*RED); c.set_line_width(14); c.set_line_cap(cairo.LINE_CAP_ROUND)
path(c, T(HATBAND), False); c.stroke()
fil_fill(c, T(SCARF), RED, (0.68, 0.16, 0.22), 11)
fil_fill(c, T(NOSE), ORANGE, (0.85, 0.42, 0.1), 9)
for x, y in EYES: dot(c, OX + x*S, OY + y*S, 15, (0.2, 0.2, 0.26))
for x, y in MOUTH: dot(c, OX + x*S, OY + y*S, 8, (0.2, 0.2, 0.26))
for x, y in BUTTONS: dot(c, OX + x*S, OY + y*S, 20, RED)
for (cx, cy, R, r) in [(1000, 300, 17, 9), (170, 760, 13, 7)]:
    c.save(); c.translate(10, 14); path(c, T(flake(cx/5.6, cy/5.6, R, r), 0, 0, 5.6)); c.set_source_rgba(0.2, 0.3, 0.5, 0.12); c.fill(); c.restore()
    fil_fill(c, T(flake(cx/5.6, cy/5.6, R, r), 0, 0, 5.6), ICE, (0.25, 0.5, 0.85), 11)
c.select_font_face("Noto Sans CJK KR", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
c.set_font_size(40); c.set_source_rgb(0.2, 0.2, 0.22)
t = "완성 모습 · 한 장으로 그린 눈사람과 눈꽃"
c.move_to(W/2 - c.text_extents(t)[4]/2, 1110); c.show_text(t)
c.select_font_face("Noto Sans CJK KR", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
c.set_font_size(28); c.set_source_rgb(0.45, 0.45, 0.5)
t = "높이 약 13cm · 오마주 3D펜 무료 도안 No.002 · homagelab.kr"
c.move_to(W/2 - c.text_extents(t)[4]/2, 1158); c.show_text(t)
s.write_to_png(OUT)
