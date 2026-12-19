import cairocffi as cairo, math, sys

MM = 72 / 25.4
W, H = 210, 297
INK = (0.18, 0.18, 0.2)
SUB = (0.45, 0.45, 0.5)
RED = (0.86, 0.2, 0.25)
GREEN = (0.13, 0.55, 0.36)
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

def tree(c, cx, top, slot):
    pts = [(0,0),(18,32),(9,32),(30,66),(18,66),(42,100),(7,100),(7,120),(-7,120),(-7,100),
           (-42,100),(-18,66),(-30,66),(-9,32),(-18,32)]
    P = lambda p: (cx + p[0], top + p[1])
    # outline
    c.set_source_rgb(*INK); c.set_line_width(1.3); c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.move_to(*P(pts[0]))
    for p in pts[1:]: c.line_to(*P(p))
    c.close_path(); c.stroke()
    # inner supports
    c.set_line_width(0.8); c.set_source_rgb(*SUB)
    for a, b in [((-9,32),(9,32)), ((-18,66),(18,66))]:
        c.move_to(*P(a)); c.line_to(*P(b)); c.stroke()
    # garlands (diagonal)
    sy = (0, 60) if slot == "top" else (60, 120)
    for a, b in [((-12,48),(14,40)), ((-24,86),(26,76)), ((-6,20),(6,16))]:
        ym = a[1] + (b[1]-a[1]) * (0 - a[0]) / (b[0]-a[0])
        if sy[0] <= ym <= sy[1]:
            f = lambda x: (x, a[1] + (b[1]-a[1]) * (x - a[0]) / (b[0]-a[0]))
            for seg in ((a, f(-3)), (f(3), b)):
                c.move_to(*P(seg[0])); c.line_to(*P(seg[1])); c.stroke()
        else:
            c.move_to(*P(a)); c.line_to(*P(b)); c.stroke()
    # center spine except slot
    y0, y1 = (60, 120) if slot == "top" else (0, 60)
    c.move_to(*P((0, y0 if slot == "top" else 0))); c.line_to(*P((0, 100 if slot == "top" else y1))); c.stroke()
    # ornaments
    c.set_line_width(0.9)
    for (x, y) in [(-8,44),(10,52),(-20,80),(12,84),(24,90),(-30,94),(-6,27)]:
        c.set_source_rgb(*RED); c.arc(cx + x, top + y, 2.6, 0, 2*math.pi); c.stroke()
    # slot
    sy0, sy1 = (0, 60) if slot == "top" else (60, 120)
    c.set_source_rgba(1, 0.9, 0.9, 1); c.rectangle(cx - 1.6, top + sy0, 3.2, sy1 - sy0); c.fill()
    c.set_source_rgb(*RED); c.set_line_width(0.6); c.set_dash([1.6, 1.2])
    for dx in (-1.6, 1.6):
        c.move_to(cx + dx, top + sy0); c.line_to(cx + dx, top + sy1); c.stroke()
    c.set_dash([])

def star(c, cx, cy, R=12, r=5):
    c.set_source_rgb(*INK); c.set_line_width(1.2)
    for i in range(10):
        a = -math.pi/2 + i * math.pi / 5
        rr = R if i % 2 == 0 else r
        (c.move_to if i == 0 else c.line_to)(cx + rr*math.cos(a), cy + rr*math.sin(a))
    c.close_path(); c.stroke()
    c.set_line_width(0.6); c.set_source_rgb(*SUB)
    c.move_to(cx, cy - R); c.line_to(cx, cy + R*0.8); c.stroke()

def page(c):
    c.set_source_rgb(1, 1, 1); c.paint()
    # header band
    c.set_source_rgb(*GREEN); c.rectangle(0, 0, W, 4); c.fill()
    text(c, "오마주 3D펜 무료 도안  No.001", 14, 14, 3.6, GREEN, cairo.FONT_WEIGHT_BOLD)
    text(c, "크리스마스 트리 — 끼워서 세우는 입체 도안", 14, 24, 7.2, INK, cairo.FONT_WEIGHT_BOLD)
    text(c, "난이도 ★★☆ 보통   ·   약 30분   ·   추천 색: 초록 · 갈색 · 노랑 · 빨강", 14, 31.5, 3.4, SUB)
    text(c, "A4 실제 크기(배율 100%)로 인쇄하세요 → 아래 눈금이 5cm인지 확인", 14, 37, 3.0, SUB)
    # scale bar
    c.set_source_rgb(*INK); c.set_line_width(0.5)
    c.move_to(150, 35); c.line_to(200, 35); c.stroke()
    for i in range(6):
        c.move_to(150 + i*10, 33.5); c.line_to(150 + i*10, 36.5); c.stroke()
    text(c, "5cm", 175, 41, 2.6, SUB, align="c")
    # pieces
    tree(c, 57, 52, "top"); tree(c, 153, 52, "bottom")
    text(c, "A  ·  위에서 틈", 57, 182, 3.6, INK, cairo.FONT_WEIGHT_BOLD, "c")
    text(c, "B  ·  아래에서 틈", 153, 182, 3.6, INK, cairo.FONT_WEIGHT_BOLD, "c")
    # star
    star(c, 105, 64)
    text(c, "별(1개)", 105, 82, 3.0, SUB, align="c")
    # legend
    y = 192
    c.set_source_rgb(*INK); c.set_line_width(1.3); c.move_to(14, y); c.line_to(26, y); c.stroke()
    text(c, "바깥선(먼저, 두껍게)", 29, y + 1.2, 3.0)
    c.set_source_rgb(*SUB); c.set_line_width(0.8); c.move_to(80, y); c.line_to(92, y); c.stroke()
    text(c, "받침선·장식선", 95, y + 1.2, 3.0)
    c.set_source_rgb(*RED); c.set_line_width(0.6); c.set_dash([1.6,1.2]); c.move_to(138, y); c.line_to(150, y); c.stroke(); c.set_dash([])
    text(c, "틈(비워 두기)", 153, y + 1.2, 3.0)
    # steps
    c.set_source_rgb(0.97, 0.97, 0.95); c.rectangle(14, 200, 182, 62); c.fill()
    text(c, "이렇게 만들어요", 20, 210, 4.2, INK, cairo.FONT_WEIGHT_BOLD)
    steps = [
        "1  도안 위에 투명 파일(OHP 필름)을 올려요. 없으면 투명 테이프를 넓게 붙여도 돼요.",
        "2  A·B를 바깥선 → 받침선 순서로 그려요. 빨간 점선 칸은 꼭 비워 두세요.",
        "3  1~2분 식힌 뒤 살살 떼어 내고, A의 틈에 B의 틈을 끼워 십자로 세워요.",
        "4  별을 그려 맨 위에 붙이고, 장식 구슬은 색을 바꿔 꾹 눌러 찍어요.",
    ]
    for i, s in enumerate(steps):
        text(c, s, 20, 220 + i * 9, 3.5)
    text(c, "⚠ 노즐이 뜨거워요. 만 14세 미만은 보호자와 함께 사용하세요.", 20, 257, 3.1, RED)
    # footer
    c.set_source_rgb(0.85, 0.85, 0.85); c.set_line_width(0.3); c.move_to(14, 274); c.line_to(196, 274); c.stroke()
    text(c, "오마주(HOMAGE) 3D펜 도안  ·  homagelab.kr", 14, 280, 3.0, INK, cairo.FONT_WEIGHT_BOLD)
    text(c, "개인·가정·수업에서 무료로 쓰세요. 재배포·판매는 금지예요.  © 2026 오마주", 14, 285, 2.7, SUB)
    text(c, "P67 3D펜 · PLA 1.75mm로 그렸어요", 196, 280, 3.0, GREEN, align="r")

out = sys.argv[1]
s = cairo.PDFSurface(out + ".pdf", W * MM, H * MM)
c = cairo.Context(s); c.scale(MM, MM); page(c); s.finish()
sc = 1000 / W
s2 = cairo.ImageSurface(cairo.FORMAT_RGB24, 1000, int(H * sc))
c2 = cairo.Context(s2); c2.scale(sc, sc); page(c2); s2.write_to_png(out + ".png")
