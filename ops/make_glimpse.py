"""TERMINUS type A glimpse pieces: rapid cuts from the fight and the final sequence, synced to the music,
modern cut transitions (zoom punch, whip blur, RGB split, flash, violet negative), beam logo end title.
Run from S01E01: python3 _agent/ig_campaign/_work/lib/make_glimpse.py NAME"""
import os, sys, subprocess, shutil, random, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tfx import *
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageOps, ImageEnhance
import numpy as np

EP = 'out/TERMINUS-1.8.mp4'
MUSIC = 'MUSIC/Event Horizon Aria - SCIFI - chase.wav'
OUTD = '_agent/ig_campaign/ab'
TMP = '/tmp/glimpse'
FPS = 24
BEAT = 60 / 139

# clip = (episode time, length in beats, transition in)
PIECES = {
 'A4_HE_WAS_NEVER_GOING_TO_STAY': dict(music_from=131.0, hook=['HE WAS NEVER', 'GOING TO STAY.'], end_line='EPISODE 1 · COMING SOON', clips=[
     (430.6, 2, 'flash'), (433.2, 1, 'whip'), (434.2, 1, 'zoom'), (436.1, 2, 'rgb'), (441.0, 1, 'neg'), (444.2, 2, 'whip'),
     (446.0, 1, 'zoom'), (448.1, 1, 'rgb'), (450.0, 1, 'whip'), (451.1, 1, 'zoom'), (452.2, 1, 'flash'), (453.2, 1, 'rgb'),
     (454.1, 2, 'whip'), (455.1, 3, 'zoom')]),
 'A5_THE_SKY_TURNS_VIOLET': dict(music_from=200.6, hook=['ONE MORNING,', 'THE SKY', 'TURNED VIOLET.'], end_line='EPISODE 1 · COMING SOON', clips=[
     (553.4, 2, 'flash'), (560.0, 1, 'whip'), (562.2, 1, 'zoom'), (569.2, 1, 'rgb'), (577.3, 1, 'whip'), (592.4, 2, 'neg'),
     (623.1, 2, 'zoom'), (628.2, 1, 'rgb'), (631.1, 1, 'flash'), (634.1, 1, 'whip'), (635.1, 1, 'rgb'), (643.0, 2, 'neg'),
     (644.2, 3, 'zoom')]),
}
BURSTS = {  # short 1.3 s bursts to drop at the end of some stories
 'GLIMPSE_FIGHT': [(436.1, 'rgb'), (446.0, 'zoom'), (451.1, 'whip'), (455.1, 'flash')],
 'GLIMPSE_VIOLET': [(592.4, 'neg'), (623.1, 'zoom'), (631.1, 'rgb'), (643.0, 'flash')],
 'GLIMPSE_MIX': [(430.6, 'flash'), (444.2, 'whip'), (553.4, 'zoom'), (628.2, 'rgb')],
}

def onset(start):
    """first strong hit after `start` in the music (10 ms resolution)"""
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(start), '-t', '6', '-i', MUSIC, '-ac', '1', '-ar', '8000', '-f', 's16le', '-'],
                         capture_output=True).stdout
    a = np.frombuffer(raw, dtype=np.int16).astype(float); w = 80
    e = np.array([np.sqrt((a[i:i + w] ** 2).mean()) for i in range(0, len(a) - w, w)])
    thr = e.max() * 0.6; idx = int(np.argmax(e > thr))
    return start + idx * 0.01

def grab(t, n, tmp):
    """n frames from the episode at t, laid out as a centered square band over its own blur (faces never cut)"""
    os.makedirs(tmp, exist_ok=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t), '-i', EP, '-frames:v', str(n), '-vf', f'fps={FPS}', f'{tmp}/%04d.png'], check=True)
    out = []
    for i in range(1, n + 1):
        f = Image.open(f'{tmp}/{i:04d}.png').convert('RGB')
        bg = cover(f, 270, 480).filter(ImageFilter.GaussianBlur(6)).resize((W, H), Image.BILINEAR)
        bg = ImageEnhance.Brightness(bg).enhance(0.55)
        sq = f.crop((420, 0, 1500, 1080))
        bg.paste(sq, (0, 420)); out.append(bg)
    shutil.rmtree(tmp, ignore_errors=True)
    return out

def zoom(im, s):
    if abs(s - 1) < 0.005: return im
    w, h = int(W * s), int(H * s); z = im.resize((w, h), Image.BILINEAR)
    x, y = (w - W) // 2, (h - H) // 2; return z.crop((x, y, x + W, y + H))

def rgb_split(im, off):
    r, g, b = im.split(); return Image.merge('RGB', (ImageChops.offset(r, -off, 0), g, ImageChops.offset(b, off, 0)))

def whip(im, amount):
    k = int(amount)
    if k < 2: return im
    sm = im.resize((W // 4, H // 4), Image.BILINEAR)
    arr = np.asarray(sm).astype(np.float32); acc = np.zeros_like(arr)
    for i in range(k): acc += np.roll(arr, i - k // 2, axis=1)
    return Image.fromarray((acc / k).astype(np.uint8)).resize((W, H), Image.BILINEAR)

def violet_neg(im):
    n = ImageOps.invert(im); r, g, b = n.split()
    return Image.merge('RGB', (r.point(lambda v: int(v * 0.8)), g.point(lambda v: int(v * 0.35)), b))

def apply_in(frames, kind):
    out = []
    for i, f in enumerate(frames):
        if kind == 'zoom' and i < 5: f = zoom(f, 1 + 0.22 * (1 - ease_out(i / 5)))
        if kind == 'flash' and i < 3: f = Image.blend(f, Image.new('RGB', (W, H), (235, 240, 255)), 0.85 - i * 0.3)
        if kind == 'whip' and i < 3: f = whip(f, 24 - i * 9)
        if kind == 'rgb' and i < 4: f = rgb_split(f, 22 - i * 6)
        if kind == 'neg' and i < 2: f = violet_neg(f)
        out.append(f)
    if len(out) > 3: out[-1] = whip(out[-1], 10)  # outgoing motion smear on the last frame of every cut
    return out

def beam_logo_end(bg, n_frames, line):
    """type A end title: violet beam descends, flash, logo white-hot then cools to ice. No plate."""
    L = logo_img(680); lx, ly = (W - 680) // 2, 760; frames = []
    base = Image.alpha_composite(bg.convert('RGBA'), Image.new('RGBA', (W, H), (0, 0, 0, 170)))
    for i in range(n_frames):
        t = i / FPS; im = base.copy()
        reach = ease_out(t / 0.35)  # beam head position
        beam_a = 1.0 if t < 0.6 else max(0.0, 1 - (t - 0.6) / 0.8)
        if beam_a > 0:
            m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m)
            yend = max(2, int(-50 + (ly + L.height // 2 + 50) * reach))
            d.rectangle([W // 2 - 14, 0, W // 2 + 14, yend], fill=255)
            soft = m.filter(ImageFilter.GaussianBlur(22)).point(lambda v: int(v * 0.8 * beam_a))
            core = m.filter(ImageFilter.GaussianBlur(3)).point(lambda v: int(v * beam_a))
            im = Image.alpha_composite(im, Image.merge('RGBA', (Image.new('L', (W, H), 170), Image.new('L', (W, H), 90), Image.new('L', (W, H), 255), soft)))
            im = Image.alpha_composite(im, Image.merge('RGBA', (Image.new('L', (W, H), 235), Image.new('L', (W, H), 220), Image.new('L', (W, H), 255), core)))
        if t >= 0.35:
            heat = max(0.0, 1 - (t - 0.35) / 1.2)  # 1 = white-hot violet, 0 = cooled ice
            lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); lay.alpha_composite(L, (lx, ly))
            col = (int(180 + 60 * (1 - heat)), int(120 + 125 * (1 - heat)), 255)
            im = glow(im, lay, r=int(18 + 30 * heat), s=0.55 + 1.2 * heat, col=col)
            if t < 0.48: im = Image.alpha_composite(im, Image.new('RGBA', (W, H), (230, 220, 255, int(200 * (1 - (t - 0.35) / 0.13)))))
        if t > 0.9 and line:
            im = spaced_small(im, line, ly + L.height + 60, 40, alpha=int(255 * ease_out((t - 0.9) / 0.5)))
        if t > 1.3:
            im = spaced_small(im, 'FOLLOW @TERMINUS.NC', ly + L.height + 120, 36, (235, 243, 255), alpha=int(255 * ease_out((t - 1.3) / 0.4)))
        frames.append(im.convert('RGB'))
    return frames

def title_over(frames, lines, start_frame, dur_frames, eff='punch'):
    f = F(HEADF, 92); d = ImageDraw.Draw(Image.new('L', (1, 1)))
    while max(text_width(d, l, f, 18) for l in lines) > 860: f = F(HEADF, f.size - 4)
    y0 = 1500 - f.size * 1.06 * len(lines)
    for i in range(start_frame, min(len(frames), start_frame + dur_frames)):
        t = (i - start_frame) / FPS; im = frames[i].convert('RGBA')
        if eff == 'punch':
            lay, shake, flash = title_punch(t, lines, f, 18, y0)
        else:
            lay = title_glitch(t, lines, f, 18, y0, 4); shake = flash = 0
        if lay is not None:
            fade = 1.0 if i < start_frame + dur_frames - 5 else (start_frame + dur_frames - i) / 5
            if fade < 1: lay.putalpha(lay.split()[3].point(lambda v: int(v * fade)))
            im = glow(im, lay, s=0.6)
        frames[i] = im.convert('RGB')
    return frames

def encode(frames, audio_from, out, music_dur):
    tmp = f'{TMP}/enc'; shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
    for i, f in enumerate(frames): f.save(f'{tmp}/{i:05d}.jpg', quality=92)
    dur = len(frames) / FPS
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', f'{tmp}/%05d.jpg',
                    '-ss', str(audio_from), '-t', str(dur), '-i', MUSIC,
                    '-filter_complex', f'[1:a]afade=t=in:st=0:d=0.05,afade=t=out:st={dur - 0.8}:d=0.8[a]',
                    '-map', '0:v', '-map', '[a]', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p',
                    '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-movflags', '+faststart', out], check=True)
    shutil.rmtree(tmp, ignore_errors=True); print(out, os.path.getsize(out), f'{dur:.2f}s')

class Sink:
    def __init__(self, d): self.d = d; shutil.rmtree(d, ignore_errors=True); os.makedirs(d); self.n = 0; self.last = None
    def add(self, frames):
        for f in frames: f.save(f'{self.d}/{self.n:05d}.jpg', quality=92); self.n += 1; self.last = f

def encode_dir(d, n, audio_from, out):
    dur = n / FPS
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', f'{d}/%05d.jpg',
                    '-ss', str(audio_from), '-t', str(dur), '-i', MUSIC,
                    '-filter_complex', f'[1:a]afade=t=in:st=0:d=0.05,afade=t=out:st={dur - 0.8}:d=0.8[a]',
                    '-map', '0:v', '-map', '[a]', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p',
                    '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-movflags', '+faststart', out], check=True)
    shutil.rmtree(d, ignore_errors=True); print(out, os.path.getsize(out), f'{dur:.2f}s')

def build_piece(name):
    P = PIECES[name]; shutil.rmtree(TMP, ignore_errors=True); os.makedirs(TMP)
    sink = Sink(f'{TMP}/enc')
    hit = onset(P['music_from'])
    lead = 1.6  # seconds of hook before the drop
    audio_from = hit - lead
    t0, _, _ = P['clips'][0]
    hook = grab(t0 - 1.0, int(lead * FPS), f'{TMP}/hook')
    hook = [zoom(f, 1.0 + 0.04 * i / len(hook)) for i, f in enumerate(hook)]
    hook = title_over(hook, P['hook'], 2, len(hook) - 2, 'glitch')
    sink.add(hook); acc = sink.n / FPS
    for k, (t, beats, kind) in enumerate(P['clips']):
        target = lead + sum(b for _, b, _ in P['clips'][:k + 1]) * BEAT
        n = max(3, int(round((target - acc) * FPS)))
        sink.add(apply_in(grab(t, n, f'{TMP}/c{k}'), kind)); acc += n / FPS
    end_bg = sink.last.filter(ImageFilter.GaussianBlur(18))
    sink.add(beam_logo_end(end_bg, int(3.2 * FPS), P['end_line']))
    os.makedirs(OUTD, exist_ok=True)
    encode_dir(sink.d, sink.n, audio_from, f'{OUTD}/TERMINUS_{name}_9x16_v01.mp4')

def build_burst(name):
    shutil.rmtree(TMP, ignore_errors=True); os.makedirs(TMP); frames = []
    for k, (t, kind) in enumerate(BURSTS[name]):
        frames += apply_in(grab(t, 8, f'{TMP}/b{k}'), kind)
    os.makedirs(OUTD + '/bursts', exist_ok=True)
    tmp = f'{TMP}/enc'; os.makedirs(tmp)
    for i, f in enumerate(frames): f.save(f'{tmp}/{i:05d}.jpg', quality=92)
    out = f'{OUTD}/bursts/{name}.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', f'{tmp}/%05d.jpg', '-c:v', 'libx264', '-preset', 'veryfast',
                    '-crf', '18', '-pix_fmt', 'yuv420p', out], check=True)
    print(out, len(frames) / FPS)

if __name__ == '__main__':
    for n in sys.argv[1:]:
        (build_piece if n in PIECES else build_burst)(n)
