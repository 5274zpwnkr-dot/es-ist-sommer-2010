"""Cut the filmed versions of the game together, with captions and a day counter."""
from bisect import bisect_right
from functools import lru_cache
import json
from pathlib import Path
import subprocess as sp
import sys

from PIL import Image, ImageDraw, ImageFont

from episode import show
from lettering import GOLD, INK, pill, text
from timeline import length

words, cues = (json.load(open('timing.json'))[k] for k in ('words', 'cues'))
captions, starts = zip(*words)
cuts = show.shots(cues.__getitem__)
films = [sorted(Path('shots').glob(f'{i}-*.jpg')) for i in range(len(cuts))]


@lru_cache(None)
def plate(day, label):
    big = 2
    im = Image.new('RGBA', (430*big, 190*big))
    pen = ImageDraw.Draw(im)
    number, small = (ImageFont.truetype('caption.woff', size*big) for size in (76, 30))
    wide = pen.textlength(f'TAG {day}', font=number)
    pen.rounded_rectangle((0, 0, wide+52*big, 104*big), 22*big, fill=(12, 13, 16, 235))
    pen.text((26*big, 79*big), 'TAG', font=number, fill='white', anchor='ls')
    pen.text((26*big+pen.textlength('TAG ', font=number), 79*big), str(day), font=number, fill=GOLD, anchor='ls')
    pen.rounded_rectangle((0, 112*big, pen.textlength(label, font=small)+36*big, 158*big), 12*big, fill=GOLD)
    pen.text((18*big, 146*big), label, font=small, fill=INK, anchor='ls')
    return im.resize((430, 190), Image.Resampling.LANCZOS)


def frame(i):
    t = i/30
    shot = bisect_right(cuts, t+1e-6)-1
    film = films[shot]
    at = round((t-cuts[shot])*30)
    assert at < len(film)+3, (shot, at, len(film))
    image = Image.open(film[min(at, len(film)-1)]).convert('RGB')
    assert image.size == (1080, 1920)
    ask = cues['rein']-.25
    if t < ask:
        stage = max(k for k in show.days if k <= shot)
        day, label = show.days[stage]
        before = show.days[max([k for k in show.days if k < stage], default=stage)][0]
        since = t-cuts[stage]
        shown = before+round((day-before)*min(since/.45, 1))       # the days tick by
        sign = plate(shown, label)
        image.paste(sign, (44, 212), sign)
    for k, (line, size, color) in enumerate(zip(show.question, (38, 20), ('white', GOLD))):
        f = min(1, (t-ask-.12*k)*5)
        if f > 0:
            im, _ = text(line, size, color, 2)
            im = im.resize((int(im.width*(1.25-.25*f)), int(im.height*(1.25-.25*f))))
            image.paste(im, ((1080-im.width)//2, 236+k*116), im if f == 1 else im.getchannel('A').point(lambda a: a*f))
    w = bisect_right(starts, t+.05)-1
    if w >= 0 and t < starts[w]+1.1:
        im = pill(captions[w].upper(), 2)
        image.paste(im, ((1080-im.width)//2, 1344-im.height//2), im)
    return image


if __name__ == '__main__':
    if sys.argv[1:]:
        for i in map(int, sys.argv[1:]):
            frame(i).resize((270, 480), Image.Resampling.LANCZOS).save(f'cut{i:04d}.jpg', quality=90)
    else:
        out = sp.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1080x1920', '-r', '30', '-i', '-', '-an',
                        '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709',
                        '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709', 'final.mp4'], stdin=sp.PIPE)
        for i in range(round(length*30)):
            out.stdin.write(frame(i).tobytes())
        out.stdin.close()
        assert out.wait() == 0
