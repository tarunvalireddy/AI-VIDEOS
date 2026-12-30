"""Shot 11, 38.10-41.25 s: the split opens and the pressure drops (slow motion)."""
from common import *
gauge = Gauge(1.35)
starch = glow('splitstarch', '#FFF3D0', .5)
pts = [(-.05, .8), (.14, .45), (-.1, .18), (.12, -.08), (-.03, -.45)]
lips = tube([surface(x, -1, z, grow=1.035) for x, z in pts], .2, starch, S.hero)
for i, p in enumerate(lips.data.splines[0].points): p.radius = (.2, .9, 1.5, 1.1, .2)[i]
steam = glow('steam', '#F4FBFF', .5, .6)
random.seed(3)
puffs = [(sphere(.2, steam, sub=3, lumps=.35), random.uniform(-.9, .9), random.uniform(-.6, 1.3), random.random()) for _ in range(14)]

def state(t):
    down, turn, *_ = camera(t, 38.1, (25, 35, 15.5, REST + Vector((0, 0, 1.0))), (15, 35, 14, REST + Vector((0, 0, .8))))
    base(t, 35, cut=False)
    S.hero.rotation_euler = (0, 0, math.radians(turn))
    S.hero.scale = (1.1, 1.1, 1.03)
    lips.data.bevel_depth = .14 + .14*ease(t, 38.1, 41.0)
    g = ease(t, 38.78, 39.05)
    fall = ease(t, 39.70, 40.5)
    gauge.set(at(REST, down, turn, 2.1, 3.6, .5), down, turn, .9*(1 - fall), g)
    show(gauge.parts, g > .01)
    for i, (p, dx, dy, ph) in enumerate(puffs):
        a = max(0, min(1, (t - 39.7 - ph*.5)/1.6))
        p.location = at(REST, down, turn, dx*(.3 + a*1.6), dy*(.2 + a*1.4), 1.2 + a*1.5)
        p.scale = (.4 + 1.6*a,)*3; p.hide_render = a <= 0

run(11, state, 40.5, 38.1, 41.25)
