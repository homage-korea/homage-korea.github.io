import cairocffi as cairo, math, subprocess, sys
from PIL import Image
import numpy as np

W, H, FPS, DUR = 1080, 1920, 30, 15.0
F = "Noto Sans CJK KR"
TREE = [(0,0),(18,32),(9,32),(30,66),(18,66),(42,100),(7,100),(7,120),(-7,120),(-7,100),
        (-42,100),(-18,66),(-30,66),(-9,32),(-18,32),(0,0)]
ORN = [(-8,44),(10,52),(-20,80),(12,84),(24,90),(-30,94),(-6,27)]
ORN_COL = [(0.95,0.35,0.42),(1,0.78,0.25),(0.45,0.6,0.98),(0.95,0.35,0.42),(1,0.78,0.25),(0.45,0.6,0.98),(0.95,0.35,0.42)]
RAINBOW = [(1,0.65,0.24),(1,0.37,0.64),(0.66,0.44,1),(0.36,0.72,1),(0.4,0.85,0.6)]
S = 4.6
PA = (320, 610); PB = (760, 610)   # tree tops
GREEN = (0.22, 0.72, 0.46); BROWN = (0.62, 0.42, 0.28); YELLOW = (1, 0.8, 0.2)

fin = Image.open(sys.argv[2]).convert("RGB").resize((860, 860), Image.LANCZOS)
fin_a = np.array(fin.convert("RGBA"))
fin_surf = cairo.ImageSurface.create_for_data(
    bytearray(np.dstack([fin_a[:,:,2],fin_a[:,:,1],fin_a[:,:,0],fin_a[:,:,3]]).tobytes()),
    cairo.FORMAT_ARGB32, 860, 860)

def ease(t): t = max(0, min(1, t)); return t*t*(3-2*t)

def text(c, s, x, y, size, col=(0.12,0.12,0.16), bold=True, alpha=1, align="c"):
    c.select_font_face(F, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(size); xb, yb, w, h, xa, ya = c.text_extents(s)
    if align == "c": x -= xa/2
    c.set_source_rgba(*col, alpha); c.move_to(x, y); c.show_text(s)

def bg(c):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, 1, 0.975, 0.95); g.add_color_stop_rgb(1, 0.95, 0.95, 1)
    c.set_source(g); c.paint()
    n = len(RAINBOW); bw = W / n
    for i, col in enumerate(RAINBOW):
        c.set_source_rgb(*col); c.rectangle(i*bw, 0, bw+1, 18); c.fill()
        c.rectangle(i*bw, H-18, bw+1, 18); c.fill()

def card(c, x, y, w, h, alpha=1):
    c.set_source_rgba(0, 0, 0, 0.06*alpha)
    for k in range(6):
        rr(c, x-k+4, y-k+10, w+2*k, h+2*k, 36); c.fill()
    c.set_source_rgba(1, 1, 1, alpha); rr(c, x, y, w, h, 36); c.fill()

def rr(c, x, y, w, h, r):
    c.new_sub_path(); c.arc(x+w-r, y+r, r, -math.pi/2, 0); c.arc(x+w-r, y+h-r, r, 0, math.pi/2)
    c.arc(x+r, y+h-r, r, math.pi/2, math.pi); c.arc(x+r, y+r, r, math.pi, 3*math.pi/2); c.close_path()

def pts(top, slot):
    return [(top[0] + p[0]*S, top[1] + p[1]*S) for p in TREE]

def plen(P): return sum(math.dist(P[i], P[i+1]) for i in range(len(P)-1))

def partial(c, P, frac):
    L = plen(P) * frac; c.move_to(*P[0]); tip = P[0]
    for i in range(len(P)-1):
        d = math.dist(P[i], P[i+1])
        if L >= d: c.line_to(*P[i+1]); L -= d; tip = P[i+1]
        else:
            t = L/d; tip = (P[i][0] + (P[i+1][0]-P[i][0])*t, P[i][1] + (P[i+1][1]-P[i][1])*t); c.line_to(*tip); break
    return tip

def filament(c, col, w=11):
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.set_source_rgba(*[v*0.75 for v in col], 1); c.set_line_width(w+3); c.stroke_preserve()
    c.set_source_rgb(*col); c.set_line_width(w); c.stroke_preserve()
    c.set_source_rgba(1, 1, 1, 0.45); c.set_line_width(w*0.3); c.stroke()

def fill_path(P, step=13):
    xs=[p[0] for p in P]; ys=[p[1] for p in P]
    x0,x1,y0,y1=min(xs),max(xs),min(ys),max(ys)
    out=[]; y=y0+step/2; k=0
    while y<y1:
        a,b=(x0,x1) if k%2==0 else (x1,x0)
        out.append((a,y)); out.append((b,y+step*0.5)); y+=step; k+=1
    return out

SLOT_HW = 1.6   # 틈 반폭(mm) — 도안 make_001.py 와 같음. 이 칸은 펜으로 채우지 않는다(끼우는 자리)

def slot_rect(P, slot):
    """A(top): 위에서 0~60mm, B(bottom): 아래 60~120mm 가운데 틈. 화면 좌표 (x, y, w, h)."""
    y0, y1 = (0, 60) if slot == "top" else (60, 120)
    return (P[0][0] - SLOT_HW*S, P[0][1] + y0*S, 2*SLOT_HW*S, (y1 - y0)*S)

def clip_without_slot(c, shape, P, slot):
    """shape(c) 로 만든 경로에서 틈 칸만 빼고 clip."""
    shape(c); c.rectangle(*slot_rect(P, slot))
    c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); c.clip(); c.set_fill_rule(cairo.FILL_RULE_WINDING)

def draw_fill(c, P, frac, col, slot):
    if frac<=0: return None
    FP=fill_path(P)
    ytr = P[0][1] + 100*S
    c.save()
    clip_without_slot(c, lambda c: (c.move_to(*P[0]), [c.line_to(*p) for p in P[1:]], c.close_path()), P, slot)
    c.rectangle(0, 0, W, ytr); c.clip()
    tip=partial(c, [p for p in FP if p[1] <= ytr+6] or FP, frac); filament(c, col, 12)
    c.restore()
    if frac >= 1:
        c.save()
        clip_without_slot(c, lambda c: c.rectangle(P[0][0]-7*S, ytr, 14*S, 20*S), P, slot)
        TP = fill_path([(P[0][0]-7*S, ytr), (P[0][0]+7*S, ytr+20*S)], 11)
        partial(c, TP, 1); filament(c, (0.8, 0.62, 0.45), 11); c.restore()
    return tip

def slot_mark(c, P, slot):
    """틈 칸: 연분홍 바탕 + 빨간 점선(도안과 같은 표시) — 채우기 뒤에도 비어 보이게 맨 위에 그림."""
    x, y, w, h = slot_rect(P, slot)
    c.set_source_rgba(1, 0.9, 0.9, 1); c.rectangle(x, y, w, h); c.fill()
    c.set_source_rgb(0.86, 0.2, 0.25); c.set_line_width(2.5); c.set_dash([8, 6])
    for dx in (0, w): c.move_to(x + dx, y); c.line_to(x + dx, y + h); c.stroke()
    c.set_dash([])

def guide(c, P):
    c.set_source_rgb(0.75, 0.75, 0.8); c.set_line_width(2.5); c.set_dash([10, 8])
    c.move_to(*P[0]); [c.line_to(*p) for p in P[1:]]; c.stroke(); c.set_dash([])

def pen_tip(c, x, y):
    c.set_source_rgb(0.2, 0.2, 0.25); c.save(); c.translate(x, y); c.rotate(-0.6)
    c.move_to(0, 0); c.line_to(14, -40); c.line_to(-14, -40); c.close_path(); c.fill()
    c.set_source_rgb(0.75, 0.68, 0.95); rr(c, -20, -260, 40, 222, 18); c.fill()
    c.set_source_rgb(0.95, 0.95, 1); rr(c, -20, -260, 40, 50, 18); c.fill()
    c.restore()

def star(c, cx, cy, R, frac=1):
    P = []
    for i in range(11):
        a = -math.pi/2 + i*math.pi/5; r = R if i % 2 == 0 else R*0.42
        P.append((cx + r*math.cos(a), cy + r*math.sin(a)))
    tip = partial(c, P, frac); filament(c, YELLOW, 9); return tip

def frame(t):
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(s); bg(c)
    # header always
    if t < 1.6:
        a = ease(t/0.6)
        text(c, "3D펜 무료 도안", W/2, 820, 110, alpha=a)
        text(c, "No.001 크리스마스 트리", W/2, 960, 64, (0.36,0.42,0.9), alpha=a)
        text(c, "끼워서 세우는 입체 도안 · 약 30분", W/2, 1060, 40, (0.45,0.45,0.52), False, alpha=a)
    elif t < 13.5:
        text(c, "No.001 크리스마스 트리", W/2, 250, 60)
        if 5.2 <= t < 9.0:
            text(c, "빨간 칸(틈)은 비워 두고 채워요", W/2, 330, 38, (0.86,0.2,0.25))
        else:
            text(c, "도안 위에 투명 파일을 올리고 따라 그려요", W/2, 330, 38, (0.45,0.45,0.52), False)
        cardA = ease((t-1.6)/0.5)
        card(c, 60, 420, 960, 1180, cardA)
        PAp, PBp = pts(PA, "top"), pts(PB, "bottom")
        if t >= 10:
            guide_a = 1 - ease((t-10)/0.6)
        else: guide_a = 1
        if guide_a > 0:
            c.push_group(); guide(c, PAp); guide(c, PBp)
            text(c, "A", PA[0], 1290, 44, (0.45,0.45,0.52)); text(c, "B", PB[0], 1290, 44, (0.45,0.45,0.52)); text(c, "별", W/2, 1545, 36, (0.45,0.45,0.52))
            # draw progress
            fa = ease((t-1.8)/1.8); fb = ease((t-3.6)/1.8)
            ga = ease((t-5.4)/1.7); gb = ease((t-7.1)/1.7)
            LG = (0.55, 0.86, 0.62)
            tip = None
            t1 = draw_fill(c, PAp, ga, LG, "top"); t2 = draw_fill(c, PBp, gb, LG, "bottom")
            if fa > 0: tip = partial(c, PAp, fa); filament(c, GREEN)
            if fb > 0: tip = partial(c, PBp, fb); filament(c, GREEN)
            if 0 < ga < 1: tip = t1
            if 0 < gb < 1: tip = t2
            # trunks brown overlay when tree done
            for k, (top, f) in enumerate(((PA, fa), (PB, fb))):
                if f >= 1:
                    c.move_to(top[0]-7*S, top[1]+100*S); c.line_to(top[0]-7*S, top[1]+120*S)
                    c.line_to(top[0]+7*S, top[1]+120*S); c.line_to(top[0]+7*S, top[1]+100*S); filament(c, BROWN, 9)
            # 틈 칸(끼우는 자리)은 채우지 않고 비워 둔 채로 보이게
            slot_mark(c, PAp, "top"); slot_mark(c, PBp, "bottom")
            # ornaments pop 8.0-9.0
            for i, (ox, oy) in enumerate(ORN):
                for top in (PA, PB):
                    a = ease((t-8.8-i*0.06)/0.2)
                    if a > 0:
                        c.set_source_rgb(*ORN_COL[i]); c.arc(top[0]+ox*S, top[1]+oy*S, 13*a, 0, 2*math.pi); c.fill()
                        c.set_source_rgba(1,1,1,0.6); c.arc(top[0]+ox*S-3, top[1]+oy*S-3, 3.5*a, 0, 2*math.pi); c.fill()
            fs = ease((t-9.0)/0.8)
            SP = []
            for i in range(11):
                a2 = -math.pi/2 + i*math.pi/5; r2 = 60 if i % 2 == 0 else 25
                SP.append((W/2 + r2*math.cos(a2), 1420 + r2*math.sin(a2)))
            guide(c, SP)
            if fs > 0:
                if fs >= 1:
                    c.save(); c.move_to(*SP[0]); [c.line_to(*p) for p in SP[1:]]; c.close_path(); c.set_source_rgb(1, 0.88, 0.45); c.fill(); c.restore()
                st = star(c, W/2, 1420, 60, fs)
                if fs < 1: tip = st
            if tip and t < 9.9: pen_tip(c, *tip)
            c.pop_group_to_source(); c.paint_with_alpha(guide_a)
        if t >= 10:
            a = ease((t-10)/0.8)
            c.save(); c.translate(110, 480); c.set_source_surface(fin_surf, 0, 0); c.paint_with_alpha(a); c.restore()
            text(c, "틈끼리 끼우면 완성!", W/2, 1480, 60, (0.13,0.55,0.36), alpha=a)
    else:
        a = ease((t-13.5)/0.5)
        text(c, "무료 다운로드", W/2, 820, 104, alpha=a)
        text(c, "A4 인쇄용 PDF · 이미지 저장", W/2, 930, 46, (0.45,0.45,0.52), False, alpha=a)
        c.set_source_rgba(0.36,0.42,0.9,a); rr(c, 190, 1010, 700, 120, 60); c.fill()
        text(c, "프로필 링크 homagelab.kr", W/2, 1088, 50, (1,1,1), alpha=a)
        text(c, "HOMAGE 3D PEN", W/2, 1700, 40, (0.6,0.6,0.66), alpha=a)
    s.flush()
    return bytes(s.get_data())

out = sys.argv[1]
n = int(DUR*FPS)
p = subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","bgra","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
    "-c:v","libx264","-preset","veryfast","-crf","23","-pix_fmt","yuv420p","-movflags","+faststart",out], stdin=subprocess.PIPE)
for i in range(n): p.stdin.write(frame(i/FPS))
p.stdin.close(); p.wait()
