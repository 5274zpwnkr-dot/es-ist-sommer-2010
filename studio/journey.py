"""Papa Karl's films: `journey.py 3` encodes one tenth, `journey.py --proof` saves stills of every shot.

One car is followed all the way. The episode brings its shots, the speedometer's readings and the acting.
"""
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

timing = json.load(open('timing.json'))
at = timing['cues'].__getitem__
shots = show.shots(at)
cuts = [row[0] for row in shots]+[length]
assert min(np.diff(cuts)) > .4, [(round(c, 2), round(d, 2)) for c, d in zip(cuts, np.diff(cuts)) if d <= .4]
readings = show.pace(at)
arrive, alone = show.arrive(at), show.alone(at)


def reading(t):
    return float(np.interp(t, *zip(*readings)))


# The road rolls by more slowly than the dial claims, or nobody could read a sign.
clock = np.arange(0, length+2, .01)
pulled = np.interp(clock, *zip(*readings))/3.6
covered = np.concatenate(([0], np.cumsum(np.minimum(pulled, 52+.30*(pulled-52))*.01)))
road = lambda t: float(np.interp(t, clock, covered[:-1]))  # noqa: E731
lane = 3.7
gate = {'austria': road(at('austria')+.80)+2., 'italia': road(at('gone')+.80)+2.}
smooth = lambda x: (lambda q: q*q*(3-2*q))(min(max(x, 0.), 1.))  # noqa: E731


def porsche(t):
    """Ahead in the left lane, then out of the way."""
    y = np.interp(t, [0, at('v300'), at('porsche')-.1, at('platz'), at('platz')+.55, at('says')+.6], [900, 90, 24, 13, 4, -30])
    return 3.7*smooth((t-at('porsche.name')-.15)/.75), float(y)


def traffic(t):
    """Everybody else: slower cars on the right, and the other carriageway."""
    travel, cars = road(t), []
    px, py = porsche(t)
    for j in range(5):
        y = (j*112+40+33*t-travel+140) % 560-140
        if at('v300') < t < at('v350') and (abs(y-py) < 16 or -12 < y < 30):
            y = -900.
        cars.append((lane, y))
    for j in range(7):
        cars.append((-8-3.7*(j % 3), (j*71-travel-36*t+125) % 500-125))
    return cars


@lru_cache(None)
def blocked(section):
    """Cars that would drive through the camera, or between it and Papa Karl, during this shot."""
    out = set()
    for t in np.linspace(cuts[section], cuts[section+1]-.01, 14):
        eye = aim(section, t)[0]
        for i, (x, y) in enumerate(traffic(t)):
            if eye[2] < 3 and (abs(x-eye[0]) < 1.6 and abs(y-eye[1]) < 4 or 0 < x < eye[0]+1.2 and abs(y) < 9):
                out.add(i)
    return out


def aim(section, t):
    begin, scene, a, b, c, d, angle, samples = shots[section]
    f = (t-begin)/(cuts[section+1]-begin)
    mix = lambda p, q: np.array(p)*(1-f)+np.array(q)*f  # noqa: E731
    shake = (.0035 if scene in ('road', 'radio') else .0008)*min(reading(t)/200, 2.)
    wobble = shake*np.array([np.sin(t*41), .3*np.sin(t*23), np.sin(t*53+1)])
    return mix(a, b)+wobble, mix(c, d)+.5*wobble, angle, samples


def heads(t):
    for name, pose in zip(('oma', 'opa', 'son', 'daughter'), show.acting(at, t)):
        s.program[name].value = tuple(pose)
    s.program['chew'].value = show.chewing(at, t)
    s.program['blink'].value = 0.


def highway(t, vp, eye, hidden=(), radio=False, base=0.):
    """Papa Karl at the origin on the Autobahn. With base, the world is seen from a car that far ahead of him."""
    travel = road(t)
    others = [(x, -900. if i in hidden else y) for i, (x, y) in enumerate(traffic(t))]
    px, py = porsche(t)
    cars = np.full((16, 3), -900.)
    cars[0] = 0
    cars[1, :2] = px, py
    cars[2:2+len(others), :2] = others
    s.program['rest'].value = 0.
    s.program['alps'].value = smooth((t-at('v350'))/2.5) if t >= at('v400')-.95 else 0.
    s.begin(cars, eye, vp, travel, t)
    me = (0, 0, 0), -1, s.paint['silver'], travel/.31, 0.
    s.draw(s.cars[2 if radio else 0], *me)
    if abs(py) < 250:
        yaw = -(porsche(t+.02)[0]-porsche(t-.02)[0])/.04/90
        s.draw(s.cars[1], (px, py, 0), -1, s.paint['silver'], travel/.32, yaw)
    for i, (x, y) in enumerate(others):
        if -140 < y < 330:
            s.draw(s.far if abs(y-eye[1]) > 32 else s.cars[3], (x, y, 0), -1 if x > 0 else 1, s.traffic_paint[i % 6], t*100)
    for k, name in enumerate(('austria', 'italia')):
        y = gate[name]-travel
        if -20 < y < 400:
            s.draw(s.cars[4+k], (6.2-3.4*k, y, 0), 1)
    block = round((road(cuts[bisect_right(cuts, t)-1]))/540)*540
    s.draw(s.road, (0, block-travel, 0), 1)
    s.pane(1, (px, py, 0), -1)
    s.pane(2 if radio else 0, *me)
    return s.finish()


def italy(t):
    """Where Papa Karl is in the car park, creeping along the full row."""
    return np.array([16.75, -14+1.9*(t-arrive), 0.])


def carpark(t, vp, eye):
    me = italy(t)
    cars = np.full((16, 3), -900.)
    cars[0] = me
    slots = [(20.05, 6.2*k) for k in range(-4, 7)]
    for k, spot in enumerate(slots):
        cars[1+k, :2] = spot
    s.program['rest'].value = 1.
    s.program['alps'].value = 0.
    s.begin(cars, eye, vp, 0., t)
    place = me, -1, s.paint['silver'], me[1]/.31, 0.
    s.draw(s.cars[0], *place)
    for k, (x, y) in enumerate(slots):
        s.draw(s.cars[3], (x+.06*np.sin(k*5), y+.15*np.sin(k*3), 0), -1, s.traffic_paint[(k*5+2) % 6], 0)
    for k in range(-5, 7):
        s.draw(s.cars[7], (25.5+1.2*np.sin(k*2.3), 7.3*k+2, 0), 1)
    for k in range(-3, 4):
        s.draw(s.cars[8], (22.5, 6.2*k*2+3.1, 0), 1)
    s.draw(s.cars[10], (17.4, -29, 0), -1)
    s.draw(s.road, (0, 0, 0), 1)
    s.pane(0, *place)
    return s.finish()


def restarea(t, vp, eye):
    cars = np.full((16, 3), -900.)
    s.program['rest'].value = 1.
    s.program['alps'].value = 0.
    s.begin(cars, eye, vp, 0., t)
    s.draw(s.cars[9], (16.4, 0, 0), 1)
    if t < at('fetch')+.62:              # out of the close-up, where the question is written
        s.draw(s.cars[6], (17.1, 9.5, 0), 1)
    s.draw(s.road, (0, 0, 0), 1)
    return s.finish()


def blinker(t, begin):
    return 2.2 if t > begin and (t-begin) % .7 < .37 else 0.


def mirror(t):
    """From the driver's seat of whoever is in front: the road ahead, and Papa Karl in the mirror."""
    f = min(t/(cuts[1]-.25), 1.)
    gap = 50-38.6*(1-(1-f)**2.2)
    jolt = .004*np.sin(t*47)
    eye = np.array([-.35, gap+.6, 1.25+jolt])
    vp = s.lens(eye, (-.1, gap+40, 1.2), 62)
    ahead = Image.fromarray(highway(t, vp, eye, range(5)))
    ahead = ahead.filter(ImageFilter.GaussianBlur(3*s.scale)).point(lambda v: v*.82)
    eye = np.array([0, gap-2.2, 1.28+jolt])
    vp = s.lens(eye, (0, gap-22, .98), 44)
    back = highway(t, vp, eye, range(5)).astype('f4').copy()
    for side in (-1, 1):
        s.flare(back, vp, (side*show.lamps[0], show.lamps[1]+.1, show.lamps[2]), .42)
    s.flare(back, vp, (show.indicator[0], show.indicator[1]+.1, show.indicator[2]), blinker(t, .15), (255, 105, 0), 2.7)
    back = Image.fromarray(back.clip(0, 255).astype('u1'))
    wide, high = 510*s.scale, 262*s.scale
    band = (s.h*.5-high*.54, s.h*.5+high*.46)
    glass = back.crop(((s.w-wide)//2, int(band[0]), (s.w-wide)//2+wide, int(band[0])+high)).transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    outer, inner = frame_of_mirror(wide, high)
    x, y = (s.w-wide)//2, 236*s.scale
    pen = ImageDraw.Draw(ahead)
    pen.rectangle((0, 0, s.w, 70*s.scale), fill=(24, 25, 28))                     # roof lining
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
    for j in range(count):
        now = t+((j+.5)/count-.5)/90
        heads(now)
        if scene == 'italy':
            shift = italy(now)
            vp = s.lens(eye+shift, target+shift, angle)
            pixels += carpark(now, vp, eye+shift)
        elif scene == 'oma':
            shift = np.array([16.4, 0, 0])
            vp = s.lens(eye+shift, target+shift, angle)
            pixels += restarea(now, vp, eye+shift)
        else:
            vp = s.lens(eye, target, angle)
            pixels += highway(now, vp, eye, tuple(blocked(section)), scene == 'radio')
    pixels /= count
    if scene == 'road' and eye[1] > show.lamps[1]+.3 and abs(eye[0]) < (eye[1]-show.lamps[1])*1.2:
        for side in (-1, 1):
            s.flare(pixels, vp, (side*show.lamps[0], show.lamps[1]+.1, show.lamps[2]), .36)
    return Image.fromarray(pixels.clip(0, 255).astype('u1'))


def overlay(frame, t):
    for begin, end, label, value in show.panels:
        if at(begin)-.1 <= t < at(end)-.1 and t < at('v200')-.45:
            row(frame, t, at(begin)-.1, 108, label, value, 46)
    begin, v = at('v200')-.45, reading(t)
    if begin <= t < alone and (t < arrive+1.6 or t < at('shade')-.12):
        speedometer(frame, t, v, begin, [at(k) for k in ('v200', 'v300', 'v350', 'v400', 'v401', 'v450')])
    asking(frame, t, at('fetch')+.62)
    caption(frame, t)


def frame(t):
    section = bisect_right(cuts, t+1e-6)-1
    image = picture(t, section)
    overlay(image, t)
    return image


if __name__ == '__main__':
    if '--proof' in sys.argv:
        wanted = [int(x) for x in sys.argv[2:]] or range(len(shots))
        for j in wanted:
            for k, f in enumerate((.15, .85)):
                frame(cuts[j]+(cuts[j+1]-cuts[j])*f).resize((270, 480), Image.Resampling.LANCZOS).save(f'still{j:02d}-{k}.jpg', quality=90)
    else:
        encode(frame, int(sys.argv[1]))
