"""Instruments every soundtrack shares: the narrator's studio chain, engines and the music machine.

A soundtrack may move `when` (the clock its engine scores were written against), `drop` and `bars`.
"""
from pathlib import Path
import subprocess as sp
import sys

import numpy as np
from scipy import ndimage

sys.path.append(str(Path(__file__).resolve().parent.parent/'mix'))
import sound  # noqa: E402
from episode import show  # noqa: E402
from timeline import build, length  # noqa: E402

sound.n = round(length*sound.rate)
from sound import band, clock, empty, env, fade, level, n, noise, put, rate, rng, room, tau  # noqa: E402

bar = 240/138
drop = 4.
# The bars where the rival is named, the winner takes over, and the last chord falls.
bars = getattr(show, 'bars', (12, getattr(show, 'lift', 22), 30))


def when(t):
    return t


def grid(k):                            # bar 12 lands exactly on the rival's name
    return drop+k*bar


def voice():
    dry = np.zeros(n)
    for x, start in build()[0]:
        t = np.arange(len(x))/rate
        i = round(start*rate)
        x, t, i = x[max(0, -i):], t[max(0, -i):], max(0, i)
        dry[i:i+len(x)] += x*fade(t, .006, .02)
    # Studio chain close to the approved session: clean lows, presence, gentle compression.
    chain = ('highpass=f=72,equalizer=f=150:t=q:w=0.9:g=1,equalizer=f=430:t=q:w=1:g=-2,'
             'equalizer=f=3400:t=q:w=0.8:g=4,treble=g=4:f=7500,'
             'acompressor=threshold=0.07:ratio=3:attack=8:release=110:makeup=2')
    raw = sp.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(rate), '-ac', '1', '-i', '-', '-af', chain,
                  '-f', 'f32le', '-'], input=(dry/abs(dry).max()*.6).astype('f4').tobytes(),
                 stdout=sp.PIPE, check=True).stdout
    x = np.frombuffer(raw, 'f4')[:n].astype(float)
    x = np.pad(x, (0, n-len(x)))
    hiss = band(x, 5200, 10800)
    energy = np.sqrt(np.maximum(0, ndimage.uniform_filter1d(hiss**2, 960)))
    x -= hiss*.4*np.clip((energy-.02)/.05, 0, 1)
    out = np.repeat(x[:, None], 2, 1)
    return out+.055*room(out, .27, .016)


def engine(bus, start, end, keys, shifts, profile, pan, orders, growl, revs=1., clatter=0., turbo=0.):
    start, end = when(start), when(end)
    keys = [(when(a), b*revs) for a, b in keys]
    profile = [(when(a), b) for a, b in profile]
    shifts = [when(a) for a in shifts]
    t = clock(end-start)
    now = t+start
    rpm = env(now, keys)*(1+.002*noise(t, 2, 12)+.003*noise(t, 18, 85))
    throttle = np.ones_like(t)
    for shift in shifts:
        throttle -= .84*np.exp(-((now-shift)/.064)**2)
        q = clock(.23)
        put(bus, shift+.012, .8*(noise(q, 75, 210)*np.exp(-q*23)+.2*noise(q, 480, 2300)*np.exp(-q*32))*fade(q, .004), pan)
        if turbo:
            q = clock(.5)
            put(bus, shift+.03, turbo*1.5*noise(q, 1500, 5200)*np.exp(-7*q)*fade(q, .015), pan)
    phase = np.cumsum(rpm/120)*tau/rate
    tone = np.zeros_like(t)
    for order, power in orders:
        drift = noise(t, 3, 44)
        tone += power*(1+.18*drift)*np.sin(phase*order+.24*drift+rng.uniform(0, tau))
    tone = np.tanh(.94*tone)
    sound = band(tone, *growl)+.3*(.84+.44*tone)*noise(t, 66, 680)+.06*noise(t, 800, 2300)
    if clatter:
        knock = np.clip(np.sin(phase*4), 0, 1)**6+.55*np.clip(np.sin(phase*4+2.1), 0, 1)**9
        sound = level(sound)+clatter*level(noise(t, 900, 3600)*knock)
    if turbo:
        load = np.clip((rpm-2500)/4000, 0, 1)
        sound = level(sound)+turbo*load*(noise(t, 1800, 6500)*.5+.25*np.sin(np.cumsum(2300+3100*load)*tau/rate))
    put(bus, start, level(sound)*throttle*env(now, profile)*fade(t, .35, .4), pan)


def pitch(midi):
    return 440*2**((midi-69)/12)


def saw(t, midi, bright, detune=(-.11, -.045, 0, .05, .12)):
    """Band-limited detuned saw stack; brightness sets how fast the harmonics fall away."""
    out = np.zeros((len(t), 2))
    for i, d in enumerate(detune):
        f = pitch(midi+d)
        start = rng.uniform(0, tau)
        wave = sum(np.sin(tau*f*k*t+start*k)/k*np.exp(-f*k/bright) for k in range(1, int(min(28, 9000/f))+1))
        side = (i/max(1, len(detune)-1)-.5)*1.5
        out += wave[:, None]*[np.cos((side+1)*np.pi/4), np.sin((side+1)*np.pi/4)]
    return out/len(detune)


def lay(bus, start, x):
    i = round(start*rate)
    a, b = max(0, -i), min(len(x), n-i)
    if b > a:
        bus[i+a:i+b] += x[a:b]


def music():
    keys, lead, kit, low = empty(), empty(), empty(), empty()
    chords, hook = show.chords, show.hook
    rise, lift, last = bars
    first = min(-3, -int(np.ceil((drop-.5)/bar)))
    six = bar/16
    calm = {*range(first, 0), rise-3, rise-2, rise-1, lift-2, lift-1, last, last+1, last+2}
    for k in range(first, last+2):
        root, chord = chords[k % 4]
        start, soft = grid(k), k in calm
        q = clock(bar+.35)
        for m in chord:
            lay(keys, start, saw(q, m, 900 if soft else 2100)*fade(q, .05, .33)[:, None]*(.26 if soft else .2))
        # Rolling sixteenth-note arpeggio, opening up as each build progresses.
        opening = 700 if k < 0 else 1500+1900*min(1, (k % 12)/8)
        for s in range(16):
            if k >= last and s > 0:
                break
            m = chord[show.arpeggio[s % 4]]+12*(s % 3 == 2)+12
            q = clock(.2)
            put(lead, start+s*six, saw(q, m, opening, (0,))[:, 0]*np.exp(-q*17)*fade(q, .003, .03)*.34, .55*(-1)**s)
        if rise <= k < lift-2 or lift <= k < last:
            for s, m, long in hook[k % 4]:
                q = clock(long*six+.12)
                lay(lead, start+s*six, saw(q, m, 3000)*(fade(q, .008, .12)*np.exp(-q*.9))[:, None]*.44)
        if soft:
            continue
        for b in range(4):
            beat = start+b*bar/4
            q = clock(.33)
            kick = np.sin(tau*(49*q+3.4*(1-np.exp(-q*38))))*np.exp(-q*9)+.18*noise(q, 1800, 6000)*np.exp(-q*160)
            put(kit, beat, 1.75*kick*fade(q, .001, .08))
            for off in (.5, .75) if b % 2 else (.5,):
                q = clock(.2)
                f = pitch(root)
                tone = sum(np.sin(tau*f*h*q)/h for h in range(1, 7))
                put(low, beat+off*bar/4, tone*fade(q, .006, .05)*np.exp(-q*4)*.85)
            q = clock(.16)
            put(kit, beat+bar/8, noise(q, 6800, 13500)*.36*np.exp(-17*q)*fade(q, .002), .1)
            for s in range(4):
                q = clock(.05)
                put(kit, beat+s*six, noise(q, 8000, 14000)*.1*np.exp(-60*q)*fade(q, .001, .01), -.35)
            if b % 2:
                q = clock(.24)
                hit = sum(np.exp(-np.maximum(q-d, 0)*85)*(q > d) for d in (0, .011, .022))+.35*np.exp(-15*q)
                put(kit, beat, .5*noise(q, 900, 7000)*hit*fade(q, .002), 0)
    for k in dict.fromkeys((0, rise, lift)):               # rising noise and snare roll into each drop, then a crash
        q = clock(bar*1.5)
        put(kit, grid(k)-bar*1.5, noise(q, 1500, 9000)*(q/q[-1])**2.4*.34*fade(q, .01, .02))
        for s in range(16):
            r = clock(.09)
            put(kit, grid(k)-bar+s*six, noise(r, 300, 5200)*np.exp(-r*42)*fade(r, .001, .01)*(.05+.33*(s/15)**1.6), .15*(-1)**s)
        q = clock(2.2)
        put(kit, grid(k), noise(q, 4200, 13000)*np.exp(-q*2.3)*.4*fade(q, .002, .4), .2)
    q = clock(3.6)
    for m in show.last_chord:
        lay(keys, grid(last), saw(q, m, 1500)*(fade(q, .01, 2.4)*np.exp(-q*.8))[:, None]*.3)
    t = clock(length)
    beat = ((t-drop) % (bar/4))/(bar/4)
    pumping = np.isin(np.floor((t-drop)/bar).astype(int), [k for k in range(first, last+3) if k not in calm])
    duck = np.where(pumping, .3+.7*np.minimum(1, beat/.55)**1.4, 1.)
    echo = np.zeros_like(lead)
    for i in (1, 2, 3):
        shift = round(i*3*six*rate)
        echo[shift:] += (lead[:, ::-1] if i % 2 else lead)[:-shift]*.42**i
    wet = keys+lead+echo
    wet += .3*room(wet, 1.7, .03)
    return (wet*duck[:, None]+kit+low)*env(t, [(0, 0), (.4, .6), (3.6, .8), (4, 1), (length-4, 1), (length-2.4, .75), (length-.4, 0), (length, 0)])[:, None]
