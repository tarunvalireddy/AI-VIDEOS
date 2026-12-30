"""Shot 4, 11.00-14.90 s: flame under the glass, heat rises, water becomes steam."""
from common import *
heat = glow('heat', ORANGE, 2.5, .8)
waves = [tube([(0, 0, 0)] + [(math.sin(j*1.3)*.18, 0, j*.22) for j in range(1, 9)], .09, heat) for i in range(10)]
steam = glow('steam', '#F4FBFF', .5, .7)
puffs = [sphere(o.dimensions.x/2 or .15, steam, o.location.copy(), S.hero, 3, lumps=.3) for o in S.drops]

def state(t):
    camera(t, 11.0, (10, 25, 11.6, REST), (8, 25, 30, (0, 0, .2)), .07)
    k = ease(t, 13.65, 14.2)
    base(t, 25, drops=k < .5)
    grow = ease(t, 11.88, 12.4)                                   # stays below the pot base
    for i, f in enumerate(S.flames):
        f.scale = (.8 + .7*grow, .8 + .7*grow, .65 + .4*grow + .04*math.sin(t*17 + i*1.7))
    h = ease(t, 12.22, 12.6)
    for i, w in enumerate(waves):
        a = i*2*math.pi/10 + .3
        p = (t*.9 + i*.37) % 1
        w.location = (math.cos(a)*(5.5 - 3.8*p), math.sin(a)*(5.5 - 3.8*p), -2.6 + 2.8*p)
        w.scale = (h, h, h*.8); w.hide_render = h <= 0
    for i, p in enumerate(puffs):
        p.location = S.drops[i].location + Vector((math.sin(t*3+i)*.08, 0, .25*k + .06*math.sin(t*5+i)))
        p.scale = (1 + .9*k,)*3; p.hide_render = k <= 0

run(4, state, 14.2, 11.0, 14.9)
