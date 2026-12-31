"""Shot 7, 21.90-26.55 s: starch grains melt into a soft gel."""
from common import *
grains = list(S.starch.children)
gm = mat('gel', '#FBF1D3', .6)
for g in grains: g.data.materials[0] = gm
homes = [g.location.copy() for g in grains]
strands = []
random.seed(11)
for i, a in enumerate(homes):
    near = sorted(range(len(homes)), key=lambda j: (homes[j]-a).length)[1:4]
    for j in near:
        if j > i and (homes[j]-a).length < .55:
            mid = (a + homes[j])/2 + Vector((0, 0, -.06))
            strands.append(tube([a, mid, homes[j]], .03, gm, S.starch))

def state(t):
    camera(t, 21.9, (10, 30, 13.6, REST + Vector((0, 0, .39))), (5, 20, 7, REST), .09)
    base(t, 20, rim=1)
    lit = ease(t, 23.93, 24.2); soft = ease(t, 24.33, 25.1); gel = ease(t, 25.37, 25.9)
    socket(gm, 'Emission Color').default_value = S.lin('#FFD9A0')
    socket(gm, 'Emission Strength').default_value = .25*ease(t, 22.77, 23.1) + .35*lit*(1 - soft)
    socket(gm, 'Roughness').default_value = .6 - .5*soft
    socket(gm, 'Coat Weight').default_value = soft
    for i, (g, h) in enumerate(zip(grains, homes)):
        w = Vector((0, 0, math.sin(t*4 + i)*.03))*gel
        g.location = h + w
        s = 1 + .55*soft
        g.scale = (s, s, s*(1 + .5*gel))
    for s in strands:
        s.data.bevel_depth = .02 + .07*gel; s.hide_render = gel <= 0

run(7, state, 25.9, 21.9, 26.55)
