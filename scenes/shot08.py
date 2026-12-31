"""Shot 8, 26.55-30.50 s: the kernel as a tiny pressure cooker."""
from common import *
shell = mat('cookerglass', '#BFD4E8', .1, alpha=.16)
edge = glow('cookeredge', ORANGE, 1.0)
root = bpy.data.objects.new('cooker', None); bpy.context.scene.collection.objects.link(root)
body = add('body', lathe([(.001, -2.4), (2.3, -2.4), (2.6, -2.1), (2.6, 2.0)], 'cb', 64), shell, parent=root)
lid = add('clid', lathe([(2.7, 2.0), (2.7, 2.35), (1.8, 2.9), (.001, 3.1)], 'cl', 64), shell, parent=root)
valve = add('valve', lathe([(.001, 3.1), (.35, 3.1), (.3, 3.7), (.5, 3.8), (.5, 4.1), (.001, 4.15)], 'cv', 32), edge, parent=root)
ring = lambda r, z: tube([(r*math.cos(i*math.pi/32), r*math.sin(i*math.pi/32), z) for i in range(65)], .08, edge, root)
rings = [ring(2.62, 2.0), ring(2.72, 2.35), ring(2.6, -2.1)]
for s in (-1, 1):
    tube([(s*2.7, 0, 1.6), (s*3.9, 0, 1.6)], .22, edge, root)
for i in range(4):
    a = i*math.pi/2 + .6
    tube([(2.6*math.cos(a), 2.6*math.sin(a), -2.1), (2.6*math.cos(a), 2.6*math.sin(a), 2.0)], .04, edge, root)
parts = list(root.children)
for o in parts: o.visible_shadow = False

def state(t):
    camera(t, 26.55, (5, 20, 6.8, REST + Vector((0, 0, -.61))), (20, 30, 22, (0, 0, 4.2)))
    base(t, 30, cut=False, clear=False)
    k = ease(t, 27.51, 28.1)
    S.hero.location = REST.lerp(Vector((0, 0, 4.2)), k)
    c = ease(t, 28.83, 29.3); lock = ease(t, 29.55, 29.8)
    root.location = (0, 0, 4.2); root.scale = (.3 + .7*c,)*3
    root.rotation_euler.z = math.radians(30)
    lid.location.z = 1.4*(1 - lock); valve.location.z = 1.4*(1 - lock)
    rings[1].location.z = 1.4*(1 - lock)
    show(parts, c > .01)

run(8, state, 29.9, 26.55, 30.5)
