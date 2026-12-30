"""Shared helpers for shots 4-14. Loads the approved scene (scene.py) without changing it.

Each shot file:  python scenes/shot04.py            one still picture
                 python scenes/shot04.py --frames   video frames (only after approval)
"""
import argparse, math, os, random, sys
import bpy, bmesh
from mathutils import Vector, Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene as S
from captions import add_caption

ease, camdir, mat, sphere, add, lathe, socket, REST = S.ease, S.camdir, S.mat, S.sphere, S.add, S.lathe, S.socket, S.REST
ORANGE, CREAM, WATER = '#E2641E', '#F3E3B8', '#2FB8C4'
CUT = [S.backskin, S.front, S.starch] + list(S.starch.children)

def camera(t, start, prev, this, raise_subject=0):
    """prev/this = (down, turn, distance, target). Travels from prev to this in 0.8 s."""
    k = ease(t, start, start + .8)
    down = prev[0] + (this[0]-prev[0])*k
    turn = prev[1] + (this[1]-prev[1])*k
    dist = prev[2] * (this[2]/prev[2])**k * (1 - .03*ease(t, start + .8, start + 5))   # slow drift
    target = Vector(prev[3]).lerp(Vector(this[3]), k)
    target.z -= raise_subject * dist * k                           # lifts the subject above the caption
    pos = target + camdir(down, turn) * dist
    S.co.location = pos
    S.co.rotation_euler = (pos - target).to_track_quat('Z', 'Y').to_euler()
    return down, turn, dist, target

def basis(down, turn):
    n = camdir(down, turn)
    r = n.cross(Vector((0, 0, 1))).normalized() * -1
    if r.dot(Vector((math.cos(math.radians(turn)), math.sin(math.radians(turn)), 0))) < 0: r = -r
    return r, n.cross(r).normalized(), n

def at(center, down, turn, x=0, y=0, z=0):
    """Point given as right, up, towards-camera from a centre."""
    r, u, n = basis(down, turn)
    return Vector(center) + r*x + u*y + n*z

def base(t, turn, cut=True, rim=1.0, clear=True, drops=False):
    """Approved scene at time t, then set the hero kernel for this shot."""
    loc, rot = S.co.location.copy(), S.co.rotation_euler.copy()
    S.set_state(t)
    S.co.location, S.co.rotation_euler = loc, rot                  # keep this shot's camera
    S.hero.location = REST.copy(); S.hero.scale = (1, 1, 1)
    S.hero.rotation_euler = (0, 0, math.radians(turn - 25))        # cut face looks at the camera
    S.whole.hide_render = cut
    for o in CUT: o.hide_render = not cut
    for o in S.drops: o.hide_render = not drops
    S.rimobj.hide_render = rim <= 0
    S.rim.node_tree.nodes['strength'].outputs[0].default_value = min(1, rim)
    d = camdir(0, turn)
    for o, loc, *_ in S.small:                                      # move kernels out of the sight line
        s = loc.x*d.x + loc.y*d.y
        o.hide_render = bool(clear and s > 0 and math.hypot(loc.x - s*d.x, loc.y - s*d.y) < 4.5)

def show(objs, on):
    for o in objs: o.hide_render = not on

def surface(vx, vy, vz, h=S.H, grow=1.0):
    """A point on the kernel skin in the direction given (same shape as scene.kernel_mesh)."""
    v = Vector((vx, vy, vz)).normalized()
    w = 1 - .55 * max(0, -v.z) ** 1.6
    return Vector((v.x*w*.82, v.y*w*.62, v.z - .12*max(0, -v.z)**3)) * (h/2) * grow

def glow(name, color, strength=1.5, alpha=1):
    return mat(name, color, .4, emit=strength, alpha=alpha)

def tube(points, radius, material, parent=None):
    cu = bpy.data.curves.new('tube', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = radius; cu.use_fill_caps = True
    sp = cu.splines.new('POLY'); sp.points.add(len(points)-1)
    for p, v in zip(sp.points, points): p.co = (*v, 1)
    cu.materials.append(material)
    o = bpy.data.objects.new('tube', cu); bpy.context.scene.collection.objects.link(o)
    o.parent = parent; o.visible_shadow = False
    return o

def arrow(material):
    """Arrow 1 unit long pointing along +Z."""
    o = add('arrow', lathe([(.001, 0), (.07, 0), (.07, .6), (.2, .6), (.001, 1)], 'arrow', 16), material, smooth=False)
    o.visible_shadow = False
    return o

def aim(o, start, direction, length, width=1.0):
    o.location = start; o.scale = (width, width, max(.001, length))
    o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector(direction).to_track_quat('Z', 'Y')

def text(body, size, material):
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = body; cu.size = size
    cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = size*.06
    cu.font = bpy.data.fonts.load('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', check_existing=True)
    cu.materials.append(material)
    o = bpy.data.objects.new('text', cu); bpy.context.scene.collection.objects.link(o); o.visible_shadow = False
    return o

class Gauge:
    """Round pressure dial. level 0 = empty, 1 = full."""
    def __init__(self, r=1.3):
        self.r = r
        self.root = bpy.data.objects.new('gauge', None); bpy.context.scene.collection.objects.link(self.root)
        disc = add('dial', lathe([(.001, 0), (r, 0), (r, .01)], 'dial', 64), glow('dialface', '#F4EFE2', .35), parent=self.root, smooth=False)
        ring = add('bezel', lathe([(r + .12*math.cos(a*math.pi/6), .12*math.sin(a*math.pi/6)) for a in range(13)], 'bz', 64), mat('bez', '#22262B', .3, .8), parent=self.root)
        dark, hot = glow('tick', '#22262B', 0), glow('hotarc', ORANGE, .8)
        arc = lambda a0, a1, m, rr, w: tube([(rr*math.cos(a), rr*math.sin(a), .05) for a in [a0 + (a1-a0)*i/16 for i in range(17)]], w, m, self.root)
        a = lambda f: math.radians(220 - 260*f)
        arc(a(0), a(.7), dark, r*.78, .04); arc(a(.7), a(1), hot, r*.78, .11)
        for i in range(9):
            tube([(r*f*math.cos(a(i/8)), r*f*math.sin(a(i/8)), .06) for f in (.66, .84)], .035, dark, self.root)
        self.needle = tube([(0, 0, .16), (r*.72, 0, .16)], .07, hot, self.root)
        hub = sphere(.16, dark, (0, 0, .15), self.root)
        self.parts = [self.root] + list(self.root.children)
    def set(self, pos, down, turn, level, size=1.0):
        self.root.location = pos; self.root.scale = (size,)*3
        r, u, n = basis(down, turn)
        self.root.rotation_euler = Matrix((r, u, n)).transposed().to_euler()
        self.needle.rotation_euler.z = math.radians(220 - 260*level)

def run(shot, state, still_time, start, end):
    ap = argparse.ArgumentParser()
    ap.add_argument('--preview', action='store_true'); ap.add_argument('--frames', action='store_true')
    ap.add_argument('--time', type=float, default=still_time)
    a = ap.parse_args()
    sc = bpy.context.scene
    sc.cycles.samples = 24                                          # stills: denoised, faster
    out = os.path.join(S.ROOT, 'renders')
    if a.preview:
        sc.render.resolution_percentage = 30; sc.cycles.samples = 12
        out = os.environ['PREVIEW_DIR']
    def one(t, path):
        state(t); bpy.context.view_layer.update()
        sc.render.filepath = path; bpy.ops.render.render(write_still=True)
        add_caption(path, t)
    if a.frames:
        sc.cycles.samples = 48
        for f in range(round(start*30), round(end*30)):
            one(f/30, os.path.join(out, 'frames', f'{f:04d}.png'))
    else:
        one(a.time, os.path.join(out, f'shot{shot:02d}_still.png'))
