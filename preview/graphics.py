from bisect import bisect_right
from functools import lru_cache
import json
from PIL import Image, ImageDraw, ImageFont, ImageFilter

words, starts = zip(*json.load(open('timing.json'))['words'])
gold = '#FFD43B'


def cue(word):
    return starts[words.index(word)]


@lru_cache(None)
def label(text, size, color, stretch=1.12, pill=False):
    font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',size*3)
    l,t,r,b = font.getbbox(text)
    im = Image.new('RGBA',(r-l+96,b-t+96))
    draw = ImageDraw.Draw(im)
    if pill:
        draw.rounded_rectangle((4,12,im.width-5,im.height-13),22,fill=gold if color=='black' else '#0C0D10')
    draw.text((48-l,48-t),text,font=font,fill=color,stroke_width=2 if not pill else 1)
    im = im.resize((int(im.width*stretch/3),im.height//3),Image.Resampling.LANCZOS)
    shadow = Image.new('RGBA',im.size,(0,0,0,0))
    shadow.putalpha(im.getchannel('A').filter(ImageFilter.GaussianBlur(2)))
    shadow.alpha_composite(im,(0,-3))
    return shadow


def overlay(frame,t):
    def spec(at,y,title,value,size):
        f = min(1,max(0,(t-at)*4.5))
        if f == 0:
            return
        for offset,im in [(0,label(title,18,gold)),(32,label(value,size,'white'))]:
            if f<1:
                im = im.copy()
                im.putalpha(im.getchannel('A').point(lambda a:a*f))
            frame.paste(im,(int(6-100*(1-f)**3),y+offset),im)
    if t<2:
        spec(-.15,87,'DEUTSCHLAND','SOMMER 2014',43)
    elif t>=cue('Golf')-.38:
        spec(cue('Golf')-.38,87,'VOLKSWAGEN','GOLF VII GTI',38)
        spec(cue('Zwei'),174,'MOTOR','1.984 cm³',33)
        spec(cue('Turbo'),248,'AUFLADUNG','R4 TURBO',30)
    idx = max(0,bisect_right(starts,t)-1)
    word = words[idx].upper()
    if t<starts[0]-.05:
        return
    pill = label(word,30,'black' if word in ('2014','RS4','PORSCHE','318') else 'white',1,True)
    frame.paste(pill,((540-pill.width)//2,624-pill.height//2),pill)
