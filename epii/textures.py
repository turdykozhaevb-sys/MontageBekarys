# Глянцевые капли сыворотки и мазки крема, нарисованные кодом
import numpy as np, math, random
from PIL import Image, ImageDraw, ImageFilter

S = 2  # суперсэмплинг

def _a(arr):
    return Image.fromarray(np.clip(arr, 0, 255).astype('uint8'))

def drop(im, cx, cy, r, base=(200, 215, 245), dots=None, seed=1):
    """Прозрачная глянцевая капля (как капля сыворотки)."""
    R = r * S; pad = R // 2; n = 2 * R + 2 * pad
    yy, xx = np.mgrid[0:n, 0:n].astype(float)
    dx, dy = (xx - pad - R) / R, (yy - pad - R) / R
    d = np.sqrt(dx ** 2 + dy ** 2)
    inside = d <= 1
    # тень
    sh = Image.new('L', (n, n), 0)
    ImageDraw.Draw(sh).ellipse((pad + R * .15, pad + R * .35, pad + R * 2.05, pad + R * 2.15), fill=60)
    sh = sh.filter(ImageFilter.GaussianBlur(R * .18))
    layer = Image.new('RGBA', (n, n), (90, 100, 140, 0)); layer.putalpha(sh)
    # тело: края плотнее, центр прозрачнее, низ-право темнее
    light = np.array([255, 255, 255.]); col = np.array(base, float)
    dark = col * .78
    t = np.clip(d, 0, 1) ** 2.2
    side = np.clip((dx + dy) * .5 + .5, 0, 1)
    rgb = light * (1 - t[..., None]) + col * t[..., None]
    rgb = rgb * (1 - .45 * side[..., None]) + dark * (.45 * side[..., None])
    alpha = np.where(inside, 95 + 150 * t, 0)
    edge = np.clip((1 - d) * R / 1.5, 0, 1)
    body = Image.fromarray(np.dstack([rgb, alpha * edge]).clip(0, 255).astype('uint8'), 'RGBA')
    layer = Image.alpha_composite(layer, body)
    dr = ImageDraw.Draw(layer)
    if dots:
        rnd = random.Random(seed)
        for _ in range(int(14 * (r / 60) ** 1.3) + 4):
            a = rnd.random() * 6.283; rr = math.sqrt(rnd.random()) * .82 * R
            x, y = pad + R + rr * math.cos(a), pad + R + rr * math.sin(a); s = max(2, R * .025)
            dr.ellipse((x - s, y - s, x + s, y + s), fill=dots + (220,))
    # блики
    hl = Image.new('L', (n, n), 0); hd = ImageDraw.Draw(hl)
    hd.ellipse((pad + R * .38, pad + R * .28, pad + R * .95, pad + R * .62), fill=235)
    hd.arc((pad + R * .18, pad + R * .18, pad + R * 1.82, pad + R * 1.82), 25, 80, fill=170, width=max(2, int(R * .07)))
    hl = hl.filter(ImageFilter.GaussianBlur(R * .05))
    white = Image.new('RGBA', (n, n), (255, 255, 255, 0)); white.putalpha(hl)
    layer = Image.alpha_composite(layer, white)
    layer = layer.resize((n // S, n // S), Image.LANCZOS)
    im.alpha_composite(layer, (int(cx - r - pad / S), int(cy - r - pad / S)))

def swirl(im, pts, w, base=(240, 242, 248), seed=0):
    """Мазок крема по ломаной pts (список точек), толщина w."""
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    x0, y0 = min(xs) - w * 2, min(ys) - w * 2
    W_, H_ = int((max(xs) - x0 + w * 2) * S), int((max(ys) - y0 + w * 2) * S)
    # сглаженная кривая (Catmull-Rom)
    P = [(x - x0, y - y0) for x, y in pts]; P = [P[0]] + P + [P[-1]]; path = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1:i + 3]
        for k in range(24):
            t = k / 24; t2, t3 = t * t, t * t * t
            path.append(tuple(.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2 + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
    path.append(P[-2])
    m = Image.new('L', (W_, H_), 0); md = ImageDraw.Draw(m)
    L = len(path)
    for i, (x, y) in enumerate(path):
        ww = w * S * (0.55 + 0.45 * math.sin(math.pi * min(1, (i + 3) / L)) ** .5)
        md.ellipse((x * S - ww, y * S - ww, x * S + ww, y * S + ww), fill=255)
    m = m.filter(ImageFilter.GaussianBlur(S * 1.2))
    M = np.asarray(m, float) / 255
    sh = np.asarray(m.filter(ImageFilter.GaussianBlur(w * S * .5)), float) / 255
    sh = np.roll(np.roll(sh, int(w * S * .35), 0), int(w * S * .15), 1)
    up = np.asarray(m.filter(ImageFilter.GaussianBlur(w * S * .25)), float) / 255
    up_s = np.roll(np.roll(up, int(w * S * .35), 0), int(w * S * .2), 1)
    lo_s = np.roll(np.roll(up, -int(w * S * .35), 0), -int(w * S * .2), 1)
    col = np.array(base, float)
    hi = np.clip(M - up_s, 0, 1)            # верхний край — светлее
    lo = np.clip(M - lo_s, 0, 1)            # нижний край — темнее
    rgb = col[None, None, :] * np.ones_like(M)[..., None]
    rgb = rgb + (255 - rgb) * (hi[..., None] * 1.3).clip(0, 1) - col * .28 * (lo[..., None] * 1.2).clip(0, 1)
    out = np.zeros((H_, W_, 4))
    out[..., :3] = 110; out[..., 3] = sh * 70 * (1 - M)
    out[..., :3] = out[..., :3] * (1 - M[..., None]) + rgb * M[..., None]
    out[..., 3] = np.maximum(out[..., 3], M * 255)
    layer = Image.fromarray(out.clip(0, 255).astype('uint8'), 'RGBA')
    # глянцевая полоска
    g = Image.new('L', (W_, H_), 0); gd = ImageDraw.Draw(g)
    seg = path[int(L * .15):int(L * .85)]
    gd.line([(x * S - w * S * .25, y * S - w * S * .4) for x, y in seg], fill=200, width=max(2, int(w * S * .18)), joint='curve')
    g = Image.fromarray((np.asarray(g.filter(ImageFilter.GaussianBlur(w * S * .08)), float) * M).astype('uint8'))
    wl = Image.new('RGBA', (W_, H_), (255, 255, 255, 0)); wl.putalpha(g)
    layer = Image.alpha_composite(layer, wl).resize((W_ // S, H_ // S), Image.LANCZOS)
    im.alpha_composite(layer, (int(x0), int(y0)))
