"""Block lettering and one-word caption pills, shared by every film."""
from functools import lru_cache

from PIL import Image, ImageDraw, ImageFilter, ImageFont

from episode import show

GOLD = '#FFD43B'
INK = '#0C0D10'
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
