"""Shot 10, 33.85-38.10 s: temperature label; the skin splits."""
from common import *
label = text('180 °C', 1.25, glow('labelorange', ORANGE, 1.1))
back = add('plate', lathe([(.001, 0), (1, 0), (1, .01)], 'plate', 48), mat('plate', '#14485E', .6, emit=.4), smooth=False)
back.visible_shadow = False
starch = glow('splitstarch', '#FFF3D0', .5)
dark = mat('crack', '#2A1404', .9)
pts = [(-.05, .78), (.14, .45), (-.1, .18), (.12, -.08), (-.03, -.4)]
line = [surface(x, -1, z, grow=1.01) for x, z in pts]
crack = tube(line, .035, dark, S.hero)
lips = tube([surface(x, -1, z, grow=1.035) for x, z in pts], .1, starch, S.hero)
for i, p in enumerate(lips.data.splines[0].points): p.radius = (.2, .9, 1.5, 1.1, .2)[i]

def state(t):
    down, turn, *_ = camera(t, 33.85, (15, 35, 9.12, REST + Vector((0, 0, -.82))), (25, 35, 16, REST + Vector((0, 0, 1.0))))
    base(t, 35, cut=False)
    S.hero.rotation_euler = (0, 0, math.radians(turn))
    S.hero.scale = (1.1, 1.1, 1.03)
    socket(S.hm, 'Emission Strength').default_value = .12 + .2*ease(t, 34.69, 35.65)
    n = int(round(20 + 160*ease(t, 34.69, 35.65)))
    label.data.body = f'{n} °C'
    r, u, nn = basis(down, turn)
    euler = Matrix((r, u, nn)).transposed().to_euler()
    on = t >= 34.69
    label.location = at(REST, down, turn, 0, 3.6, 1.2); label.rotation_euler = euler
    back.location = at(REST, down, turn, 0, 3.6, 1.05); back.rotation_euler = euler; back.scale = (2.4, 1.0, 1)
    label.hide_render = back.hide_render = not on
    k = ease(t, 37.13, 37.45)
    lips.data.bevel_depth = .14*k; lips.hide_render = k <= 0

run(10, state, 37.6, 33.85, 38.1)
