from bisect import bisect_right
from functools import lru_cache
import json
from PIL import Image, ImageDraw, ImageFont, ImageFilter

words, starts = zip(*json.load(open('timing.json'))['words'])
gold = '#FFD43B'


def cue(word):
    return starts[words.index(word)]


@lru_cache(None)
def label(text, size, color, stretch=1.12, pill=False, scale=1):
    font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',size*3)
    l,t,r,b = font.getbbox(text)
    im = Image.new('RGBA',(r-l+96,b-t+96))
    draw = ImageDraw.Draw(im)
    if pill:
        draw.rounded_rectangle((4,12,im.width-5,im.height-13),22,fill=gold if color=='black' else '#0C0D10')
    draw.text((48-l,48-t),text,font=font,fill=color,stroke_width=2 if not pill else 1)
    im = im.resize((int(im.width*stretch*scale/3),im.height*scale//3),Image.Resampling.LANCZOS)
    shadow = Image.new('RGBA',im.size,(0,0,0,0))
    shadow.putalpha(im.getchannel('A').filter(ImageFilter.GaussianBlur(2*scale)))
    shadow.alpha_composite(im,(0,-3*scale))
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


def final_overlay(frame,t):
    scale = frame.width//540

    def paste(im,x,y,alpha=1.):
        if alpha<1:
            im = im.copy()
            im.putalpha(im.getchannel('A').point(lambda a:a*alpha))
        frame.paste(im,(int(x*scale),int(y*scale)),im)

    def spec(at,y,title,value,size):
        f = min(1,max(0,(t-at)*5))
        if f<=0:
            return
        x = 6-84*(1-f)**3
        paste(label(title,18,gold,scale=scale),x,y,f)
        paste(label(value,size,'white',scale=scale),x,y+30,f)

    idx = max(0,bisect_right(starts,t)-1)
    if t<2:
        spec(-.12,87,'DEUTSCHLAND','SOMMER 2014',43)
    else:
        for first,end,rows in panels:
            if first<=idx<end:
                for j,(i,title,value) in enumerate(rows):
                    spec(starts[i],87+j*79,title,value,33 if len(value)<14 else 27)
    if t<starts[0]-.06:
        return
    word = words[idx].upper()
    pill = label(word,30,'black' if word in ('2014','RS4','PORSCHE','318') else 'white',1,True,scale)
    frame.paste(pill,((frame.width-pill.width)//2,int(.65*frame.height)-pill.height//2),pill)


panels = [
    (13,19,[(13,'VOLKSWAGEN','GOLF VII GTI'),(16,'HUBRAUM','1.984 cm³'),(18,'MOTOR','R4 TURBO')]),
    (19,24,[(19,'LEISTUNG','220 PS'),(21,'DREHMOMENT','350 Nm')]),
    (24,31,[(24,'0–100 KM/H','6,5 s'),(27,'TOPSPEED','246 km/h')]),
    (40,45,[(40,'AUDI','RS4 B8 AVANT'),(42,'MOTOR','V8 SAUGMOTOR'),(43,'HUBRAUM','4.163 cm³')]),
    (45,49,[(45,'LEISTUNG','450 PS'),(47,'DREHMOMENT','430 Nm')]),
    (49,54,[(49,'AUFLADUNG','SAUGMOTOR'),(50,'TURBOLADER','0')]),
    (54,61,[(54,'0–100 KM/H','4,7 s'),(57,'TOPSPEED','250 km/h')]),
    (69,77,[(69,'PORSCHE · 991','911 TURBO S'),(73,'HUBRAUM','3.800 cm³'),(75,'MOTOR','B6 BITURBO')]),
    (77,82,[(77,'LEISTUNG','560 PS'),(79,'DREHMOMENT','700 Nm')]),
    (82,90,[(82,'0–100 KM/H','3,1 s'),(85,'GETRIEBE','7-GANG PDK')]),
    (90,96,[(90,'TOPSPEED','318 km/h')])
]
