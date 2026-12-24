import cairocffi as cairo, math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geom_004 import *

MM = 72 / 25.4
W, H = 210, 297
INK = (0.18, 0.18, 0.2)
SUB = (0.45, 0.45, 0.5)
RED = (0.86, 0.2, 0.25)
ACC = (0.72, 0.48, 0.2)     # 머리띠 색(양 — 따뜻한 갈색)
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

def slot(c, g, ox, oy):
    x0, y0, x1, y1 = g.bounds
    c.set_source_rgba(1, 0.9, 0.9, 1); c.rectangle(ox + x0, oy + y0, x1 - x0, y1 - y0); c.fill()
    c.set_source_rgb(*RED); c.set_line_width(0.6); c.set_dash([1.6, 1.2])
    for x in (x0, x1): c.move_to(ox + x, oy + y0); c.line_to(ox + x, oy + y1); c.stroke()
    c.set_dash([])

def body_draw(c, ox, oy):
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    for g in LEG_SLOTS: slot(c, g, ox, oy)
    # 털·얼굴·다리 칸 나누는 보조선
    c.set_source_rgb(*SUB); c.set_line_width(0.8)
    path(c, HEAD, ox, oy); c.stroke()
    for x0 in LEGS_X:
        c.move_to(ox + x0, oy + 10); c.line_to(ox + x0 + LEG_W, oy + 10)
    # 다리 윗선은 털에 가려지므로 털 바깥선이 칸 경계 — 보조선은 털 바깥선 아래쪽만
    c.new_path()
    c.save()
    for x0 in LEGS_X: c.rectangle(ox + x0, oy + 8, LEG_W, 30)
    c.clip()
    path(c, FLEECE_ALL, ox, oy); c.stroke(); c.restore()
    c.set_source_rgb(*INK); c.set_line_width(1.3); path(c, BODY, ox, oy); c.stroke()
    # 남색: 눈·입
    c.set_source_rgb(0.24, 0.3, 0.6); c.set_line_width(0.8)
    c.arc(ox + EYE[0], oy + EYE[1], 2.2, 0, 2 * math.pi); c.stroke()
    c.set_dash([1.2, 0.9]); c.move_to(ox + MOUTH[0][0], oy + MOUTH[0][1])
    for p in MOUTH[1:]: c.line_to(ox + p[0], oy + p[1])
    c.stroke(); c.set_dash([])

def stand_draw(c, cx, top):
    slot(c, STAND_SLOT, cx, top)
    c.set_source_rgb(*INK); c.set_line_width(1.3); path(c, STAND, cx, top); c.stroke()

def page(c):
    c.set_source_rgb(1, 1, 1); c.paint()
    c.set_source_rgb(*ACC); c.rectangle(0, 0, W, 4); c.fill()
    text(c, "오마주 3D펜 무료 도안  No.004", 14, 14, 3.6, ACC, cairo.FONT_WEIGHT_BOLD)
    text(c, "2027 정미년 양 — 받침에 끼워 세우는 도안", 14, 24, 7.2, INK, cairo.FONT_WEIGHT_BOLD)
    text(c, "난이도 ★★☆ 보통   ·   약 30분   ·   추천 색: 흰색 · 베이지 · 초록 · 남색", 14, 31.5, 3.4, SUB)
    text(c, "A4 실제 크기(배율 100%)로 인쇄하세요 → 아래 눈금이 5cm인지 확인", 14, 37, 3.0, SUB)
    c.set_source_rgb(*INK); c.set_line_width(0.5)
    c.move_to(150, 35); c.line_to(200, 35); c.stroke()
    for i in range(6):
        c.move_to(150 + i*10, 33.5); c.line_to(150 + i*10, 36.5); c.stroke()
    text(c, "5cm", 175, 41, 2.6, SUB, align="c")
    body_draw(c, 72, 92)
    text(c, "몸통(1개) · 길이 약 9.5cm", 72, 152, 3.6, INK, cairo.FONT_WEIGHT_BOLD, "c")
    text(c, "다리 아래 빨간 칸이 틈이에요", 72, 158, 3.0, SUB, align="c")
    stand_draw(c, 165, 70); stand_draw(c, 165, 104)
    text(c, "받침(2개)", 165, 134, 3.6, INK, cairo.FONT_WEIGHT_BOLD, "c")
    text(c, "위 가운데 빨간 칸이 틈", 165, 140, 3.0, SUB, align="c")
    y = 182
    c.set_source_rgb(*INK); c.set_line_width(1.3); c.move_to(14, y); c.line_to(26, y); c.stroke()
    text(c, "바깥선(먼저, 두껍게)", 29, y + 1.2, 3.0)
    c.set_source_rgb(*SUB); c.set_line_width(0.8); c.move_to(76, y); c.line_to(88, y); c.stroke()
    text(c, "색 나누는 선", 91, y + 1.2, 3.0)
    c.set_source_rgb(*RED); c.set_line_width(0.6); c.set_dash([1.6,1.2]); c.move_to(124, y); c.line_to(136, y); c.stroke(); c.set_dash([])
    text(c, "틈(비워 두기)", 139, y + 1.2, 3.0)
    text(c, "털 흰색 · 얼굴·귀·다리 베이지 · 받침 초록 · 눈·입 남색", 14, 191, 3.0, SUB)
    c.set_source_rgb(0.97, 0.97, 0.95); c.rectangle(14, 198, 182, 64); c.fill()
    text(c, "이렇게 만들어요", 20, 207, 4.2, INK, cairo.FONT_WEIGHT_BOLD)
    steps = [
        "1  도안 위에 투명 파일(OHP 필름)을 올려요. 흰색으로 털 바깥선을 그리고 털 칸을 채워요.",
        "2  베이지로 바꿔 얼굴·귀·다리 2개를 그리고 채워요. 다리 아래 빨간 칸(틈)은 비워 둬요.",
        "3  초록으로 바꿔 받침 2개를 그리고 채워요. 받침 위 빨간 칸(틈)도 비워 둬요.",
        "4  남색으로 바꿔 눈과 입을 올려요. 식힌 뒤 떼어 내 다리 틈을 받침 틈에 십자로 끼우면 서요.",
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
