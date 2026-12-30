"""Shot 13, 46.00-51.40 s: the foam cools and sets into popcorn. Camera circles 40 degrees."""
from common import *
C = REST + Vector((0, 0, 1.0))

def state(t):
    turn = 25 + 40*ease(t, 46.8, 51.4)                             # 45 degrees in the middle
    camera(t, 46.0, (20, 35, 17.5, REST + Vector((0, 0, .8))), (30, turn, 20, C))
    base(t, turn, cut=False, rim=0)
    S.whole.hide_render = True
    cool = ease(t, 47.78, 49.2)
    col = [a + (b-a)*cool for a, b in zip(S.lin('#FF9A3C'), S.lin('#F6EEDB'))]
    socket(S.pm, 'Base Color').default_value = col
    socket(S.pm, 'Emission Color').default_value = col
    socket(S.pm, 'Emission Strength').default_value = .5*(1 - cool)
    wob = .06*math.sin(t*14)*(1 - ease(t, 49.4, 49.94))
    S.corn.location = C; S.corn.rotation_euler = (0, 0, math.radians(30))
    S.corn.scale = (1.35 + wob, 1.35 - wob, 1.35 + wob*.5)
    show([S.corn] + list(S.corn.children), True)

run(13, state, 50.2, 46.0, 51.4)
