# No.002 눈사람 — 도안 좌표(mm, 모자 꼭대기 가운데 = (0,0), 아래로 +)
import math

HEAD = ((0, 48), 22)
BODY = ((0, 98), 33)

def arc(c, r, a0, a1, n):
    return [(c[0] + r*math.cos(math.radians(a0 + (a1-a0)*i/n)),
             c[1] + r*math.sin(math.radians(a0 + (a1-a0)*i/n))) for i in range(n+1)]

def _ang(c, p): return math.degrees(math.atan2(p[1]-c[1], p[0]-c[0]))

def _x_at(c, r, y): return math.sqrt(r*r - (y-c[1])**2)
SY0, SY1 = 61, 71   # 목도리 위·아래 (목 부분은 목도리 선이 곧 바깥선)

def outline():
    (hc, hr), (bc, br) = HEAD, BODY
    by = 27; bx = _x_at(hc, hr, by)
    hx, bx1 = _x_at(hc, hr, SY0), _x_at(bc, br, SY1)
    P = [(-13, 0), (13, 0), (13, 21), (20, 21), (20, by), (bx, by)]
    P += arc(hc, hr, _ang(hc, (bx, by)), _ang(hc, (hx, SY0)), 18)[1:]
    P += arc(bc, br, _ang(bc, (bx1, SY1)), _ang(bc, (-bx1, SY1)) + 360, 48)
    P += arc(hc, hr, _ang(hc, (-hx, SY0)), _ang(hc, (-bx, by)) + 360, 18)
    P += [(-20, by), (-20, 21), (-13, 21), (-13, 0)]
    return P

HAT = [(-13, 0), (13, 0), (13, 21), (20, 21), (20, 27), (-20, 27), (-20, 21), (-13, 21), (-13, 0)]
HATBAND = [(-13, 15), (13, 15)]
SCARF = [(-_x_at(*HEAD, 61), 61), (_x_at(*HEAD, 61), 61), (_x_at(*BODY, 71), 71),
         (14, 71), (16, 93), (6, 93), (5, 71), (-_x_at(*BODY, 71), 71), (-_x_at(*HEAD, 61), 61)]
NOSE = [(0, 45), (13, 48), (0, 51), (0, 45)]
EYES = [(-7, 40), (7, 40)]
MOUTH = [(-6, 54), (-2, 56), (2, 56), (6, 54)]
BUTTONS = [(0, 82), (0, 97), (0, 112)]

def flake(cx, cy, R, r):
    return [(cx + (R if i % 2 == 0 else r)*math.cos(-math.pi/2 + i*math.pi/6),
             cy + (R if i % 2 == 0 else r)*math.sin(-math.pi/2 + i*math.pi/6)) for i in range(13)]
