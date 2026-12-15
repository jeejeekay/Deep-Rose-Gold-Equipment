"""Retexture the RGE sister mods with a hue-shifted ramp and more contrast.
Items: RGE item shapes, RGE tone order mapped onto the ramp (deeper darks, brighter highlights).
Worn armor: vanilla gold's shading (same pixel layout as RGE's worn armor) mapped onto the ramp,
so the worn sprite gets vanilla's contrast and blending in the mod's colours."""
import colorsys, numpy as np
from PIL import Image

# ramp stops: (t, hue deg, sat, light). t=0 darkest outline, t=1 highlight. Hue-shifted like vanilla.
RAMPS = {
 'deeprosegold': [(0.0,205,0.45,0.12),(0.2,196,0.42,0.24),(0.42,184,0.38,0.42),(0.62,174,0.38,0.60),
                  (0.8,168,0.42,0.75),(0.92,162,0.50,0.86),(1.0,150,0.60,0.95)],
 'creakingrosegold': [(0.0,350,0.40,0.14),(0.2,358,0.40,0.27),(0.42,6,0.46,0.45),(0.62,13,0.55,0.63),
                  (0.8,18,0.65,0.76),(0.92,24,0.75,0.86),(1.0,34,0.85,0.94)],
}

def ramp(mod, t):
    st = RAMPS[mod]; t = min(1, max(0, t))
    for (a,*ca),(b,*cb) in zip(st, st[1:]):
        if t <= b:
            f = (t-a)/(b-a); ha, hb = ca[0], cb[0]
            if abs(hb-ha) > 180: hb += 360 if hb < ha else -360
            h = (ha+(hb-ha)*f) % 360; s = ca[1]+(cb[1]-ca[1])*f; l = ca[2]+(cb[2]-ca[2])*f
            r,g,b_ = colorsys.hls_to_rgb(h/360, l, s)
            return tuple(int(round(x*255)) for x in (r,g,b_))
    return ramp(mod, 1)

def lum(px): return 0.299*px[0]+0.587*px[1]+0.114*px[2]

def is_wood(px):
    h,l,s = colorsys.rgb_to_hls(*[c/255 for c in px[:3]])
    return 15 <= h*360 <= 40 and s > 0.2 and l < 0.6

# ---- Recolouring (saturation / lightness adjustable, softer outlines) ----
def ramp_v(mod, t, sat_mul=1.0, light_add=0.0):
    """ramp() with saturation scaled and lightness raised."""
    r, g, b = ramp(mod, t)
    h, l, s = colorsys.rgb_to_hls(r/255, g/255, b/255)
    l = min(0.97, l + light_add * (1 - t) * 0.5 + light_add * 0.5)
    r, g, b = colorsys.hls_to_rgb(h, l, min(1.0, s * sat_mul))
    return tuple(int(round(x*255)) for x in (r, g, b))

def _item_t(a, keep_wood):
    """Per-pixel ramp position like recolor_item."""
    pix = [tuple(p) for p in a.reshape(-1,4) if p[3] > 0 and not (keep_wood and is_wood(p))]
    tones = sorted(set(p[:3] for p in pix), key=lum)
    lo, hi = (lum(tones[0]), lum(tones[-1])) if tones else (0, 1)
    tmap = {c: 0.5*i/max(1,len(tones)-1) + 0.5*(lum(c)-lo)/max(1,hi-lo) for i, c in enumerate(tones)}
    T = np.full(a.shape[:2], -1.0)
    for y in range(a.shape[0]):
        for x in range(a.shape[1]):
            p = a[y,x]
            if p[3] > 0 and not (keep_wood and is_wood(p)): T[y,x] = tmap[tuple(p[:3])]
    return T

def recolor_item(mod, src, dst, keep_wood=False, sat_mul=1.0, light_add=0.0, outline=0.30):
    """RGE icon tones mapped onto the ramp; edge pixels (next to transparency) get a shade between the darkest tone and
    the pixels inside them: outline = 0.06 + outline * (average of the inside neighbours), so the outline
    has several close shades that follow the shading instead of two far-apart ones."""
    a = np.array(Image.open(src).convert('RGBA')); T = _item_t(a, keep_wood); out = a.copy()
    H, W = T.shape
    solid = a[...,3] > 0
    def edge(y, x):
        return any(not (0 <= y+dy < H and 0 <= x+dx < W) or not solid[y+dy, x+dx] for dy, dx in ((1,0),(-1,0),(0,1),(0,-1)))
    for y in range(H):
        for x in range(W):
            if T[y,x] < 0: continue
            t = T[y,x]
            if outline and edge(y, x):
                inner = [T[y+dy,x+dx] for dy in (-1,0,1) for dx in (-1,0,1)
                         if (dy or dx) and 0 <= y+dy < H and 0 <= x+dx < W and T[y+dy,x+dx] >= 0 and not edge(y+dy, x+dx)]
                t = 0.06 + outline * (sum(inner)/len(inner) if inner else t)
            out[y,x,:3] = ramp_v(mod, t, sat_mul, light_add)
    Image.fromarray(out).save(dst, 'PNG')

def recolor_worn(mod, shading_src, mask_src, dst, sat_mul=1.0, light_add=0.0, lo_t=0.36):
    s = np.array(Image.open(shading_src).convert('RGBA')).astype(float)
    m = np.array(Image.open(mask_src).convert('RGBA'))
    L = 0.299*s[...,0]+0.587*s[...,1]+0.114*s[...,2]
    on = (m[...,3] > 0) & (s[...,3] > 0)
    lo, hi = np.percentile(L[on], 1), np.percentile(L[on], 99.5)
    out = np.zeros_like(m)
    for y, x in zip(*np.nonzero(on)):
        t = min(1, max(0, (L[y,x]-lo)/max(1,hi-lo)))
        out[y,x,:3] = ramp_v(mod, lo_t + (1-lo_t)*t**0.8, sat_mul, light_add); out[y,x,3] = 255
    Image.fromarray(out).save(dst, 'PNG')

RAMPS['witherrose'] = [(0.0,280,0.40,0.12),(0.2,286,0.37,0.22),(0.42,292,0.32,0.40),(0.62,299,0.28,0.53),
                       (0.8,307,0.36,0.66),(0.92,312,0.44,0.78),(1.0,316,0.52,0.88)]   # WRG netherite orchid
