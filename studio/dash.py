"""What lies over the pictures of Papa Karl's films: speedometer, captions, panels, the mirror's frame, and the encoder."""
from bisect import bisect_right
from functools import lru_cache
import json
import subprocess as sp

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import scene as s
from episode import show
from lettering import GOLD, pill, text
from timeline import length

rate, seconds = 30, length/10
captions, starts = zip(*json.load(open('timing.json'))['words'])


@lru_cache(None)
def frame_of_mirror(wide, high):
    """The housing of the rear-view mirror: outer mask and glass mask."""
    big = 3
    out = []
    for inset, radius in ((0, .34), (11*s.scale, .30)):
        im = Image.new('L', (wide*big, high*big))
        ImageDraw.Draw(im).rounded_rectangle((inset*big, inset*big, (wide-inset)*big-1, (high-inset)*big-1), high*big*radius, fill=255)
        out.append(im.resize((wide, high), Image.Resampling.LANCZOS))
    return out


@lru_cache(None)
def dial():
    """An Octavia speedometer. It ends at 240."""
    big = 3*s.scale
    size = 236
    im = Image.new('RGBA', (size*big, size*big))
    pen = ImageDraw.Draw(im)
    c = size/2*big
    ring = lambda r, **how: pen.ellipse((c-r*big, c-r*big, c+r*big, c+r*big), **how)  # noqa: E731
    ring(116, fill=(190, 195, 204, 255))
    ring(111, fill=(13, 15, 19, 246))
    font = ImageFont.truetype('caption.woff', int(15*big))
    for v in range(0, 241, 10):
        a = np.deg2rad(v-120)
        r0, heavy = (91, 3.4) if v % 20 == 0 else (98, 1.8)
        pen.line([(c+np.sin(a)*r*big, c-np.cos(a)*r*big) for r in (r0, 107)], fill='white' if v < 200 else '#FF4B3E', width=int(heavy*big))
        if v % 40 == 0:
            pen.text((c+np.sin(a)*75*big, c-np.cos(a)*75*big), str(v), font=font, fill='white' if v < 200 else '#FF4B3E', anchor='mm')
    return im.resize((size*s.scale, size*s.scale), Image.Resampling.LANCZOS)


def speedometer(frame, t, v, begin, marks):
    """The dial, its needle and the live number, which jumps a little at every mark."""
    shown = int(round(v+(.0 if v < 20 else .6*np.sin(t*9))))
    f = min((t-begin)*4, 1)
    size, big = 236*s.scale, 2
    face = dial().copy()
    layer = Image.new('RGBA', (size*big, size*big))
    pen = ImageDraw.Draw(layer)
    c, u = size*big/2, s.scale*big
    a = np.deg2rad(v-120+(1.5*np.sin(t*37) if v > 200 else 0))
    tip, side = np.array([np.sin(a), -np.cos(a)]), np.array([np.cos(a), np.sin(a)])
    pen.polygon([tuple(c+p) for p in (tip*101*u, side*4.2*u-tip*20*u, -side*4.2*u-tip*20*u)], fill='#FF3B2E')
    pen.ellipse((c-13*u, c-13*u, c+13*u, c+13*u), fill='#2B2F37')
    face.alpha_composite(layer.resize((size, size), Image.Resampling.LANCZOS))
    x, y = (frame.width-size)//2, int((84-200*(1-f)**3)*s.scale)
    frame.paste(face, (x, y), face)
    pulse = max(0., 1-abs(t-max([m for m in marks if m <= t+.05] or [0]))*3)
    number = digits(str(shown), v >= 250)
    grow = 1+.22*pulse
    if grow > 1.01:
        number = number.resize((int(number.width*grow), int(number.height*grow)), Image.Resampling.BILINEAR)
    frame.paste(number, ((frame.width-number.width)//2, y+size+int(30*s.scale)-number.height//2), number)


@lru_cache(None)
def digits(value, hot):
    """The live number in a plate below the dial."""
    k = s.scale*2
    im = Image.new('RGBA', (190*k, 62*k))
    pen = ImageDraw.Draw(im)
    pen.rounded_rectangle((0, 0, 190*k-1, 62*k-1), 16*k, fill=(13, 15, 19, 246), outline=(190, 195, 204, 255), width=3*k)
    pen.text((118*k, 48*k), value, font=ImageFont.truetype('caption.woff', 48*k), fill='#FF4B3E' if hot else 'white', anchor='rs')
    pen.text((124*k, 48*k), 'km/h', font=ImageFont.truetype('caption.woff', 20*k), fill=GOLD, anchor='ls')
    return im.resize((190*s.scale, 62*s.scale), Image.Resampling.LANCZOS)


def row(frame, t, since, y, label, value, size):
    """A label and its value, sliding in on the left."""
    f = min(1, (t-since)*5)
    for words, wide, color, dy in ((label, 19, GOLD, 0), (value, size, 'white', 25)):
        im, pad = text(words, wide, color, s.scale)
        if f < 1:
            im = im.copy()
            im.putalpha(im.getchannel('A').point(lambda a: a*max(f, 0)))
        frame.paste(im, (int((20-84*(1-f)**3)*s.scale-pad), int((y+dy)*s.scale)), im)


def asking(frame, t, ask):
    """The closing question."""
    if t >= ask:
        for k, (words, size, color) in enumerate(zip(show.question, (38, 20), ('white', GOLD))):
            f = min(1, (t-ask-.12*k)*5)
            if f > 0:
                im, _ = text(words, size, color, s.scale)
                im = im.resize((int(im.width*(1.25-.25*f)), int(im.height*(1.25-.25*f))))
                frame.paste(im, ((frame.width-im.width)//2, int((98+k*60)*s.scale)), im if f == 1 else im.getchannel('A').point(lambda a: a*f))


def caption(frame, t):
    i = bisect_right(starts, t+.05)-1
    if i >= 0 and t < starts[i]+1.25:
        im = pill(captions[i].upper(), s.scale)
        frame.paste(im, ((frame.width-im.width)//2, int(.70*frame.height)-im.height//2), im)


def encode(frame, part):
    out = sp.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{s.w}x{s.h}',
                    '-r', str(rate), '-i', '-', '-an', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '15',
                    '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
                    '-vf', 'scale=out_color_matrix=bt709', f'film{part}.mp4'], stdin=sp.PIPE)
    for i in range(round(part*seconds*rate), round((part+1)*seconds*rate)):
        out.stdin.write(frame(i/rate).tobytes())
        if i % rate == 0:
            print(i//rate, flush=True)
    out.stdin.close()
    if out.wait():
        raise RuntimeError('Encoding failed')
