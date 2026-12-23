import cairocffi as cairo, math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geom_003 import *

MM = 72 / 25.4
W, H = 210, 297
INK = (0.18, 0.18, 0.2)
SUB = (0.45, 0.45, 0.5)
RED = (0.86, 0.2, 0.25)
BLUE = (0.2, 0.42, 0.75)
F = "Noto Sans CJK KR"

def text(c, s, x, y, size, color=INK, weight=cairo.FONT_WEIGHT_NORMAL, align="l"):
    c.select_font_face(F, cairo.FONT_SLANT_NORMAL, weight)
    c.set_font_size(size)
    c.set_source_rgb(*color)
    xb, yb, w, h, xa, ya = c.text_extents(s)
    if align == "c": x -= xa / 2
    elif align == "r": x -= xa
    c.move_to(x, y)
    c.show_text(s)

def poly(c, P, ox, oy, close=True):
    c.move_to(ox + P[0][0], oy + P[0][1])
    for p in P[1:]: c.line_to(ox + p[0], oy + p[1])
    if close: c.close_path()

def flake_draw(c, ox, oy, BODY, HEXA, LINES, DOTS):
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.set_source_rgb(*INK); c.set_line_width(1.3)
    poly(c, BODY, ox, oy); c.stroke()
    c.set_source_rgb(*SUB); c.set_line_width(0.8)
    poly(c, HEXA, ox, oy); c.stroke()
    c.set_source_rgb(*BLUE); c.set_line_width(0.7); c.set_dash([1.6, 1.2])
    for P in LINES: poly(c, P, ox, oy, False); c.stroke()
    c.set_dash([])
    for (x, y) in DOTS: c.arc(ox + x, oy + y, 2.2, 0, 2*math.pi); c.stroke()

def page(c):
    c.set_source_rgb(1, 1, 1); c.paint()
    c.set_source_rgb(*BLUE); c.rectangle(0, 0, W, 4); c.fill()
    text(c, "오마주 3D펜 무료 도안  No.003", 14, 14, 3.6, BLUE, cairo.FONT_WEIGHT_BOLD)
    text(c, "눈꽃 결정 — 여섯 가지 눈꽃 평면 도안", 14, 24, 7.2, INK, cairo.FONT_WEIGHT_BOLD)
    text(c, "난이도 ★☆☆ 쉬움   ·   약 25분   ·   추천 색: 하늘색 · 흰색 · 남색", 14, 31.5, 3.4, SUB)
    text(c, "A4 실제 크기(배율 100%)로 인쇄하세요 → 아래 눈금이 5cm인지 확인", 14, 37, 3.0, SUB)
    c.set_source_rgb(*INK); c.set_line_width(0.5)
    c.move_to(150, 35); c.line_to(200, 35); c.stroke()
    for i in range(6):
        c.move_to(150 + i*10, 33.5); c.line_to(150 + i*10, 36.5); c.stroke()
    text(c, "5cm", 175, 41, 2.6, SUB, align="c")
    flake_draw(c, 78, 115, BIG, BIG_HEX, BIG_LINES, BIG_DOTS)
    text(c, "큰 눈꽃(1개) · 높이 약 13cm", 78, 190, 3.6, INK, cairo.FONT_WEIGHT_BOLD, "c")
    flake_draw(c, 168, 100, SMALL, SMALL_HEX, SMALL_LINES, SMALL_DOTS)
    text(c, "작은 눈꽃(1개)", 168, 144, 3.4, INK, cairo.FONT_WEIGHT_BOLD, "c")
    text(c, "가지 사이 빈 곳에 실을", 168, 152, 3.0, SUB, align="c")
    text(c, "꿰어 걸 수 있어요", 168, 157, 3.0, SUB, align="c")
    y = 196
    c.set_source_rgb(*INK); c.set_line_width(1.3); c.move_to(14, y); c.line_to(26, y); c.stroke()
    text(c, "바깥선(하늘색)", 29, y + 1.2, 3.0)
    c.set_source_rgb(*SUB); c.set_line_width(0.8); c.move_to(72, y); c.line_to(84, y); c.stroke()
    text(c, "가운데 육각형(흰색)", 87, y + 1.2, 3.0)
    c.set_source_rgb(*BLUE); c.set_line_width(0.7); c.set_dash([1.6, 1.2]); c.move_to(136, y); c.line_to(148, y); c.stroke(); c.set_dash([])
    text(c, "위에 올리는 선·점(남색)", 151, y + 1.2, 3.0)
    c.set_source_rgb(0.97, 0.97, 0.95); c.rectangle(14, 202, 182, 60); c.fill()
    text(c, "이렇게 만들어요", 20, 210, 4.2, INK, cairo.FONT_WEIGHT_BOLD)
    steps = [
        "1  도안 위에 투명 파일(OHP 필름)을 올려요. 없으면 투명 테이프를 넓게 붙여도 돼요.",
        "2  하늘색으로 두 눈꽃의 바깥선을 그리고, 육각형만 남기고 가지를 지그재그로 채워요.",
        "3  흰색으로 바꿔 두 눈꽃의 가운데 육각형을 그리고 채워요.",
        "4  남색으로 바꿔 가지 가운데 선과 점을 올리고, 식힌 뒤 떼어 내요.",
    ]
    for i, s in enumerate(steps):
        text(c, s, 20, 221 + i * 8.5, 3.5)
    text(c, "같은 색부터 한 번에 그리면 필라멘트를 덜 갈아 끼워요.  ⚠ 노즐이 뜨거워요. 만 14세 미만은 보호자와 함께.", 20, 257, 3.1, RED)
    c.set_source_rgb(0.85, 0.85, 0.85); c.set_line_width(0.3); c.move_to(14, 274); c.line_to(196, 274); c.stroke()
    text(c, "오마주(HOMAGE) 3D펜 도안  ·  homagelab.kr", 14, 280, 3.0, INK, cairo.FONT_WEIGHT_BOLD)
    text(c, "개인·가정·수업에서 무료로 쓰세요. 재배포·판매는 금지예요.  © 2026 오마주", 14, 285, 2.7, SUB)
    text(c, "P67 3D펜 · PLA 1.75mm로 그렸어요", 196, 280, 3.0, BLUE, align="r")

out = sys.argv[1]
s = cairo.PDFSurface(out + ".pdf", W * MM, H * MM)
c = cairo.Context(s); c.scale(MM, MM); page(c); s.finish()
px = int(sys.argv[2]) if len(sys.argv) > 2 else 1000
sc = px / W
s2 = cairo.ImageSurface(cairo.FORMAT_RGB24, px, int(H * sc))
c2 = cairo.Context(s2); c2.scale(sc, sc); page(c2); s2.write_to_png(out + ".png")
