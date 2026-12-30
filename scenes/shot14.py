"""Shot 14, 51.40-57.50 s: all kernels pop, the pot fills, pull back to the whole kitchen."""
from common import *
am = glow('push', ORANGE, 1.5)
arrows = [arrow(am) for _ in range(8)]
# the kitchen continues beyond the edges of the earlier shots
S.box(420, 200, 3.8, S.counter, (0, -70, -9.35), 0)
S.box(440, 1.8, 240, S.wall, (0, 31.6, 80), 0)
random.seed(14)
meshes = [(c.data, c.location.copy(), c.scale.copy()) for c in S.corn.children]
def flake():
    root = bpy.data.objects.new('flake', None); bpy.context.scene.collection.objects.link(root)
    for me, loc, sc in meshes:
        o = bpy.data.objects.new('p', me); bpy.context.scene.collection.objects.link(o)
        o.parent = root; o.location = loc; o.scale = sc
    return root
spots = [loc for _, loc, *_ in S.small]                 # the hero popped in shots 12-13
flakes = []
for layer in range(3):
    for i, p in enumerate(spots):
        if layer and i % (layer + 1): continue
        r = .93 if layer else 1.0
        end = Vector((p.x*r + random.uniform(-.6, .6), p.y*r + random.uniform(-.6, .6), 1.3 + layer*2.5 + random.random()))
        flakes.append((flake(), p, end, 54.64 + layer*.3 + random.random()*.7,
                       (random.random()*6, random.random()*6, random.random()*6), random.uniform(.8, 1.0)))

def state(t):
    camera(t, 51.4, (30, 65, 19, REST + Vector((0, 0, 1))), (35, 35, 60, (0, 0, 4)))
    k = ease(t, 55.5, 57.5)
    if t >= 55.5:
        pos = Vector((0, 0, 4)) + camdir(35, 35) * (58.2 + (150 - 58.2)*k)
        S.co.location = pos
    base(t, 35, cut=False, rim=0, clear=False)
    S.hero.location = REST
    S.hero.rotation_euler = (0, 0, math.radians(35))
    drop = ease(t, 51.4, 52.2)                                     # the popcorn from shot 13 settles
    S.corn.location = (REST + Vector((0, 0, 1.0))).lerp(REST + Vector((0, 0, .3)), drop)
    S.corn.rotation_euler = (0, 0, math.radians(30)); S.corn.scale = (1.35,)*3
    show([S.corn] + list(S.corn.children), True)
    S.whole.hide_render = True; S.rimobj.hide_render = True
    socket(S.pm, 'Base Color').default_value = S.lin('#F6EEDB')
    socket(S.pm, 'Emission Strength').default_value = 0
    replay = ease(t, 52.74, 53.0)*(1 - ease(t, 54.3, 54.6))
    for i, a in enumerate(arrows):
        ang = i*math.pi/4
        d = Vector((math.cos(ang), math.sin(ang), .25)).normalized()
        aim(a, REST + d*(2.3 + .4*((t*2) % 1)), d, replay*2.2, 2.0)
        a.hide_render = replay <= 0
    for o, start, end, t0, rot, size in flakes:
        a = min(1, max(0, (t - t0)/.55))
        pos = start.lerp(end, a); pos.z += 5.0*math.sin(math.pi*a)*(1 - .4*a)
        o.location = pos; o.rotation_euler = [v*a for v in rot]
        o.scale = (size*min(1, a*5),)*3
        show(o.children, a > 0)
    gone = {(round(s.x, 3), round(s.y, 3)) for _, s, _, t0, *_ in flakes if t > t0}
    for o, loc, *_ in S.small:
        o.hide_render = (round(loc.x, 3), round(loc.y, 3)) in gone
    lift = ease(t, 55.3, 55.8)
    S.lid.location = (0, 0, 12.3 + 1.6*lift*abs(math.sin(t*7))*(1 - k))

run(14, state, 56.3, 51.4, 57.5)
