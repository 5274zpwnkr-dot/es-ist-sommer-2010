"""Soundtrack of the racing game's sixteen days: its first beeping engine, then real ones."""
import json

import numpy as np
from scipy import ndimage

import tracks
from tracks import engine, music, voice
from episode import show
from timeline import length
from sound import clock, db, empty, env, fade, level, noise, passby, print_mix, put, rate, save, tau

at = json.load(open('timing.json'))['cues'].__getitem__
cuts = show.shots(at)+[length]
go = cuts[7]+.2                                      # the lights go out
tracks.drop = go
tracks.bars = (0, 0, 5)


def beeper(bus, start, end, keys, power):
    """The first version's whole engine: one sawtooth."""
    q = clock(end-start)
    phase = np.cumsum(env(q+start, keys))/rate
    put(bus, start, power*(2*(phase % 1)-1)*fade(q, .03, .08))


def lap(bus, k, rpm, power, pan=.0, end=None):
    """An onboard shot: the revs climb, and every upshift drops them."""
    start, end = cuts[k], end or cuts[k+1]
    keys, shifts, t, r = [(start, rpm)], [], start, rpm
    while t < end:
        rise = (11800-r)/3600
        if t+rise >= end:
            keys.append((end, r+3600*(end-t)))
            break
        keys += [(t+rise, 11800), (t+rise+.05, 9500)]
        shifts.append(t+rise)
        t, r = t+rise+.05, 9500
    engine(bus, start, end, keys, shifts, [(start, power), (end-.05, power), (end, power*.6)], pan, **show.six)


def crowd(bus, start, end, power):
    q = clock(end-start)
    for side in (-.8, .8):
        put(bus, start, power*noise(q, 320, 2100)*(1+.5*noise(q, .5, 4))*fade(q, .15, .2), side)


def bed():
    fx = empty()
    beeper(fx, 0, cuts[2], [(0, 130), (cuts[1], 215), (cuts[1]+.02, 150), (cuts[2], 270)], .5)
    q = clock(cuts[3]-at('egg'))                     # the fried egg sizzles
    crackle = np.clip(noise(q, 20, 90), 0, None)**2
    put(fx, at('egg'), (.35*noise(q, 3200, 11000)+.5*crackle*noise(q, 1800, 8000))*fade(q, .9, .12))
    lap(fx, 3, 10000, 1.)
    for k, lo, hi, power in ((2, 180, 900, .5), (4, 55, 240, .55)):      # wind high above the track, the hum of the showroom
        q = clock(cuts[k+1]-cuts[k])
        put(fx, cuts[k], power*noise(q, lo, hi)*(1+.4*noise(q, .4, 2))*fade(q, .15, .1))
    q = clock(.7)                                    # the camera dives to the wheel
    put(fx, cuts[4]+1.0, .5*noise(q, 250, 2600)*np.sin(np.pi*q/q[-1])**2*fade(q, .01, .02))
    engine(fx, cuts[5], cuts[6], [(cuts[5], 5200), (cuts[6], 5400)], [], [(cuts[5], .55), (cuts[6], .55)], -.1, **show.six)
    engine(fx, cuts[5], cuts[6], [(cuts[5], 5600), (cuts[6], 5300)], [], [(cuts[5], .25), (at('meinem'), .6), (cuts[6], .6)], .25, **show.six)
    q = clock(.3)                                    # two cars, one place
    put(fx, at('meinem')+.42, 2.4*(np.sin(tau*240*q)+.7*np.sin(tau*613*q)+noise(q, 300, 3000)*np.exp(-q*60))*np.exp(-q*19)*fade(q, .001, .05))
    crowd(fx, cuts[6], cuts[8], .5)
    engine(fx, cuts[6]+1., go, [(cuts[6]+1, 5200), (go-.9, 6500), (go-.5, 10800), (go, 11300)], [], [(cuts[6]+1, 0), (cuts[7], .6), (go, .9)], .1, **show.six)
    for tone, moment, long in ((440, go-1.65, .13), (440, go-.9, .13), (880, go, .38)):            # the game's own start signal
        q = clock(long)
        put(fx, moment, .55*np.sign(np.sin(tau*tone*q))*fade(q, .004, .03))
    engine(fx, go, cuts[8], [(go, 9800), (go+.5, 11900), (go+.55, 9300), (go+1.15, 11900), (go+1.2, 9500), (cuts[8], 10700)], [go+.5, go+1.15],
           [(go, 1.5), (cuts[8], 1.3)], 0, **show.six)
    passby(fx, go+.75, .16, -1, 1.3)
    for k, rpm, power in ((8, 9600, 1.3), (9, 9000, 1.5), (10, 9300, 1.0), (11, 9900, 1.3), (12, 10300, 1.5)):
        lap(fx, k, rpm, power)
    for k, later, side in ((8, .8, 1), (9, .5, -1), (11, .7, 1)):
        passby(fx, cuts[k]+later, .14, side, 1.1)
    q = clock(cuts[11]-cuts[10])
    for side in (-.9, .9):
        put(fx, cuts[10], (.55*noise(q, 1400, 9500)+.4*noise(q, 200, 900))*fade(q, .03, .04), side)
    # The block among the real cars: a thin beep, then they leave and it stays.
    crowd(fx, cuts[13], length, .3)
    beeper(fx, cuts[13]+.1, length-.1, [(cuts[13], 82), (length-1.3, 82), (length-.95, 190), (length-.7, 84), (length, 78)], .3)
    for k, side in enumerate((-1, -1, -1)):
        passby(fx, cuts[14]+.12+.3*k, .2, side, 1.5-.3*k)
    return fx


if __name__ == '__main__':
    spoken = voice()
    presence = ndimage.maximum_filter1d(abs(spoken[:, 0]), size=7200)
    presence = ndimage.uniform_filter1d(np.clip(presence/.18, 0, 1), size=6900)[:, None]
    t = clock(length)
    cars = level(bed())*db(-20-7*presence)
    push = db(np.interp(t, [0, go-.1, go, cuts[13], length], [5, 4, 2, 0, 1]))[:, None]
    tune = level(music())*db(-22-4*presence)*push
    spoken = level(spoken)*db(-16)
    for name, track in (('voice', spoken), ('cars', cars), ('music', tune)):
        save(name, track)
    print_mix(show.title, [spoken, cars, tune])
    print_mix(show.title+'-ohne-Musik', [spoken, cars])
