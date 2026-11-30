"""TERMINUS Reels v3 (lot du 30/11/2026), fabriqués uniquement à partir des images du dépôt.

Type A : coupes calées sur les attaques de la musique, mots qui claquent, passes négatif / seuil / violet,
         titre de fin par le rayon violet (incandescent puis refroidi), sans bloc noir.
Type B : deux plans longs en léger travelling, fondus, une seule phrase en petit, logo discret,
         puis couverture du pack avec le logo qui arrive par une mise au point et un seul reflet.

Règles appliquées : image toujours montrée en bande centrée sur un fond flou d'elle-même (aucun visage coupé),
aucun texte ni logo sur la bande (donc jamais sur un personnage), musique de ops/music/ sur chaque Reel.

Usage : python3 ops/make_reels_v3.py [R01 R02 ...]   (sans argument : tout le lot)
"""
import os, sys, json, math, random, subprocess
import numpy as np
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps, ImageChops

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FD = ROOT + '/ops/fonts/'
HEADF = FD + 'BarlowCondensed-SemiBold.ttf'
SMALLF = FD + 'BarlowCondensed-Medium.ttf'
SUBF = FD + 'Barlow-Medium.ttf'
LOGO = ROOT + '/ops/assets/logo_white.png'
OUT = ROOT + '/reels_v3/'
W, H, FPS, DUR = 1080, 1920, 30, 14.0
ICE = (238, 245, 255)
VIOLET = (170, 90, 255)
BAND_MAX_W, BAND_MAX_H, BAND_CY = 1080, 860, 830   # bande : de 400 à 1260 au maximum

def F(p, s): return ImageFont.truetype(p, s)
def ease_out(t): t = min(max(t, 0), 1); return 1 - (1 - t) ** 3
def ease_io(t): t = min(max(t, 0), 1); return t * t * (3 - 2 * t)

# ---------- images sources (zones propres, sans texte) ----------
C04 = 'posts/04_carousel_meet_the_characters/'
C07 = 'posts/07_carousel_the_world/'
C11 = 'posts/11_carousel_how_its_made/'
ST = 'stories/'
SQ = (0, 0, 1080, 1070); WIDE = (0, 335, 1080, 935); STB = (0, 335, 1080, 1275)
SRC = {
 'jona': (C04 + 'slide_1_jona.jpg', SQ), 'masaki': (C04 + 'slide_2_masaki.jpg', SQ),
 'eve': (C04 + 'slide_3_eve.jpg', SQ), 'jeff': (C04 + 'slide_4_jeff.jpg', SQ),
 'trium': (C04 + 'slide_5_the_triumvirate.jpg', SQ), 'blindspot': (C04 + 'slide_6_blind_spot.jpg', SQ),
 'ruins': (C07 + 'slide_1.jpg', WIDE), 'home': (C07 + 'slide_2.jpg', WIDE), 'pond': (C07 + 'slide_3.jpg', WIDE),
 'ferry': (C07 + 'slide_4.jpg', WIDE), 'town': (C07 + 'slide_5.jpg', WIDE), 'market': (C07 + 'slide_6.jpg', WIDE),
 'control': (C11 + 'slide_3.jpg', WIDE), 'officer': (C11 + 'slide_4.jpg', WIDE),
 'jona_boat': (ST + 'day_01/story_2.jpg', STB), 'masaki2': (ST + 'day_02/story_1.jpg', STB),
 'spider': (ST + 'day_02/story_2.jpg', STB), 'eve2': (ST + 'day_03/story_1.jpg', STB),
 'jelly': (ST + 'day_03/story_2.jpg', STB), 'ruins2': (ST + 'day_03/story_3.jpg', STB),
 'home2': (ST + 'day_04/story_1.jpg', STB), 'pond2': (ST + 'day_04/story_2.jpg', STB),
 'ferry2': (ST + 'day_04/story_3.jpg', STB), 'trium2': (ST + 'day_05/story_1.jpg', STB),
 'chamber': (ST + 'day_05/story_2.jpg', STB), 'cap': (ST + 'day_05/story_3.jpg', STB),
 'jeff2': (ST + 'day_06/story_1.jpg', STB), 'blindspot2': (ST + 'day_06/story_2.jpg', STB),
 'market2': (ST + 'day_06/story_3.jpg', STB),
}
COVERS = {  # couvertures verticales du pack, logo dans une zone libre (même placement que les pièces B)
 'crossing': ('ab/covers/cover_crossing.jpg', 200), 'eye_sky': ('ab/covers/cover_eye_sky.jpg', 880),
 'jellyfish': ('ab/covers/cover_jellyfish.jpg', 200),
}

# ---------- le lot ----------
REELS = [
 ('R01', 'A', 'bed_dark_1', ['WHO DO', 'YOU TRUST?'], ['eve', 'jeff', 'blindspot', 'trium', 'masaki', 'officer', 'eve2', 'trium2']),
 ('R02', 'B', 'bed_home_1', 'a morning like any other.', ['ferry', 'town'], 'crossing'),
 ('R03', 'A', 'bed_golden_1', ['SCHEDULED', 'FOR DELETION.'], ['masaki', 'spider', 'control', 'trium2', 'chamber', 'masaki2', 'cap']),
 ('R04', 'B', 'bed_home_2', 'a quiet house at the edge of japan.', ['home', 'pond'], 'eye_sky'),
 ('R05', 'A', 'bed_golden_2', ['SOMEONE IS', 'ALWAYS WATCHING.'], ['trium', 'control', 'officer', 'cap', 'chamber', 'trium2']),
 ('R06', 'B', 'bed_dark_2', 'something has been waiting under the surface.', ['ruins', 'jelly'], 'jellyfish'),
 ('R07', 'A', 'bed_dark_1', ['TWO YEARS.', 'NO ANSWERS.'], ['jona', 'eve', 'home2', 'pond', 'jeff', 'jona_boat', 'eve2']),
 ('R08', 'B', 'bed_home_1', 'nobody is looking up.', ['town', 'ruins2'], 'eye_sky'),
 ('R09', 'A', 'bed_golden_1', ['THE CHAMBER', 'IS READY.'], ['chamber', 'control', 'trium', 'cap', 'officer', 'trium2']),
 ('R10', 'B', 'bed_home_2', 'every morning, a ferry to the big island.', ['ferry2', 'market'], 'crossing'),
 ('R11', 'A', 'bed_golden_2', ['UNCOVERED', 'TRUTHS.'], ['blindspot', 'blindspot2', 'control', 'officer', 'trium', 'jeff2']),
 ('R12', 'B', 'bed_dark_2', 'he never stopped looking.', ['jeff2', 'home2'], 'eye_sky'),
 ('R13', 'A', 'bed_dark_1', ['THE SPIDER', 'DOES NOTHING', 'BUT WAIT.'], ['spider', 'masaki2', 'control', 'masaki', 'cap', 'spider']),
 ('R14', 'B', 'bed_home_1', "stay here. i'll be right back.", ['town', 'market2'], 'crossing'),
 ('R15', 'A', 'bed_golden_1', ['WHERE', 'IS EVE?'], ['eve', 'jona_boat', 'home', 'eve2', 'jeff', 'pond2', 'jona']),
 ('R16', 'B', 'bed_home_2', 'a quiet house. an empty chair.', ['pond2', 'home'], 'jellyfish'),
 ('R17', 'A', 'bed_golden_2', ['ONE NAME', 'ON THE LIST.'], ['trium2', 'officer', 'control', 'cap', 'masaki', 'chamber']),
 ('R18', 'B', 'bed_dark_2', 'the island keeps its secrets.', ['ruins2', 'ferry'], 'eye_sky'),
 ('R19', 'A', 'bed_dark_1', ['HIS GUARDS', 'ARE THE ONES', 'SHAKING.'], ['masaki2', 'spider', 'masaki', 'control', 'cap']),
 ('R20', 'B', 'bed_home_1', 'jona is 10. he still waits for her.', ['jona_boat', 'pond'], 'crossing'),
]

# ---------- outils ----------
_cache = {}
def src_img(k):
    if k not in _cache:
        p, box = SRC[k]; _cache[k] = Image.open(ROOT + '/' + p).convert('RGB').crop(box)
    return _cache[k]

def cover(im, w, h, z=1.0, ax=0.5, ay=0.5):
    r = max(w / im.width, h / im.height) * z
    nw, nh = int(im.width * r) + 1, int(im.height * r) + 1
    im = im.resize((nw, nh), Image.BILINEAR)
    x = int((nw - w) * ax); y = int((nh - h) * ay)
    return im.crop((x, y, x + w, y + h))

_bg = {}
def blur_bg(k, dark=0.42):
    key = (k, dark)
    if key not in _bg:
        b = cover(src_img(k), W, H).filter(ImageFilter.GaussianBlur(38))
        _bg[key] = Image.eval(b, lambda v: int(v * dark))
    return _bg[key]

def band_box(k):
    im = src_img(k); r = min(BAND_MAX_W / im.width, BAND_MAX_H / im.height)
    bw, bh = int(im.width * r), int(im.height * r)
    return (W - bw) // 2, BAND_CY - bh // 2, bw, bh

def band_frame(k, z=1.0, px=0.0):
    """Bande nette : zoom z (>= 1) et décalage horizontal px (-1..1), toujours rognée dans son propre cadre."""
    im = src_img(k); x0, y0, bw, bh = band_box(k)
    cw, ch = im.width / z, im.height / z
    cx = (im.width - cw) / 2 * (1 + px); cy = (im.height - ch) / 2
    return im.resize((bw, bh), Image.BILINEAR, box=(cx, cy, cx + cw, cy + ch)), (x0, y0)

def compose_band(k, z=1.0, px=0.0, dark=0.42):
    fr = blur_bg(k, dark).copy()
    b, (x0, y0) = band_frame(k, z, px)
    sh = Image.new('L', (W, H), 0); ImageDraw.Draw(sh).rectangle([x0, y0 + 8, x0 + b.width, y0 + b.height + 14], fill=150)
    fr.paste((0, 0, 0), (0, 0), sh.filter(ImageFilter.GaussianBlur(18)))
    fr.paste(b, (x0, y0)); return fr

def text_w(d, s, f, tr): return sum(d.textlength(c, font=f) for c in s) + tr * (len(s) - 1)
_D = ImageDraw.Draw(Image.new('L', (1, 1)))

def draw_text(img, s, f, y, color, tr=0, alpha=255, shadow=True, cx=W / 2):
    L = Image.new('RGBA', img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    x = cx - text_w(d, s, f, tr) / 2
    for c in s: d.text((x, y), c, font=f, fill=color + (alpha,)); x += d.textlength(c, font=f) + tr
    if shadow:
        sh = Image.new('RGBA', img.size, (0, 0, 0, 0)); sh.putalpha(L.split()[3].filter(ImageFilter.GaussianBlur(6)).point(lambda v: int(v * 0.8)))
        img = Image.alpha_composite(img, sh)
    return Image.alpha_composite(img, L)

def chrome(img, alpha=255):
    """Petites mentions des pièces A/B : série en haut, crédits en bas."""
    f = F(SMALLF, 28); d = ImageDraw.Draw(img)
    x = 60
    for c in 'TERMINUS  S01E01': d.text((x, 64), c, font=f, fill=(200, 215, 235, int(alpha * 0.8))); x += d.textlength(c, font=f) + 4
    s = 'AN ORIGINAL ANIMATED SERIES  /  DIRECTED BY NUKEBOX  /  PRODUCED BY NARRATIVE CODERS'
    f2 = F(SMALLF, 24); x = W / 2 - text_w(d, s, f2, 3) / 2
    for c in s: d.text((x, 1850), c, font=f2, fill=(190, 205, 225, int(alpha * 0.7))); x += d.textlength(c, font=f2) + 3
    return img

def local_glow(img, layer, box, r=16, s=0.6, col=(110, 185, 255)):
    x0, y0, x1, y1 = box
    a = layer.crop(box).split()[3].filter(ImageFilter.GaussianBlur(r)).point(lambda v: int(min(255, v * s)))
    g = Image.new('RGBA', (x1 - x0, y1 - y0), col + (0,)); g.putalpha(a)
    reg = Image.alpha_composite(img.crop(box), g); img.paste(reg, box[:2])
    return Image.alpha_composite(img, layer)

_logo = {}
def logo(width, color=(255, 255, 255)):
    k = (width, color)
    if k not in _logo:
        lg = Image.open(LOGO).convert('RGBA'); a = lg.split()[3]
        o = Image.new('RGBA', lg.size, color + (0,)); o.putalpha(a)
        _logo[k] = o.resize((width, round(lg.height * width / lg.width)), Image.LANCZOS)
    return _logo[k]

def music_onsets(name):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{ROOT}/ops/music/{name}.m4a', '-ac', '1', '-ar', '22050', '-f', 'f32le', '-'], capture_output=True).stdout
    x = np.frombuffer(raw, np.float32); hop = 512; n = len(x) // hop; fr = x[:n * hop].reshape(n, hop)
    flux = np.maximum(0, np.diff(np.log1p(np.abs(np.fft.rfft(fr * np.hanning(hop), axis=1))), axis=0)).sum(1)
    thr = flux.mean() + flux.std()
    t = [(i + 1) * hop / 22050 for i in range(1, len(flux) - 1) if flux[i] > thr and flux[i] >= flux[i - 1] and flux[i] >= flux[i + 1]]
    sel = []
    for v in t:
        if not sel or v - sel[-1] > 0.3: sel.append(v)
    return sel

# ---------- type A ----------
A_END = 10.8
def plan_a(shots, bed):
    on = [t for t in music_onsets(bed) if 0.45 < t < A_END - 0.3]
    # combler les trous : une coupe au moins toutes les 1,1 s
    cuts = [0.0]
    for t in on + [A_END]:
        while t - cuts[-1] > 1.1: cuts.append(cuts[-1] + 0.8)
        if t - cuts[-1] >= 0.35: cuts.append(t)
    if cuts[-1] != A_END: cuts.append(A_END)
    seq = [(cuts[i], cuts[i + 1], shots[i % len(shots)], i) for i in range(len(cuts) - 1)]
    return seq, on

def words_times(lines, on):
    words = [w for l in lines for w in l.split(' ')]
    times = [0.12]
    for t in on:
        if len(times) == len(words): break
        if t - times[-1] >= 0.32: times.append(t)
    while len(times) < len(words): times.append(times[-1] + 0.4)
    return times

def punch_layer(t, lines, wt, f, tr=16):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); shake = 0; flash = 0; n = 0
    lh = f.size * 1.08; y0 = 1560 - lh * len(lines)
    for r, line in enumerate(lines):
        ws = line.split(' '); gap = 38
        total = sum(text_w(_D, w, f, tr) for w in ws) + gap * (len(ws) - 1); x = W / 2 - total / 2
        for w in ws:
            p = (t - wt[n]) / 0.13; n += 1
            ww = text_w(_D, w, f, tr)
            if p > 0:
                p = min(p, 1); s = 1 + 0.9 * (1 - ease_out(p))
                wl = Image.new('RGBA', (int(ww + 40), int(f.size * 1.45)), (0, 0, 0, 0)); dw = ImageDraw.Draw(wl); xx = 20
                for c in w: dw.text((xx, 4), c, font=f, fill=ICE + (int(255 * min(1, p * 2)),)); xx += dw.textlength(c, font=f) + tr
                if s > 1.01:
                    ow, oh = wl.size; wl = wl.resize((int(ow * s), int(oh * s)), Image.BILINEAR).filter(ImageFilter.GaussianBlur(4 * (s - 1)))
                    lay.alpha_composite(wl, (int(x - 20 - (wl.width - ow) / 2), int(y0 + r * lh - 4 - (wl.height - oh) / 2)))
                else:
                    lay.alpha_composite(wl, (int(x - 20), int(y0 + r * lh - 4)))
                if p < 0.5: shake = max(shake, 10 * (1 - p / 0.5)); flash = max(flash, 0.22 * (1 - p / 0.5))
            x += ww + gap
    return lay, shake, flash

PASSES = ['none', 'neg', 'thresh', 'violet', 'none', 'violet', 'neg', 'thresh']
def frame_a(t, seq, lines, wt, fsize, seed):
    if t >= A_END: return end_a(t - A_END, lines)
    s0, s1, k, i = next(s for s in seq if s[0] <= t < s[1])
    dt = t - s0; L = s1 - s0
    z = 1.0 + 0.10 * (dt / max(L, 0.4)) + (0.06 if i % 2 else 0)
    fr = compose_band(k, z, px=(0.25 if i % 3 == 1 else -0.25 if i % 3 == 2 else 0) * dt / max(L, 0.4))
    ps = PASSES[(i + seed) % len(PASSES)] if i else 'none'
    nf = int(dt * FPS)
    if ps == 'neg' and nf < 3: fr = ImageOps.invert(fr)
    elif ps == 'thresh' and 1 <= nf < 6:
        g = ImageOps.grayscale(fr).point(lambda v: 255 if v > 110 else 0)
        fr = Image.merge('RGB', [g.point(lambda v, c=c: c if v else 8) for c in (225, 235, 255)])
    elif ps == 'violet' and nf < 5:
        fr = Image.blend(fr, Image.new('RGB', (W, H), VIOLET), 0.42 * (1 - nf / 5))
    img = fr.convert('RGBA')
    if nf < 2: img = Image.alpha_composite(img, Image.new('RGBA', (W, H), (215, 230, 255, int(120 * (1 - nf / 2)))))
    lay, shake, flash = punch_layer(t, lines, wt, F(HEADF, fsize))
    sx = sy = 0
    if nf < 4: random.seed(int(t * 97) + seed); sx = random.randint(-12, 12); sy = random.randint(-8, 8)
    if shake: random.seed(int(t * 60)); sx += int(random.uniform(-shake, shake)); sy += int(random.uniform(-shake, shake))
    if sx or sy: img = ImageChops.offset(img, sx, sy); lay = ImageChops.offset(lay, sx, sy)
    img = local_glow(img, lay, (0, 1200, W, 1720), s=0.6)
    if flash: img = Image.alpha_composite(img, Image.new('RGBA', (W, H), (200, 225, 255, int(255 * flash))))
    return chrome(img).convert('RGB')

_endbg = None
def end_bg():
    global _endbg
    if _endbg is None:
        g = Image.linear_gradient('L').resize((W, H)).point(lambda v: int(6 + v * 0.05))
        b = Image.merge('RGB', (g, g.point(lambda v: v + 3), g.point(lambda v: v + 12)))
        rnd = random.Random(7); d = ImageDraw.Draw(b)
        for _ in range(160):
            x, y = rnd.randint(0, W), rnd.randint(0, H); c = rnd.randint(60, 150); d.point((x, y), fill=(c, c, c + 20))
        _endbg = b
    return _endbg

def end_a(t, lines):
    """Rayon violet qui descend, flash, logo incandescent qui refroidit vers le blanc, ombre douce, sans plaque."""
    img = end_bg().copy().convert('RGBA'); LW = 780; lg = logo(LW); lx = (W - LW) // 2; ly = 880 - lg.height // 2
    if t < 0.45:
        p = ease_io(t / 0.45); tip = int(ly + lg.height / 2) * p
        beam = Image.new('L', (W, H), 0); dd = ImageDraw.Draw(beam)
        dd.rectangle([W // 2 - 26, 0, W // 2 + 26, tip], fill=255)
        beam = beam.filter(ImageFilter.GaussianBlur(22))
        core = Image.new('L', (W, H), 0); ImageDraw.Draw(core).rectangle([W // 2 - 5, 0, W // 2 + 5, tip], fill=255)
        v = Image.new('RGBA', (W, H), VIOLET + (0,)); v.putalpha(beam); img = Image.alpha_composite(img, v)
        c = Image.new('RGBA', (W, H), (245, 235, 255, 0)); c.putalpha(core.filter(ImageFilter.GaussianBlur(3))); img = Image.alpha_composite(img, c)
        return chrome(img).convert('RGB')
    u = t - 0.45
    heat = max(0.0, 1 - u / 1.6)   # 1 = incandescent, 0 = refroidi
    col = tuple(int(255 * (1 - heat) + c * heat) for c in (220, 170, 255))
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); L.alpha_composite(logo(LW, col), (lx, ly))
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sh.putalpha(L.split()[3].filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * 0.85)))
    img = Image.alpha_composite(img, ImageChops.offset(sh, 0, 8))
    img = local_glow(img, L, (0, ly - 200, W, ly + lg.height + 200), r=26 + 20 * heat, s=0.35 + 1.1 * heat, col=VIOLET if heat > 0.2 else (120, 170, 255))
    if u < 0.35: img = Image.alpha_composite(img, Image.new('RGBA', (W, H), (235, 215, 255, int(230 * (1 - u / 0.35)))))
    a = int(255 * ease_out((u - 0.9) / 0.6))
    if a > 0: img = draw_text(img, 'EPISODE 1  ·  COMING SOON', F(SMALLF, 40), ly + lg.height + 60, (190, 215, 255), tr=10, alpha=a)
    return chrome(img).convert('RGB')

# ---------- type B ----------
B_COVER = 9.0
def frame_b(t, phrase, shots, cov):
    k1, k2 = shots
    def shot(k, t0, t1, dirx):
        p = (t - t0) / (t1 - t0); return compose_band(k, 1.0 + 0.05 * p, px=dirx * (-0.6 + 1.2 * p), dark=0.38)
    if t < 4.6: img = shot(k1, 0, 5.4, 1)
    elif t < 5.4: img = Image.blend(shot(k1, 0, 5.4, 1), shot(k2, 4.6, 9.8, -1), ease_io((t - 4.6) / 0.8))
    elif t < B_COVER: img = shot(k2, 4.6, 9.8, -1)
    else: img = None
    path, ly = COVERS[cov]
    if t >= B_COVER - 0.2:
        cimg = cover(Image.open(ROOT + '/' + path).convert('RGB'), W, H, z=1.0 + 0.04 * (t - B_COVER + 0.2) / 5.2)
        img = cimg if img is None else Image.blend(img, cimg, ease_io((t - B_COVER + 0.2) / 1.2)) if t < B_COVER + 1.0 else cimg
        if t >= B_COVER + 1.0: img = cimg
    img = img.convert('RGBA')
    if t < B_COVER:
        a = int(170 * min(ease_out(t / 1.0), 1 - ease_io((t - (B_COVER - 0.8)) / 0.6)))
        lgs = logo(220); L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); L.alpha_composite(lgs, ((W - 220) // 2, 150))
        L.putalpha(L.split()[3].point(lambda v: v * a // 255)); img = Image.alpha_composite(img, L)
        pa = int(255 * min(ease_out((t - 1.2) / 0.9), 1 - ease_io((t - 7.4) / 0.9)))
        if pa > 0: img = draw_text(img, phrase, F(SUBF, 50), 1400, (236, 242, 250), tr=1, alpha=pa)
        return chrome(img, alpha=int(255 * (1 - ease_io((t - 8.2) / 0.6)))).convert('RGB')
    # mise au point du logo sur la couverture
    u = t - (B_COVER + 0.5)
    if u > 0:
        LW = 800; p = ease_out(u / 1.3); s = 1.22 - 0.22 * p; bl = 22 * (1 - p)
        lg = logo(LW); w2 = int(LW * s); lg2 = lg.resize((w2, int(lg.height * s)), Image.BILINEAR)
        L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); L.alpha_composite(lg2, ((W - w2) // 2, ly + lg.height // 2 - lg2.height // 2))
        if bl > 0.5: L = L.filter(ImageFilter.GaussianBlur(bl))
        L.putalpha(L.split()[3].point(lambda v: int(v * min(1, u / 0.5))))
        sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sh.putalpha(L.split()[3].filter(ImageFilter.GaussianBlur(16)).point(lambda v: int(v * 0.8)))
        img = Image.alpha_composite(img, ImageChops.offset(sh, 0, 6)); img = Image.alpha_composite(img, L)
        g = (u - 1.7) / 0.8   # un seul reflet qui traverse les lettres
        if 0 < g < 1:
            m = Image.new('L', (W, H), 0); gx = int(-200 + (W + 400) * g)
            ImageDraw.Draw(m).polygon([(gx, 0), (gx + 70, 0), (gx - 190, H), (gx - 260, H)], fill=200)
            m = ImageChops.multiply(m.filter(ImageFilter.GaussianBlur(18)), L.split()[3])
            gl = Image.new('RGBA', (W, H), (255, 255, 255, 0)); gl.putalpha(m); img = Image.alpha_composite(img, gl)
    return img.convert('RGB')

# ---------- rendu ----------
def render(spec):
    rid, typ, bed = spec[:3]
    out = f'{OUT}TERMINUS_{rid}_{typ}_9x16_v01.mp4'; os.makedirs(OUT, exist_ok=True)
    if typ == 'A':
        lines, shots = spec[3], spec[4]; seq, on = plan_a(shots, bed); wt = words_times(lines, on)
        fsize = 118
        while max(text_w(_D, l, F(HEADF, fsize), 16) for l in lines) > 900: fsize -= 4
        seed = int(rid[1:]); fn = lambda t: frame_a(t, seq, lines, wt, fsize, seed)
    else:
        phrase, shots, cov = spec[3], spec[4], spec[5]; fn = lambda t: frame_b(t, phrase, shots, cov)
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-i', f'{ROOT}/ops/music/{bed}.m4a', '-map', '0:v', '-map', '1:a', '-af', 'afade=t=out:st=12.6:d=1.4',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '21', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k',
                          '-t', str(DUR), '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)): p.stdin.write(fn(i / FPS).tobytes())
    p.stdin.close(); p.wait()
    return out

if __name__ == '__main__':
    want = set(sys.argv[1:])
    specs = [s for s in REELS if not want or s[0] in want]
    with Pool(2) as pool:
        for o in pool.imap_unordered(render, specs): print(o, flush=True)
