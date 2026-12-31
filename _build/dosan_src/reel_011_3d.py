# 도안 No.011 벙어리장갑 — 릴스 입체 완성형. 색 순서: 초록 → 흰색 → 빨강(교체 2번). 본보기 reel_006_3d.py(평면 한 장짜리)·reel_009_3d.py 에서 조각만 바꿈
# 사용: python3 reel_011_3d.py out.mp4 <저장소>/_build/dosan_src/reel_011.py <finished.webp> [확인할 초,...]
import math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine3d import Piece, run, T_SWAY

BX, BY, S = 540, 735, 6.2
TH = 3.4 * S
SX, SY, SS = 540, 1250, 4.0
GAP = 31.0

def pieces(G):
    out = []
    sets = [
        (G["B_BODY"][0], G["B_CUFF"][0], G["B_HEART"][0], BX - GAP * S, BY, S, (385, 730, 300), 0.80, 0.0),
        (G["B_BODY"][1], G["B_CUFF"][1], G["B_HEART"][1], BX + GAP * S, BY, S, (695, 730, 300), 0.80, 0.9),
        (G["S_BODY"][0], G["S_CUFF"][0], G["S_HEART"][0], SX - GAP * SS, SY, SS, (445, 1200, 220), 0.92, 1.8),
        (G["S_BODY"][1], G["S_CUFF"][1], G["S_HEART"][1], SX + GAP * SS, SY, SS, (635, 1200, 220), 0.92, 2.7),
    ]
    for body, cuff, heart, ox, oy, s, target, kt, ph in sets:
        th = 3.4 * s; u = s / S
        layers = [([body], 0, th, G["GRN"], G["GRNFILL"], 13 * u),
                  ([cuff], 0, th, G["WHT"], G["WHTFILL"], 12 * u),
                  ([heart], th * 0.7, th * 1.5, G["RED"], G["REDFILL"], 8 * u)]
        outline = body + cuff   # 그림자용 대략 바깥선
        from shapely.geometry import Polygon
        from shapely.ops import unary_union
        whole = unary_union([Polygon(body), Polygon(cuff)]).buffer(0.5)
        out.append(Piece((ox, oy + 2 * s), layers, (), (), target, kt, ph, u, outline=list(whole.exterior.coords)))
    return out

def guides(G):
    return [P + [P[0]] for P in G["B_BODY"] + G["S_BODY"] + G["B_CUFF"] + G["S_CUFF"] + G["B_HEART"] + G["S_HEART"]]

run(dict(
    badge="겨울방학 도안 11", title="No.011 벙어리장갑", tagline="평면으로 그려서 톡 떼어 내면 완성",
    pieces=pieces, guides=guides,
    title_at=[(400, 930, 0.85), (680, 930, 0.85), (460, 1250, 0.75), (620, 1250, 0.75)],
    title_spin=lambda t, i, pc: math.radians(28) * math.sin(2 * math.pi * t / 2.4 + pc.phase + 0.6),
    sub_last="빨강 필라멘트: 하트는 위에 올려요",
    subs=lambda t: "식으면 종이에서 톡 떼어 내요" if t < T_SWAY + 0.4 else "필라멘트 3색 · 교체는 2번뿐",
    labels=[
        ("① 초록 · 장갑 몸과 엄지", "r", 1016, 470, 1, (BX + (GAP + 4) * S, BY + 14 * S, TH), (0.2, 0.55, 0.32), 10.1),
        ("② 흰색 · 손목 단", "l", 64, 1400, 2, (SX - (GAP + 2) * SS, SY + 29 * SS, 3.4 * SS), (0.45, 0.52, 0.66), 10.6),
        ("③ 빨강 · 하트", "l", 64, 470, 0, (BX - (GAP + 1) * S, BY - 8 * S, TH * 1.5), (0.82, 0.22, 0.3), 11.1),
    ],
    final_text="작은 장갑은 끈을 달아 가방 장식으로!", final_col=(0.2, 0.45, 0.3),
))
