"""Pull-out shine for tools: when you switch to one of the mod's tools, a glint runs from the handle to the tip
over 8 frames (about half a second), then the tool sits still. Shared by Wither Rose Gold (tools/make_pullout.py)
and the generator for Deep / Creaky.

What it writes, for every tool item (sword, pickaxe, axe, shovel, hoe, spear):
  textures/item/<texture>_pullout_0..7.png   the tool's own texture with the glint band drawn on
  models/item/<model>_pullout_0..7.json      copies of the tool's model using those textures
  items/<item>.json                          each model wrapped in a "range_dispatch" on <mod>:pullout, which
                                             client/PulloutShine sets to the frame number right after a switch
                                             (and -1 otherwise, which shows the normal model).
The spear has two models (flat icon, in-hand); both get frames. Running it again first removes the old frames.

python pullout.py <assets/<mod> folder> <mod id> <item prefix, e.g. wither_rose_golden> <r,g,b core> <mid> <edge>
"""
import colorsys, copy, glob, json, os, sys
from PIL import Image

FRAMES = 8
TOOLS = ['sword', 'pickaxe', 'axe', 'shovel', 'hoe', 'spear']


def is_wood(p):
    h, l, s = colorsys.rgb_to_hls(*[c / 255 for c in p[:3]])
    return 15 <= h * 360 <= 40 and s > 0.2 and l < 0.6


def frames(base, colors):
    """The glint band from the handle (bottom left) to the tip (top right), on the brighter ~60% of the pixels.
    Same steps as New-PulloutFrames in the apply-textures.ps1 scripts."""
    base = base.convert('RGBA'); W, H = base.size; px = base.load()
    pts = [(x, y) for y in range(H) for x in range(W) if px[x, y][3] > 0 and not is_wood(px[x, y])]
    if not pts: return [base.copy() for _ in range(FRAMES)]
    L = {p: 0.299 * px[p][0] + 0.587 * px[p][1] + 0.114 * px[p][2] for p in pts}
    cut = sorted(L.values())[len(L) * 40 // 100]
    core, mid, edge = [tuple(c) + (255,) for c in colors]
    span = W + H
    out = []
    for f in range(FRAMES):
        im = base.copy(); o = im.load()
        pos = -3 + (span + 6) * f / (FRAMES - 1)          # along the handle-to-tip diagonal
        for (x, y) in pts:
            if L[(x, y)] < cut: continue
            d = abs((x - y + H - 1) - pos)
            if d < 0.7: o[x, y] = core
            elif d < 1.5: o[x, y] = mid
            elif d < 2.3 and (x + y + f) % 2 == 0: o[x, y] = edge
        out.append(im)
    return out


def apply(assets, mod, prefix, colors):
    prop = f'{mod}:pullout'
    for f in glob.glob(f'{assets}/textures/item/*_pullout_*.png') + glob.glob(f'{assets}/models/item/*_pullout_*.json'):
        os.remove(f)
    done = 0
    for t in TOOLS:
        item_file = f'{assets}/items/{prefix}_{t}.json'
        if not os.path.exists(item_file): continue
        d = json.load(open(item_file))

        def wrap(node):
            if isinstance(node, dict):
                if node.get('type') == 'minecraft:range_dispatch' and node.get('property') == prop:
                    return wrap(node['fallback'])      # already wrapped: unwrap and redo
                if node.get('type') == 'minecraft:model' and node.get('model', '').startswith(f'{mod}:item/'):
                    return make_frames(node)
                return {k: wrap(v) for k, v in node.items()}
            if isinstance(node, list): return [wrap(v) for v in node]
            return node

        def make_frames(node):
            name = node['model'].split(':item/')[1]
            model = json.load(open(f'{assets}/models/item/{name}.json'))
            tex = model['textures']['layer0']; tex_name = tex.split(':item/')[1]
            for i, im in enumerate(frames(Image.open(f'{assets}/textures/item/{tex_name}.png'), colors)):
                im.save(f'{assets}/textures/item/{tex_name}_pullout_{i}.png')
                m2 = copy.deepcopy(model); m2['textures']['layer0'] = f'{mod}:item/{tex_name}_pullout_{i}'
                json.dump(m2, open(f'{assets}/models/item/{name}_pullout_{i}.json', 'w'), indent=2)
            return {'type': 'minecraft:range_dispatch', 'property': prop, 'entries': [
                {'threshold': i, 'model': {'type': 'minecraft:model', 'model': f'{mod}:item/{name}_pullout_{i}'}}
                for i in range(FRAMES)], 'fallback': node}

        d['model'] = wrap(d['model'])
        open(item_file, 'w').write(json.dumps(d, indent=2) + '\n')
        done += 1
    return done


if __name__ == '__main__':
    a, mod, prefix = sys.argv[1:4]
    cols = [tuple(int(v) for v in c.split(',')) for c in sys.argv[4:7]]
    print(apply(a, mod, prefix, cols), 'tools')
