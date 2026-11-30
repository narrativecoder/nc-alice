"""Stories v3: beam logo (option 3) in a free zone above the picture, picture in a 4:5 band (faces never under the logo),
animated Barlow titles, optional glimpse burst at the end, music bed from ops/music."""
import os, sys, json, subprocess, random
sys.path.insert(0, '/home/claude/fonts')
from tfx import *
import make_stories_v2 as V2
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageEnhance

FPS, DUR = 30, 6.0
OUTD = '/home/claude/nc-alice/stories_v3'
MUSIC = '/home/claude/nc-alice/ops/music/'
BURSTS = '/mnt/user-data/uploads/S01E01/_agent/ig_campaign/ab/bursts/'
HF = F(HEADF, 92)
BAND_Y, BAND_H = 430, 1350
LOGO_W, LOGO_Y = 560, 268
_L = None

def logo():
    global _L
    if _L is None: _L = logo_img(LOGO_W)
    return _L

_src = {}
def prep(k):
    if k not in _src:
        p, ax, ay = V2.S[k]; im = Image.open(p).convert('RGB')
        r = max(W / im.width, BAND_H / im.height) * 1.08
        band = im.resize((round(im.width * r) + 2, round(im.height * r) + 2), Image.LANCZOS)
        bg = cover(im, 270, 480, ax, ay).filter(ImageFilter.GaussianBlur(5)).resize((W, H), Image.BILINEAR)
        bg = ImageEnhance.Brightness(bg).enhance(0.42).convert('RGBA')
        _src[k] = (band, bg, ax, ay)
    return _src[k]

def beam_logo(img, t):
    L = logo(); lx = (W - LOGO_W) // 2
    reach = ease_out(t / 0.4); beam_a = 1.0 if t < 0.7 else max(0.25, 1 - (t - 0.7) / 0.9)
    m = Image.new('L', (W, H), 0)
    ImageDraw.Draw(m).rectangle([W // 2 - 12, 0, W // 2 + 12, max(2, int((LOGO_Y + L.height // 2) * reach))], fill=255)
    soft = m.filter(ImageFilter.GaussianBlur(20)).point(lambda v: int(v * 0.75 * beam_a))
    core = m.filter(ImageFilter.GaussianBlur(3)).point(lambda v: int(v * 0.9 * beam_a))
    img = Image.alpha_composite(img, Image.merge('RGBA', (Image.new('L', (W, H), 160), Image.new('L', (W, H), 110), Image.new('L', (W, H), 255), soft)))
    img = Image.alpha_composite(img, Image.merge('RGBA', (Image.new('L', (W, H), 230), Image.new('L', (W, H), 225), Image.new('L', (W, H), 255), core)))
    if t >= 0.35:
        heat = max(0.0, 1 - (t - 0.35) / 1.1)
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); lay.alpha_composite(L, (lx, LOGO_Y))
        col = (int(170 + 70 * (1 - heat)), int(120 + 125 * (1 - heat)), 255)
        img = glow(img, lay, r=int(14 + 24 * heat), s=0.5 + 1.0 * heat, col=col)
        if t < 0.46: img = Image.alpha_composite(img, Image.new('RGBA', (W, H), (230, 220, 255, int(150 * (1 - (t - 0.35) / 0.11)))))
    return img

def band_shade(img):
    m = Image.new('L', (W, H), 0)
    g = Image.linear_gradient('L').resize((W, BAND_H)).point(lambda v: int(255 * 0.95 * max(0, (v / 255 - 0.42) / 0.58) ** 1.15))
    m.paste(g, (0, BAND_Y)); m.paste(255, (0, BAND_Y + BAND_H, W, H))
    dk = Image.new('RGBA', (W, H), (3, 6, 14, 255)); dk.putalpha(m.point(lambda v: int(v * 0.96)))
    # soft top edge of the band so it melts into the blurred background
    e = Image.new('L', (W, H), 0); ImageDraw.Draw(e).rectangle([0, BAND_Y - 30, W, BAND_Y + 30], fill=255)
    return Image.alpha_composite(img, dk)

def frame(k, lines, small, eff, t, seed):
    band, bg, ax, ay = prep(k)
    z = 1.08 - 0.07 * (t / DUR)
    cw, ch = int(W * 1.08 / z), int(BAND_H * 1.08 / z)
    cw, ch = min(cw, band.width), min(ch, band.height)
    x = int((band.width - cw) * ax); y = int((band.height - ch) * ay)
    img = bg.copy(); b = band.crop((x, y, x + cw, y + ch)).resize((W, BAND_H), Image.BILINEAR).convert('RGBA')
    fade = Image.new('L', (W, BAND_H), 255); ImageDraw.Draw(fade).rectangle([0, 0, W, 40], fill=0)
    fade = fade.filter(ImageFilter.GaussianBlur(20))
    img.paste(b, (0, BAND_Y), fade)
    img = band_shade(img)
    img = beam_logo(img, t)
    hf = HF; d = ImageDraw.Draw(Image.new('L', (1, 1)))
    while max(text_width(d, l, hf, 18) for l in lines) > 880: hf = F(HEADF, hf.size - 4)
    y0 = 1500 - hf.size * 1.06 * len(lines); st = t - 0.6
    if eff == 'glitch':
        lay = title_glitch(st, lines, hf, 18, y0, seed)
        if lay is not None: img = glow(img, lay, s=0.55)
    else:
        lay, shake, flash = title_punch(st, lines, hf, 18, y0)
        if lay is not None:
            if shake:
                random.seed(int(t * 60)); lay = ImageChops.offset(lay, int(random.uniform(-shake, shake)), int(random.uniform(-shake, shake)))
            img = glow(img, lay, s=0.55)
            if flash: img = Image.alpha_composite(img, Image.new('RGBA', (W, H), (200, 225, 255, int(255 * flash * 0.6))))
    if small:
        a = int(255 * ease_out((t - 1.8) / 0.6))
        if a > 0:
            sz = 40
            while text_width(d, small, F(SMALLF, sz), 8) > 940: sz -= 2
            img = spaced_small(img, small, 1532, sz, alpha=a)
    return img.convert('RGB')

def render(day, n, burst=None, bed='bed_dark_1.m4a'):
    k, lines, small, eff = V2.DAYS[day - 1][n - 1]
    tmp = f'/tmp/s3_{day}_{n}'; subprocess.run(['rm', '-rf', tmp]); os.makedirs(tmp)
    nf = int(DUR * FPS)
    for i in range(nf): frame(k, lines, small, eff, i / FPS, day * 10 + n).save(f'{tmp}/{i:04d}.jpg', quality=90)
    vid = f'{tmp}/v.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', f'{tmp}/%04d.jpg', '-c:v', 'libx264', '-preset', 'veryfast',
                    '-crf', '19', '-pix_fmt', 'yuv420p', vid], check=True)
    if burst:  # glimpse burst appended after the title has landed
        b = f'{tmp}/b.mp4'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', BURSTS + burst + '.mp4', '-vf', f'trim=0:1.2,setpts=PTS-STARTPTS,fps={FPS},scale={W}:{H}', '-c:v', 'libx264',
                        '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', b], check=True)
        cat = f'{tmp}/c.mp4'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', vid, '-i', b, '-filter_complex', '[0:v][1:v]concat=n=2:v=1:a=0[v]', '-map', '[v]',
                        '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', cat], check=True)
        vid = cat
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', vid], capture_output=True, text=True).stdout)
    out = f'{OUTD}/day_{day:02d}/story_{n}.mp4'; os.makedirs(os.path.dirname(out), exist_ok=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', vid, '-stream_loop', '-1', '-i', MUSIC + bed, '-filter_complex',
                    f'[1:a]atrim=0:{dur},afade=t=in:st=0:d=0.3,afade=t=out:st={dur - 0.8}:d=0.8,asetpts=PTS-STARTPTS[a]',
                    '-map', '0:v', '-map', '[a]', '-t', str(dur), '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', out], check=True)
    subprocess.run(['rm', '-rf', tmp]); print(out, f'{dur:.2f}s', flush=True)
    return out

PLAN = {  # (day, n): (burst, music bed)
 (5, 1): (None, 'bed_dark_1.m4a'), (5, 2): (None, 'bed_dark_2.m4a'), (5, 3): ('GLIMPSE_VIOLET', 'bed_dark_1.m4a'),
 (6, 1): (None, 'bed_home_1.m4a'), (6, 2): (None, 'bed_golden_1.m4a'), (6, 3): ('GLIMPSE_FIGHT', 'bed_dark_2.m4a'),
 (7, 1): (None, 'bed_golden_2.m4a'), (7, 2): ('GLIMPSE_MIX', 'bed_dark_1.m4a'), (7, 3): (None, 'bed_home_2.m4a'),
}
if __name__ == '__main__':
    keys = [tuple(map(int, a.split('.'))) for a in sys.argv[1:]] or list(PLAN)
    for key in keys: render(*key, *PLAN[key])
