"""Stereo soundtrack of the roof box duel: three voices, a diesel against a V10, and something knocking."""
import numpy as np
from scipy import ndimage

import json

import tracks
from tracks import bar, engine, music, voice
from episode import show
from timeline import length
from sound import band, clock, db, empty, env, fade, level, noise, passby, print_mix, put, rate, save, tau

at = json.load(open('timing.json'))['cues'].__getitem__
arrive, leave, rolls = show.arrive(at), show.leave(at), show.rolls(at)
loud = leave+1.95                                    # his hand turns the radio up

tracks.drop = at('v200')
tracks.bars = (round((at('v300')-tracks.drop)/bar), round((loud-tracks.drop)/bar), int((length-2.6-tracks.drop)/bar))


def whoosh(bus, moment, power):
    q = clock(.75)
    put(bus, moment-.75, power*noise(q, 500, 6000)*(q/q[-1])**3*fade(q, .01, .02))
    q = clock(.5)
    put(bus, moment, power*1.5*np.sin(tau*(44*q+3*(1-np.exp(-q*30))))*np.exp(-q*8)*fade(q, .001, .1))


def thud(bus, moment, power):
    """A knock on thick plastic, from inside."""
    q = clock(.28)
    body = np.sin(tau*(118*q+2.2*(1-np.exp(-q*45))))*np.exp(-q*17)+.55*np.sin(tau*287*q)*np.exp(-q*30)
    put(bus, moment, power*(body+.5*noise(q, 250, 1900)*np.exp(-q*55))*fade(q, .001, .05), .08)


def bed():
    fx = empty()
    t = clock(length)
    speed = np.interp(t, *zip(*show.pace(at)))
    moving = np.clip((speed-60)/340, 0, 1)*((t < arrive) | (t >= leave))
    gate = ((t < arrive) | (t >= leave)).astype(float)
    for side in (-.87, .87):
        roll = noise(t, 100, 460)+.5*noise(t, 450, 1900)+(.1+.5*moving)*noise(t, 1900, 6800)
        put(fx, 0, roll*(1+.12*noise(t, .7, 3))*(.16+.36*moving)*gate*fade(t, .2, .2), side)
    third = at('dritten')-.05
    shifts = [at('v300')-.6, at('v350')-.5, at('schaltet')+.1]
    engine(fx, 0, arrive, [(0, 2500), (at('v200'), 3300), (shifts[0]-.02, 4200), (shifts[0]+.07, 3200), (shifts[1]-.02, 4500), (shifts[1]+.07, 3400),
                           (shifts[2]-.02, 4700), (shifts[2]+.10, 2500), (third, 2900), (arrive, 5300)], shifts,
           [(0, .55), (at('v200'), .85), (at('v300'), 1.1), (third, 1.1), (third+.15, 1.9), (arrive, 1.5)], -.1, **show.diesel)
    # The V10: impatient behind, loud beside him, and then further and further away.
    engine(fx, 0, at('third'), [(0, 5200), (.33, 6900), (.6, 5600), (.86, 7200), (1.3, 5900), (at('gt'), 5600), (at('gt.power'), 7600), (at('skoda'), 6400),
                                (at('move')-.7, 7400), (at('move'), 5200), (at('v200')-.5, 5300), (at('v200')+.1, 7400), (at('dran'), 7600), (at('sweat'), 8100),
                                (at('v350'), 8300), (at('third'), 8300)], [],
           [(0, .25), (at('mistake')-.2, .55), (at('mistake'), .2), (at('gt'), 1.2), (at('skoda')-.15, .9), (at('skoda'), .12), (at('move')-.8, .2), (at('move')-.5, .7),
            (at('move'), .35), (at('v200')-.5, .25), (at('v200'), .9), (at('v300')-.5, .6), (at('sweat')-.2, .25), (at('sweat'), 1.1), (at('v350')-.5, .9), (at('v350')-.3, .15),
            (at('third'), 0)], .35, **show.ten)
    for k in show.flashes:                           # the lever of his headlights
        for off, tone in ((0, 1900), (.14, 1400)):
            q = clock(.05)
            put(fx, k+off, 1.3*(np.sin(tau*tone*q)+.7*noise(q, 1500, 6000))*np.exp(-q*120)*fade(q, .001, .01), .1)
    passby(fx, at('gt'), .22, 1, 1.6)
    for cue, power in (('v200', .6), ('v300', .85), ('v350', .95)):
        whoosh(fx, at(cue), power)
    q = clock(.16)                                   # into third: clack, and everything goes
    put(fx, at('schaltet')+.18, 3.2*(noise(q, 300, 2600)+np.sin(tau*170*q))*np.exp(-q*42)*fade(q, .001, .03))
    whoosh(fx, third+.05, 1.9)
    q = clock(arrive-third)
    put(fx, third, .55*np.sin(np.cumsum(1500+2600*(q/q[-1])**.6)*tau/rate)*fade(q, .1, .05)*(.3+.7*q/q[-1]), .2)       # turbo

    # The filling station: birds, a clock, a fork on china, then the Porsche coasting in.
    for begin, low, count, side in ((.15, 3400, 4, -.7), (1.3, 4200, 3, .6), (2.5, 3600, 5, -.5), (3.6, 4400, 3, .7), (5.0, 3500, 4, -.6), (6.8, 4100, 4, .6),
                                    (8.4, 3500, 4, -.7), (10., 4300, 3, .5)):
        for k in range(count):
            q = clock(.085)
            if arrive+begin+k*.125 < leave-.2:
                put(fx, arrive+begin+k*.125, .55*np.sin(np.cumsum(low*(1+.22*np.sin(np.pi*q/q[-1]))+k*70)*tau/rate)*fade(q, .012, .03), side)
    q = clock(leave-arrive)                          # a breeze, and the motorway behind the trees
    for side in (-.7, .7):
        put(fx, arrive, (.16*noise(q, 90, 420)+.07*noise(q, 500, 2600))*(1+.4*noise(q, .3, 2))*fade(q, .1, .05), side)
    for moment in (at('second')+.15, at('second')+1.05, at('what')+1.15, at('und.box')+.35):
        q = clock(.5)
        put(fx, moment, .55*(np.sin(tau*3120*q)+.6*np.sin(tau*5270*q)+.3*np.sin(tau*7900*q))*np.exp(-q*19)*fade(q, .001, .1), -.15)
    engine(fx, rolls-.3, at('what')-.3, [(rolls-.3, 1900), (rolls+.5, 1100), (at('what')-.3, 500)], [], [(rolls-.3, .2), (rolls+.4, .9), (at('what')-.75, .8), (at('what')-.45, 0)], .2, **show.ten)
    for k, m in enumerate((.42, .60, .74)):          # it coughs
        q = clock(.15)
        put(fx, rolls+m, 1.8*noise(q, 70, 900)*np.exp(-q*24)*fade(q, .002, .03), .25)
    q = clock(.6)
    put(fx, rolls+.45, .9*(noise(q, 900, 3200)+.6*np.sin(tau*(1250-350*q)*q))*np.exp(-q*4)*fade(q, .02, .2), .2)
    q = clock(leave-rolls)                           # and hisses
    put(fx, rolls, (.34*np.exp(-q*.55)+.06)*noise(q, 2600, 9000)*(1+.5*noise(q, 1, 6))*fade(q, .3, .05), .3)

    engine(fx, leave, length, [(leave, 2600), (at('question'), 3100), (length, 3300)], [], [(leave, .7), (length-.5, .7), (length, 0)], 0, **show.diesel)
    for moment, power in show.knocks(at):
        thud(fx, moment, 4.6*power)
        thud(fx, moment+.13, 2.4*power)
    return fx


def radio(tune):
    """Full in the race, silent at the station, thin on the way home, until he turns it up."""
    t = clock(length)
    thin = np.stack([band(tune[:, k], 350, 2600) for k in (0, 1)], 1)
    amount = np.interp(t, [0, leave, leave+.01, loud-.25, loud+.15, length], [0, 0, 1, 1, 0, 0])[:, None]
    sounding = np.interp(t, [0, arrive-.05, arrive+.03, leave, leave+.05, length], [1, 1, 0, 0, 1, 1])[:, None]
    push = db(np.interp(t, [0, at('v200')-.1, at('v200'), at('v300')-.1, at('v300'), length], [7, 8, 4, 2, 0, 3]))[:, None]
    return (tune*(1-amount)+.25*thin*amount)*sounding*push


if __name__ == '__main__':
    spoken = voice()
    presence = ndimage.maximum_filter1d(abs(spoken[:, 0]), size=7200)
    presence = ndimage.uniform_filter1d(np.clip(presence/.18, 0, 1), size=6900)[:, None]
    t = clock(length)
    calm = db(np.interp(t, [0, arrive, arrive+.2, leave, leave+.1, length], [0, 0, 7, 7, 0, 0]))[:, None]
    cars = level(bed())*db(-23.5-5*presence)*calm
    tune = radio(level(music())*db(-21-5*presence))
    spoken = level(spoken)*db(-16)
    for name, track in (('voice', spoken), ('cars', cars), ('music', tune)):
        save(name, track)
    print_mix(show.title, [spoken, cars, tune])
    print_mix(show.title+'-ohne-Musik', [spoken, cars])
