"""TERMINUS motion graphics: chart B (Barlow Condensed), title effects glitch / punch, logo plate on light frosted glass."""
import math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

FD = '/home/claude/fonts/'
LOGO = '/mnt/user-data/uploads/S01E01/_marketing-pack/logo_v04.png'
W, H = 1080, 1920
ICE = (238, 245, 255)
BLUE = (150, 200, 255)
HEADF = FD + 'BarlowCondensed-SemiBold.ttf'
SMALLF = FD + 'BarlowCondensed-Medium.ttf'

def F(path, size): return ImageFont.truetype(path, size)

def ease_out(t): t = min(max(t, 0), 1); return 1 - (1 - t) ** 3
def ease_io(t): t = min(max(t, 0), 1); return t * t * (3 - 2 * t)

def cover(im, w, h, ax=0.5, ay=0.5, zoom=1.0):
    r = max(w / im.width, h / im.height) * zoom
    nw, nh = round(im.width * r) + 1, round(im.height * r) + 1
    im = im.resize((nw, nh), Image.BILINEAR if zoom != 1.0 else Image.LANCZOS)
    x = int((nw - w) * ax); y = int((nh - h) * ay)
    return im.crop((x, y, x + w, y + h))

def text_width(d, s, f, track): return sum(d.textlength(c, font=f) for c in s) + track * (len(s) - 1)

def draw_lines(lines, f, track, y0, color=ICE, alpha=255, lh=1.06, cx=W / 2):
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for i, line in enumerate(lines):
        x = cx - text_width(d, line, f, track) / 2; y = y0 + i * f.size * lh
        for c in line:
            d.text((x, y), c, font=f, fill=color + (alpha,)); x += d.textlength(c, font=f) + track
    return L

def glow(img, layer, r=16, s=0.6, col=(110, 185, 255)):
    a = layer.split()[3].filter(ImageFilter.GaussianBlur(r)).point(lambda v: int(min(255, v * s)))
    g = Image.new('RGBA', img.size, col + (0,)); g.putalpha(a)
    return Image.alpha_composite(Image.alpha_composite(img, g), layer)

def title_glitch(t, lines, f, track, y0, seed=3):
    """t in seconds since the title starts. Returns an RGBA layer (not glowed)."""
    random.seed(int(t * 60) + seed)
    if t < 0: return None
    lay = draw_lines(lines, f, track, y0)
    k = max(0.0, 1 - t / 0.7)
    if t > 1.6 and int(t * 30) % 23 == 0: k = 0.3
    if k > 0:
        r, g, b, a = lay.split(); z = Image.new('L', (W, H), 0); off = int(24 * k)
        base = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        base.alpha_composite(Image.merge('RGBA', (r, z, z, a)), (-off, 0))
        base.alpha_composite(Image.merge('RGBA', (z, z, b, a)), (off, 0))
        comb = ImageChops.add(base, lay); out = comb.copy()
        top = int(y0) - 20; bot = int(y0 + f.size * 1.06 * len(lines)) + 20
        for _ in range(int(8 * k) + 1):
            y = random.randint(top, max(top + 1, bot - 10)); h = random.randint(6, 30); dx = random.randint(-60, 60)
            sl = comb.crop((0, y, W, y + h)); out.paste((0, 0, 0, 0), (0, y, W, y + h)); out.alpha_composite(sl, (dx, y))
        lay = out
        if t < 0.06: return None
    return lay

def title_punch(t, lines, f, track, y0, gap=44):
    """Each word slams in. Returns (layer, shake_px, flash_alpha)."""
    if t < 0: return None, 0, 0
    d = ImageDraw.Draw(Image.new('L', (1, 1)))
    words = [(w, r) for r, line in enumerate(lines) for w in line.split(' ')]
    pos = {}
    for r, line in enumerate(lines):
        ws = line.split(' '); total = sum(text_width(d, w, f, track) for w in ws) + gap * (len(ws) - 1)
        x = W / 2 - total / 2
        for i, w in enumerate(ws):
            pos[(r, i)] = (x, y0 + r * f.size * 1.06); x += text_width(d, w, f, track) + gap
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); shake = 0; flash = 0; idx = {}
    step = min(0.16, 0.9 / max(1, len(words)))
    for n, (w, r) in enumerate(words):
        i = idx.get(r, 0); idx[r] = i + 1
        p = (t - n * step) / 0.16
        if p <= 0: continue
        p = min(p, 1); s = 1 + 0.8 * (1 - ease_out(p))
        ww = int(text_width(d, w, f, track) + 40); hh = int(f.size * 1.4)
        wl = Image.new('RGBA', (ww, hh), (0, 0, 0, 0)); dw = ImageDraw.Draw(wl); x = 20
        for c in w: dw.text((x, 6), c, font=f, fill=ICE + (int(255 * min(1, p * 2)),)); x += dw.textlength(c, font=f) + track
        if s > 1.01:
            wl = wl.resize((int(ww * s), int(hh * s)), Image.BILINEAR).filter(ImageFilter.GaussianBlur(5 * (s - 1)))
        cx, cy = pos[(r, i)]
        lay.alpha_composite(wl, (int(cx - 20 - (wl.width - ww) / 2), int(cy - 6 - (wl.height - hh) / 2)))
        if p < 0.4: shake = max(shake, 9 * (1 - p / 0.4)); flash = max(flash, 0.28 * (1 - p / 0.4))
    return lay, shake, flash

def logo_img(width, color=ICE):
    lg = Image.open(LOGO).convert('RGBA'); lg = lg.crop(lg.getbbox())
    a = lg.split()[3]; out = Image.new('RGBA', lg.size, color + (0,)); out.putalpha(a)
    return out.resize((width, round(lg.height * width / lg.width)), Image.LANCZOS)

_LOGO_CACHE = {}
def logo_plate(img, width=640, y=250, alpha=1.0):
    """Light frosted glass under a dark rounded plate with a blue edge, then the logo."""
    if width not in _LOGO_CACHE: _LOGO_CACHE[width] = logo_img(width)
    L = _LOGO_CACHE[width]; lx = (W - width) // 2
    px, py = 46, 34; box = [lx - px, y - py, lx + width + px, y + L.height + py]
    # frosted glass band (light): blur what is behind, slight tint
    gb = (0, box[1] - 40, W, box[3] + 40)
    region = img.crop(gb).filter(ImageFilter.GaussianBlur(14))
    region = Image.alpha_composite(region, Image.new('RGBA', region.size, (10, 18, 32, 60)))
    m = Image.new('L', region.size, 0); ImageDraw.Draw(m).rectangle([0, 18, region.width, region.height - 18], fill=int(255 * alpha))
    m = m.filter(ImageFilter.GaussianBlur(14))
    img.paste(region, gb[:2], m)
    halo = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(halo).rounded_rectangle(box, 24, fill=(60, 140, 255, int(110 * alpha)))
    img = Image.alpha_composite(img, halo.filter(ImageFilter.GaussianBlur(22)))
    pl = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(pl).rounded_rectangle(box, 24, fill=(4, 8, 16, int(200 * alpha)), outline=(120, 190, 255, int(200 * alpha)), width=2)
    img = Image.alpha_composite(img, pl)
    if alpha < 1:
        L2 = L.copy(); L2.putalpha(L.split()[3].point(lambda v: int(v * alpha))); img.alpha_composite(L2, (lx, y))
    else:
        img.alpha_composite(L, (lx, y))
    return img

def bottom_shade(img, start=0.40, amt=0.96):
    key = (start, amt)
    if key not in _SHADE:
        m = Image.linear_gradient('L').resize((W, H))
        m = m.point(lambda v: int(255 * amt * max(0, (v / 255 - start) / (1 - start)) ** 1.15))
        dk = Image.new('RGBA', (W, H), (3, 6, 14, 255)); dk.putalpha(m); _SHADE[key] = dk
    return Image.alpha_composite(img, _SHADE[key])
_SHADE = {}

def spaced_small(img, text, y, size=40, color=(185, 220, 255), track=8, alpha=255):
    f = F(SMALLF, size); lay = draw_lines([text], f, track, y, color, alpha)
    sh = draw_lines([text], f, track, y, (0, 0, 0), alpha).filter(ImageFilter.GaussianBlur(5))
    img = Image.alpha_composite(img, sh); img.alpha_composite(lay); return img
