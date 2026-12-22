import cairocffi as cairo, math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geom_002 import *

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

def snowman(c, ox, oy):
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.set_source_rgb(*SUB); c.set_line_width(0.8)
    c.move_to(ox - 20, oy + 21); c.line_to(ox + 20, oy + 21); c.stroke()   # 모자 챙
    poly(c, HATBAND, ox, oy, False); c.stroke()
    poly(c, SCARF, ox, oy); c.stroke()
    poly(c, NOSE, ox, oy); c.stroke()
    c.set_line_width(0.9)
    for (x, y) in EYES: c.arc(ox + x, oy + y, 2.4, 0, 2*math.pi); c.stroke()
    for (x, y) in MOUTH: c.arc(ox + x, oy + y, 1.2, 0, 2*math.pi); c.stroke()
    c.set_source_rgb(*RED)
    for (x, y) in BUTTONS: c.arc(ox + x, oy + y, 3.5, 0, 2*math.pi); c.stroke()
    c.set_source_rgb(*INK); c.set_line_width(1.3)
    poly(c, outline(), ox, oy); c.stroke()

def flake_piece(c, cx, cy, R, r):
    c.set_source_rgb(*INK); c.set_line_width(1.2); c.set_line_join(cairo.LINE_JOIN_ROUND)
    poly(c, flake(cx, cy, R, r), 0, 0); c.stroke()
    c.set_source_rgb(*SUB); c.set_line_width(0.6)
    for i in range(3):
        a = -math.pi/2 + i*math.pi/3
        c.move_to(cx - R*0.6*math.cos(a), cy - R*0.6*math.sin(a)); c.line_to(cx + R*0.6*math.cos(a), cy + R*0.6*math.sin(a)); c.stroke()

def page(c):
    c.set_source_rgb(1, 1, 1); c.paint()
    c.set_source_rgb(*BLUE); c.rectangle(0, 0, W, 4); c.fill()
    text(c, "오마주 3D펜 무료 도안  No.002", 14, 14, 3.6, BLUE, cairo.FONT_WEIGHT_BOLD)
    text(c, "눈사람 — 한 장으로 그리는 평면 도안", 14, 24, 7.2, INK, cairo.FONT_WEIGHT_BOLD)
    text(c, "난이도 ★☆☆ 쉬움   ·   약 20분   ·   추천 색: 흰색 · 남색 · 빨강 · 주황", 14, 31.5, 3.4, SUB)
    text(c, "A4 실제 크기(배율 100%)로 인쇄하세요 → 아래 눈금이 5cm인지 확인", 14, 37, 3.0, SUB)
    c.set_source_rgb(*INK); c.set_line_width(0.5)
    c.move_to(150, 35); c.line_to(200, 35); c.stroke()
    for i in range(6):
        c.move_to(150 + i*10, 33.5); c.line_to(150 + i*10, 36.5); c.stroke()
    text(c, "5cm", 175, 41, 2.6, SUB, align="c")
    snowman(c, 78, 48)
    text(c, "눈사람(1장)", 78, 186, 3.6, INK, cairo.FONT_WEIGHT_BOLD, "c")
    flake_piece(c, 160, 82, 17, 9)
    flake_piece(c, 160, 140, 13, 7)
    text(c, "눈꽃(2개) · 옆에 붙이거나 따로 걸어요", 160, 170, 3.0, SUB, align="c")
    y = 194
    c.set_source_rgb(*INK); c.set_line_width(1.3); c.move_to(14, y); c.line_to(26, y); c.stroke()
    text(c, "바깥선(먼저, 두껍게)", 29, y + 1.2, 3.0)
    c.set_source_rgb(*SUB); c.set_line_width(0.8); c.move_to(80, y); c.line_to(92, y); c.stroke()
    text(c, "모자·목도리·코 선", 95, y + 1.2, 3.0)
    c.new_path(); c.set_source_rgb(*RED); c.set_line_width(0.9); c.arc(142, y, 2, 0, 2*math.pi); c.stroke()
    text(c, "단추(꾹 눌러 찍기)", 147, y + 1.2, 3.0)
    c.set_source_rgb(0.97, 0.97, 0.95); c.rectangle(14, 200, 182, 62); c.fill()
    text(c, "이렇게 만들어요", 20, 210, 4.2, INK, cairo.FONT_WEIGHT_BOLD)
    steps = [
        "1  도안 위에 투명 파일(OHP 필름)을 올려요. 없으면 투명 테이프를 넓게 붙여도 돼요.",
        "2  흰색으로 바깥선을 한 바퀴 그리고, 모자·목도리·코 선을 따라 그려요.",
        "3  칸 안을 지그재그로 채워요. 몸은 흰색, 모자는 남색, 목도리는 빨강, 코는 주황.",
        "4  눈·입·단추를 꾹 눌러 찍고, 식힌 뒤 떼어 내요. 눈꽃도 같은 방법으로 그려요.",
    ]
    for i, s in enumerate(steps):
        text(c, s, 20, 220 + i * 9, 3.5)
    text(c, "⚠ 노즐이 뜨거워요. 만 14세 미만은 보호자와 함께 사용하세요.", 20, 257, 3.1, RED)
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
