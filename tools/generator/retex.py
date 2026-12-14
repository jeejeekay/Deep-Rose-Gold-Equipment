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

def recolor_item(mod, src, dst, keep_wood=False):
    """Tone order of the RGE icon -> ramp. Distinct tones are spread over the ramp by rank,
    weighted by their real lightness so the original's spacing is kept but stretched."""
    im = Image.open(src).convert('RGBA'); a = np.array(im)
    pix = [tuple(p) for p in a.reshape(-1,4) if p[3] > 0 and not (keep_wood and is_wood(p))]
    tones = sorted(set(p[:3] for p in pix), key=lum)
    if not tones: im.save(dst, 'PNG'); return
    lo, hi = lum(tones[0]), lum(tones[-1])
    tmap = {}
    for i,c in enumerate(tones):
        rank = i/max(1,len(tones)-1); real = (lum(c)-lo)/max(1,hi-lo)
        tmap[c] = 0.5*rank + 0.5*real
    out = a.copy()
    for y in range(a.shape[0]):
        for x in range(a.shape[1]):
            p = a[y,x]
            if p[3] == 0 or (keep_wood and is_wood(p)): continue
            out[y,x,:3] = ramp(mod, tmap[tuple(p[:3])])
    Image.fromarray(out).save(dst, 'PNG')

def recolor_worn(mod, shading_src, mask_src, dst, lo_t=0.36, hi_t=1.0):
    """Vanilla shading (lightness, stretched to the full range) on the mod's ramp, inside the RGE mask."""
    s = np.array(Image.open(shading_src).convert('RGBA')).astype(float)
    m = np.array(Image.open(mask_src).convert('RGBA'))
    L = 0.299*s[...,0]+0.587*s[...,1]+0.114*s[...,2]
    on = (m[...,3] > 0) & (s[...,3] > 0)
    lo, hi = np.percentile(L[on], 1), np.percentile(L[on], 99.5)
    out = np.zeros_like(m)
    for y,x in zip(*np.nonzero(on)):
        t = (L[y,x]-lo)/max(1,hi-lo)
        out[y,x,:3] = ramp(mod, lo_t + (hi_t-lo_t)*min(1,max(0,t))**0.8); out[y,x,3] = 255
    Image.fromarray(out).save(dst, 'PNG')
