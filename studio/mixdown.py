"""Stereo soundtrack: Voice B, three engines and the episode's original music."""
from pathlib import Path
import subprocess as sp
import sys

import numpy as np
from scipy import ndimage, signal

sys.path.append(str(Path(__file__).resolve().parent.parent/'mix'))
import sound  # noqa: E402
from episode import show  # noqa: E402
from timeline import build, length  # noqa: E402

sound.n = round(length*sound.rate)
from sound import band, clock, db, empty, env, fade, level, n, noise, passby, print_mix, put, rate, rng, room, save, tau  # noqa: E402

from direction import at, park, pass1, pass2, speed, yield1, yield2  # noqa: E402

bar = 240/138
# The bars where the rival is named, the winner takes over, and the last chord falls.
rise, lift, last = getattr(show, 'bars', (12, getattr(show, 'lift', 22), 30))
drop = 4.
grid = lambda k: drop+k*bar  # noqa: E731   bar 12 lands exactly on the rival's name


# The engine scores below were written against these moments; `when` moves them to this episode's cues.
written = [0, 4.85, 7.96, 10.53, 14.37, 16.98, 20.94, 24.09, 26.05, 29.5, 33.54, 36.65, 38.4, 41.25, 43.1, 44.75, 47.14,
           49.4, 51.42, 53.61, 55.96, 60]
actual = [0, *(at(c) for c in ('hero', 'hero.engine', 'hero.power', 'hero.sprint', 'cruise', 'sudden', 'rival', 'rival.engine',
                               'rival.stats', 'rival.sprint')), yield1, pass1, yield2, pass2,
          *(at(c) for c in ('winner', 'winner.engine', 'winner.power', 'gag', 'lane', 'forever')), length]
assert np.all(np.diff(actual) > 0), actual
when = lambda t: float(np.interp(t, written, actual))  # noqa: E731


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
    six = bar/16
    calm = {-3, -2, -1, rise-3, rise-2, rise-1, lift-2, lift-1, last, last+1, last+2}
    for k in range(-3, last+2):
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
    for k in (0, rise, lift):               # rising noise and snare roll into each drop, then a crash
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
    pumping = np.isin(np.floor((t-drop)/bar).astype(int), [k for k in range(-3, last+3) if k not in calm])
    duck = np.where(pumping, .3+.7*np.minimum(1, beat/.55)**1.4, 1.)
    echo = np.zeros_like(lead)
    for i in (1, 2, 3):
        shift = round(i*3*six*rate)
        echo[shift:] += (lead[:, ::-1] if i % 2 else lead)[:-shift]*.42**i
    wet = keys+lead+echo
    wet += .3*room(wet, 1.7, .03)
    return (wet*duck[:, None]+kit+low)*env(t, [(0, 0), (.4, .6), (3.6, .8), (4, 1), (length-4, 1), (length-2.4, .75), (length-.4, 0), (length, 0)])[:, None]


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
