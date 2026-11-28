"""21 video stories (6 s, 30 fps) in chart B with animated titles, from the episode and the marketing pack."""
import os, sys, json, subprocess, random
from PIL import Image, ImageChops
sys.path.insert(0, '/home/claude/fonts')
from tfx import *

U = '/mnt/user-data/uploads/S01E01/'
FR = U + '_agent/ig_campaign/_work/frames2/'
OUTD = '/home/claude/nc-alice/stories_v2'
FPS, DUR = 30, 6.0
HF = F(HEADF, 92)

S = {
 'keyart': (U + '_marketing-pack/_bazart/0d9a8c5e-c7b8-4c5e-a36e-39123afcbf15 (1).png', 0.5, 0.55),
 'jona': (U + '_marketing-pack/_bazart/ChatGPT Image 17 sept. 2026, 10_53_22.png', 0.5, 0.3),
 'split': (U + '_marketing-pack/_bazart/ChatGPT Image 17 sept. 2026, 10_59_52.png', 0.5, 0.35),
 'masaki': (U + '_marketing-pack/Masaki-0.png', 0.5, 0.5),
 'spider': (FR + 'f_401.5.jpg', 0.45, 0.5),
 'guards': (FR + 'f_113.jpg', 0.22, 0.5),
 'eve': (U + '_characters/EVE/hf_20260520_145810_6ef5d0a5-3191-4820-a99e-283eab822ea3.png', 0.5, 0.5),
 'jelly': (U + '_marketing-pack/_bazart/df0da084-aca6-4e01-897e-b9e5206a4154.png', 0.5, 0.4),
 'vanished': (U + '_characters/JONA/26ae767d-1cc7-400a-8795-bc3683a6f727.png', 0.2, 0.5),
 'house': (FR + 'f_136.jpg', 0.42, 0.5),
 'pond': (FR + 'f_152.jpg', 0.5, 0.5),
 'door': (FR + 'f_170.jpg', 0.42, 0.5),
 'trium': (U + '_characters/TRIUMVIRAT/SCENE_ALL.00_10_44_17.Still003.png', 0.55, 0.5),
 'chamber': (U + '_marketing-pack/0f82a56e-3df3-4242-87fc-3dc31d083daf.png', 0.5, 0.5),
 'satellite': (FR + 'f_58.jpg', 0.5, 0.5),
 'jeff': (FR + 'f_200.jpg', 0.5, 0.5),
 'blindspot': (U + '_characters/_JOURNALIST_SQUAD/hf_20260228_234101_7966b3a3-6d17-4279-9e12-acc0a9d99869.png', 0.5, 0.5),
 'market': (FR + 'f_472.jpg', 0.5, 0.5),
 'seagull': (FR + 'f_344.jpg', 0.55, 0.5),
 'eye': (U + '_marketing-pack/_bazart/75bdc5f7-1796-4dd6-be35-43d14df807d9.png', 0.5, 0.35),
}
# day -> 3 stories: (source, title lines, small line, effect)
DAYS = [
 [('keyart', ['A BOY.', 'A CONDEMNED MAN.'], 'EPISODE 1 · COMING SOON', 'glitch'),
  ('jona', ['JONA. 10.'], 'HIS MOTHER VANISHED TWO YEARS AGO TODAY', 'punch'),
  ('split', ['ONE OF THEM', 'IS A KILLER.'], 'WHO DO YOU TRUST?', 'glitch')],
 [('masaki', ['MASAKI.'], 'SCHEDULED FOR DELETION', 'punch'),
  ('spider', ['THE SPIDER', 'DOES NOTHING', 'BUT WAIT.'], 'HE HAS BEEN WATCHING FOR YEARS', 'glitch'),
  ('guards', ['HIS GUARDS ARE', 'THE ONES SHAKING.'], 'TERMINUS · EPISODE 1', 'punch')],
 [('eve', ['EVE.'], 'SHE FOUND THE SOLUTION', 'punch'),
  ('jelly', ['THE KEY WAS', 'BENEATH', 'THE SURFACE.'], 'WHAT DID SHE HEAR?', 'glitch'),
  ('vanished', ['TWO YEARS AGO,', 'SHE VANISHED.'], 'NO ONE KNOWS WHERE', 'punch')],
 [('house', ['HOME.'], 'A TINY ISLAND OFF YONAGUNI', 'punch'),
  ('pond', ['TWO YEARS', 'OF SILENCE.'], 'A QUIET HOUSE, AN EMPTY CHAIR', 'glitch'),
  ('door', ['SOME DOORS', 'STAY CLOSED.'], 'WHAT IS BEHIND IT?', 'punch')],
 [('trium', ['THEY DECIDE', 'WHO GETS ERASED.'], 'THE TRIUMVIRATE', 'glitch'),
  ('chamber', ['THE CHAMBER', 'IS READY.'], 'TODAY IS A GREAT DAY', 'punch'),
  ('satellite', ['THE SATELLITE', 'IS ALIGNED.'], 'ON ONE MAN', 'glitch')],
 [('jeff', ['JEFF.'], 'HE NEVER STOPPED LOOKING', 'punch'),
  ('blindspot', ['BLIND SPOT.'], 'INDEPENDENT INVESTIGATIONS', 'glitch'),
  ('market', ['STAY HERE.', "I'LL BE", 'RIGHT BACK.'], 'ONE MORNING AT THE MARKET', 'punch')],
 [('seagull', ['TODAY, HE', 'FOLLOWED', 'A SEAGULL.'], 'TERMINUS · EPISODE 1', 'glitch'),
  ('eye', ['SOME DISTANCES', 'WERE NEVER MEANT', 'TO BE CROSSED.'], 'COMING SOON', 'punch'),
  ('keyart', ['EPISODE 1', 'COMING SOON.'], 'FOLLOW @TERMINUS.NC', 'glitch')],
]

_src = {}
def source(k):
    if k not in _src:
        p, ax, ay = S[k]; im = Image.open(p).convert('RGB')
        # pre-cover at 1.08x so the slow zoom only crops
        r = max(W / im.width, H / im.height) * 1.08
        im = im.resize((round(im.width * r) + 2, round(im.height * r) + 2), Image.LANCZOS)
        _src[k] = (im, ax, ay)
    return _src[k]

def frame(k, lines, small, eff, t, seed):
    im, ax, ay = source(k)
    z = 1.08 - 0.07 * (t / DUR)  # slow push-in
    # crop window in the pre-scaled (1.08x cover) image
    cw = int(W * 1.08 / z); chh = int(H * 1.08 / z)
    cw = min(cw, im.width); chh = min(chh, im.height)
    x = int((im.width - cw) * ax); y = int((im.height - chh) * ay)
    bg = im.crop((x, y, x + cw, y + chh)).resize((W, H), Image.BILINEAR).convert('RGBA')
    bg = bottom_shade(bg)
    bg = logo_plate(bg, 640, 250, alpha=ease_out(t / 0.45))
    hf = HF
    from PIL import ImageDraw as _D
    _d = _D.Draw(Image.new('L', (1, 1)))
    while max(text_width(_d, l, hf, 18) for l in lines) > 880: hf = F(HEADF, hf.size - 4)
    y0 = 1500 - hf.size * 1.06 * len(lines)
    st = t - 0.45
    if eff == 'glitch':
        lay = title_glitch(st, lines, hf, 18, y0, seed)
        if lay is not None: bg = glow(bg, lay, s=0.55)
    else:
        lay, shake, flash = title_punch(st, lines, hf, 18, y0)
        if lay is not None:
            if shake:
                random.seed(int(t * 60)); sx = int(random.uniform(-shake, shake)); sy = int(random.uniform(-shake, shake))
                bg = ImageChops.offset(bg, sx, sy); lay = ImageChops.offset(lay, sx, sy)
            bg = glow(bg, lay, s=0.55)
            if flash: bg = Image.alpha_composite(bg, Image.new('RGBA', (W, H), (200, 225, 255, int(255 * flash))))
    if small:
        a = int(255 * ease_out((t - 1.7) / 0.6))
        if a > 0: bg = spaced_small(bg, small, 1532, alpha=a)
    return bg.convert('RGB')

def render(day, n):
    k, lines, small, eff = DAYS[day - 1][n - 1]
    tmp = f'/tmp/st_{day}_{n}'; os.makedirs(tmp, exist_ok=True)
    for i in range(int(DUR * FPS)):
        frame(k, lines, small, eff, i / FPS, day * 10 + n).save(f'{tmp}/{i:04d}.jpg', quality=90)
    out = f'{OUTD}/day_{day:02d}/story_{n}.mp4'; os.makedirs(os.path.dirname(out), exist_ok=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', f'{tmp}/%04d.jpg',
                    '-f', 'lavfi', '-t', str(DUR), '-i', 'anullsrc=r=48000:cl=stereo',
                    '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20',
                    '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '128k', '-shortest', '-movflags', '+faststart', out], check=True)
    subprocess.run(['rm', '-rf', tmp])
    # poster frame for review
    Image.open  # noqa
    return out, k, lines, small

if __name__ == '__main__':
    which = sys.argv[1:]  # e.g. 1 2 3 (days)
    man = []
    for day in [int(x) for x in which]:
        for n in (1, 2, 3):
            out, k, lines, small = render(day, n)
            man.append({'day': day, 'n': n, 'file': out.split('nc-alice/')[1], 'text': ' '.join(lines) + ' / ' + small, 'source': k})
            print(out, flush=True)
    mp = OUTD + '/manifest.json'
    old = json.load(open(mp)) if os.path.exists(mp) else []
    old = [m for m in old if m['day'] not in [int(x) for x in which]] + man
    json.dump(sorted(old, key=lambda m: (m['day'], m['n'])), open(mp, 'w'), indent=1, ensure_ascii=False)
