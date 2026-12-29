# reel_001.py 틀(화면 구성·색·글꼴·속도) 그대로 — 도안 좌표·제목·색만 No.009 북극곰으로 바꿈 (reel_008 구조 사용)
# 색 순서(필라멘트 원리, 대표 12/22 21:50): 흰색 → 하늘색 → 검정, 교체 2번. 되돌아가는 색 없음.
#   흰색: 큰·작은 북극곰 바깥선 → 몸 전체 채우기(다리 사이는 비움)
#   하늘색: 큰·작은 얼음판 선 → 채우기(곰 발 아래는 곰이 덮고 있어 비움)
#   검정: 큰·작은 눈 꾹 → 코 선 → 코 채우기(위에 올림)
import cairocffi as cairo, math, subprocess, sys, os
from PIL import Image
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geom_009 import BEAR, ICE, EYE, EYE_R, EYE_RING, NOSE, show_rings

W, H, FPS, DUR = 1080, 1920, 30, 15.0
F = "Noto Sans CJK KR"
RAINBOW = [(1,0.65,0.24),(1,0.37,0.64),(0.66,0.44,1),(0.36,0.72,1),(0.4,0.85,0.6)]
S = 5.0
BX, BY = 545, 700            # 큰 북극곰 몸통 가운데
SS = 3.4
SX, SY = 545, 1195           # 작은 북극곰
WHT = (0.64, 0.7, 0.8); WHTFILL = (0.93, 0.95, 0.98)
SKY = (0.28, 0.58, 0.88); SKYFILL = (0.62, 0.84, 0.98)
BLK = (0.12, 0.12, 0.15); BLKFILL = (0.27, 0.27, 0.32)

fin = Image.open(sys.argv[2]).convert("RGB").resize((860, 860), Image.LANCZOS)
fin_a = np.array(fin.convert("RGBA"))
fin_surf = cairo.ImageSurface.create_for_data(
    bytearray(np.dstack([fin_a[:,:,2],fin_a[:,:,1],fin_a[:,:,0],fin_a[:,:,3]]).tobytes()),
    cairo.FORMAT_ARGB32, 860, 860)

def T(P, ox, oy, s): return [(ox + x*s, oy + y*s) for x, y in P]
B_BEAR, S_BEAR = T(BEAR, BX, BY, S), T(BEAR, SX, SY, SS)
B_ICE, S_ICE = T(ICE, BX, BY, S), T(ICE, SX, SY, SS)
B_ICE_SHOW = [T(P, BX, BY, S) for P in show_rings()]; S_ICE_SHOW = [T(P, SX, SY, SS) for P in show_rings()]
B_EYE, S_EYE = T(EYE_RING, BX, BY, S), T(EYE_RING, SX, SY, SS)
B_NOSE, S_NOSE = T(NOSE, BX, BY, S), T(NOSE, SX, SY, SS)
EYE_PTS = [(BX + EYE[0]*S, BY + EYE[1]*S, EYE_R*S), (SX + EYE[0]*SS, SY + EYE[1]*SS, EYE_R*SS)]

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
    """P 안(hole 은 빼고 — 하나 또는 여러 개)을 지그재그 필라멘트로 채움. 펜 끝(안쪽으로 맞춘 값)을 돌려줌"""
    if frac <= 0: return None
    FP = fill_path(P, step)
    c.save(); c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); poly_path(c, P)
    holes = [] if not hole else (hole if isinstance(hole[0][0], (list, tuple)) else [hole])
    for hh in holes: poly_path(c, hh)
    c.clip(); tip = partial(c, FP, frac); filament(c, col, 12); c.restore()
    xs = [p[0] for p in P]; cx = (min(xs)+max(xs))/2; hw = (max(xs)-min(xs))/2*0.25
    return (max(cx-hw, min(cx+hw, tip[0])), tip[1])

def stroke_part(c, P, f, col, w=11, close=False):
    if f <= 0: return None
    PP = P + [P[0]] if close else P
    tip = partial(c, PP, f); filament(c, col, w); return tip if f < 1 else None

# 색별 일정 (시작, 길이)
SCHED = {
    "w_big": (1.8, 0.85), "w_sm": (2.65, 0.45),
    "w_fill_big": (3.1, 1.65), "w_fill_sm": (4.75, 0.55),
    "swap1": (5.3, 0.5),
    "s_line": (5.8, 0.6), "s_fill": (6.4, 1.3),
    "swap2": (7.7, 0.5),
    "k_eye": (8.2, 0.35), "k_line": (8.55, 0.4), "k_fill": (8.95, 0.85),
}
def P_(t, k): a, d = SCHED[k]; return ease((t-a)/d)

def phase(t):
    if t < 3.1: return WHT, "흰색 필라멘트: 북극곰 바깥선부터"
    if t < 5.3: return WHT, "다리 사이는 비워 두고 몸을 채워요"
    if t < 5.8: return None, "이제 하늘색 필라멘트로 바꿔요"
    if t < 7.7: return SKY, "하늘색 필라멘트: 얼음판을 채워요"
    if t < 8.2: return None, "이제 검정 필라멘트로 바꿔요"
    return BLK, "검정 필라멘트: 눈 꾹, 코는 위에"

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
        text(c, "No.009 북극곰", W/2, 960, 64, (0.36,0.42,0.9), alpha=a)
        text(c, "한 장으로 그리는 쉬운 도안 · 약 25분", W/2, 1060, 40, (0.45,0.45,0.52), False, alpha=a)
    elif t < 13.5:
        text(c, "No.009 북극곰", W/2, 250, 60)
        col, sub = phase(t) if t < 10 else (None, "같은 색부터 한 번에 그리면 덜 갈아 끼워요")
        text(c, sub, W/2, 330, 36, (0.45,0.45,0.52), False)
        card(c, 60, 420, 960, 1180, ease((t-1.6)/0.5))
        guide_a = 1 - ease((t-10)/0.6) if t >= 10 else 1
        if guide_a > 0:
            c.push_group()
            for P in [B_BEAR, S_BEAR, B_EYE, S_EYE, B_NOSE, S_NOSE] + B_ICE_SHOW + S_ICE_SHOW: guide(c, P + [P[0]])
            text(c, "큰 북극곰", BX, 1025, 36, (0.45,0.45,0.52)); text(c, "작은 북극곰", SX, 1440, 34, (0.45,0.45,0.52))
            tips = []
            # ① 흰색 — 북극곰 몸 전체
            tips.append(fill_zig(c, B_BEAR, None, P_(t, "w_fill_big"), WHTFILL))
            tips.append(fill_zig(c, S_BEAR, None, P_(t, "w_fill_sm"), WHTFILL, 11))
            tips.append(stroke_part(c, B_BEAR, P_(t, "w_big"), WHT, 10, True))
            tips.append(stroke_part(c, S_BEAR, P_(t, "w_sm"), WHT, 9, True))
            # ② 하늘색 — 얼음판(곰이 덮은 곳은 빼고)
            sl, sf = P_(t, "s_line"), P_(t, "s_fill")
            for i, (P, B) in enumerate(((B_ICE, B_BEAR), (S_ICE, S_BEAR))):
                tips.append(fill_zig(c, P, B, max(0, min(1, sf*1.6 - i*0.6)), SKYFILL, 12 if i == 0 else 10))
            for i, Ps in enumerate((B_ICE_SHOW, S_ICE_SHOW)):
                for P in Ps:
                    tips.append(stroke_part(c, P, max(0, min(1, sl*2 - i)), SKY, 9, True))
            # ③ 검정 — 눈 꾹 · 코
            for i, (ex, ey, er) in enumerate(EYE_PTS):
                a_ = max(0, min(1, P_(t, "k_eye") * 2 - i))
                pop(c, ex, ey, er, BLK, a_)
                if 0 < a_ < 1: tips.append((ex, ey))
            kl, kf = P_(t, "k_line"), P_(t, "k_fill")
            for i, P in enumerate((B_NOSE, S_NOSE)):
                tips.append(fill_zig(c, P, None, max(0, min(1, kf*2 - i)), BLKFILL, 7))
            for i, P in enumerate((B_NOSE, S_NOSE)):
                tips.append(stroke_part(c, P, max(0, min(1, kl*2 - i)), BLK, 7, True))
            tip = None
            for cand in tips:
                if cand: tip = cand
            if t < 9.9:
                if 5.3 <= t < 5.8: swap_scene(c, t, "swap1", WHT, SKY, (BX + 60*S, BY + 44*S))
                elif 7.7 <= t < 8.2: swap_scene(c, t, "swap2", SKY, BLK, (BX - 52*S, BY - 16*S))
                elif tip and col: pen_tip_col(c, *tip, col)
            c.pop_group_to_source(); c.paint_with_alpha(guide_a)
        if t >= 10:
            a = ease((t-10)/0.8)
            c.save(); c.translate(110, 480); c.set_source_surface(fin_surf, 0, 0); c.paint_with_alpha(a); c.restore()
            text(c, "창문·냉장고에 붙이면 겨울 장식 완성!", W/2, 1480, 50, (0.2,0.3,0.6), alpha=a)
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
