"""The roof box duel: `duel.py 3` encodes one tenth, `duel.py --proof` saves stills of every shot."""
from bisect import bisect_right
from functools import lru_cache
import json
import os
import sys

if '--proof' in sys.argv:
    os.environ['PROOF'] = '1'
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import scene as s
from dash import asking, caption, encode, frame_of_mirror, row, speedometer
from episode import show
from timeline import length

at = json.load(open('timing.json'))['cues'].__getitem__
shots = show.shots(at)
cuts = [r[0] for r in shots]+[length]
assert min(np.diff(cuts)) > .4, [(i, round(c, 2), round(d, 2)) for i, (c, d) in enumerate(zip(cuts, np.diff(cuts))) if d <= .4]
arrive, leave, rolls = show.arrive(at), show.leave(at), show.rolls(at)
readings, knocks = show.pace(at), show.knocks(at)
model = {name: 4+i for i, name in enumerate(show.props)}
FRONT = (0, 0, 0)
smooth = lambda x: (lambda q: q*q*(3-2*q))(min(max(x, 0.), 1.))  # noqa: E731


def reading(t):
    return float(np.interp(t, *zip(*readings)))


clock = np.arange(0, length+2, .01)
pulled = np.interp(clock, *zip(*readings))/3.6
covered = np.concatenate(([0], np.cumsum(np.minimum(pulled, 52+.30*(pulled-52))*.01)))
road = lambda t: float(np.interp(t, clock, covered[:-1]))  # noqa: E731


def porsche(t):
    """Where the Carrera GT is, seen from Papa Karl: beside him, behind him, far behind him."""
    beside = [(at('gt')-.2, 3.7, -7), (at('move')-1.2, 3.7, -5), (at('move')-.3, 3.7, .2), (at('darling'), 3.7, .6), (at('v200')-.5, 3.7, .9),
              (at('v200')+.5, 3.7, -2.6), (at('still'), 3.7, -4.6), (at('still')+.05, .15, -6.6), (at('dran')+.5, .15, -7.2), (at('v300')+.3, .25, -12),
              (at('sweat'), .25, -15), (at('v350')-.5, .25, -17), (at('v350')+.5, .25, -40), (at('third'), .25, -60), (leave, 0, -900)]
    return tuple(float(np.interp(t, [b[0] for b in beside], [b[i] for b in beside])) for i in (1, 2))


def launch(t):
    """Third gear: Papa Karl leaves everything behind, the camera included."""
    q = max(t-at('dritten')+.05, 0.)
    return 1.5*q*q*q+19*q*q


def traffic(t):
    travel, cars = road(t), []
    for j in range(5):
        y = (j*112+40+33*t-travel+140) % 560-140
        cars.append((7.4, y))
    for j in range(7):
        cars.append((-8-3.7*(j % 3), (j*71-travel-36*t+125) % 500-125))
    return cars


@lru_cache(None)
def blocked(section):
    out = set()
    for t in np.linspace(cuts[section], cuts[section+1]-.01, 14):
        eye = aim(section, t)[0]
        for i, (x, y) in enumerate(traffic(t)):
            if eye[2] < 3 and abs(x-eye[0]) < 1.8 and abs(y-eye[1]) < 5 or i < 5 and -12 < y < 14:
                out.add(i)
    return out


def aim(section, t):
    begin, scene, a, b, c, d, angle, samples = shots[section]
    f = (t-begin)/(cuts[section+1]-begin)
    mix = lambda p, q: np.array(p)*(1-f)+np.array(q)*f  # noqa: E731
    shake = .0008 if scene == 'station' else .0035*min(reading(t)/200, 2.)
    wobble = shake*np.array([np.sin(t*41), .3*np.sin(t*23), np.sin(t*53+1)])
    shift = np.array([*porsche(t), 0]) if scene == 'porsche' else 0
    return mix(a, b)+wobble+shift, mix(c, d)+.5*wobble+shift, angle, samples


def heads(t):
    for name, pose in zip(('oma', 'opa', 'son', 'daughter'), show.acting(at, t)):
        s.program[name].value = tuple(pose)
    s.program['chew'].value, s.program['mouth'].value = show.speaking(at, t)
    s.program['blink'].value = 0.


def rattle(t):
    """How far the roof box jumps, and how it twists."""
    lift = twist = 0.
    for moment, power in knocks:
        q = t-moment
        if 0 <= q < .5:
            lift += power*.13*abs(np.sin(q*24))*np.exp(-q*9)
            twist += power*.13*np.sin(q*38)*np.exp(-q*8)
    return lift, twist


def who(t):
    """Papa Karl and Mama, as this moment needs them."""
    if t >= leave:
        return ('karl-radio' if leave+1.4 <= t < at('question')-.5 else 'karl-drive'), 'mama'
    if t < at('kuchen')+.30:
        return 'karl-cake', 'mama'
    if at('shifts')-.3 <= t < at('third')-.05:
        return f"karl-shift{int(3.99*smooth((t-at('schaltet')-.12)/.16))}", 'mama-cake'
    return 'karl-drive', 'mama-cake'


def skoda(t, place, spin, crew):
    here = np.array(place, float)
    me = -1, s.paint['silver'], spin
    s.draw(s.cars[0], here, *me)
    lift, twist = rattle(t)
    s.draw(s.cars[model['roofbox']], here+[0, 0, lift], *me, twist)
    for name in crew:
        s.draw(s.cars[model[name]], here, *me)
    return here, *me


def begin(t, vp, eye, spots, travel, rest=0.):
    cars = np.full((16, 3), -900.)
    for i, (x, y) in enumerate(spots):
        cars[i, :2] = x, y
    s.program['rest'].value = rest
    s.program['alps'].value = 0.
    s.begin(cars, eye, vp, travel, t)


def highway(t, vp, eye, hidden=(), ahead=0., wet=False):
    travel = road(t)
    others = [(x, -900. if i in hidden else y) for i, (x, y) in enumerate(traffic(t))]
    px, py = porsche(t)
    begin(t, vp, eye, [(0, ahead), (px, py), *others], travel)
    me = skoda(t, (0, ahead, 0), travel/.31, who(t))
    rival = (px, py, 0), -1, s.paint['silver'], travel/.34
    near = abs(py-eye[1]) < 120
    if near:
        s.draw(s.cars[1], *rival)
        s.draw(s.cars[model['driver-wet' if wet else 'driver']], *rival)
    for i, (x, y) in enumerate(others):
        if -140 < y < 330:
            s.draw(s.far if abs(y-eye[1]) > 32 else s.cars[3], (x, y, 0), -1 if x > 0 else 1, s.traffic_paint[i % 6], t*100)

    block = round(road(cuts[bisect_right(cuts, t)-1])/540)*540
    s.draw(s.road, (0, block-travel, 0), 1)

    if near:
        s.pane(1, *rival)
    s.pane(0, *me)
    return s.finish()


KARL_AT, KARL_YAW = np.array([17.42, .2, 0]), -.72
DRIVER_AT, DRIVER_YAW = np.array([16.5, -1.4, 0]), 2.61


# Close-ups of Papa Karl are filmed from where the other man stands.
alone_with_karl = {bisect_right(cuts, at(k))-1 for k in ('tdi', 'rest')}


def coasting(t):
    """The Porsche rolls in on its last breath."""
    q = smooth((t-rolls)/1.0)
    return np.array([15.7, -15+8.4*(1-(1-min(max((t-rolls+.25)/1.25, 0), 1))**2), 0]) if t < at('what')-.3 else np.array([15.7, -6.6, 0]), q


def station(t, vp, eye):
    rival, _ = coasting(t)
    here = t >= rolls
    out = t >= at('what')-.3                         # he has got out
    begin(t, vp, eye, [(19.15, 0), *([rival[:2]] if here else [])], 0., 2.)
    s.draw(s.cars[model['gas']], (28, 0, 0), -1)
    me = skoda(t, (19.15, 0, 0), 0., ('mama',))
    s.draw(s.cars[model['karl-stand']], KARL_AT, 1, (1, 1, 1), 0., KARL_YAW)
    place = rival, -1, s.paint['silver'], rival[1]/.34
    if here:
        s.draw(s.cars[1], *place)
        talking = bisect_right(cuts, t+1e-6)-1 not in alone_with_karl
        if out and talking:
            s.draw(s.cars[model['driver-stand']], DRIVER_AT, 1, (1, 1, 1), 0., DRIVER_YAW)
        elif not out:
            s.draw(s.cars[model['driver-wet']], *place)
    s.draw(s.road, FRONT, 1)
    if here:
        s.pane(1, *place)
    s.pane(0, *me)
    return s.finish()


def puff(pixels, vp, point, size, cover, color):
    """One soft cloud of smoke, size in metres."""
    x, y, q = s.project(vp, point)
    if q < .6 or cover <= .004:
        return
    r = size/q*s.h*1.05
    reach = r*2.2
    l, u, r_, b = (int(np.clip(v, 0, m)) for v, m in ((x-reach, s.w), (y-reach, s.h), (x+reach, s.w), (y+reach, s.h)))
    if r_-l < 2 or b-u < 2:
        return
    dy, dx = np.ogrid[u:b, l:r_]
    a, c = (dx-x)/r, (dy-y)/r
    lump = 1+.22*np.sin(3.1*a+point[0]*9+point[1])*np.cos(2.7*c+point[2]*7)
    veil = (cover*np.exp(-(a*a+c*c)*lump*1.5)).clip(0, .96)[:, :, None]
    pixels[u:b, l:r_] += veil*(np.array(color)-pixels[u:b, l:r_])


def steam(pixels, vp, t, source):
    """White clouds from the Porsche's engine lid."""
    for k in range(int((t-rolls)/.07), -1, -1):
        age = t-rolls-k*.07
        if age < 1.9:
            rng = np.random.default_rng(k)
            drift = rng.normal(0, .22, 2)
            puff(pixels, vp, source+[.35*rng.uniform(-1, 1)+drift[0]*age+.25*age, drift[1]*age, .95+1.15*age], .16+.42*age, (.50 if t < at('what')-.3 else .26)*min(age*5, 1)*(1-age/1.9)**1.3, (238, 241, 245))


def soot(pixels, vp, t, ahead):
    """What a 1.9 TDI leaves behind in third gear."""
    start = at('dritten')-.05
    for k in range(34):
        born = start+k*.028
        age = t-born
        if 0 < age < 1.5:
            rng = np.random.default_rng(90+k)
            y = launch(born)-2.3-age*(6+3*rng.random())
            puff(pixels, vp, (.45+rng.normal(0, .10)+rng.normal(0, .5)*age, y, .32+.75*age), .18+.85*age, .74*min(age*9, 1)*(1-age/1.5), (28, 28, 31))


def flash(t):
    return max((1. if 0 <= t-k < .15 else 0. for k in show.flashes), default=0.)


def mirror(t):
    """From Papa Karl's seat: the road ahead, and in the mirror a Porsche in a hurry."""
    f = min(t/(cuts[1]-.35), 1.)
    gap = 42-30.6*(1-(1-f)**2.3)
    jolt = .004*np.sin(t*47)
    eye = np.array([-.35, gap+.6, 1.25+jolt])
    vp = s.lens(eye, (-.1, gap+40, 1.2), 62)
    away = range(5)

    def view(vp, eye, rival):
        travel = road(t)
        others = [(x, -900. if i in away else y) for i, (x, y) in enumerate(traffic(t))]
        begin(t, vp, eye, [(0, 0), *others], travel)
        place = FRONT, -1, s.paint['silver'], travel/.34
        if rival:
            s.draw(s.cars[1], *place)
            s.draw(s.cars[model['driver']], *place)
        for i, (x, y) in enumerate(others):
            if -140 < y < 330:
                s.draw(s.cars[3], (x, y, 0), 1, s.traffic_paint[i % 6], t*100)
        s.draw(s.road, (0, -travel, 0), 1)
        if rival:
            s.pane(1, *place)
        return s.finish()
    ahead = Image.fromarray(view(vp, eye, False)).filter(ImageFilter.GaussianBlur(3*s.scale)).point(lambda v: v*.82)
    eye = np.array([0, gap-2.2, 1.18+jolt])
    vp = s.lens(eye, (0, gap-22, -.05), 42)
    back = view(vp, eye, True).astype('f4').copy()
    for side in (-1, 1):
        s.flare(back, vp, (side*show.lamps[0], show.lamps[1]+.15, show.lamps[2]), .22+1.5*flash(t))
    back = Image.fromarray(back.clip(0, 255).astype('u1'))
    wide, high = 510*s.scale, 262*s.scale
    top = int(s.h*.5-high*.54)
    glass = back.crop(((s.w-wide)//2, top, (s.w-wide)//2+wide, top+high)).transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    outer, inner = frame_of_mirror(wide, high)
    x, y = (s.w-wide)//2, 236*s.scale
    pen = ImageDraw.Draw(ahead)
    pen.rectangle((0, 0, s.w, 70*s.scale), fill=(24, 25, 28))
    pen.rectangle((s.w//2-16*s.scale, 70*s.scale, s.w//2+16*s.scale, y+20), fill=(20, 21, 24))
    pen.polygon([(0, s.h), (0, 800*s.scale), (s.w*.5, 772*s.scale), (s.w, 800*s.scale), (s.w, s.h)], fill=(20, 21, 24))
    ahead.paste((15, 16, 18), (x, y), outer)
    ahead.paste(glass, (x, y), inner)
    return ahead


def picture(t, section):
    scene = shots[section][1]
    if scene == 'mirror':
        heads(t)
        return mirror(t)
    eye, target, angle, samples = aim(section, t)
    count = 1 if '--proof' in sys.argv else samples
    pixels = np.zeros((s.h, s.w, 3), 'f4')
    ahead = launch(t) if scene == 'launch' else 0.
    vp = s.lens(eye, target, angle)
    for j in range(count):
        now = t+((j+.5)/count-.5)/90
        heads(now)
        if scene == 'station':
            pixels += station(now, vp, eye)
        else:
            far = launch(now) if scene == 'launch' else 0.
            pixels += highway(now, vp, eye, tuple(blocked(section)), far, now > at('v300'))
    pixels /= count
    if scene == 'launch':
        soot(pixels, vp, t, ahead)
    if scene == 'station' and t >= rolls:
        steam(pixels, vp, t, coasting(t)[0]-[0, 1.2, 0])
    if scene == 'road' and arrive > t > at('v200')-.5 and eye[1] > 3 and abs(porsche(t)[1]) < 45:
        px, py = porsche(t)
        for side in (-1, 1):
            s.flare(pixels, vp, (px+side*show.lamps[0], py+show.lamps[1]+.15, show.lamps[2]), .30)
    return Image.fromarray(pixels.clip(0, 255).astype('u1'))


def overlay(frame, t):
    for first, last, rows, later in show.panels:
        if at(first)-.1 <= t < at(last)-.15:
            for k, (label, value) in enumerate(rows):
                since = (at(first) if k == 0 else at(later))-.1
                if t >= since:
                    row(frame, t, since, 108+82*k, label, value, 46)
    start = at('v200')-.45
    if start <= t < arrive:
        speedometer(frame, t, reading(t), start, [at(k) for k in ('v200', 'v300', 'v350', 'dritten')])
    asking(frame, t, at('end.box')+.55)
    caption(frame, t)


def frame(t):
    section = bisect_right(cuts, t+1e-6)-1
    image = picture(t, section)
    overlay(image, t)
    return image


if __name__ == '__main__':
    if '--proof' in sys.argv:
        for j in [int(x) for x in sys.argv[2:]] or range(len(shots)):
            for k, f in enumerate((.15, .85)):
                frame(cuts[j]+(cuts[j+1]-cuts[j])*f).resize((270, 480), Image.Resampling.LANCZOS).save(f'still{j:02d}-{k}.jpg', quality=90)
    else:
        encode(frame, int(sys.argv[1]))
