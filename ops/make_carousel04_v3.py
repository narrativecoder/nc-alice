"""Carrousel 04 « Meet the characters », v3 (30/11/2026) : le logo sur sa plaque passe au-dessus de l'image,
jamais sur un personnage ; l'art (zones propres des vignettes v1) est montré entier, sur un fond flou de lui-même."""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FD = ROOT + '/ops/fonts/'
CW, CH = 1080, 1350
ICE = (238, 245, 255)
SRC = ROOT + '/posts/04_carousel_meet_the_characters/'
OUT = ROOT + '/posts_v3/04_carousel_meet_the_characters/'
SLIDES = [
 ('slide_1_jona.jpg', 'JONA, 10.', 'HIS MOTHER VANISHED TWO YEARS AGO TODAY'),
 ('slide_2_masaki.jpg', 'MASAKI.', 'THE MOST DANGEROUS PRISONER ON YONAGUNI'),
 ('slide_3_eve.jpg', 'EVE.', 'SHE FOUND THE SOLUTION. THEN SHE VANISHED'),
 ('slide_4_jeff.jpg', 'JEFF.', 'A FATHER WHO NEVER STOPPED LOOKING'),
 ('slide_5_the_triumvirate.jpg', 'THE TRIUMVIRATE.', 'THEY DECIDE WHO GETS ERASED'),
 ('slide_6_blind_spot.jpg', 'BLIND SPOT.', 'INDEPENDENT INVESTIGATIONS. UNCOVERED TRUTHS'),
]

def tw(d, s, f, tr): return sum(d.textlength(c, font=f) for c in s) + tr * (len(s) - 1)
def text(img, s, f, y, col, tr, glow=False):
    L = Image.new('RGBA', img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L); x = CW / 2 - tw(d, s, f, tr) / 2
    for c in s: d.text((x, y), c, font=f, fill=col + (255,)); x += d.textlength(c, font=f) + tr
    a = L.split()[3]
    sh = Image.new('RGBA', img.size, (0, 0, 0, 0)); sh.putalpha(a.filter(ImageFilter.GaussianBlur(6)).point(lambda v: int(v * .8))); img = Image.alpha_composite(img, sh)
    if glow:
        g = Image.new('RGBA', img.size, (110, 185, 255, 0)); g.putalpha(a.filter(ImageFilter.GaussianBlur(16)).point(lambda v: int(v * .55))); img = Image.alpha_composite(img, g)
    return Image.alpha_composite(img, L)

def plate(img, width=340, y=52):
    lg = Image.open(ROOT + '/ops/assets/logo_white.png').convert('RGBA')
    lg = lg.resize((width, round(lg.height * width / lg.width)), Image.LANCZOS)
    a = lg.split()[3]; lg = Image.new('RGBA', lg.size, ICE + (0,)); lg.putalpha(a)
    lx = (CW - width) // 2; px, py = 40, 26; box = [lx - px, y - py, lx + width + px, y + lg.height + py]
    gb = (0, max(0, box[1] - 20), CW, box[3] + 20)
    reg = img.crop(gb).filter(ImageFilter.GaussianBlur(14)); reg = Image.alpha_composite(reg, Image.new('RGBA', reg.size, (10, 18, 32, 60)))
    img.paste(reg, gb[:2])
    halo = Image.new('RGBA', img.size, (0, 0, 0, 0)); ImageDraw.Draw(halo).rounded_rectangle(box, 22, fill=(60, 140, 255, 110))
    img = Image.alpha_composite(img, halo.filter(ImageFilter.GaussianBlur(20)))
    pl = Image.new('RGBA', img.size, (0, 0, 0, 0))
    ImageDraw.Draw(pl).rounded_rectangle(box, 22, fill=(4, 8, 16, 200), outline=(120, 190, 255, 200), width=2)
    img = Image.alpha_composite(img, pl); img.alpha_composite(lg, (lx, y)); return img

os.makedirs(OUT, exist_ok=True)
for i, (f, title, small) in enumerate(SLIDES, 1):
    art = Image.open(SRC + f).convert('RGB').crop((0, 0, 1080, 1070))
    r = max(CW / art.width, CH / art.height)
    bg = art.resize((int(art.width * r) + 1, int(art.height * r) + 1)).crop((0, 0, CW, CH)).filter(ImageFilter.GaussianBlur(36))
    bg = Image.eval(bg, lambda v: int(v * .38)).convert('RGBA')
    a2 = art.resize((900, 892), Image.LANCZOS); ax, ay = (CW - 900) // 2, 178
    sh = Image.new('L', (CW, CH), 0); ImageDraw.Draw(sh).rectangle([ax, ay + 8, ax + 900, ay + 906], fill=160)
    bg.paste((0, 0, 0, 255), (0, 0), sh.filter(ImageFilter.GaussianBlur(18))); bg.paste(a2, (ax, ay))
    img = plate(bg)
    d = ImageDraw.Draw(Image.new('L', (1, 1))); fh = ImageFont.truetype(FD + 'BarlowCondensed-SemiBold.ttf', 84)
    img = text(img, title, fh, 1110, ICE, 16, glow=True)
    sz = 34
    while tw(d, small, ImageFont.truetype(FD + 'BarlowCondensed-Medium.ttf', sz), 7) > 960: sz -= 2
    img = text(img, small, ImageFont.truetype(FD + 'BarlowCondensed-Medium.ttf', sz), 1232, (185, 220, 255), 7)
    img.convert('RGB').save(f'{OUT}slide_{i}.jpg', quality=92); print(f'{OUT}slide_{i}.jpg')
