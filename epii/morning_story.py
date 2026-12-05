# Утренняя сторис «Қайырлы таң!» 1080x1920: картинка + анимация (mp4)
# python3 morning_story.py
import os, math, subprocess, shutil
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from textures import drop, swirl
OUT = os.path.dirname(os.path.abspath(__file__))
W, H = 1080, 1920
BG = (252, 241, 244); BLOB = (249, 206, 222); DARK = (64, 36, 52); PINK = (212, 90, 140)
SHADOW = (190, 120, 150); SUN = (255, 214, 140)
C_PINK = (244, 186, 208); C_CLEAR = (242, 200, 216); C_GREEN = (205, 220, 165); C_BLUE = (190, 208, 245); C_DOT = (196, 150, 60)

TXT = dict(
    hello='Қайырлы таң!',
    sub='Теріңізге жақсы күн тілейміз',
    diag='Теріңізге арналған диагностикадан өтіп, өзіңізге қажетті күтім өнімдерін жинай аласыз',
    where='Бізді мына жерден табасыз:',
    shops=[('«Зиба» сауда орталығы', '10:00 – 22:00'), ('«Жаңаөзен» сауда орталығы', '10:00 – 20:00')],
    bye='Сізді күтеміз!',
)

def F(w, s): return ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{w}.otf', s)
def fit(d, t, w, s, mw):
    while d.textlength(t, font=F(w, s)) > mw: s -= 2
    return F(w, s)
def center(d, y, t, f, fill, cx=W / 2): d.text((cx - d.textlength(t, font=f) / 2, y), t, font=f, fill=fill)
def wrap(d, text, font, mw):
    out, line = [], ''
    for w in text.split():
        tt = (line + ' ' + w).strip()
        if d.textlength(tt, font=font) <= mw: line = tt
        else: out.append(line); line = w
    return out + [line]
def cut(n):
    c = Image.open(f'{OUT}/cutouts/{n}.png').convert('RGBA'); return c.crop(c.getbbox())
def layer(color, mask, size=(W, H)):
    return Image.merge('RGBA', (*Image.new('RGB', size, color).split(), mask))
def product(im, box, img):
    x0, y0, x1, y1 = [int(v) for v in box]
    s = min((x1 - x0) / img.width, (y1 - y0) / img.height)
    t = img.resize((round(img.width * s), round(img.height * s)), Image.LANCZOS)
    px = x0 + (x1 - x0 - t.width) // 2; py = y1 - t.height
    sh = Image.new('L', im.size, 0)
    ImageDraw.Draw(sh).ellipse((px + t.width * .08, py + t.height - 14, px + t.width * .92, py + t.height + 14), fill=110)
    im.alpha_composite(layer(SHADOW, sh.filter(ImageFilter.GaussianBlur(14)), im.size))
    im.alpha_composite(t, (px, py))
def pin(d, x, y, s, c):  # значок геолокации
    d.ellipse((x - s, y - s, x + s, y + s), fill=c)
    d.polygon([(x - s * .82, y + s * .5), (x + s * .82, y + s * .5), (x, y + s * 2.1)], fill=c)
    d.ellipse((x - s * .4, y - s * .4, x + s * .4, y + s * .4), fill='white')
def clock(d, x, y, s, c):
    d.ellipse((x - s, y - s, x + s, y + s), outline=c, width=max(3, s // 5))
    d.line((x, y, x, y - s * .6), fill=c, width=max(3, s // 5)); d.line((x, y, x + s * .45, y + s * .15), fill=c, width=max(3, s // 5))

def background():
    im = Image.new('RGBA', (W, H), BG + (255,))
    g = Image.new('L', (W, H), 0); gd = ImageDraw.Draw(g)
    gd.ellipse((-300, -200, 600, 600), fill=110); gd.ellipse((600, 1450, 1400, 2250), fill=90); gd.ellipse((-200, 900, 400, 1400), fill=60)
    im.alpha_composite(layer(BLOB, g.filter(ImageFilter.GaussianBlur(140))))
    # утреннее солнце
    s = Image.new('L', (W, H), 0); ImageDraw.Draw(s).ellipse((640, 120, 1180, 660), fill=200)
    im.alpha_composite(layer(SUN, s.filter(ImageFilter.GaussianBlur(90))))
    return im

def foreground(im):
    d = ImageDraw.Draw(im)
    lg = Image.open(f'{OUT}/koko_logo.png').convert('RGBA'); lg = lg.crop(lg.getbbox())
    lg = lg.resize((round(lg.width * 54 / lg.height), 54), Image.LANCZOS); im.alpha_composite(lg, ((W - lg.width) // 2, 215))
    center(d, 300, TXT['hello'], fit(d, TXT['hello'], 'ExtraBold', 120, W - 140), PINK)
    center(d, 450, TXT['sub'], F('Medium', 36), DARK)
    P = {k: cut(k) for k in ['double', 'cream', 'drop', 'dropf', 'shot']}
    for k, cx, h, by in (('double', 330, 420, 1000), ('shot', 770, 440, 1000), ('drop', 195, 260, 1090), ('cream', 545, 215, 1090), ('dropf', 880, 300, 1090)):
        c = P[k]; w = c.width * h / c.height; product(im, (cx - w / 2, by - h, cx + w / 2, by), c)
    d = ImageDraw.Draw(im)
    # диагностика — карточка
    f = F('SemiBold', 36); lines = wrap(d, TXT['diag'], f, W - 220)
    y0 = 1150; ch = 60 + len(lines) * 48
    card = Image.new('L', (W, H), 0); ImageDraw.Draw(card).rounded_rectangle((70, y0, W - 70, y0 + ch), 40, fill=200)
    im.alpha_composite(layer((255, 255, 255), card))
    d = ImageDraw.Draw(im); y = y0 + 30
    for l in lines: center(d, y, l, f, DARK); y += 48
    # адреса
    y = y0 + ch + 40
    center(d, y, TXT['where'], F('Bold', 36), PINK); y += 70
    for name, hours in TXT['shops']:
        d.rounded_rectangle((70, y, W - 70, y + 96), 48, fill=PINK)
        pin(d, 125, y + 38, 15, 'white')
        nf = fit(d, name, 'Bold', 34, 600); d.text((160, y + 48 - (nf.getbbox(name)[1] + nf.getbbox(name)[3]) / 2), name, font=nf, fill='white')
        hf = F('Bold', 34); hw = d.textlength(hours, font=hf)
        d.text((W - 110 - hw, y + 48 - (hf.getbbox(hours)[1] + hf.getbbox(hours)[3]) / 2), hours, font=hf, fill='white')
        clock(d, W - 140 - hw, y + 48, 17, 'white')
        y += 116
    center(d, y + 10, TXT['bye'], F('ExtraBold', 44), DARK)
    return im

def sprite(fn, size, *a, **k):
    sp = Image.new('RGBA', size, (0, 0, 0, 0)); fn(sp, *a, **k); return sp
# декор: (спрайт, x, y, амплитуда, фаза) — левый верхний угол спрайта
def decor():
    D = []
    def dr(cx, cy, r, col, dots=None, seed=1, amp=14, ph=0):
        n = r * 4; sp = sprite(drop, (n, n), n // 2, n // 2, r, col, dots=dots, seed=seed); D.append((sp, cx - n // 2, cy - n // 2, amp, ph))
    def sw(pts, w, col, amp=10, ph=0):
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]; x0, y0 = min(xs) - 3 * w, min(ys) - 3 * w
        size = (int(max(xs) - x0 + 3 * w), int(max(ys) - y0 + 3 * w))
        sp = sprite(swirl, size, [(x - x0, y - y0) for x, y in pts], w, col); D.append((sp, x0, y0, amp, ph))
    dr(95, 560, 52, C_GREEN, C_DOT, 3, 16, 0.0); dr(985, 610, 40, C_CLEAR, amp=12, ph=1.3)
    dr(160, 760, 24, C_BLUE, amp=10, ph=2.1); dr(960, 700, 28, C_GREEN, C_DOT, 6, 14, 0.7)
    dr(70, 180, 30, C_CLEAR, amp=8, ph=2.8); dr(1010, 300, 20, C_PINK, amp=8, ph=1.9)
    sw([(890, 800), (950, 760), (1010, 800), (1080, 765)], 14, C_PINK, 8, 0.4)
    sw([(-10, 880), (60, 840), (130, 880), (200, 845)], 14, C_BLUE, 8, 2.4)
    return D

def frame(base, fore, D, t):
    im = base.copy()
    for sp, x, y, amp, ph in D:
        im.alpha_composite(sp, (int(x), int(y + amp * math.sin(2 * math.pi * t / 4 + ph))))
    im.alpha_composite(fore)
    return im

if __name__ == '__main__':
    os.makedirs(f'{OUT}/stories', exist_ok=True)
    base = background()
    fore = foreground(Image.new('RGBA', (W, H), (0, 0, 0, 0)))
    D = decor()
    frame(base, fore, D, 0).convert('RGB').save(f'{OUT}/stories/morning_story_kz.png')
    tmp = '/tmp/claude-0/s/250874078033/scratchpad/frames'; shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
    fps, dur = 30, 8
    for i in range(fps * dur):
        frame(base, fore, D, i / fps).convert('RGB').save(f'{tmp}/f{i:04d}.jpg', quality=92)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(fps), '-i', f'{tmp}/f%04d.jpg',
                    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20', '-movflags', '+faststart',
                    f'{OUT}/stories/morning_story_kz.mp4'], check=True)
    print('ok')
