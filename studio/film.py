"""Render the picture: `film.py 3` encodes seconds 18-24, `film.py --proof` saves stills of every shot."""
from functools import lru_cache
import os
import subprocess as sp
import sys
from bisect import bisect_right

if '--proof' in sys.argv:
    os.environ['PROOF'] = '1'
import numpy as np
from PIL import Image

import scene as s
from episode import show
from direction import at, cuts, park, pass1, pass2, road, setup, speed, track, yield1
from overlay import overlay
from timeline import length

rate, seconds = 30, length/10


def positions(t, focus):
    """All sixteen cars around the tracked one, which stays at y = 0."""
    here = track(t)
    travel = road(t)+here[focus, 1]
    here[:, 1] -= here[focus, 1]
    cars = list(here)
    cut = cuts[bisect_right(cuts, t)-1]
    for j in range(1, 7):
        if j % 2:
            # Once passed, a car reappears far ahead at the next cut, until the lane is needed for yielding.
            lead = j*62+20
            while lead-(speed-34)*cut < -6:
                lead += 540
            y = lead+34*t-travel if lead/(speed-34) < yield1-5 else -900.
            cars.append((3.7, y, 0.))
        else:
            cars.append((7.4, (j*58+23+25*t-travel+135) % 420-135, 0.))
    for j in range(7, 14):
        cars.append((-8-3.7*(j % 3), (j*71-travel-36*t+125) % 500-125, 0.))
    return travel, np.array(cars)


@lru_cache(None)
def obstructing(section):
    """Traffic that would drive through the camera, or between it and the car, during this shot."""
    blocked = set()
    for t in np.linspace(cuts[section], cuts[section+1]-.01, 12):
        _, focus, eye, _, _, _ = setup(t)
        _, cars = positions(t, focus)
        for i in range(3, len(cars)):
            dx, dy = abs(cars[i][:2]-eye[:2])
            between = 2 < cars[i][0]-cars[focus][0] < eye[0]-cars[focus][0]+1.2 and eye[2] < 3
            if dx < 1.4 and dy < 3.4 and eye[2] < 3 or between and abs(cars[i][1]) < 8:
                blocked.add(i)
    return blocked


def picture(t, vp, eye, focus, section):
    travel, cars = positions(t, focus)
    cars[list(obstructing(section)), 1] = -900.
    s.begin(cars, eye, vp, travel, t)
    s.program['rest'].value = float(t >= park)
    s.program['alarm'].value = float(hasattr(show, 'alarm') and t >= show.alarm(at))
    if hasattr(show, 'acting'):
        s.program['oma'].value, s.program['opa'].value, s.program['blink'].value = show.acting(at, t)
    if hasattr(show, 'chewing'):
        s.program['chew'].value = show.chewing(at, t)
    windows = []
    early = hasattr(show, 'prologue') and t < at('year')-.15
    for i, pos in enumerate(cars):
        if i == 1 and t < at('sudden')-1.2 or i == 2 and t < pass1+.6 and focus != 2 and not early:
            continue
        x, y, q = s.project(vp, pos)
        pad = 4700*s.scale/max(q, 1)
        if not (i == focus or q > -3 and -pad < x < s.w+pad and -pad < y < s.h+pad and q < 330):
            continue
        if i < 3:
            yaw = -(track(t+.01)[i, 0]-track(t-.01)[i, 0])/.02/speed if abs(t-park) > .03 else 0.
            hidden = i == 2 and t < pass1+.6 and not getattr(show, 'reveal', False)
            place = pos, -1, s.paint['silver'], (travel+pos[1])/s.radius[i], yaw
            k = show.double(at, t) if i == 2 and hasattr(show, 'double') else i      # the same car, another scene
            s.draw(s.teaser if hidden else s.cars[k], *place)
            if not hidden:
                windows.append((k, *place))
        else:
            s.draw(s.far if q > 32 else s.cars[3], pos, -1 if i < 9 else 1, s.traffic_paint[i % 6], t*100)
    if hasattr(show, 'roadside'):        # signs that stand still while the cars drive past
        for prop, x, y in show.roadside(at, road):
            if -30 < y-travel < 330:
                s.draw(s.cars[prop], (x, y-travel, 0), 1)
    # The roadside is finite; recentre it only on a cut.
    block = round((road(cuts[section])+track(cuts[section])[focus, 1])/540)*540
    s.draw(s.road, (0, block-travel, 0), 1)
    for place in windows:
        s.pane(*place)
    return s.finish()


def flare(frame, vp, point, power, color=(205, 226, 255), grow=1.):
    x, y, q = s.project(vp, point)
    if q < 1 or not (0 <= x < s.w and 0 <= y < s.h) or power <= 0:
        return
    size = max(1.7*s.scale, 33*s.scale/q)*grow
    reach = int(size*12)
    l, u, r, b = max(0, int(x)-reach), max(0, int(y)-reach), min(s.w, int(x)+reach), min(s.h, int(y)+reach)
    dy, dx = np.ogrid[u:b, l:r]
    a, c = (dx-x)/size, (dy-y)/size
    glow = 1.45*np.exp(-(.44*a*a+c*c))+.53*np.exp(-.052*(a*a+c*c))+.29*np.exp(-.019*a*a-7*c*c)
    if grow > 1:                         # an orange lamp must stay orange on yellow paint
        glow = 1.1*np.exp(-.5*(a*a+c*c))+.22*np.exp(-.05*(a*a+c*c))
        cover = (.45*power*glow).clip(0, 1)[:, :, None]
        frame[u:b, l:r] += cover*(np.array(color)+[0, 95, 90]*(cover > .985)-frame[u:b, l:r])
        return
    frame[u:b, l:r] += (power*glow)[:, :, None]*np.array(color)


def flash(t, begin, end):
    """Lichthupe: two quick pulls of the stalk, again and again."""
    if not begin <= t < end:
        return 0.
    beat = (t-begin) % 1.15
    return 2.1 if beat < .17 or .3 < beat < .47 else 0.


def blinker(t, begin, end):
    return 2.2 if begin <= t < end and (t-begin) % .7 < .37 else 0.


def headlights(frame, t, eye, vp, focus):
    _, cars = positions(t, focus)
    if hasattr(show, 'indicators'):
        # The left indicator of whoever wants to get past.
        for car, begin, end in ((1, at('sudden')-.55, pass1+.2), (2, at('must')-.3, pass2)):
            (dx, dy, z), (x, y, _) = show.indicators[car-1], cars[car]
            ahead = eye[1]-y-dy
            if ahead > .14 and abs(eye[0]-x) < ahead*1.4 and (car == 2 or t < at('rival.model')+.4 or t > at('but')):
                flare(frame, vp, (x-dx, y+dy+.05, z), blinker(t, begin, end), (255, 105, 0), 2.7)
    if t >= park:                        # he never cancels his indicator
        (dx, dy, z), (x, y, _) = show.indicators[1], cars[2]
        flare(frame, vp, (x-dx, y+dy+.05, z), blinker(t, park, 1e9), (255, 105, 0), 2.7)
        return
    power = [0., flash(t, at('sudden')-.55, at('rival')-.3) if not hasattr(show, 'indicators') else .3*(t < at('rival')-.3), 0.]
    if hasattr(show, 'prologue') and t < at('year')-.15:
        (dx, dy, z), (x, y, _) = show.indicators[1], cars[2]
        ahead = eye[1]-y-dy
        if ahead > .14 and abs(eye[0]-x) < ahead*1.4:
            flare(frame, vp, (x-dx, y+dy+.05, z), blinker(t, .25, at('year')), (255, 105, 0), 2.7)
        power[2] = .42
    if t >= pass1+.6:
        power[2] = .42+(0. if hasattr(show, 'indicators') else flash(t, at('must')-.25, at('over')+.5))
    for (dx, dy, z), (x, y, _), p in zip(show.lamps, cars, power):
        ahead = eye[1]-y-dy
        # Only from in front, and not through another car's bodywork.
        if ahead > .14 and abs(eye[0]-x) < ahead*1.2:
            for side in (-1, 1):
                flare(frame, vp, (x+side*dx, y+dy+.05, z), p)


def frame(t, quick=False):
    section, focus, eye, target, angle, samples = setup(t)
    vp = s.lens(eye, target, angle)
    count = 1 if quick else samples
    pixels = np.zeros((s.h, s.w, 3), 'f4')
    for j in range(count):
        pixels += picture(t+((j+.5)/count-.5)/90, vp, eye, focus, section)
    pixels /= count
    headlights(pixels, t, eye, vp, focus)
    if hasattr(show, 'alarm') and t >= show.alarm(at) and (t*2.6) % 1 > .5:
        _, cars = positions(t, focus)
        x, y, _ = cars[2]
        flare(pixels, vp, (x+show.beacon[0], y+show.beacon[1], show.beacon[2]), 1.5, (60, 120, 255))
    image = Image.fromarray(pixels.clip(0, 255).astype('u1'))
    overlay(image, t)
    return image


def encode(part):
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


if __name__ == '__main__':
    if '--proof' in sys.argv:
        for j, (a, b) in enumerate(zip(cuts, cuts[1:])):
            for k, f in enumerate((.12, .88)):
                frame(a+(b-a)*f, True).resize((270, 480), Image.Resampling.LANCZOS).save(f'still{j:02d}-{k}.jpg', quality=90)
    else:
        encode(int(sys.argv[1]))
