import cairocffi as cairo, math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geom_009 import *

MM = 72 / 25.4
W, H = 210, 297
INK = (0.18, 0.18, 0.2)
SUB = (0.45, 0.45, 0.5)
RED = (0.86, 0.2, 0.25)
BLUE = (0.2, 0.42, 0.75)
GOLD = (0.85, 0.62, 0.05)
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

def poly(c, P, close=True):
    c.move_to(*P[0])
    for p in P[1:]: c.line_to(*p)
    if close: c.close_path()

def bear(c, ox, oy, s):
    T = lambda P: scaled(P, s, ox, oy)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    # 얼음판 보조 표시(하늘색 자리) — 곰 뒤쪽은 그리지 않음
    c.save()
    c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    c.rectangle(-50, -50, 400, 400); poly(c, T(BEAR)); c.clip()
    c.set_source_rgb(*INK); c.set_line_width(1.2); poly(c, T(ICE)); c.stroke()
    c.restore()
    # 북극곰 바깥선(진하게)
    c.set_source_rgb(*INK); c.set_line_width(1.35)
    poly(c, T(BEAR)); c.stroke()
    # 눈·코(검정으로 위에 올림)
    c.set_line_width(1.2)
    poly(c, T(EYE_RING)); c.fill()
    poly(c, T(NOSE)); c.stroke()
    if s < 0.7: return
    text(c, "흰색", ox + 8*s, oy + 2*s, 3.6*s, SUB, align="c")
    text(c, "하늘색(얼음)", ox + 58*s, oy + 46*s, 3.2*s, SUB, align="c")

def page(c):
    c.set_source_rgb(1, 1, 1); c.paint()
    c.set_source_rgb(*BLUE); c.rectangle(0, 0, W, 4); c.fill()
    text(c, "오마주 3D펜 무료 도안  No.009", 14, 14, 3.6, BLUE, cairo.FONT_WEIGHT_BOLD)
    text(c, "북극곰 — 한 장으로 그리는 평면 도안", 14, 24, 7.2, INK, cairo.FONT_WEIGHT_BOLD)
    text(c, "난이도 ★☆☆ 쉬움   ·   약 25분   ·   추천 색: 흰색 · 하늘색 · 검정", 14, 31.5, 3.4, SUB)
    text(c, "A4 실제 크기(배율 100%)로 인쇄하세요 → 아래 눈금이 5cm인지 확인", 14, 37, 3.0, SUB)
    c.set_source_rgb(*INK); c.set_line_width(0.5)
    c.move_to(150, 35); c.line_to(200, 35); c.stroke()
    for i in range(6):
        c.move_to(150 + i*10, 33.5); c.line_to(150 + i*10, 36.5); c.stroke()
    text(c, "5cm", 175, 41, 2.6, SUB, align="c")
    bear(c, 106, 80, 1.0)
    text(c, "큰 북극곰(1개) · 얼음판 길이 약 16cm", 105, 143, 3.6, INK, cairo.FONT_WEIGHT_BOLD, "c")
    bear(c, 76, 165, 0.5)
    text(c, "작은 북극곰(1개)", 160, 168, 3.4, INK, cairo.FONT_WEIGHT_BOLD, "c")
    text(c, "창문·방문에", 160, 176, 3.0, SUB, align="c")
    text(c, "붙여 꾸며요", 160, 181, 3.0, SUB, align="c")
    y = 196
    c.set_source_rgb(*INK); c.set_line_width(1.3); c.move_to(14, y); c.line_to(26, y); c.stroke()
    text(c, "바깥선(먼저 그리기)", 29, y + 1.2, 3.0)
    c.new_path(); c.set_source_rgb(*INK); c.arc(82, y, 1.8, 0, 2*math.pi); c.fill()
    text(c, "눈(검정으로 꾹 찍기)", 86, y + 1.2, 3.0)
    text(c, "코는 검정으로 맨 위에", 150, y + 1.2, 3.0)
    c.set_source_rgb(0.97, 0.97, 0.95); c.rectangle(14, 202, 182, 60); c.fill()
    text(c, "이렇게 만들어요", 20, 210, 4.2, INK, cairo.FONT_WEIGHT_BOLD)
    steps = [
        "1  도안 위에 투명 파일(OHP 필름)을 올려요. 없으면 투명 테이프를 넓게 붙여도 돼요.",
        "2  흰색으로 두 북극곰의 바깥선을 그리고 몸 전체를 빈틈없이 채워요(다리 사이는 비워요).",
        "3  하늘색으로 바꿔 얼음판 선을 그리고 곰 발에 닿게 채워요.",
        "4  검정으로 바꿔 눈을 꾹 찍고 코를 위에 올려 그려요. 식힌 뒤 떼어 내요.",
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
