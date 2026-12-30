"""Shot 9, 30.50-33.85 s: the skin stretches and cracks."""
from common import *
am = glow('push', ORANGE, 1.5)
arrows = [arrow(am) for _ in range(8)]
dark = mat('crack', '#2A1404', .9)
def crackline(pts):
    return tube([surface(x, -1, z, grow=1.008) for x, z in pts], .035, dark, S.hero)
cracks = [crackline([(-.05, .75), (.12, .45), (-.08, .2), (.1, -.05), (-.02, -.35)]),
          crackline([(-.08, .2), (-.3, .1), (-.42, -.12)]), crackline([(.1, -.05), (.34, -.1), (.45, -.3)])]

def state(t):
    down, turn, *_ = camera(t, 30.5, (20, 30, 21.3, (0, 0, 4.2)), (15, 35, 9.4, REST), .09)
    base(t, 35, cut=False)
    bulge = ease(t, 31.57, 32.1)*.07 + .008*math.sin(t*30)*ease(t, 32.0, 32.5)
    S.hero.scale = (1 + bulge*1.4, 1 + bulge*1.4, 1 + bulge*.4)
    S.hero.rotation_euler = (0, 0, math.radians(turn))
    socket(S.hm, 'Emission Strength').default_value = .12*ease(t, 31.57, 32.1)
    a = ease(t, 32.65, 32.95)
    r, u, n = basis(down, turn)
    for i, o in enumerate(arrows):
        ang = i*math.pi/4 + .39
        d = r*math.cos(ang) + u*math.sin(ang)
        aim(o, at(REST, down, turn, z=.3) + d*(1.85 + .08*math.sin(t*12)), d, a*.8, 1.3)
        o.hide_render = a <= 0
    k = ease(t, 32.99, 33.3)
    for i, c in enumerate(cracks):
        c.data.bevel_factor_end = ease(k, i*.25, .5 + i*.25); c.hide_render = k <= i*.25

run(9, state, 33.5, 30.5, 33.85)
