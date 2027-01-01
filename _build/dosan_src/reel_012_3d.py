# 도안 No.012 붕어빵 — 릴스 입체 완성형. 색 순서: 노랑 → 주황 → 갈색(교체 2번). 본보기 reel_006_3d.py(평면 한 장짜리)·reel_011_3d.py 에서 조각만 바꿈
# 사용: python3 reel_012_3d.py out.mp4 <저장소>/_build/dosan_src/reel_012.py <finished.webp> [확인할 초,...]
import math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine3d import Piece, run, T_SWAY

BX, BY, S = 540, 760, 7.2
TH = 3.4 * S
SX, SY, SS = 540, 1270, 4.4

def pieces(G):
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    out = []
    sets = [(0, S, (330, 650, 300), 0.80, 0.0), (1, S, (750, 650, 300), 0.80, 0.9),
            (2, SS, (420, 985, 240), 0.92, 1.8), (3, SS, (660, 985, 240), 0.92, 2.7)]
    for i, s, target, kt, ph in sets:
        th = 3.4 * s; u = s / S
        body, tail, ft, fb = G["A_BODY"][i], G["A_TAIL"][i], G["A_FINT"][i], G["A_FINB"][i]
        layers = [([body], 0, th, G["YEL"], G["YELFILL"], 13 * u),
                  ([tail], 0, th, G["ORG"], G["ORGFILL"], 12 * u),
                  ([ft], 0, th, G["ORG"], G["ORGFILL"], 11 * u),
                  ([fb], 0, th, G["ORG"], G["ORGFILL"], 11 * u)]
        w = 9 if i < 2 else 7
        ridges = [(G["A_GILL"][i], th, G["BRN"], w)] + [(P, th, G["BRN"], w - 1) for P in G["A_SCALES"][i]]
        dots = [(G["A_EYE"][i], G["A_EYER"][i], th, G["BRN"])]
        whole = unary_union([Polygon(P) for P in (body, tail, ft, fb)]).buffer(0.8)
        if whole.geom_type != "Polygon": whole = max(whole.geoms, key=lambda g: g.area)
        cx = Polygon(body).centroid
        out.append(Piece((cx.x, cx.y), layers, ridges, dots, target, kt, ph, u, outline=list(whole.exterior.coords)))
    return out

def guides(G):
    g = [P + [P[0]] for P in G["A_BODY"] + G["A_TAIL"] + G["A_FINT"] + G["A_FINB"]]
    g += [P for P in G["A_GILL"]] + [P for L in G["A_SCALES"] for P in L]
    return g

run(dict(
    badge="겨울방학 도안 12", title="No.012 붕어빵", tagline="평면으로 그려서 톡 떼어 내면 완성",
    pieces=pieces, guides=guides,
    title_at=[(350, 900, 0.78), (730, 900, 0.78), (430, 1230, 0.72), (650, 1230, 0.72)],
    title_spin=lambda t, i, pc: math.radians(28) * math.sin(2 * math.pi * t / 2.4 + pc.phase + 0.6),
    sub_last="갈색 필라멘트: 눈·비늘은 위에 올려요",
    subs=lambda t: "식으면 종이에서 톡 떼어 내요" if t < T_SWAY + 0.4 else "필라멘트 3색 · 교체는 2번뿐",
    labels=[
        ("① 노랑 · 몸과 머리", "r", 1016, 470, 1, (BX + 20 * S, BY + 6 * S, TH), (0.78, 0.52, 0.08), 10.1),
        ("② 주황 · 꼬리·지느러미", "l", 64, 470, 0, (BX - 50 * S, BY, TH), (0.86, 0.4, 0.12), 10.6),
        ("③ 갈색 · 눈과 비늘", "r", 1016, 1110, 3, (SX + 11.5 * SS, SY - 3 * SS, 3.4 * SS * 1.6), (0.5, 0.3, 0.18), 11.1),
    ],
    final_text="작은 붕어빵은 자석 붙여 냉장고에!", final_col=(0.55, 0.32, 0.12),
))
