# 도안 No.013 귤 — 릴스 입체 완성형. 색 순서: 주황 → 초록 → 갈색(교체 2번). 틈은 비워 두고, 떠오른 뒤 A·B를 틈끼리 십자로 끼워 세워 돌림
# 본보기 reel_007_3d.py(두 장을 끼워 세우는 도안) → reel_010_3d.py 에서 조각·색·이름표·자막만 바꿈 (A엔 몸통만, B엔 잎·꼭지까지)
# 사용: python3 reel_013_3d.py out.mp4 <저장소>/_build/dosan_src/reel_013.py <finished.webp> [확인할 초,...]
import math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine3d import Piece, run

S, PX, PY = 6.0, (300, 780), 590
TH = 3.4 * S
T_ASM, D1, D2 = 9.0, 0.7, 0.6
T_SPIN = T_ASM + D1 + D2

def pieces(G):
    import geom_013 as g7
    out = []
    for i, pc in enumerate((g7.A, g7.B)):
        ox = PX[i]
        px = lambda R: [(ox + x * S, PY + y * S) for x, y in R]
        layers = []
        for key, col, fcol in (("peel", G["RED"], G["RFILL"]), ("leaf", G["BLUE"], G["BFILL"]), ("stem", G["YEL"], G["YFILL"])):
            for part in g7.parts(pc[key]):
                rings = [px(list(part.exterior.coords))] + [px(list(h.coords)) for h in part.interiors]
                layers.append((rings, 0, TH, col, fcol, 11))
        out.append(Piece((ox, PY + g7.HALF * S), layers, (), (), ((330, 800) + (300,)) if i == 0 else (750, 800, 300), 0.8, 0.0, 1.0, outline=px(list(pc["body"].exterior.coords)) if hasattr(pc["body"], "exterior") else None))
    return out

def guides(G):
    return [G["ring_pts"](g) for g in G["GUIDE_S"]]

def spin(t):
    return 0.0 if t < T_SPIN else 2 * math.pi * 0.42 * (t - T_SPIN)

def subs(t):
    if t < T_ASM: return "식으면 종이에서 톡 떼어 내요"
    if t < T_SPIN + 0.2: return "두 장을 틈끼리 십자로 끼워요"
    return "끼우면 서는 입체 귤 · 필라멘트 3색"

run(dict(
    badge="겨울방학 도안 13", title="No.013 귤", tagline="두 장을 그려 틈끼리 끼우면 서요",
    pieces=pieces, guides=guides,
    assemble=dict(t0=T_ASM, d1=D1, d2=D2, target=(540, 985, 300), kt=0.95, rise=50 * S, spin=spin, shadow_at=(540, 1120)),
    title_at=[(540, 1030, 1.25), (540, 1030, 1.25)],
    title_spin=lambda t, i, pc: 2 * math.pi * 0.42 * t + 0.5 + (math.pi / 2 if i == 1 else 0),
    sub_last="갈색: B의 꼭지 — 바닥은 평평하게 다듬어요",
    subs=subs,
    labels=[
        ("① 주황 · 귤 몸통", "l", 64, 1100, 0, (PX[0], PY + 55 * S, 0), (0.88, 0.45, 0.08), T_SPIN + 0.2),
        ("② 초록 · 잎", "r", 1016, 600, 1, (PX[1] + 14 * S, PY + 6 * S, 0), (0.25, 0.58, 0.25), T_SPIN + 0.7),
        ("③ 갈색 · 꼭지", "l", 64, 640, 1, (PX[1], PY + 6 * S, 0), (0.5, 0.33, 0.2), T_SPIN + 1.2),
    ],
    final_text="틈끼리 끼우면 서는 귤 완성!", final_col=(0.75, 0.25, 0.3), final_t=12.0,
))
