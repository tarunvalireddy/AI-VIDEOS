"""Render video frames for one shot without changing the shot files.

python scenes/render_video.py SHOT FIRST LAST --scale 50 --samples 8 --out DIR
SHOT 1 means scene.py (shots 1-3, 0-11 s). Frames that already exist are skipped.
"""
import argparse, importlib, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ap = argparse.ArgumentParser()
for n in ('shot', 'first', 'last'): ap.add_argument(n, type=int)
ap.add_argument('--scale', type=int, default=50); ap.add_argument('--samples', type=int, default=8)
ap.add_argument('--threads', type=int, default=0); ap.add_argument('--step', type=int, default=1)
ap.add_argument('--out', required=True)
a = ap.parse_args()
import bpy, scene as S, common
from captions import add_caption
got = {}
if a.shot > 1:
    common.run = lambda shot, state, *_: got.update(state=state)
    importlib.import_module(f'shot{a.shot:02d}')
state = got.get('state', S.set_state)
sc = bpy.context.scene
sc.render.resolution_percentage = a.scale; sc.cycles.samples = a.samples
if a.threads:
    sc.render.threads_mode = 'FIXED'; sc.render.threads = a.threads
os.makedirs(a.out, exist_ok=True)
for f in range(a.first, a.last, a.step):
    path = os.path.join(a.out, f'{f:04d}.png')
    if os.path.exists(path): continue
    t0 = time.time()
    state(f / 30); bpy.context.view_layer.update()
    tmp = path + '.tmp.png'
    sc.render.filepath = tmp; bpy.ops.render.render(write_still=True)
    add_caption(tmp, f / 30); os.replace(tmp, path)
    print(f'FRAME {f} {time.time()-t0:.1f}s', flush=True)
