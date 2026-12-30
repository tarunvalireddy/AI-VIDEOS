"""First 10 seconds (shots 1-3 of SHOTS.md). Units: 1 = 1 cm.

Stills: python scenes/scene.py --stills 2.6,6.7,9.99
Video frames (only after approval): python scenes/scene.py --frames 0 300
"""
import argparse, math, os, random, sys
import bpy, bmesh
from mathutils import Vector, Matrix, noise

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from captions import add_caption

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPS = 30
random.seed(7)

def lin(h):
    c = [int(h[i:i+2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c) + (1,)

def ease(t, a, b):
    x = min(1, max(0, (t - a) / (b - a)))
    return x * x * (3 - 2 * x)

def mat(name, color, rough=.6, metal=0, emit=0, alpha=1, coat=0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    p = m.node_tree.nodes['Principled BSDF'].inputs
    p['Base Color'].default_value = lin(color)
    p['Roughness'].default_value = rough
    p['Metallic'].default_value = metal
    p['Alpha'].default_value = alpha
    p['Coat Weight'].default_value = coat
    p['Emission Color'].default_value = lin(color)
    p['Emission Strength'].default_value = emit
    return m

def socket(m, name):
    return m.node_tree.nodes['Principled BSDF'].inputs[name]

def glass_mat():
    """Clear glass without bending the view: transparent, with reflections at the edges."""
    m = bpy.data.materials.new('glass'); m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    n.remove(n['Principled BSDF'])
    tr = n.new('ShaderNodeBsdfTransparent'); tr.inputs['Color'].default_value = (.94, .98, .98, 1)
    gl = n.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = .04
    lw = n.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = .12
    mix = n.new('ShaderNodeMixShader')
    l.new(lw.outputs['Fresnel'], mix.inputs['Fac'])
    l.new(tr.outputs[0], mix.inputs[1]); l.new(gl.outputs[0], mix.inputs[2])
    l.new(mix.outputs[0], n['Material Output'].inputs['Surface'])
    return m

def rim_mat():
    """Orange outline: only the far side of a slightly bigger shell is drawn."""
    m = bpy.data.materials.new('rim'); m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    n.remove(n['Principled BSDF'])
    geo = n.new('ShaderNodeNewGeometry'); tr = n.new('ShaderNodeBsdfTransparent')
    em = n.new('ShaderNodeEmission'); em.inputs['Color'].default_value = lin('#E2641E')
    mix = n.new('ShaderNodeMixShader'); off = n.new('ShaderNodeMixShader')
    l.new(geo.outputs['Backfacing'], mix.inputs['Fac'])
    l.new(em.outputs[0], mix.inputs[1]); l.new(tr.outputs[0], mix.inputs[2])
    fac = n.new('ShaderNodeValue'); fac.name = 'strength'
    tr2 = n.new('ShaderNodeBsdfTransparent')
    l.new(fac.outputs[0], off.inputs['Fac'])
    l.new(tr2.outputs[0], off.inputs[1]); l.new(mix.outputs[0], off.inputs[2])
    l.new(off.outputs[0], n['Material Output'].inputs['Surface'])
    return m

def add(name, mesh, material=None, loc=(0, 0, 0), parent=None, smooth=True):
    o = bpy.data.objects.new(name, mesh); bpy.context.scene.collection.objects.link(o)
    o.location = loc
    if material: mesh.materials.append(material)
    if smooth:
        for p in mesh.polygons: p.use_smooth = True
    if parent: o.parent = parent
    return o

def from_bm(bm, name):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); return me

def lathe(profile, name, seg=96):
    bm = bmesh.new()
    rings = [[bm.verts.new((r*math.cos(2*math.pi*i/seg), r*math.sin(2*math.pi*i/seg), z)) for i in range(seg)] for r, z in profile]
    for a, b in zip(rings, rings[1:]):
        for i in range(seg):
            bm.faces.new((a[i], a[(i+1) % seg], b[(i+1) % seg], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return from_bm(bm, name)

def box(sx, sy, sz, material, loc, bevel=.3):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
    o = add('box', from_bm(bm, 'box'), material, loc, smooth=False)
    if bevel:
        mod = o.modifiers.new('b', 'BEVEL'); mod.width = bevel; mod.segments = 3
    return o

def sphere(r, material, loc=(0, 0, 0), parent=None, sub=3, lumps=0, scale=(1, 1, 1)):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    if lumps:
        off = Vector((random.random()*9, random.random()*9, random.random()*9))
        for v in bm.verts:
            v.co *= 1 + lumps * noise.noise(v.co * (2.2 / r) + off)
    o = add('s', from_bm(bm, 's'), material, loc, parent); o.scale = scale
    return o

def kernel_mesh(h, grow=1.0):
    """Teardrop: round top, pointed bottom, slightly flat front to back. Centre at origin."""
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=5, radius=1)
    for v in bm.verts:
        x, y, z = v.co
        w = 1 - .55 * max(0, -z) ** 1.6
        v.co = Vector((x * w * .82, y * w * .62, z - .12 * max(0, -z) ** 3)) * (h / 2) * grow
    return from_bm(bm, 'kernel')

# ---------------------------------------------------------------- scene
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

wall = mat('wall', '#14485E', .8)
counter = mat('counter', '#D9CBA8', .55)
earth = mat('wood', '#6B5747', .6)
steel = mat('steel', '#3A3F44', .35, .8)
white = mat('white', '#E9E4D8', .5)
glass = glass_mat()

box(200, 90, 4, counter, (0, -15, -9.2))                       # counter, top at z = -7.2
box(200, 2, 120, wall, (0, 31, 40), 0)                          # back wall
for i in range(-7, 8):                                          # wall tiles
    box(.25, .3, 120, mat('grout', '#1E5A70', .7), (i*12, 29.86, 40), 0)
for i in range(0, 9):
    box(200, .3, .25, mat('grout2', '#1E5A70', .7), (0, 29.9, -7 + i*12), 0)
box(22, 1, 30, mat('sky', '#9DBFDD', 1, emit=.85), (-9, 29.5, 25), 0)   # window
for dx, sx, sz, dz in [(-11.5, 1.6, 33, 0), (11.5, 1.6, 33, 0), (0, 24.6, 1.6, 15.8), (0, 24.6, 1.6, -15.8), (0, 1, 30, 0), (0, 23, 1, 0)]:
    box(sx, 1.4, sz, white, (-9 + dx, 29 if dx else (28.94 if sx > 2 else 28.88), 25 + dz), .2)
box(27, 3.5, 1.4, white, (-9, 28.3, 8.4), .3)                   # sill
box(9, 9, 11, earth, (20, 22, -1.7), 2.0)                       # jar
box(9.6, 9.6, 1.6, steel, (20, 22, 4.6), .6)

# stove
box(32, 32, 3, mat('stovetop', '#22262B', .25, .5), (0, 0, -5.7), 1.0)
add('burner', lathe([(0.1, -4.2), (7, -4.2), (7, -3.4), (5.5, -3.0), (0.1, -3.0)], 'burner'), steel)
for a in range(4):                                              # pot supports
    ang = a*math.pi/2 + math.pi/4
    o = box(8, 1.1, 1.1, steel, (math.cos(ang)*9.5, math.sin(ang)*9.5, -1.35), .3); o.rotation_euler.z = ang
    box(1.1, 1.1, 3.2, steel, (math.cos(ang)*13, math.sin(ang)*13, -2.9), .3)
flames = []
fm = mat('flame', '#3C8CFF', 1, emit=4, alpha=.6)
for i in range(30):
    a = i*2*math.pi/30
    fl = add('flame', lathe([(0.01, 0), (.45, .5), (.3, 1.3), (0.01, 2.4)], 'fl', 12), fm, (6.4*math.cos(a), 6.4*math.sin(a), -3.4))
    fl.visible_shadow = False; flames.append(fl)

# glass pot (24 cm wide), floor top at z = 0
add('pot', lathe([(0.01, -.8), (11.2, -.8), (12, 0), (12, 11.6), (12.4, 12.0)], 'pot'), glass)
floorm = mat('base', '#B9D8D8', .9, alpha=.18); socket_floor = floorm.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level']
socket_floor.default_value = .08
add('floor', lathe([(0.01, 0), (11.4, 0)], 'floor'), floorm)
ring = mat('glassedge', '#CFEDEA', .1, alpha=.75)
for r, z, t in [(12.4, 12.0, .22), (11.6, -.55, .16)]:
    add('edge', lathe([(r + t*math.cos(a*math.pi/6), z + t*math.sin(a*math.pi/6)) for a in range(13)], 'edge'), ring)
for s in (-1, 1):
    box(3.6, 6, 1.2, steel, (s*13.9, 0, 10.6), .5)

lid = bpy.data.objects.new('lid', None); sc.collection.objects.link(lid); lid.location = (0, 0, 12.3)
add('dome', lathe([(12.4, 0), (11, .9), (8, 1.9), (4, 2.6), (0.01, 2.85)], 'dome'), glass, parent=lid)
add('lidring', lathe([(12.4 + .35*math.cos(a*math.pi/6), .35*math.sin(a*math.pi/6)) for a in range(13)], 'lr'), steel, parent=lid)
add('knob', lathe([(0.01, 2.7), (1.1, 2.8), (.9, 3.8), (2.0, 4.4), (1.8, 5.2), (0.01, 5.5)], 'knob'), steel, parent=lid)

# small kernels
km = mat('kernel', '#C98A2E', .35, coat=.3)
small = []
spots = []
while len(spots) < 55:
    x, y = random.uniform(-9.8, 9.8), random.uniform(-9.8, 9.8)
    if x*x + y*y < 96 and math.hypot(x, y) > 3.4 and all(math.hypot(x-a, y-b) > 1.55 for a, b in spots):
        spots.append((x, y))
for x, y in spots:
    o = add('k', kernel_mesh(1.6), km, (x, y, .55))
    o.rotation_euler = (random.uniform(1.2, 1.9), 0, random.uniform(0, 6.3))
    small.append((o, Vector(o.location), o.rotation_euler.copy(), random.random()*9))

# hero kernel (3.6 cm tall)
H = 3.6
REST = Vector((0, 0, 1.75))
hero = bpy.data.objects.new('hero', None); sc.collection.objects.link(hero)
hm = mat('herokernel', '#D9A23A', .38, coat=.2)
whole = add('whole', kernel_mesh(H), hm, parent=hero)

rim = rim_mat()
rimobj = add('rim', kernel_mesh(H, 1.09), rim, parent=hero)
rimobj.data.flip_normals()
for ray in ('shadow', 'diffuse', 'glossy', 'transmission'):
    setattr(rimobj, 'visible_' + ray, False)   # outline only: it must not light the kernel

# cutaway for shot 3: the half of the skin that faces the camera fades
def camdir(down, turn):
    d, t = math.radians(down), math.radians(turn)
    return Vector((math.sin(t)*math.cos(d), -math.cos(t)*math.cos(d), math.sin(d)))

N = camdir(10, 25)

def half(mesh, keep_front, cap=False):
    bm = bmesh.new(); bm.from_mesh(mesh)
    g = bm.verts[:] + bm.edges[:] + bm.faces[:]
    r = bmesh.ops.bisect_plane(bm, geom=g, plane_co=(0, 0, 0), plane_no=N,
                               clear_outer=not keep_front, clear_inner=keep_front)
    if cap:
        edges = [e for e in r['geom_cut'] if isinstance(e, bmesh.types.BMEdge)]
        bmesh.ops.edgeloop_fill(bm, edges=edges)
    return from_bm(bm, 'half')

backskin = add('back', half(kernel_mesh(H), False), hm, parent=hero)
frontm = mat('frontskin', '#D9A23A', .25, coat=.2)
front = add('front', half(kernel_mesh(H), True), frontm, parent=hero)
starch = add('starch', half(kernel_mesh(H, .9), False, cap=True), mat('starch', '#F3E3B8', .75), parent=hero)
for p in starch.data.polygons:
    if p.normal.dot(N) > .99: p.use_smooth = False
for _ in range(150):                                            # starch grains on the cut face
    right = N.cross(Vector((0, 0, 1))).normalized(); up = right.cross(N).normalized()
    u, v = random.uniform(-1, 1), random.uniform(-1.2, 1.35)
    if (u/1.05)**2 + (v/1.4)**2 < 1 and (v > -.5 or abs(u) < .6):
        g = sphere(random.uniform(.07, .13), mat('grain', '#FBF1D3', .6), right*u + up*v - N*.03, starch, 2)

dropm = mat('water', '#2FB8C4', .08, emit=0, coat=1)
drops = []
right = N.cross(Vector((0, 0, 1))).normalized(); up = right.cross(N).normalized()
for u, v, r in [(-.55, .75, .2), (.35, .95, .15), (.1, .3, .25), (-.65, -.1, .15), (.6, .0, .2), (-.15, -.65, .17), (.3, -.55, .12), (-.1, 1.15, .11)]:
    drops.append(sphere(r, dropm, right*u + up*v + N*.1, hero, 3))

# popcorn flake
pm = mat('popcorn', '#F6EEDB', .7)
corn = bpy.data.objects.new('corn', None); sc.collection.objects.link(corn)
for loc, r in [((0, 0, .1), 1.5), ((1.3, .2, .7), 1.1), ((-1.25, -.1, .6), 1.15), ((.2, -1.0, .9), 1.0),
               ((-.3, .9, 1.1), 1.05), ((.4, .1, 1.75), 1.0), ((-.9, -.7, -.45), .85), ((1.0, -.6, -.4), .8)]:
    sphere(r, pm, loc, corn, 4, lumps=.38)
sphere(.75, km, (0, -.3, -1.25), corn, 3, scale=(1, .8, .65))

# ---------------------------------------------------------------- light, camera, render
def sun():
    l = bpy.data.lights.new('sun', 'SUN'); l.color = lin('#FFF1DC')[:3]; l.energy = 2.6
    l.angle = math.radians(5)
    o = bpy.data.objects.new('sun', l); sc.collection.objects.link(o)
    o.rotation_euler = camdir(50, 30 + 35).to_track_quat('Z', 'Y').to_euler()
    o.visible_glossy = False                                     # no glare spots on the glass
sun()
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes['Background']
bg.inputs['Color'].default_value = lin('#BFD4E8'); bg.inputs['Strength'].default_value = .75

cam = bpy.data.cameras.new('cam'); cam.sensor_fit = 'VERTICAL'; cam.angle_y = math.radians(55)
co = bpy.data.objects.new('cam', cam); sc.collection.objects.link(co); sc.camera = co

sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = 48
sc.cycles.use_denoising = True
sc.cycles.transparent_max_bounces = 24
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
sc.render.fps = FPS
sc.view_settings.view_transform = 'Standard'
sc.render.use_persistent_data = True

# shot camera keys from SHOTS.md: (down, turn, distance, target)
def pose(t):
    s1 = (35, 35 - 2.0*ease(t, -1, 4.6), 60 - 2.0*t/3.75, Vector((0, 0, 4)))
    s2 = (30, 30, 20 - .5*ease(t, 4.3, 8.5), REST.copy())
    s3 = (10, 25, 12 - .35*ease(t, 8.6, 11), REST.copy())
    def blend(a, b, k):
        return (a[0]+(b[0]-a[0])*k, a[1]+(b[1]-a[1])*k, a[2]*(b[2]/a[2])**k, a[3].lerp(b[3], k))
    p = blend(s1, s2, ease(t, 3.75, 4.65))
    return blend(p, s3, ease(t, 7.85, 8.7))

def set_state(t):
    down, turn, dist, target = pose(t)
    pos = target + camdir(down, turn) * dist
    co.location = pos
    co.rotation_euler = (pos - target).to_track_quat('Z', 'Y').to_euler()

    # shot 1: tremble from 0.20
    amp = ease(t, .2, .5) * (1 - ease(t, 3.2, 3.8))
    for o, loc, rot, ph in small:
        o.location = loc + Vector((math.sin(t*47+ph)*.09, math.cos(t*41+ph*2)*.09, abs(math.sin(t*23+ph))*.22)) * amp
        o.rotation_euler = (rot.x + math.sin(t*31+ph)*.12*amp, rot.y, rot.z + math.sin(t*19+ph)*.1*amp)

    popped = 2.34 <= t < 4.24 + .9
    back = ease(t, 4.24, 5.1)                                    # rewind on 4.24
    # popcorn: up to the lid, down again, then folds back
    if popped:
        a = t - 2.34
        if a < .2:   z = 1.75 + 7.6 * ease(a, 0, .2)
        elif a < .75: z = 9.35 - 6.8 * ((a-.2)/.55)**2
        else:        z = 2.55 + .5*abs(math.sin((a-.75)*11))*max(0, 1-(a-.75)*2.5)
        corn.location = Vector((0, 0, z)).lerp(REST, back)
        corn.scale = (Vector((1, 1, 1)) * (.3 + .7*ease(a, 0, .12)) * (1 - .9*back))
        corn.rotation_euler = (a*3*(1-back) if a < .75 else 2.25*(1-back), 0, 0)
    for o in [corn] + list(corn.children):
        o.hide_render = not (popped and back < .85)

    # hero kernel
    show = t < 2.36 or back > .45
    jitter = Vector((math.sin(t*53)*.07, math.cos(t*44)*.07, abs(math.sin(t*29))*.1)) * ease(t, .2, .5) * (1 - ease(t, 2.3, 2.34))
    hop = 1.2*math.sin(math.pi*min(1, max(0, (t-5.14)/.6))) if t < 5.74 else 0
    if 5.44 < t < 5.74: hop = .0 + .22*math.sin(math.pi*(t-5.44)/.3)
    elif 5.14 < t <= 5.44: hop = 1.2*math.sin(math.pi/2 + math.pi/2*(t-5.14)/.3)
    hero.location = REST + jitter + Vector((0, 0, hop))
    hero.scale = Vector((1, 1, 1)) * (ease(back, .45, 1)*.7 + .3 if 2.36 <= t else 1)

    cut = ease(t, 8.90, 9.3)
    cutting = t >= 8.9
    for o in [whole]: o.hide_render = not (show and not cutting)
    for o in [backskin, front, starch] + list(starch.children) + drops:
        o.hide_render = not (show and cutting)
    socket(frontm, 'Alpha').default_value = 1 - .93*cut

    glow = ease(t, 1.80, 2.1) * (1 - ease(t, 2.34, 2.4)) + ease(t, 5.0, 5.4)
    rimobj.hide_render = not (show and glow > .01)
    rim.node_tree.nodes['strength'].outputs[0].default_value = min(1, glow)
    socket(hm, 'Emission Strength').default_value = .35 * ease(t, 1.80, 2.1) * (1 - ease(t, 2.34, 2.4))
    # dry skin shines on 6.48
    shine = ease(t, 6.48, 6.7) * (1 - ease(t, 7.3, 7.7))
    socket(hm, 'Roughness').default_value = .38 - .3*shine
    socket(hm, 'Coat Weight').default_value = .2 + .8*shine
    # water drops light up on 9.98
    socket(dropm, 'Emission Strength').default_value = .15 + 1.2*ease(t, 9.93, 9.99)

    # lid rattles from 2.34 to 3.18
    r = (1 if 2.45 <= t <= 3.18 else 0) * (1 - (t-2.45)/.8)
    lid.location = (0, 0, 12.3 + abs(math.sin((t-2.45)*30))*.9*r)
    lid.rotation_euler = (math.sin((t-2.45)*37)*.045*r, math.cos((t-2.45)*29)*.045*r, 0)

    for i, f in enumerate(flames):
        f.scale = (1, 1, 1 + .15*math.sin(t*17 + i*1.7))

def render(t, path, caption=True):
    set_state(t)
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    if caption: add_caption(path, t)

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--stills'); ap.add_argument('--preview', action='store_true'); ap.add_argument('--frames', nargs=2, type=int)
    a = ap.parse_args()
    if a.preview:
        sc.render.resolution_percentage = 35; sc.cycles.samples = 16
        ROOT = os.environ.get('PREVIEW_DIR', ROOT)
    if a.stills:
        for i, t in enumerate(map(float, a.stills.split(',')), 1):
            render(t, os.path.join(ROOT, 'renders', f'still_{i}_{t:05.2f}s.png'))
    if a.frames:
        for f in range(*a.frames):
            render(f / FPS, os.path.join(ROOT, 'renders', 'frames', f'{f:04d}.png'))
