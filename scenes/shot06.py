"""Shot 6, 18.45-21.90 s: pressure gauge beside the kernel."""
from common import *
gauge = Gauge(1.35)
am = glow('push', ORANGE, 1.5)
arrows = [arrow(am) for _ in range(8)]

def state(t):
    down, turn, *_ = camera(t, 18.45, (10, 30, 9.7, REST + Vector((0, 0, -.78))), (10, 30, 14, REST + Vector((0, 0, .8))), .03)
    base(t, turn)
    g = ease(t, 19.67, 19.95)
    level = .2 + .65*ease(t, 20.65, 21.5) + .015*math.sin(t*40)
    gauge.set(at(REST, down, turn, 2.1, 3.6, .5), down, turn, level, g)
    show(gauge.parts, g > .01)
    push = ease(t, 20.23, 20.5)
    r, u, n = basis(down, turn)
    for i, a in enumerate(arrows):
        ang = i*math.pi/4 + .39
        d = r*math.cos(ang) + u*math.sin(ang)
        rad = .45 + .14*((t*2.2) % 1)
        aim(a, at(REST, down, turn, z=1.0) + d*rad, d, push*(.8 + .15*math.sin(t*9 + i)), 1.0)
        a.hide_render = push <= 0

run(6, state, 21.3, 18.45, 21.9)
