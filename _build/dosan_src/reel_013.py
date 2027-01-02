# reel_001.py 틀(화면 구성·색·글꼴·속도) 그대로 — 도안 좌표·제목·색만 No.013 귤로 바꿈 (reel_010.py 털모자의 색별 구성·틈 처리 이어받음)
# 색 순서(필라멘트 원리, 대표 12/22 21:50): 주황 → 초록 → 갈색, 교체 2번. 되돌아가는 색 없음.
#   주황: A·B 귤 몸통 테두리 → 채우기(틈은 비움)
#   초록: B 잎 테두리 → 채우기
#   갈색: B 꼭지 테두리 → 채우기
# 실행: python3 reel_013.py out.mp4 dosan/013-tangerine/finished.webp  [확인용: 세 번째 인자 "1,3,6" → 그 초 장면 jpg]
import cairocffi as cairo, math, subprocess, sys, os
from PIL import Image
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geom_013 import *
from shapely import affinity
from shapely.geometry import Point
from shapely.ops import nearest_points

W, H, FPS, DUR = 1080, 1920, 30, 15.0
F = "Noto Sans CJK KR"
RAINBOW = [(1,0.65,0.24),(1,0.37,0.64),(0.66,0.44,1),(0.36,0.72,1),(0.4,0.85,0.6)]
S = 6.0
PX = (300, 780); PY = 590             # A·B 손잡이 맨 위 가운데 위치
# 변수 이름은 입체 틀(engine3d)과 맞추려고 그대로 둠: RED=주황 · BLUE=초록 · YEL=갈색
RED = (0.95, 0.5, 0.1); RFILL = (1.0, 0.72, 0.4)         # 주황 필라멘트
YEL = (0.55, 0.36, 0.22); YFILL = (0.78, 0.6, 0.45)      # 갈색 필라멘트
BLUE = (0.3, 0.65, 0.3); BFILL = (0.6, 0.86, 0.5)        # 초록 필라멘트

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

def fill_path(b, step=13):
    x0, y0, x1, y1 = b
    out=[]; y=y0+step/2; k=0
    while y<y1:
        a,bb=(x0,x1) if k%2==0 else (x1,x0)
        out.append((a,y)); out.append((bb,y+step*0.5)); y+=step; k+=1
    return out

# 도형을 화면 좌표로
def scr(g, ox, oy): return affinity.translate(affinity.scale(g, S, S, origin=(0, 0)), ox, oy)
PCS = [A, B]
RED_S = [scr(P["peel"], x, PY) for P, x in zip(PCS, PX) if not P["peel"].is_empty]
BAND_S = [scr(P["stem"], x, PY) for P, x in zip(PCS, PX) if not P["stem"].is_empty]
BLUE_S = [scr(P["leaf"], x, PY) for P, x in zip(PCS, PX) if not P["leaf"].is_empty]
SLOT_S = [scr(P["slot"], x, PY) for P, x in zip(PCS, PX)]
GUIDE_S = [scr(P["body"], x, PY) for P, x in zip(PCS, PX)]

def all_rings(gs):
    out = []
    for g in gs:
        for gg in parts(g): out.append(list(gg.exterior.coords))
    return out
RED_R, BAND_R, BLUE_R = all_rings(RED_S), all_rings(BAND_S), all_rings(BLUE_S)

def ring_pts(g):
    gg = max(getattr(g, "geoms", [g]), key=lambda k: k.area)
    return list(gg.exterior.coords)

def geom_path(c, g):
    for R in rings(g):
        c.move_to(*R[0]); [c.line_to(*p) for p in R[1:]]; c.close_path()

def fill_zig(c, g, frac, col, step=13):
    """칸(g) 안을 지그재그 필라멘트로 채움 — 틈은 g 에 들어 있지 않으므로 채워지지 않음. 펜 끝(칸 안으로 맞춘 값)을 돌려줌"""
    if frac <= 0: return None
    FP = fill_path(g.bounds, step)
    c.save(); c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); geom_path(c, g); c.clip()
    tip = partial(c, FP, frac); filament(c, col, 12); c.restore()
    if frac >= 1: return None
    p = Point(tip)
    if not g.contains(p): p = nearest_points(g, p)[0]
    return (p.x, p.y)

def stroke_part(c, P, f, col, w=10):
    if f <= 0: return None
    tip = partial(c, P, f); filament(c, col, w); return tip if f < 1 else None

def guide(c, P):
    c.set_source_rgb(0.75, 0.75, 0.8); c.set_line_width(2.5); c.set_dash([10, 8])
    c.move_to(*P[0]); [c.line_to(*p) for p in P[1:]]; c.stroke(); c.set_dash([])

def slot_mark(c, g):
    """틈 칸: 연분홍 바탕 + 빨간 점선 — 채우기 뒤에도 비어 보이게 맨 위에 그림"""
    x0, y0, x1, y1 = g.bounds
    c.set_source_rgba(1, 0.9, 0.9, 1); c.rectangle(x0, y0, x1-x0, y1-y0); c.fill()
    c.set_source_rgb(0.86, 0.2, 0.25); c.set_line_width(2.5); c.set_dash([8, 6])
    for x in (x0, x1): c.move_to(x, y0); c.line_to(x, y1); c.stroke()
    c.set_dash([])

def pop(c, x, y, r, col, a):
    if a <= 0: return
    c.set_source_rgb(*col); c.arc(x, y, r*a, 0, 2*math.pi); c.fill()
    c.set_source_rgba(1,1,1,0.6); c.arc(x-r*0.3, y-r*0.3, r*0.28*a, 0, 2*math.pi); c.fill()

def pen_tip_col(c, x, y, col, lift=0):
    y -= lift
    c.save(); c.translate(x, y); c.rotate(-0.6)
    c.set_source_rgb(*[v*0.8 for v in col]); c.rectangle(-5, -330, 10, 80); c.fill()
    c.set_source_rgb(*col); c.rectangle(-3, -330, 6, 80); c.fill()
    c.set_source_rgb(0.2, 0.2, 0.25); c.move_to(0, 0); c.line_to(14, -40); c.line_to(-14, -40); c.close_path(); c.fill()
    c.set_source_rgb(*[v*0.8 for v in col]); c.arc(0, -2, 5, 0, 2*math.pi); c.fill()
    c.set_source_rgb(0.75, 0.68, 0.95); rr(c, -20, -260, 40, 222, 18); c.fill()
    c.set_source_rgb(0.95, 0.95, 1); rr(c, -20, -260, 40, 50, 18); c.fill()
    c.restore()

# 색별 일정 (시작, 길이)
SCHED = {
    "r_line": (1.8, 1.1), "r_fill": (2.9, 2.3),
    "swap1": (5.2, 0.5),
    "b_line": (5.7, 0.5), "b_fill": (6.2, 1.2),
    "swap2": (7.4, 0.5),
    "y_line": (7.9, 0.4), "y_fill": (8.3, 1.0),
}
def P_(t, k): a, d = SCHED[k]; return ease((t-a)/d)

def phase(t):
    if t < 5.2: return RED, "주황: 귤 몸통 — 빨간 칸(틈)은 비워 두고 채워요", True
    if t < 5.7: return None, "이제 초록색 필라멘트로 바꿔요", False
    if t < 7.4: return BLUE, "초록: B의 잎 — 몸통에 맞닿게 채워요", False
    if t < 7.9: return None, "이제 갈색 필라멘트로 바꿔요", False
    return YEL, "갈색: B의 꼭지 — 바닥은 평평하게 다듬어요", False

def seq(n, f, i):
    """n개를 차례로 그릴 때 i번째의 진행도"""
    return max(0, min(1, f * n - i))

def swap_scene(c, t, k, old, new, at):
    a, d = SCHED[k]; u = (t - a) / d
    lift = 120 * math.sin(math.pi * max(0, min(1, u)))
    pen_tip_col(c, *at, old if u < 0.5 else new, lift)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for cc, dx, al in ((old, -40, 1-u), (new, 40, u)):
        c.set_source_rgba(*cc, max(0, min(1, al))); c.set_line_width(14)
        c.move_to(540 + dx - 120, 1520); c.line_to(540 + dx + 120, 1520 - 50); c.stroke()

def frame(t):
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(s); bg(c)
    if t < 1.6:
        a = ease(t/0.6)
        text(c, "3D펜 무료 도안", W/2, 820, 110, alpha=a)
        text(c, "No.013 귤", W/2, 960, 64, (0.36,0.42,0.9), alpha=a)
        text(c, "두 장을 끼워 세우는 도안 · 약 30분", W/2, 1060, 40, (0.45,0.45,0.52), False, alpha=a)
    elif t < 13.5:
        text(c, "No.013 귤", W/2, 250, 60)
        col, sub, red = phase(t) if t < 10 else (None, "같은 색부터 한 번에 그리면 덜 갈아 끼워요", False)
        text(c, sub, W/2, 330, 36, (0.86,0.2,0.25) if red else (0.45,0.45,0.52), red)
        card(c, 60, 420, 960, 1180, ease((t-1.6)/0.5))
        guide_a = 1 - ease((t-10)/0.6) if t >= 10 else 1
        if guide_a > 0:
            c.push_group()
            for g in GUIDE_S: guide(c, ring_pts(g))
            text(c, "A · 위에서 틈", PX[0], 1250, 38, (0.45,0.45,0.52)); text(c, "B · 아래에서 틈", PX[1], 1250, 38, (0.45,0.45,0.52))
            text(c, "두 장을 그려 틈끼리 끼워요", W/2, 1400, 36, (0.45,0.45,0.52))
            tips = []
            for (rs, gs, kl, kf, lc, fc) in ((RED_R, RED_S, "r_line", "r_fill", RED, RFILL),
                                             (BLUE_R, BLUE_S, "b_line", "b_fill", BLUE, BFILL),
                                             (BAND_R, BAND_S, "y_line", "y_fill", YEL, YFILL)):
                ff = P_(t, kf)
                for i, g in enumerate(gs): tips.append(fill_zig(c, g, seq(len(gs), ff, i), fc, 11))
                fl = P_(t, kl)
                for i, R in enumerate(rs): tips.append(stroke_part(c, R, seq(len(rs), fl, i), lc, 9))
            # 틈은 끝까지 비어 보이게
            for g in SLOT_S: slot_mark(c, g)
            tip = None
            for cand in tips:
                if cand: tip = cand
            if t < 9.9:
                if 5.2 <= t < 5.7: swap_scene(c, t, "swap1", RED, BLUE, (PX[1] + 8*S, PY + 40*S))
                elif 7.4 <= t < 7.9: swap_scene(c, t, "swap2", BLUE, YEL, (PX[1] - 8*S, PY + 40*S))
                elif tip and col: pen_tip_col(c, *tip, col)
            c.pop_group_to_source(); c.paint_with_alpha(guide_a)
        if t >= 10:
            a = ease((t-10)/0.8)
            c.save(); c.translate(110, 480); c.set_source_surface(fin_surf, 0, 0); c.paint_with_alpha(a); c.restore()
            text(c, "틈끼리 끼우면 서는 귤 완성!", W/2, 1480, 56, (0.75,0.25,0.3), alpha=a)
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
if len(sys.argv) > 3:   # 확인용: 지정한 초의 장면만 jpg로
    for tt in sys.argv[3].split(","):
        fr_ = frame(float(tt)); im = Image.frombuffer("RGBA", (W, H), fr_, "raw", "BGRA", 0, 1).convert("RGB"); im.save(out.replace(".mp4", f"_{tt}.jpg"), quality=85)
    sys.exit()
n = int(DUR*FPS)
p = subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","bgra","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
    "-c:v","libx264","-preset","veryfast","-crf","23","-pix_fmt","yuv420p","-movflags","+faststart",out], stdin=subprocess.PIPE)
for i in range(n): p.stdin.write(frame(i/FPS))
p.stdin.close(); p.wait()
