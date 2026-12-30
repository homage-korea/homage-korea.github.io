import cairocffi as cairo, math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geom_010 import *

MM = 72 / 25.4
W, H = 210, 297
INK = (0.18, 0.18, 0.2)
SUB = (0.45, 0.45, 0.5)
RED = (0.86, 0.2, 0.25)
ACC = (0.2, 0.42, 0.78)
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

def path(c, geom, ox, oy):
    for R in rings(geom):
        c.move_to(ox + R[0][0], oy + R[0][1])
        for p in R[1:]: c.line_to(ox + p[0], oy + p[1])
        c.close_path()

def slot_draw(c, g, ox, oy):
    x0, y0, x1, y1 = g.bounds
    c.set_source_rgba(1, 0.9, 0.9, 1); c.rectangle(ox + x0, oy + y0, x1 - x0, y1 - y0); c.fill()
    c.set_source_rgb(*RED); c.set_line_width(0.6); c.set_dash([1.6, 1.2])
    for x in (x0, x1): c.move_to(ox + x, oy + y0); c.line_to(ox + x, oy + y1); c.stroke()
    c.set_dash([])

def top_draw(c, P, ox, oy):
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    slot_draw(c, P["slot"], ox, oy)
    # 색 나누는 선(연하게): 손잡이 아래 · 띠 위아래 · 받침 끝 위 — 틈 칸은 건너뜀
    c.set_source_rgb(*SUB); c.set_line_width(0.8)
    for y in (19, 43, 51, 64):
        sect = P["body"].intersection(box(-40, y - 0.05, 40, y + 0.05))
        for g in parts(sect) if sect.area > 0 else []:
            x0, _, x1, _ = g.bounds
            c.move_to(ox + x0, oy + y); c.line_to(ox + x1, oy + y); c.stroke()
    c.set_source_rgb(*INK); c.set_line_width(1.3); path(c, P["body"], ox, oy); c.stroke()
    # 색 글자
    for (lab, y) in (("하늘", 12.5), ("빨강", 33), ("흰색", 48.2), ("빨강", 59), ("하늘색", 78)):
        if lab == "하늘": text(c, lab, ox + 2.6, oy + y, 2.6, SUB)
        else: text(c, lab, ox + 16, oy + y, 3.0, SUB, align="c")

def page(c):
    c.set_source_rgb(1, 1, 1); c.paint()
    c.set_source_rgb(*ACC); c.rectangle(0, 0, W, 4); c.fill()
    text(c, "오마주 3D펜 무료 도안  No.010", 14, 14, 3.6, ACC, cairo.FONT_WEIGHT_BOLD)
    text(c, "털모자 — 끼워서 세우는 입체 도안", 14, 24, 7.2, INK, cairo.FONT_WEIGHT_BOLD)
    text(c, "난이도 ★★☆ 보통   ·   약 30분   ·   추천 색: 빨강 · 하늘색 · 흰색", 14, 31.5, 3.4, SUB)
    text(c, "A4 실제 크기(배율 100%)로 인쇄하세요 → 아래 눈금이 5cm인지 확인", 14, 37, 3.0, SUB)
    c.set_source_rgb(*INK); c.set_line_width(0.5)
    c.move_to(150, 35); c.line_to(200, 35); c.stroke()
    for i in range(6):
        c.move_to(150 + i*10, 33.5); c.line_to(150 + i*10, 36.5); c.stroke()
    text(c, "5cm", 175, 41, 2.6, SUB, align="c")
    top_draw(c, A, 57, 66)
    top_draw(c, B, 153, 66)
    text(c, "A  ·  위에서 틈", 57, 166, 3.6, INK, cairo.FONT_WEIGHT_BOLD, "c")
    text(c, "B  ·  아래에서 틈", 153, 166, 3.6, INK, cairo.FONT_WEIGHT_BOLD, "c")
    text(c, "높이 약 9cm · 접은 단 바닥은 평평하게", 105, 173, 3.0, SUB, align="c")
    y = 184
    c.set_source_rgb(*INK); c.set_line_width(1.3); c.move_to(14, y); c.line_to(26, y); c.stroke()
    text(c, "바깥선(먼저, 두껍게)", 29, y + 1.2, 3.0)
    c.set_source_rgb(*SUB); c.set_line_width(0.8); c.move_to(76, y); c.line_to(88, y); c.stroke()
    text(c, "색 나누는 선", 91, y + 1.2, 3.0)
    c.set_source_rgb(*RED); c.set_line_width(0.6); c.set_dash([1.6,1.2]); c.move_to(124, y); c.line_to(136, y); c.stroke(); c.set_dash([])
    text(c, "틈(비워 두기)", 139, y + 1.2, 3.0)
    text(c, "모자 몸통 빨강 · 방울·접은 단 하늘색 · 가운데 줄무늬 흰색", 14, 192, 3.0, SUB)
    c.set_source_rgb(0.97, 0.97, 0.95); c.rectangle(14, 198, 182, 64); c.fill()
    text(c, "이렇게 만들어요", 20, 207, 4.2, INK, cairo.FONT_WEIGHT_BOLD)
    steps = [
        "1  도안 위에 투명 파일(OHP 필름)을 올려요. 빨강으로 A·B 모자 몸통 칸의 테두리를 그리고 채워요.",
        "2  하늘색으로 바꿔 A·B 방울과 접은 단을 그리고 채워요. 빨간 점선 칸(틈)은 꼭 비워 두세요.",
        "3  흰색으로 바꿔 A·B 가운데 줄무늬를 채워요. 접은 단 바닥은 평평하게 다듬어요.",
        "4  1~2분 식힌 뒤 떼어 내고, A의 틈에 B의 틈을 끼워 십자로 세우면 털모자 완성!",
    ]
    for i, s in enumerate(steps):
        text(c, s, 20, 217 + i * 8.5, 3.4)
    text(c, "같은 색부터 한 번에 그리면 필라멘트를 덜 갈아 끼워요.  ⚠ 노즐이 뜨거워요. 만 14세 미만은 보호자와 함께.", 20, 256, 3.1, RED)
    c.set_source_rgb(0.85, 0.85, 0.85); c.set_line_width(0.3); c.move_to(14, 274); c.line_to(196, 274); c.stroke()
    text(c, "오마주(HOMAGE) 3D펜 도안  ·  homagelab.kr", 14, 280, 3.0, INK, cairo.FONT_WEIGHT_BOLD)
    text(c, "개인·가정·수업에서 무료로 쓰세요. 재배포·판매는 금지예요.  © 2026 오마주", 14, 285, 2.7, SUB)
    text(c, "P67 3D펜 · PLA 1.75mm로 그렸어요", 196, 280, 3.0, ACC, align="r")

out = sys.argv[1]
s = cairo.PDFSurface(out + ".pdf", W * MM, H * MM)
c = cairo.Context(s); c.scale(MM, MM); page(c); s.finish()
px = int(sys.argv[2]) if len(sys.argv) > 2 else 1000
sc = px / W
s2 = cairo.ImageSurface(cairo.FORMAT_RGB24, px, int(H * sc))
c2 = cairo.Context(s2); c2.scale(sc, sc); page(c2); s2.write_to_png(out + ".png")
