# Сторис-афиша акции 1080x1920 (розовая): python3 promo_story.py
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from textures import drop, swirl
OUT = os.path.dirname(os.path.abspath(__file__))
W, H = 1080, 1920
BG = (252, 241, 244); BLOB = (249, 206, 222); DARK = (64, 36, 52); PINK = (212, 90, 140)
GREY = (140, 104, 120); SHADOW = (190, 120, 150)
C_PINK = (244, 186, 208); C_GREEN = (205, 220, 165); C_DOT = (196, 150, 60)

def F(w, s): return ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{w}.otf', s)
def cut(n):
    c = Image.open(f'{OUT}/cutouts/{n}.png').convert('RGBA'); return c.crop(c.getbbox())
def fit(d, t, w, s, mw):
    while d.textlength(t, font=F(w, s)) > mw: s -= 2
    return F(w, s)
def center(d, y, t, f, fill, cx=W / 2): d.text((cx - d.textlength(t, font=f) / 2, y), t, font=f, fill=fill)
def product(im, box, img, pad=10):
    x0, y0, x1, y1 = [int(v) for v in box]; w, h = x1 - x0 - 2 * pad, y1 - y0 - 2 * pad
    s = min(w / img.width, h / img.height)
    t = img.resize((round(img.width * s), round(img.height * s)), Image.LANCZOS)
    px = x0 + (x1 - x0 - t.width) // 2; py = y1 - pad - t.height
    sh = Image.new('L', im.size, 0)
    ImageDraw.Draw(sh).ellipse((px + t.width * .1, py + t.height - 12, px + t.width * .9, py + t.height + 12), fill=110)
    im.alpha_composite(Image.merge('RGBA', (*Image.new('RGB', im.size, SHADOW).split(), sh.filter(ImageFilter.GaussianBlur(12)))))
    im.alpha_composite(t, (px, py))

NAMES = [('double', 'Double Up Cream'), ('cream', 'HPT6 Ultra Cream Forte'), ('drop', 'HPT6 Ultra Drop'),
         ('dropf', 'HPT6 Ultra Drop Forte'), ('shot', 'HPR Pro Shot')]
T = {
    'kz': dict(h1='2 ӨНІМ АЛСАҢЫЗ —', h2='ШОТ СЫЙЛЫҚҚА!', gift='СЫЙЛЫҚ', pill='1 HPR PRO SHOT — ТЕГІН',
               choose='2 өнімді таңдаңыз:', cta='Тапсырыс беру үшін директке жазыңыз'),
    'ru': dict(h1='КУПИ 2 ПРОДУКТА —', h2='ШОТ В ПОДАРОК!', gift='ПОДАРОК', pill='1 HPR PRO SHOT — БЕСПЛАТНО',
               choose='Выберите 2 продукта:', cta='Для заказа пишите в директ'),
}

def build(lang):
    t = T[lang]; P = {k: cut(k) for k, _ in NAMES}
    im = Image.new('RGBA', (W, H), BG + (255,))
    g = Image.new('L', (W, H), 0); gd = ImageDraw.Draw(g)
    gd.ellipse((-300, -200, 600, 600), fill=110); gd.ellipse((600, 1450, 1400, 2250), fill=90); gd.ellipse((650, 450, 1250, 1000), fill=70)
    im.alpha_composite(Image.merge('RGBA', (*Image.new('RGB', (W, H), BLOB).split(), g.filter(ImageFilter.GaussianBlur(140)))))
    # декор
    drop(im, 110, 720, 46, C_GREEN, dots=C_DOT, seed=4); drop(im, 980, 610, 34, C_GREEN, dots=C_DOT, seed=8)
    drop(im, 960, 900, 22, C_PINK); drop(im, 160, 930, 18, C_PINK)
    d = ImageDraw.Draw(im)
    # логотип
    lg = Image.open(f'{OUT}/koko_logo.png').convert('RGBA'); lg = lg.crop(lg.getbbox())
    lg = lg.resize((round(lg.width * 54 / lg.height), 54), Image.LANCZOS); im.alpha_composite(lg, ((W - lg.width) // 2, 215))
    # заголовок
    f = fit(d, max(t['h1'], t['h2'], key=len), 'ExtraBold', 84, W - 120)
    center(d, 315, t['h1'], f, DARK); center(d, 412, t['h2'], f, PINK)
    # подарок: круг-подсветка + шот + бейдж
    glow = Image.new('L', (W, H), 0); ImageDraw.Draw(glow).ellipse((330, 540, 750, 960), fill=255)
    im.alpha_composite(Image.merge('RGBA', (*Image.new('RGB', (W, H), (255, 255, 255)).split(), glow.filter(ImageFilter.GaussianBlur(30)).point(lambda v: v * .85))))
    product(im, (390, 535, 690, 975), P['shot'], pad=0)
    d = ImageDraw.Draw(im)
    bf = F('ExtraBold', 30); bw = d.textlength(t['gift'], font=bf) + 50
    bx, by = 640, 600
    d.rounded_rectangle((bx, by, bx + bw, by + 58), 29, fill=PINK)
    d.text((bx + 25, by + 11), t['gift'], font=bf, fill='white')
    pf = fit(d, t['pill'], 'ExtraBold', 40, W - 200); pw = d.textlength(t['pill'], font=pf) + 70
    d.rounded_rectangle(((W - pw) / 2, 1000, (W + pw) / 2, 1080), 40, fill=PINK)
    center(d, 1040 - (pf.getbbox(t['pill'])[1] + pf.getbbox(t['pill'])[3]) / 2, t['pill'], pf, 'white')
    # выбор продуктов
    center(d, 1118, t['choose'], F('Bold', 36), DARK)
    cw, ch, gap = 300, 232, 22
    rows = [NAMES[:3], NAMES[3:]]
    y = 1170
    for row in rows:
        x = (W - (len(row) * cw + (len(row) - 1) * gap)) / 2
        for k, name in row:
            card = Image.new('RGBA', (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(card).rounded_rectangle((x, y, x + cw, y + ch), 30, fill=(255, 255, 255, 165))
            im.alpha_composite(card)
            product(im, (x + 20, y + 12, x + cw - 20, y + ch - 62), P[k], pad=6)
            d = ImageDraw.Draw(im); nf = fit(d, name, 'SemiBold', 23, cw - 24)
            center(d, y + ch - 48, name, nf, DARK, cx=x + cw / 2)
            x += cw + gap
        y += ch + gap
    # призыв
    cf = fit(d, t['cta'], 'Bold', 34, W - 160)
    center(d, 1680, t['cta'], cf, PINK)
    im.convert('RGB').save(f'{OUT}/stories/promo_story_{lang}.png')

os.makedirs(f'{OUT}/stories', exist_ok=True)
for lang in ('kz', 'ru'): build(lang)
print('ok')
