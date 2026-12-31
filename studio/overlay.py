"""Title, specification panels and one-word captions, clear of TikTok's buttons."""
from bisect import bisect_right
from functools import lru_cache

from PIL import Image, ImageDraw, ImageFilter, ImageFont

from direction import at, timing
from episode import show
from timeline import length

GOLD = '#FFD43B'
INK = '#0C0D10'
captions, starts = zip(*timing['words'])
bright = show.bright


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
    font = ImageFont.truetype('caption.woff', size)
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


# A panel stays until the next one, or until the picture moves on.
order = list(show.panels)
until = {'hero.sprint': at('sudden')-.75, 'rival.sprint': at('yield')-.2, 'winner.power': at('gag')-.35,
         'gag2': at('lane')-.35, 'lane': at('forever')-.3, **getattr(show, 'until', lambda at: {})(at)}
panels = []
for key, after in zip(order, order[1:]+[None]):
    rows = [(at(cue)-(.1 if j == 0 else 0), label, value) for j, (cue, label, value) in enumerate(show.panels[key])]
    panels.append((min(rows[0][0], at(key)-.1), until.get(key) or (at(after)-.1 if after else length), rows))


@lru_cache(None)
def limit(size):
    """The speed limit as a big round sign."""
    im = Image.new('RGBA', (1040, 1040))
    pen = ImageDraw.Draw(im)
    pen.ellipse((20, 20, 1020, 1020), fill='#F4F5F2')
    pen.ellipse((38, 38, 1002, 1002), fill='#C8102E')
    pen.ellipse((160, 160, 880, 880), fill='#F4F5F2')
    pen.text((520, 640), show.limit, font=ImageFont.truetype('caption.woff', 350), fill='#111216', anchor='ms')
    return im.resize((size, size), Image.Resampling.LANCZOS)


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

    title = at('year')-.15 if hasattr(show, 'opening') else -.12
    if t < title:
        row(-.12, 108, *show.teaser, 32)
    elif t < at('road')-.12:
        row(title, 108, 'DEUTSCHLAND', 'SOMMER '+show.year, 43)
    for first, end, rows in panels:
        if first <= t < end:
            for j, (since, label, value) in enumerate(rows):
                row(since, 108+j*84, label, value, 38 if len(value) < 12 else 32)
    if hasattr(show, 'limit') and t >= at('limit')-.05:
        f = min(1, (t-at('limit')+.05)*4)
        im = limit(int(190*scale*(1+.5*(1-f)**2)))
        frame.paste(im, (int(.72*frame.width)-im.width//2, int(.19*frame.height)-im.height//2), im if f == 1 else
                    im.getchannel('A').point(lambda a: a*f))
    i = bisect_right(starts, t+.05)-1
    if i >= 0 and t < starts[i]+1.25:
        im = pill(captions[i].upper(), scale)
        frame.paste(im, ((frame.width-im.width)//2, int(.65*frame.height)-im.height//2), im)
