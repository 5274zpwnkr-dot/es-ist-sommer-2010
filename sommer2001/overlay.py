"""Title, specification panels and one-word captions, clear of TikTok's buttons."""
from bisect import bisect_right
from functools import lru_cache
import json
import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

from direction import at
from timeline import Cues

GOLD = '#FFD43B'
INK = '#0C0D10'
# The picture always follows the German cues; captions follow whichever voice is heard.
czech = os.getenv('FILM_LANGUAGE') == 'cs'
captions = Cues(json.load(open('captions.json'))) if czech else at
bright = {'DÍTĚ', '2001', '280', 'FERRARI', 'VEYRON', '1001', 'PASSAT', 'BABY'}


@lru_cache(None)
def text(value, size, color, scale, stretch=1.14):
    """Wide block lettering with a hard offset shadow, as in the reference."""
    big = size*scale*2
    font = ImageFont.truetype('title.woff', big)
    l, t, r, b = font.getbbox(value)
    pad = big//4
    im = Image.new('RGBA', (r-l+2*pad, int(big*1.5)))
    pen = ImageDraw.Draw(im)
    drop = max(2, big//13)
    for k in range(drop, 0, -1):
        pen.text((pad-l+k, pad//2+k), value, font=font, fill='#0F1A2B')
    pen.text((pad-l, pad//2), value, font=font, fill=color)
    return im.resize((int(im.width*stretch/2), im.height//2), Image.Resampling.LANCZOS), pad*stretch/2


@lru_cache(None)
def pill(value, scale):
    gold = value in bright
    size = 33*scale*2
    font = ImageFont.truetype('caption-cs.ttf' if czech else 'caption.woff', size)
    l, _, r, _ = font.getbbox(value)
    width, height = r-l+size, int(size*1.36)
    im = Image.new('RGBA', (width+40, height+40))
    pen = ImageDraw.Draw(im)
    pen.rounded_rectangle((20, 20, 20+width, 20+height), size//3.4, fill=GOLD if gold else INK)
    pen.text((20+width/2, 20+height/2+size*.36), value, font=font, fill=INK if gold else 'white', anchor='ms')
    im = im.resize((im.width//2, im.height//2), Image.Resampling.LANCZOS)
    shade = Image.new('RGBA', im.size, INK)
    shade.putalpha(im.getchannel('A').filter(ImageFilter.GaussianBlur(3*scale)).point(lambda a: a*.55))
    shade.alpha_composite(im)
    return shade


# from, until, rows of (appears, label, value)
panels = [
    (at('Ferrari')-.2, at('V8')-.1, [(at('Ferrari')-.2, 'FERRARI', '360 MODENA')]),
    (at('V8')-.1, at('400')-.1, [(at('V8'), 'MOTOR', 'V8'), (at('3,6'), 'HUBRAUM', '3.586 cm³')]),
    (at('400')-.1, at('In')-.1, [(at('400'), 'LEISTUNG', '400 PS'), (at('373'), 'DREHMOMENT', '373 Nm')]),
    (at('In')-.1, at('Plötzlich')-.75, [(at('4,5'), '0–100 KM/H', '4,5 s'), (at('280'), 'TOPSPEED', '295 km/h')]),
    (at('Ein')-.2, at('W16')-.1, [(at('Bugatti')-.1, 'BUGATTI', 'VEYRON 16.4')]),
    (at('W16')-.1, at('1001')-.1, [(at('W16'), 'MOTOR', 'W16'), (at('8'), 'HUBRAUM', '7.993 cm³'),
                                  (at('vier'), 'AUFLADUNG', '4 TURBOS')]),
    (at('1001')-.1, at('In', 1)-.1, [(at('1001'), 'LEISTUNG', '1.001 PS'), (at('1250'), 'DREHMOMENT', '1.250 Nm')]),
    (at('In', 1)-.1, at('Du', 3)-.2, [(at('2,5'), '0–100 KM/H', '2,5 s'), (at('100', 1), 'TOPSPEED', '407 km/h')]),
    (at('Volkswagen')-.2, at('1,9')-.1, [(at('Volkswagen')-.1, 'VOLKSWAGEN', 'PASSAT VARIANT')]),
    (at('1,9')-.1, at('130')-.1, [(at('1,9'), 'HUBRAUM', '1.896 cm³'), (at('Diesel'), 'MOTOR', 'R4 TDI')]),
    (at('130')-.1, at('Baby')-.45, [(at('130'), 'LEISTUNG', '130 PS'), (at('PS', 2)+.1, '0–100 KM/H', '10,2 s')]),
    (at('Die')-.35, at('Für')-.3, [(at('Die')-.2, 'TOPSPEED', '201 km/h')]),
]


def overlay(frame, t):
    scale = frame.width//540

    def row(since, y, label, value, size):
        f = min(1, (t-since)*5)
        if f <= 0:
            return
        shift = -84*(1-f)**3
        for words, s, color, dy in ((label, 19, GOLD, 0), (value, size, 'white', 25)):
            im, pad = text(words, s, color, scale)
            if f < 1:
                im = im.copy()
                im.putalpha(im.getchannel('A').point(lambda a: a*f))
            frame.paste(im, (int((20+shift)*scale-pad), int((y+dy)*scale)), im)

    if t < at('Du')-.12:
        row(-.12, 108, 'DEUTSCHLAND', 'SOMMER 2001', 43)
    for first, end, rows in panels:
        if first <= t < end:
            for j, (since, label, value) in enumerate(rows):
                row(since, 108+j*84, label, value, 38 if len(value) < 12 else 32)
    i = bisect_right(captions.starts, t+.05)-1
    if i >= 0 and t < captions.starts[i]+1.25:
        im = pill(captions.words[i].upper(), scale)
        frame.paste(im, ((frame.width-im.width)//2, int(.65*frame.height)-im.height//2), im)
