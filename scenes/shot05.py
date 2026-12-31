"""Shot 5, 14.90-18.45 s: steam hits the inside of the hard skin."""
from common import *
skin = glow('skinline', ORANGE, 1.2)
outline = tube([surface(math.cos(a), 0, math.sin(a), grow=.97) for a in [i*2*math.pi/72 for i in range(73)]], .05, skin, S.hero)
tilt = math.radians(25)
outline.rotation_euler = (0, 0, tilt)
steam = glow('steam', '#F4FBFF', .9)
random.seed(5)
dots = [(sphere(random.uniform(.07, .13), steam, parent=S.hero), random.uniform(0, 6.28), random.random()) for _ in range(34)]

def state(t):
    camera(t, 14.9, (8, 25, 29.1, (0, 0, -1.84)), (10, 30, 10, REST), .08)
    base(t, 30)
    outline.data.bevel_depth = .05 + .09*ease(t, 16.13, 16.6)
    n = camdir(10, 25); r = n.cross(Vector((0, 0, 1))).normalized(); u = r.cross(n).normalized()
    rush = ease(t, 16.85, 17.7); bounce = ease(t, 17.71, 18.1)
    for i, (d, a, ph) in enumerate(dots):
        reach = .25 + ph*.35 + rush*(.75 - ph*.35) - bounce*.3*(.5 + ph)
        jit = .06*math.sin(t*23 + i)
        d.location = r*(math.cos(a)*reach*1.15 + jit) + u*(math.sin(a)*reach*1.4 + .15) + n*.3

run(5, state, 17.6, 14.9, 18.45)
