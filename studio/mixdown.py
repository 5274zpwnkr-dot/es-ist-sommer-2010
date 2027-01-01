"""Stereo soundtrack: Voice B, three engines and the episode's original music."""
import numpy as np
from scipy import ndimage

import tracks  # noqa: E402
from tracks import engine, music, voice  # noqa: E402
from episode import show  # noqa: E402
from timeline import length  # noqa: E402
from sound import clock, db, empty, env, fade, level, noise, passby, print_mix, put, rate, save, tau  # noqa: E402

from direction import at, park, pass1, pass2, speed, yield1, yield2  # noqa: E402

# The engine scores below were written against these moments; `when` moves them to this episode's cues.
written = [0, 4.85, 7.96, 10.53, 14.37, 16.98, 20.94, 24.09, 26.05, 29.5, 33.54, 36.65, 38.4, 41.25, 43.1, 44.75, 47.14,
           49.4, 51.42, 53.61, 55.96, 60]
actual = [0, *(at(c) for c in ('hero', 'hero.engine', 'hero.power', 'hero.sprint', 'cruise', 'sudden', 'rival', 'rival.engine',
                               'rival.stats', 'rival.sprint')), yield1, pass1, yield2, pass2,
          *(at(c) for c in ('winner', 'winner.engine', 'winner.power', 'gag', 'lane', 'forever')), length]
assert np.all(np.diff(actual) > 0), actual
tracks.when = lambda t: float(np.interp(t, written, actual))


def road():
    fx = empty()
    t = clock(length)
    surface = env(np.interp(t, actual, written), [(0, .03), (1.9, .18), (3.2, .4), (8, .34), (9.6, .55), (11.2, .3), (18, .3), (20.2, .2), (22.5, .24),
                      (24, .42), (33.4, .3), (33.6, .54), (35, .34), (38, .5), (40, .34), (43, .45), (49.3, .3),
                      (49.5, .54), (51, .32), (55.7, .35), (57, .16), (59.7, 0)])
    for side in (-.87, .87):
        roll = noise(t, 100, 460)+.52*noise(t, 450, 1900)+.16*noise(t, 2100, 6700)
        put(fx, 0, roll*(1+.12*noise(t, .7, 3))*surface*fade(t, .3, .2), side)
    engine(fx, 1.4, 24.4,
           [(1.4, 4300), (5, 6100), (8.6, 8100), (8.8, 5900), (13.9, 8000), (14.5, 8450), (14.65, 6300), (18.4, 7900),
            (20.5, 7000), (24.4, 6300)], [8.7, 14.57],
           [(1.4, 0), (2.1, .3), (3.3, .75), (4.8, .34), (7.6, .5), (7.95, .8), (9.6, .4), (10.9, 1), (12.8, .5), (14.4, 1.15),
            (16.2, .7), (17, .85), (20, .4), (22.5, .22), (24.3, 0)], -.12, **show.sounds[0])
    engine(fx, 21.6, 44.4,
           [(21.6, 2900), (24.3, 4300), (28.9, 6100), (29.1, 4300), (33.4, 5900), (35.4, 6400), (35.6, 4500), (38.3, 6300),
            (41, 4600), (44.4, 3300)], [29., 35.5],
           [(21.6, 0), (23.8, .5), (26, .9), (27.4, 1), (29.6, .6), (33.4, .75), (35, 1.05), (36.6, .7), (38.1, 1.5),
            (39.4, .6), (41, .5), (43, .25), (44, 0)], .14, **show.sounds[1])
    engine(fx, 40.4, 59.8,
           [(40.4, 2300), (43, 3300), (47, 3650), (48.1, 3900), (48.35, 2900), (53, 3600), (56, 3900), (59.8, 3950)], [48.2],
           [(40.4, 0), (42, .4), (42.8, 1.25), (44, .75), (46, .65), (48, 1.05), (49.4, .8), (51.2, .9), (53.5, .7), (55.7, .85),
            (57.5, .35), (59.7, 0)], -.1, **show.sounds[2])
    if hasattr(show, 'prologue'):        # the diesel that already sits on your bumper
        end = at('year')-.1
        scale = 4.85/at('hero')
        engine(fx, 0, end*scale, [(0, 3500), (end*scale, 4100)], [], [(0, .9), (end*scale*.8, 1.5), (end*scale, .2)], 0, **show.sounds[2])
        passby(fx, end, .3, -1, 1.6)
    for j in (1, 3, 5):                 # slower traffic brushing past on the right
        lead = j*62+20
        while lead/(speed-34) < yield1-5:
            put_at = lead/(speed-34)
            passby(fx, put_at, .2, 1, .62 if put_at > 2 else .35)
            lead += 540
    for moment, width, side, power in ((1.95, .3, -1, .6), (pass1, .26, -1, 2.3), (pass2, .33, -1, 1.7),
                                     (at('lane')-.3, .2, 1, .6), (at('forever')-.26, .3, -1, .5)):
        passby(fx, moment, width, side, power)
    if hasattr(show, 'indicators'):      # tick, tock
        for begin, end in ((at('sudden')-.55, at('rival')-.1),):
            for k in range(int((end-begin)/.7)+1):
                for off, tone in ((0, 2100), (.37, 1500)):
                    q = clock(.05)
                    put(fx, begin+k*.7+off, 1.1*(np.sin(tau*tone*q)+.6*noise(q, 1500, 6000))*np.exp(-q*130)*fade(q, .001, .01), .1)
    if park < length:                    # engine off: birds, a stray car, and the indicator he forgot
        fx *= env(t, [(0, 1), (park-.04, 1), (park+.10, .045), (length, .045)])[:, None]
        for k in range(int((length-park)/.7)+1):
            for off, tone in ((0, 1900), (.37, 1350)):
                q = clock(.05)
                put(fx, park+k*.7+off, 2.6*(np.sin(tau*tone*q)+.6*noise(q, 1500, 6000))*np.exp(-q*130)*fade(q, .001, .01), .1)
        for begin, low, count, side in ((.9, 3300, 4, -.7), (1.7, 4200, 3, .6), (2.4, 3600, 5, -.4), (3.3, 4400, 3, .8), (4.1, 3400, 4, -.6), (4.8, 4100, 3, .5)):
            for k in range(count):
                q = clock(.085)
                sweep = low*(1+.22*np.sin(np.pi*q/q[-1]))+k*70
                put(fx, park+begin+k*.125, .85*np.sin(np.cumsum(sweep)*tau/rate)*fade(q, .012, .03), side)
        passby(fx, park+2.9, .55, -.8, .55)
    for cue, later, long, power in getattr(show, 'siren', []):       # the two-tone horn, a fourth apart
        q = clock(long)
        high = (q % 1.) >= .5
        f = np.where(high, 580., 435.)
        horn = sum(np.sin(k*np.cumsum(f)*tau/rate)/k**1.1 for k in range(1, 9))
        put(fx, at(cue)+later, power*horn*fade(q, .02, .5), 0)
    return fx


if __name__ == '__main__':
    spoken = voice()
    presence = ndimage.maximum_filter1d(abs(spoken[:, 0]), size=7200)
    presence = ndimage.uniform_filter1d(np.clip(presence/.18, 0, 1), size=6900)[:, None]
    # The cars and the music step back whenever the narrator speaks.
    cars = level(road())*db(-24.5-6*presence)
    tune = level(music())*db(-22.3-5*presence)
    spoken = level(spoken)*db(-16)
    for name, track in (('voice', spoken), ('cars', cars), ('music', tune)):
        save(name, track)
    print_mix(getattr(show, 'title', f'Sommer-{show.year}'), [spoken, cars, tune])
    print_mix(getattr(show, 'title', f'Sommer-{show.year}')+'-ohne-Musik', [spoken, cars])
