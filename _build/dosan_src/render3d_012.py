import cairocffi as cairo, math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geom_012 import *
# 완성 모습: 3D펜으로 그려 떼어 낸 평면 붕어빵 큰 두 마리·작은 두 마리 (코드로 그림, AI 이미지 생성 아님)
W, H = 1200, 1200
OUT = sys.argv[1]
YEL = (1.0, 0.84, 0.42); YEL_L = (0.88, 0.62, 0.18)
ORG = (1.0, 0.62, 0.3); ORG_L = (0.86, 0.42, 0.14)
BRN = (0.55, 0.33, 0.2)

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

def ridge(c, P, w, col):
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    path(c, P, False); c.set_source_rgb(*[v*0.75 for v in col]); c.set_line_width(w + 3); c.stroke_preserve()
    c.set_source_rgb(*col); c.set_line_width(w); c.stroke_preserve()
    c.set_source_rgba(1, 1, 1, 0.4); c.set_line_width(w*0.3); c.stroke()

def fishes(c, ox, oy, s):
    T = lambda P: scaled(P, s, ox, oy)
    for k in "LR":
        c.save(); c.translate(16*s/6, 20*s/6)
        path(c, T(FISH[k])); c.set_source_rgba(0.2, 0.3, 0.45, 0.13); c.fill(); c.restore()
    for k in "LR":
        fil_fill(c, T(TAIL[k]), ORG, ORG_L, 13*s/6.4, 9*s/6.4)
        fil_fill(c, T(FIN_T[k]), ORG, ORG_L, 12*s/6.4, 9*s/6.4)
        fil_fill(c, T(FIN_B[k]), ORG, ORG_L, 12*s/6.4, 9*s/6.4)
        fil_fill(c, T(BODY[k]), YEL, YEL_L, 13*s/6.4, 9*s/6.4)
        ridge(c, T(GILL[k]), 9*s/6.4, BRN)
        for P in SCALES[k]: ridge(c, T(P), 8*s/6.4, BRN)
        ex, ey = EYE[k]; dot(c, ox + ex*s, oy + ey*s, EYE_R*s, BRN)

s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(s)
g = cairo.LinearGradient(0, 0, 0, H)
g.add_color_stop_rgb(0, 0.95, 0.97, 1.0); g.add_color_stop_rgb(1, 0.99, 0.95, 0.92)
c.set_source(g); c.paint()
fishes(c, 600, 370, 8.6)
fishes(c, 600, 840, 4.6)
c.select_font_face("Noto Sans CJK KR", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
c.set_font_size(40); c.set_source_rgb(0.2, 0.2, 0.22)
t = "완성 모습 · 한 장으로 그린 붕어빵 네 마리"
c.move_to(W/2 - c.text_extents(t)[4]/2, 1110); c.show_text(t)
c.select_font_face("Noto Sans CJK KR", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
c.set_font_size(28); c.set_source_rgb(0.45, 0.45, 0.5)
t = "한 마리 길이 약 7.5cm · 오마주 3D펜 무료 도안 No.012 · homagelab.kr"
c.move_to(W/2 - c.text_extents(t)[4]/2, 1158); c.show_text(t)
s.write_to_png(OUT)
