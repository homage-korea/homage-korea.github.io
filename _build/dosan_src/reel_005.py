# reel_001.py 틀(화면 구성·색·글꼴·속도) 그대로 — 도안 좌표·제목·색만 No.005 복주머니로 바꿈 (reel_003 구조 사용)
# 색 순서(필라멘트 원리, 대표 12/22 21:50): 빨강 → 분홍 → 노랑, 교체 2번. 되돌아가는 색 없음.
#   빨강: 큰·작은 몸통 바깥선 → 몸통 채우기
#   분홍: 큰·작은 주름 바깥선 → 채우기 → 주름 결 선(위에 올림)
#   노랑: 큰·작은 매듭 띠 선 → 채우기 → 꽃·점(위에 꾹 찍기)
import cairocffi as cairo, math, subprocess, sys, os
from PIL import Image
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geom_005 import BODY, FRILL, FRILL_LINES, BAND, FLOWER, FLOWER_R, SIDE_DOTS

W, H, FPS, DUR = 1080, 1920, 30, 15.0
F = "Noto Sans CJK KR"
RAINBOW = [(1,0.65,0.24),(1,0.37,0.64),(0.66,0.44,1),(0.36,0.72,1),(0.4,0.85,0.6)]
S = 5.8
BX, BY = 360, 600            # 큰 복주머니 주름 맨 위 가운데
SS = S * 0.6
SX, SY = 835, 860            # 작은 복주머니
RED = (0.9, 0.3, 0.36); REDFILL = (0.95, 0.45, 0.5)
PINK = (0.95, 0.55, 0.68); PINKFILL = (1.0, 0.72, 0.8)
YEL = (0.98, 0.76, 0.2); YELFILL = (1.0, 0.85, 0.4)

fin = Image.open(sys.argv[2]).convert("RGB").resize((860, 860), Image.LANCZOS)
fin_a = np.array(fin.convert("RGBA"))
fin_surf = cairo.ImageSurface.create_for_data(
    bytearray(np.dstack([fin_a[:,:,2],fin_a[:,:,1],fin_a[:,:,0],fin_a[:,:,3]]).tobytes()),
    cairo.FORMAT_ARGB32, 860, 860)

def T(P, ox, oy, s): return [(ox + x*s, oy + y*s) for x, y in P]
B_BODY, B_FRILL, B_BAND = T(BODY, BX, BY, S), T(FRILL, BX, BY, S), T(BAND, BX, BY, S)
S_BODY, S_FRILL, S_BAND = T(BODY, SX, SY, SS), T(FRILL, SX, SY, SS), T(BAND, SX, SY, SS)
B_FL = [T(L, BX, BY, S) for L in FRILL_LINES]; S_FL = [T(L, SX, SY, SS) for L in FRILL_LINES]
DOTS = ([(BX + x*S, BY + y*S, r*S*0.95) for (x, y), r in zip(FLOWER, FLOWER_R)]
        + [(BX + x*S, BY + y*S, 3*S) for (x, y) in SIDE_DOTS]
        + [(SX + x*SS, SY + y*SS, r*SS*0.95) for (x, y), r in zip(FLOWER, FLOWER_R)]
        + [(SX + x*SS, SY + y*SS, 3*SS) for (x, y) in SIDE_DOTS])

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


def poly_path(c, P):
    c.move_to(*P[0]); [c.line_to(*p) for p in P[1:]]; c.close_path()

def fill_zig(c, P, hole, frac, col, step=13):
    """P 안(hole 육각형은 빼고)을 지그재그 필라멘트로 채움. 펜 끝(안쪽으로 맞춘 값)을 돌려줌"""
    if frac <= 0: return None
    FP = fill_path(P, step)
    c.save(); c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); poly_path(c, P)
    if hole: poly_path(c, hole)
    c.clip(); tip = partial(c, FP, frac); filament(c, col, 12); c.restore()
    xs = [p[0] for p in P]; cx = (min(xs)+max(xs))/2; hw = (max(xs)-min(xs))/2*0.25
    return (max(cx-hw, min(cx+hw, tip[0])), tip[1])

def stroke_part(c, P, f, col, w=11, close=False):
    if f <= 0: return None
    PP = P + [P[0]] if close else P
    tip = partial(c, PP, f); filament(c, col, w); return tip if f < 1 else None

# 색별 일정 (시작, 길이)
SCHED = {
    "r_big": (1.8, 1.0), "r_sm": (2.8, 0.5), "r_fill_big": (3.3, 1.7), "r_fill_sm": (5.0, 0.6),
    "swap1": (5.6, 0.5),
    "p_big": (6.1, 0.45), "p_sm": (6.55, 0.3), "p_fill_big": (6.85, 0.55), "p_fill_sm": (7.4, 0.3), "p_line": (7.7, 0.3),
    "swap2": (8.0, 0.5),
    "y_big": (8.5, 0.25), "y_sm": (8.75, 0.15), "y_fill_big": (8.9, 0.25), "y_fill_sm": (9.15, 0.15), "y_dot": (9.3, 0.55),
}
def P_(t, k): a, d = SCHED[k]; return ease((t-a)/d)

def phase(t):
    if t < 5.6: return RED, "빨강 필라멘트: 몸통 바깥선 → 지그재그로 채우기"
    if t < 6.1: return None, "이제 분홍색 필라멘트로 바꿔요"
    if t < 8.0: return PINK, "분홍 필라멘트: 주름 그리고 채우기 → 결 선"
    if t < 8.5: return None, "이제 노란색 필라멘트로 바꿔요"
    return YEL, "노랑 필라멘트: 매듭 띠 → 꽃·점 꾹 찍기"

def pen_tip_col(c, x, y, col, lift=0):
    y -= lift
    c.save(); c.translate(x, y); c.rotate(-0.6)
    c.set_source_rgb(*[v*0.8 for v in col]); c.rectangle(-5, -330, 10, 80); c.fill()   # 꽂힌 필라멘트
    c.set_source_rgb(*col); c.rectangle(-3, -330, 6, 80); c.fill()
    c.set_source_rgb(0.2, 0.2, 0.25); c.move_to(0, 0); c.line_to(14, -40); c.line_to(-14, -40); c.close_path(); c.fill()
    c.set_source_rgb(*[v*0.8 for v in col]); c.arc(0, -2, 5, 0, 2*math.pi); c.fill()
    c.set_source_rgb(0.75, 0.68, 0.95); rr(c, -20, -260, 40, 222, 18); c.fill()
    c.set_source_rgb(0.95, 0.95, 1); rr(c, -20, -260, 40, 50, 18); c.fill()
    c.restore()

def swap_scene(c, t, k, old, new, at):
    a, d = SCHED[k]; u = (t - a) / d
    lift = 120 * math.sin(math.pi * max(0, min(1, u)))
    col = old if u < 0.5 else new
    pen_tip_col(c, *at, col, lift)
    # 필라멘트 두 가닥(빠지는 것 · 들어가는 것)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for cc, dx, al in ((old, -40, 1-u), (new, 40, u)):
        c.set_source_rgba(*cc, max(0, min(1, al))); c.set_line_width(14)
        c.move_to(SX + dx - 120, 1530); c.line_to(SX + dx + 120, 1530 - 50); c.stroke()

def frame(t):
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(s); bg(c)
    if t < 1.6:
        a = ease(t/0.6)
        text(c, "3D펜 무료 도안", W/2, 820, 110, alpha=a)
        text(c, "No.005 복주머니", W/2, 960, 64, (0.36,0.42,0.9), alpha=a)
        text(c, "한 장으로 그리는 쉬운 도안 · 약 25분", W/2, 1060, 40, (0.45,0.45,0.52), False, alpha=a)
    elif t < 13.5:
        text(c, "No.005 복주머니", W/2, 250, 60)
        col, sub = phase(t) if t < 10 else (None, "같은 색부터 한 번에 그리면 덜 갈아 끼워요")
        text(c, sub, W/2, 330, 36, (0.45,0.45,0.52), False)
        card(c, 60, 420, 960, 1180, ease((t-1.6)/0.5))
        guide_a = 1 - ease((t-10)/0.6) if t >= 10 else 1
        if guide_a > 0:
            c.push_group()
            for P in (B_BODY, B_FRILL, B_BAND, S_BODY, S_FRILL, S_BAND): guide(c, P + [P[0]])
            text(c, "큰 복주머니", BX, 1420, 40, (0.45,0.45,0.52)); text(c, "작은 복주머니", SX, 1370, 36, (0.45,0.45,0.52))
            tips = []
            # ① 빨강 — 몸통
            tips.append(fill_zig(c, B_BODY, None, P_(t, "r_fill_big"), REDFILL))
            tips.append(fill_zig(c, S_BODY, None, P_(t, "r_fill_sm"), REDFILL, 11))
            tips.append(stroke_part(c, B_BODY, P_(t, "r_big"), RED, 10, True))
            tips.append(stroke_part(c, S_BODY, P_(t, "r_sm"), RED, 9, True))
            # ② 분홍 — 주름
            tips.append(fill_zig(c, B_FRILL, None, P_(t, "p_fill_big"), PINKFILL, 12))
            tips.append(fill_zig(c, S_FRILL, None, P_(t, "p_fill_sm"), PINKFILL, 10))
            tips.append(stroke_part(c, B_FRILL, P_(t, "p_big"), PINK, 10, True))
            tips.append(stroke_part(c, S_FRILL, P_(t, "p_sm"), PINK, 9, True))
            fl = P_(t, "p_line")
            for i, L in enumerate(B_FL + S_FL):
                f = max(0, min(1, fl*6 - i)); tips.append(stroke_part(c, L, f, PINK, 8))
            # ③ 노랑 — 매듭 띠(위에) · 꽃·점
            tips.append(fill_zig(c, B_BAND, None, P_(t, "y_fill_big"), YELFILL, 10))
            tips.append(fill_zig(c, S_BAND, None, P_(t, "y_fill_sm"), YELFILL, 8))
            tips.append(stroke_part(c, B_BAND, P_(t, "y_big"), YEL, 10, True))
            tips.append(stroke_part(c, S_BAND, P_(t, "y_sm"), YEL, 8, True))
            nd = len(DOTS)
            for i, (x, y, r) in enumerate(DOTS): pop(c, x, y, r, YEL, ease((t-9.3-i*0.5/nd)/0.12))
            tip = None
            for cand in tips:
                if cand: tip = cand
            if 9.3 <= t < 9.85:
                d = DOTS[min(nd-1, int((t-9.3)/(0.55/nd)))]; tip = (d[0], d[1])
            if t < 9.9:
                if 5.6 <= t < 6.1: swap_scene(c, t, "swap1", RED, PINK, (BX, BY + 40*S))
                elif 8.0 <= t < 8.5: swap_scene(c, t, "swap2", PINK, YEL, (BX, BY + 20*S))
                elif tip and col: pen_tip_col(c, *tip, col)
            c.pop_group_to_source(); c.paint_with_alpha(guide_a)
        if t >= 10:
            a = ease((t-10)/0.8)
            c.save(); c.translate(110, 480); c.set_source_surface(fin_surf, 0, 0); c.paint_with_alpha(a); c.restore()
            text(c, "새해 선물 상자에 붙이면 완성!", W/2, 1480, 56, (0.8,0.25,0.32), alpha=a)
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
if len(sys.argv) > 3:   # 확인용: 지정한 초의 장면만 png로
    for tt in sys.argv[3].split(","):
        fr_ = frame(float(tt)); im = Image.frombuffer("RGBA", (W, H), fr_, "raw", "BGRA", 0, 1).convert("RGB"); im.save(out.replace(".mp4", f"_{tt}.jpg"), quality=85)
    sys.exit()
n = int(DUR*FPS)
p = subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","bgra","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
    "-c:v","libx264","-preset","veryfast","-crf","23","-pix_fmt","yuv420p","-movflags","+faststart",out], stdin=subprocess.PIPE)
for i in range(n): p.stdin.write(frame(i/FPS))
p.stdin.close(); p.wait()
