"""Stereo soundtrack of a Papa Karl film: narrator, diesel, and a radio that he really turns down."""
import numpy as np
from scipy import ndimage

import json

import tracks
from tracks import bar, engine, grid, music, voice
from episode import show
from timeline import length
from sound import band, clock, db, empty, env, fade, level, noise, passby, print_mix, put, rate, save, tau

at = json.load(open('timing.json'))['cues'].__getitem__
arrive, alone = show.arrive(at), show.alone(at)

# The tune drops on the first number on the dial, and lifts again on 400.
tracks.drop = at('v200')
lift = round((at('v400')-tracks.drop)/bar)
tracks.bars = (round((at('v300')-tracks.drop)/bar), lift, int((arrive-tracks.drop)/bar)+1)


def whoosh(bus, moment, power):
    """Air rushing in just before a new number lands, and a thump on it."""
    q = clock(.75)
    put(bus, moment-.75, power*noise(q, 500, 6000)*(q/q[-1])**3*fade(q, .01, .02))
    q = clock(.5)
    put(bus, moment, power*1.5*np.sin(tau*(44*q+3*(1-np.exp(-q*30))))*np.exp(-q*8)*fade(q, .001, .1))


def road():
    fx = empty()
    t = clock(length)
    speed = np.interp(t, *zip(*show.pace(at)))
    moving = np.clip((speed-60)/340, 0, 1)
    for side in (-.87, .87):
        roll = noise(t, 100, 460)+.5*noise(t, 450, 1900)+(.1+.5*moving)*noise(t, 1900, 6800)
        put(fx, 0, roll*(1+.12*noise(t, .7, 3))*(.14+.36*moving)*(speed > 60)*fade(t, .2, .2), side)
    shifts = [at(k)-.55 for k in ('v300', 'v350', 'v400', 'v450')]
    keys = [(0, 3100), (at('v200'), 3400)]
    for moment, top in zip(shifts, (4300, 4500, 4700, 5000)):
        keys += [(moment-.02, top), (moment+.07, top-1150), (moment+.7, top-250)]
    engine(fx, 0, arrive+.05, [*keys, (arrive+.05, 4900)], shifts,
           [(0, .5), (at('box'), .9), (at('v200'), .8), *[(m+.25, 1.15) for m in shifts], (arrive+.05, 1.2)], 0, **show.diesel)
    engine(fx, at('v300')+.2, at('says')+.9, [(at('v300'), 5200), (at('platz'), 4700), (at('says')+.9, 3600)], [],
           [(at('v300')+.2, 0), (at('porsche'), .5), (at('platz')+.2, .9), (at('says')+.9, 0)], .45, **show.boxer)
    passby(fx, at('platz')+.45, .2, 1, 1.5)
    passby(fx, at('austria')+.80, .2, .3, 2.)        # underneath the two gantries
    passby(fx, at('gone')+.80, .2, .3, 2.)
    for cue, power in (('v200', .6), ('v300', .8), ('v350', .9), ('v400', 1.1), ('v401', .35), ('v450', 1.2)):
        whoosh(fx, at(cue), power)
    for k in range(int((at('box')-.3-.15)/.7)+1):     # his indicator, in the mirror
        for off, tone in ((0, 2100), (.37, 1500)):
            q = clock(.05)
            put(fx, .15+k*.7+off, 1.0*(np.sin(tau*tone*q)+.6*noise(q, 1500, 6000))*np.exp(-q*130)*fade(q, .001, .01), .1)
    for k in range(3):                                # click, click, click: the volume knob
        q = clock(.03)
        put(fx, at('leiser')-.12+k*.11, 2.2*noise(q, 1200, 7000)*np.exp(-q*220)*fade(q, .001, .005), .1)
    # A full car park in the midday sun: brakes, a diesel ticking over, cicadas.
    q = clock(.55)
    put(fx, arrive-.12, 1.3*(noise(q, 900, 3200)+.5*np.sin(tau*(1150-300*q)*q))*np.exp(-q*5)*fade(q, .01, .2))
    engine(fx, arrive, alone, [(arrive, 1050), (arrive+.5, 900), (alone, 900)], [], [(arrive, .2), (arrive+.5, .28), (alone-.1, .25), (alone, 0)], 0, **show.diesel)
    q = clock(alone-arrive)
    for side, beat in ((-.6, 17.), (.6, 19.3)):
        put(fx, arrive, .20*noise(q, 4300, 6600)*(.5+.5*np.sin(tau*beat*q))**2*(.7+.3*np.sin(tau*.6*q))*fade(q, .2, .05), side)
    # The rest area: birds, and a lorry that does not stop either.
    for begin, low, count, side in ((.25, 3300, 4, -.7), (1.1, 4200, 3, .6), (1.9, 3600, 5, -.4), (2.7, 4400, 3, .8), (3.3, 3400, 4, -.6)):
        for k in range(count):
            q = clock(.085)
            sweep = low*(1+.22*np.sin(np.pi*q/q[-1]))+k*70
            if alone+begin+k*.125 < length-.2:
                put(fx, alone+begin+k*.125, .8*np.sin(np.cumsum(sweep)*tau/rate)*fade(q, .012, .03), side)
    passby(fx, alone+1.5, .55, -.8, .7)
    return fx


def radio(tune):
    """The music comes out of his radio: quiet and thin once he has turned it down, gone when they have arrived."""
    t = clock(length)
    down, up = at('leiser'), at('v400')-.05
    amount = np.interp(t, [0, down-.10, down+.22, up-.04, up, arrive-.08, arrive, length], [0, 0, 1, 1, 0, 0, 0, 0])[:, None]
    thin = np.stack([band(tune[:, k], 350, 2600) for k in (0, 1)], 1)
    sounding = np.interp(t, [0, arrive-.06, arrive+.02, length], [1, 1, 0, 0])[:, None]
    # Quiet under the opening, loud from the first number on.
    push = db(np.interp(t, [0, at('v200')-.1, at('v200'), at('v300')-.1, at('v300'), length], [6, 7, 9, 7, 0, 0]))[:, None]
    return (tune*(1-amount)+.22*thin*amount)*sounding*push


if __name__ == '__main__':
    spoken = voice()
    presence = ndimage.maximum_filter1d(abs(spoken[:, 0]), size=7200)
    presence = ndimage.uniform_filter1d(np.clip(presence/.18, 0, 1), size=6900)[:, None]
    t = clock(length)
    calm = db(np.interp(t, [0, arrive, arrive+.3, length], [0, 0, 8, 8]))[:, None]       # parked: let the cicadas and birds be heard
    cars = level(road())*db(-24-5*presence)*calm
    tune = radio(level(music())*db(-21-5*presence))
    spoken = level(spoken)*db(-16)
    for name, track in (('voice', spoken), ('cars', cars), ('music', tune)):
        save(name, track)
    print_mix(show.title, [spoken, cars, tune])
    print_mix(show.title+'-ohne-Musik', [spoken, cars])
