"""Captions from STYLE.md: 1-5 words, 65% from top, height 2.5%, current word orange."""
import json, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORDS = json.load(open(os.path.join(ROOT, 'audio', 'word_times.json'), encoding='utf8'))
FONT = '/usr/share/fonts/truetype/noto/NotoSansTelugu-Bold.ttf'
LATIN = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'

def chunks():
    out, cur = [], []
    for w in WORDS:
        if cur and (w['line'] != cur[0]['line'] or len(cur) == 3):
            out.append(cur); cur = []
        cur.append(w)
    return out + [cur]

def add_caption(path, t):
    groups = chunks()
    live = [g for i, g in enumerate(groups)
            if g[0]['start'] - .1 <= t < (groups[i+1][0]['start'] - .1 if i+1 < len(groups) else 1e9)]
    if not live or t > live[0][-1]['end'] + .5:
        return
    g = live[0]
    img = Image.open(path).convert('RGBA')
    W, H = img.size
    size = int(H * .025 * 1.15)
    font = ImageFont.truetype(FONT, size, layout_engine=ImageFont.Layout.RAQM)
    space = size * .3
    widths = [font.getlength(w['word']) for w in g]
    x = (W - sum(widths) - space*(len(g)-1)) / 2
    y = H * .65
    cur = max([w for w in g if w['start'] <= t] or [g[0]], key=lambda w: w['start'])
    text = Image.new('RGBA', img.size); shadow = Image.new('RGBA', img.size)
    for w, wd in zip(g, widths):
        ImageDraw.Draw(shadow).text((x, y+3), w['word'], font=font, fill=(0, 0, 0, 230), anchor='lm', stroke_width=3, stroke_fill=(0, 0, 0, 230))
        ImageDraw.Draw(text).text((x, y), w['word'], font=font, fill='#E2641E' if w is cur else '#FFFFFF', anchor='lm')
        x += wd + space
    img.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(6)))
    img.alpha_composite(text)
    img.convert('RGB').save(path)
