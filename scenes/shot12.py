"""Shot 12, 41.25-46.00 s: steam expands and pushes the starch out as foam (slow motion)."""
from common import *
foam = mat('foam', '#F6EEDB', .7, emit=.08)
random.seed(12)
blobs = []
for i in range(34):
    dx, dy = random.uniform(-1, 1), random.uniform(-1, 1)
    b = sphere(random.uniform(.45, .85), foam, sub=4, lumps=.38)
    blobs.append((b, dx, dy, i/34))
steam = glow('steam', '#F4FBFF', .5, .5)
puffs = [(sphere(.3, steam, sub=3, lumps=.35), random.uniform(-1, 1), random.uniform(-.5, 1.2)) for _ in range(10)]

def state(t):
    down, turn, *_ = camera(t, 41.25, (15, 35, 13.6, REST + Vector((0, 0, .8))), (20, 35, 18, REST + Vector((0, 0, .8))))
    base(t, 35, cut=False, rim=1 - ease(t, 43.9, 44.3))
    S.hero.rotation_euler = (0, 0, math.radians(turn))
    swell = ease(t, 42.58, 43.3)
    S.hero.scale = (1.1 + .18*swell, 1.1 + .18*swell, 1.03 + .1*swell)
    g = .15*ease(t, 43.88, 44.4) + .45*ease(t, 44.44, 45.26) + .4*ease(t, 45.26, 45.6)
    for i, (b, dx, dy, order) in enumerate(blobs):
        k = max(0, min(1, (g - order*.6)/.4))
        b.location = at(REST, down, turn, dx*(.4 + 1.9*g), dy*(.4 + 1.7*g) + .2, 1.0 + .9*g*(1 - abs(dx)*.4) + .1*math.sin(i))
        b.scale = (k*(.6 + .6*g),)*3; b.hide_render = k <= .01
    s = ease(t, 42.58, 43.0)
    for i, (p, dx, dy) in enumerate(puffs):
        a = (t*.35 + i*.13) % 1
        p.location = at(REST, down, turn, dx*(1 + a*1.8), dy + a*2.4, .6)
        p.scale = (s*(.5 + a),)*3; p.hide_render = s <= 0

run(12, state, 45.5, 41.25, 46.0)
