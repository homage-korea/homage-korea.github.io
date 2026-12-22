# reel_001.py 틀 그대로 — 도안 좌표·제목·색만 No.002 눈사람으로 바꿈
import cairocffi as cairo, math, subprocess, sys, os
from PIL import Image
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geom_002 import outline, HAT, HATBAND, SCARF, NOSE, EYES, MOUTH, BUTTONS, flake

W, H, FPS, DUR = 1080, 1920, 30, 15.0
F = "Noto Sans CJK KR"
RAINBOW = [(1,0.65,0.24),(1,0.37,0.64),(0.66,0.44,1),(0.36,0.72,1),(0.4,0.85,0.6)]
S = 6.2
OX, OY = 430, 560            # 눈사람 모자 꼭대기 가운데
FLAKES = [(820, 720, 85, 45), (820, 1060, 65, 35)]
ICEBLUE = (0.45, 0.66, 0.95); SNOWFILL = (0.86, 0.92, 1.0)
NAVY = (0.3, 0.36, 0.62); RED = (0.95, 0.35, 0.42); ORANGE = (1, 0.6, 0.22); DARK = (0.22, 0.22, 0.28)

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

def rr(c, x, y, w, h, r):
    c.new_sub_path(); c.arc(x+w-r, y+r, r, -math.pi/2, 0); c.arc(x+w-r, y+h-r, r, 0, math.pi/2)
    c.arc(x+r, y+h-r, r, math.pi/2, math.pi); c.arc(x+r, y+r, r, math.pi, 3*math.pi/2); c.close_path()

def card(c, x, y, w, h, alpha=1):
    c.set_source_rgba(0, 0, 0, 0.06*alpha)
    for k in range(6):
        rr(c, x-k+4, y-k+10, w+2*k, h+2*k, 36); c.fill()
    c.set_source_rgba(1, 1, 1, alpha); rr(c, x, y, w, h, 36); c.fill()

def T(P): return [(OX + x*S, OY + y*S) for x, y in P]
SNOW_P, HAT_P, SCARF_P, NOSE_P, BAND_P = T(outline()), T(HAT), T(SCARF), T(NOSE), T(HATBAND)
FLAKE_P = [flake(cx, cy, R, r) for cx, cy, R, r in FLAKES]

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

def draw_fill(c, P, frac, col, step=13):
    """테두리 안을 지그재그 필라멘트로 채움. 진행 중 펜 끝 좌표를 돌려줌(선 밖이면 가장 가까운 안쪽)."""
    if frac <= 0: return None
    FP = fill_path(P, step)
    c.save(); c.move_to(*P[0]); [c.line_to(*p) for p in P[1:]]; c.close_path(); c.clip()
    tip = partial(c, FP, frac); filament(c, col, 12); c.restore()
    xs = [p[0] for p in P]; cx = (min(xs)+max(xs))/2; hw = (max(xs)-min(xs))/2*0.7
    return (max(cx-hw, min(cx+hw, tip[0])), tip[1])

def guide(c, P):
    c.set_source_rgb(0.75, 0.75, 0.8); c.set_line_width(2.5); c.set_dash([10, 8])
    c.move_to(*P[0]); [c.line_to(*p) for p in P[1:]]; c.stroke(); c.set_dash([])

def pen_tip(c, x, y):
    c.set_source_rgb(0.2, 0.2, 0.25); c.save(); c.translate(x, y); c.rotate(-0.6)
    c.move_to(0, 0); c.line_to(14, -40); c.line_to(-14, -40); c.close_path(); c.fill()
    c.set_source_rgb(0.75, 0.68, 0.95); rr(c, -20, -260, 40, 222, 18); c.fill()
    c.set_source_rgb(0.95, 0.95, 1); rr(c, -20, -260, 40, 50, 18); c.fill()
    c.restore()

def pop(c, x, y, r, col, a):
    if a <= 0: return
    c.set_source_rgb(*col); c.arc(x, y, r*a, 0, 2*math.pi); c.fill()
    c.set_source_rgba(1,1,1,0.6); c.arc(x-r*0.3, y-r*0.3, r*0.28*a, 0, 2*math.pi); c.fill()

def frame(t):
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(s); bg(c)
    if t < 1.6:
        a = ease(t/0.6)
        text(c, "3D펜 무료 도안", W/2, 820, 110, alpha=a)
        text(c, "No.002 눈사람", W/2, 960, 64, (0.36,0.42,0.9), alpha=a)
        text(c, "한 장으로 그리는 쉬운 도안 · 약 20분", W/2, 1060, 40, (0.45,0.45,0.52), False, alpha=a)
    elif t < 13.5:
        text(c, "No.002 눈사람", W/2, 250, 60)
        text(c, "도안 위에 투명 파일을 올리고 따라 그려요", W/2, 330, 38, (0.45,0.45,0.52), False)
        card(c, 60, 420, 960, 1180, ease((t-1.6)/0.5))
        guide_a = 1 - ease((t-10)/0.6) if t >= 10 else 1
        if guide_a > 0:
            c.push_group()
            for P in (SNOW_P, SCARF_P, NOSE_P, *FLAKE_P): guide(c, P)
            text(c, "눈사람", OX, 1440, 40, (0.45,0.45,0.52)); text(c, "눈꽃 2개", FLAKES[0][0], 1190, 36, (0.45,0.45,0.52))
            tip = None
            fo = ease((t-1.8)/2.6)                  # 바깥선
            fs = ease((t-4.4)/0.6); fn = ease((t-5.0)/0.4)   # 목도리·코 선
            gb = ease((t-5.4)/1.8); gh = ease((t-7.2)/0.8); gs = ease((t-8.0)/0.8)  # 채우기
            t1 = draw_fill(c, SNOW_P, gb, SNOWFILL)
            t2 = draw_fill(c, HAT_P, gh, NAVY, 12)
            t3 = draw_fill(c, SCARF_P, gs, RED, 11)
            if gs >= 1: draw_fill(c, NOSE_P, 1, ORANGE, 8)
            if gh >= 1: c.move_to(*BAND_P[0]); c.line_to(*BAND_P[1]); filament(c, RED, 10)
            if fo > 0: tip = partial(c, SNOW_P, fo); filament(c, ICEBLUE)
            if fs > 0:
                tp = partial(c, SCARF_P, fs); filament(c, RED, 9)
                if fs < 1: tip = tp
            if fn > 0:
                tp = partial(c, NOSE_P, fn); filament(c, ORANGE, 8)
                if fn < 1: tip = tp
            for f, tt in ((gb, t1), (gh, t2), (gs, t3)):
                if 0 < f < 1: tip = tt
            for i, (x, y) in enumerate(EYES): pop(c, OX+x*S, OY+y*S, 15, DARK, ease((t-8.8-i*0.06)/0.2))
            for i, (x, y) in enumerate(MOUTH): pop(c, OX+x*S, OY+y*S, 8, DARK, ease((t-8.95-i*0.05)/0.2))
            for i, (x, y) in enumerate(BUTTONS): pop(c, OX+x*S, OY+y*S, 19, RED, ease((t-9.1-i*0.08)/0.2))
            ff = ease((t-9.0)/0.8)
            for P in FLAKE_P:
                if ff > 0:
                    if ff >= 1:
                        c.move_to(*P[0]); [c.line_to(*p) for p in P[1:]]; c.close_path(); c.set_source_rgb(0.78, 0.88, 1); c.fill()
                    st = partial(c, P, ff); filament(c, ICEBLUE, 9)
                    if ff < 1: tip = st
            if tip and t < 9.9: pen_tip(c, *tip)
            c.pop_group_to_source(); c.paint_with_alpha(guide_a)
        if t >= 10:
            a = ease((t-10)/0.8)
            c.save(); c.translate(110, 480); c.set_source_surface(fin_surf, 0, 0); c.paint_with_alpha(a); c.restore()
            text(c, "창문에 붙이면 겨울 장식 완성!", W/2, 1480, 56, (0.2,0.42,0.75), alpha=a)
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
