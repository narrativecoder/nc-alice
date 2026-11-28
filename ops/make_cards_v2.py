"""Carousel cards (1080x1350) in chart B: image, logo plate, Barlow Condensed title, small line."""
import os, sys
sys.path.insert(0, '/home/claude/fonts')
import tfx
from tfx import *
from PIL import Image, ImageDraw

U = '/mnt/user-data/uploads/S01E01/'; FR = U + '_agent/ig_campaign/_work/frames2/'
OUT = '/home/claude/nc-alice/posts_v2/'
CW, CH = 1080, 1350

def shade(img, start=0.42, amt=0.95):
    m = Image.linear_gradient('L').resize((CW, CH)).point(lambda v: int(255 * amt * max(0, (v / 255 - start) / (1 - start)) ** 1.15))
    dk = Image.new('RGBA', (CW, CH), (3, 6, 14, 255)); dk.putalpha(m); return Image.alpha_composite(img, dk)

def card(src, ax, ay, lines, small, out, logo=True):
    im = cover(Image.open(src).convert('RGB'), CW, CH, ax, ay).convert('RGBA'); im = shade(im)
    # tfx helpers assume 1080x1920; paste the card onto a tall canvas, then crop back
    tall = Image.new('RGBA', (W, H), (0, 0, 0, 0)); tall.alpha_composite(im, (0, 0))
    if logo: tall = logo_plate(tall, 440, 92)
    f = F(HEADF, 92); d = ImageDraw.Draw(Image.new('L', (1, 1)))
    while max(text_width(d, l, f, 18) for l in lines) > 900: f = F(HEADF, f.size - 4)
    y0 = 1180 - f.size * 1.06 * len(lines)
    tall = glow(tall, draw_lines(lines, f, 18, y0), s=0.55)
    if small:
        sz = 40
        while text_width(d, small, F(SMALLF, sz), 8) > 940: sz -= 2
        tall = spaced_small(tall, small, 1212, sz)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    tall.crop((0, 0, CW, CH)).convert('RGB').save(out, quality=92); return out

C = OUT + '04_carousel_meet_the_characters/'
chars = [
 (U + '_marketing-pack/_bazart/ChatGPT Image 17 sept. 2026, 10_53_22.png', 0.5, 0.3, ['JONA, 10.'], 'HIS MOTHER VANISHED TWO YEARS AGO TODAY'),
 (U + '_marketing-pack/Masaki-0.png', 0.5, 0.45, ['MASAKI.'], 'THE MOST DANGEROUS PRISONER ON YONAGUNI'),
 (U + '_characters/EVE/hf_20260520_145810_6ef5d0a5-3191-4820-a99e-283eab822ea3.png', 0.5, 0.4, ['EVE.'], 'SHE FOUND THE SOLUTION. THEN SHE VANISHED'),
 (FR + 'f_200.jpg', 0.5, 0.4, ['JEFF.'], 'A FATHER WHO NEVER STOPPED LOOKING'),
 (U + '_characters/TRIUMVIRAT/SCENE_ALL.00_10_44_17.Still003.png', 0.55, 0.4, ['THE TRIUMVIRATE.'], 'THEY DECIDE WHO GETS ERASED'),
 (U + '_characters/_JOURNALIST_SQUAD/hf_20260228_234101_7966b3a3-6d17-4279-9e12-acc0a9d99869.png', 0.5, 0.4, ['BLIND SPOT.'], 'INDEPENDENT INVESTIGATIONS. UNCOVERED TRUTHS'),
]
for i, (s, ax, ay, l, sm) in enumerate(chars, 1): print(card(s, ax, ay, l, sm, f'{C}slide_{i}.jpg'))

C = OUT + '07_carousel_the_world/'
world = [
 (FR + 'f_136.jpg', 0.42, 0.5, ['THE WORLD', 'OF TERMINUS'], 'SWIPE'),
 (FR + 'f_136.jpg', 0.55, 0.5, ['HOME.'], 'A TINY ISLAND OFF YONAGUNI'),
 (FR + 'f_152.jpg', 0.5, 0.5, ['THE POND.'], 'TWO YEARS OF SILENCE'),
 (FR + 'f_170.jpg', 0.42, 0.5, ['THE DOOR.'], 'NOBODY OPENS IT ANYMORE'),
 (FR + 'f_344.jpg', 0.55, 0.5, ['THE CROSSING.'], 'EVERY MORNING, THE FERRY TO YONAGUNI'),
 (FR + 'f_472.jpg', 0.5, 0.5, ['THE MARKET.'], "STAY HERE. I'LL BE RIGHT BACK"),
]
for i, (s, ax, ay, l, sm) in enumerate(world, 1): print(card(s, ax, ay, l, sm, f'{C}slide_{i}.jpg'))

C = OUT + '11_carousel_how_its_made/'
how = [
 (U + '_characters/MASAKI/hf_20260506_120039_10c70fbe-d9d3-4247-929b-03262407f71e.png', 0.5, 0.0, ['STEP 1', 'CHARACTER SHEET'], 'EVERY CHARACTER STARTS AS A LOCKED DESIGN'),
 (U + '_characters/TRIUMVIRAT/DUO---GS.png', 0.1, 0.5, ['STEP 2', 'GREEN SCREEN'], 'CHARACTERS ARE GENERATED APART FROM THE SET'),
 (U + '_characters/TRIUMVIRAT/DUO.png', 0.88, 0.5, ['STEP 3', 'COMPOSITE'], 'THEN PLACED INTO HAND-DIRECTED BACKGROUNDS'),
 (U + '_characters/TRIUMVIRAT/SCENE_ALL.00_10_44_17.Still003.png', 0.55, 0.4, ['STEP 4', 'THE SHOT'], 'ANIMATED, VOICED, GRADED, CUT. A TEAM OF A FEW'),
]
for i, (s, ax, ay, l, sm) in enumerate(how, 1): print(card(s, ax, ay, l, sm, f'{C}slide_{i}.jpg', logo=(i != 1)))

# sheet
import glob
fs = sorted(glob.glob(OUT + '*/*.jpg')); tw, th = 216, 270
sh = Image.new('RGB', (6 * tw, ((len(fs) + 5) // 6) * th), (20, 20, 24))
for i, f in enumerate(fs):
    sh.paste(Image.open(f).resize((tw, th)), ((i % 6) * tw, (i // 6) * th))
sh.save('/mnt/user-data/outputs/TERMINUS_carrousels_v2.jpg', quality=88)
