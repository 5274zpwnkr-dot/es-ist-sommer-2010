"""Blocking, camera and cut list, all tied to cues in the script. Metres; y points down the road."""
from bisect import bisect_right
import json

import numpy as np

from episode import show
from timeline import length

timing = json.load(open('timing.json'))
at = timing['cues'].__getitem__
speed = show.speed/3.6

# The hero yields to the rival; the rival yields to the winner.
yield1 = at('yield.now')-.15
pass1 = yield1+1.75
yield2 = at('rival.yield')-.1
pass2 = at('over')+1.15


# From here on the winner is parked in a lay-by and the road stands still.
park = show.parked(at) if hasattr(show, 'parked') else float('inf')


def road(t):
    """Metres of road the hero has covered, at second t."""
    return min(t, park)*speed


def smooth(x):
    x = min(max(x, 0.), 1.)
    return x*x*(3-2*x)


def track(t):
    """Lane offset and road position of the three cars, relative to the hero."""
    if hasattr(show, 'prologue') and t < at('year')-.15:       # the winner already fills the mirror
        return np.array([[0, 0, 0], [0, -900, 0], [0, show.prologue(at, t), 0]], float)
    if t >= park:
        return np.array([[0, -900, 0], [0, -900, 0], [20.05, 0, 0]], float)
    hero = 3.7*smooth((t-yield1)/1.35)
    rival = 3.7*smooth((t-yield2)/1.3)
    second = np.interp(t, [0, at('sudden')-1, at('flash'), at('mirror')+.6, at('rival.engine'), at('yield'), pass1-.25,
                           pass1+.45, pass1+1.4, pass1+4, length],
                       [-420, -120, -58, -30, -17, -12.5, 0, 8.5, 13, 16, 15])
    third = np.interp(t, [0, pass1, at('but'), at('must'), at('right'), pass2, pass2+1.4, at('winner.fuel'),
                          at('lane'), at('forever'), length],
                      [-900, -300, -85, -30, -13, 0, 8, 11, 13, 16, 25])
    return np.array([[hero, 0., 0.], [rival, second, 0.], [0., second+third, 0.]])


h, r, g = show.roofs
# start, car, camera from -> to, aim from -> to, vertical field of view, shutter samples
# An episode with fewer words brings its own shots.
shots = show.middle(at, yield1, pass1, yield2, pass2) if hasattr(show, 'middle') else [
    (0 if not hasattr(show, 'opening') else at('year')-.15, 0, (13, -52, 62), (3.2, -17, 9), (-3, 12, 0), (.2, 3, .5), 60, 1),
    (at('road')-.12, 0, (-1.2, 21, 7.5), (.8, 11.5, 2.2), (.4, 0, .4), (0, .3, .5), 54, 1),
    (at('autobahn')-.1, 0, (2.9, -6.6, .7), (1.2, -6.0, 1.3), (0, -.3, .6), (0, -.6, .7), 55, 2),
    (at('hero')-.1, 0, (2.5, 7.0, 1.3), (.5, 5.5, .72), (0, .6, .6), (0, 1.5, .56), 54, 2),
    (at('hero.model')-.05, 0, (5.6, 5.0, 1.25), (6.9, .8, .95), (0, .3, .6), (0, .05, .58), 55, 3),
    (at('hero.engine')-.1, 0, (1.6, 5.1, 2.35), (.4, 4.5, 1.85), (0, 1.1, .8), (0, 1.4, .72), 50, 2),
    (at('hero.size')+.45, 0, (3.3, 3.0, .74), (2.7, .95, .42), (.78, 1.3, .43), (.78, 1.36, .33), 52, 5),
    (at('hero.power')+.65, 0, (-1.2, -5.2, .62), (.7, -4.7, .55), (-.1, -1.9, .62), (.1, -2, .62), 54, 2),
    (at('hero.torque')+.35, 0, (1.1, 5.0, 1.0), (-.1, 4.2, .72), (.2, 1.8, .6), (0, 2, .52), 50, 2),
    (at('hero.sprint')-.1, 0, (.3, -7.4, .6), (-.2, -11.6, 2.1), (0, 0, .65), (0, 1.2, .65), 53, 2),
    (at('hero.hundred')+.35, 0, (7.4, .8, 1.0), (7.6, -3.6, 1.2), (0, .2, .58), (0, -.2, .58), 57, 4),
    (at('cruise.speed')-.15, 0, (.1, .55, h+.2), (-.25, .55, h+.13), (0, 16, .3), (0, 24, .5), 63, 1),
    (at('sudden')-.75, 0, (-1.16, -.35, .98), (-1.18, -.8, .94), (-.16, -24, .78), (-.22, -17, .72), 47, 2),
    (at('mirror')-.2, 0, (0, -2.6, 1.12), (.2, -2.6, .95), (0, -17, .72), (0, -13, .66), 36, 1),
    (at('rival')-.25, 1, (2.2, 9.6, 1.3), (.6, 6.4, .7), (0, .1, .65), (0, .6, .56), 50, 2),
    (at('rival.model')+.1, 1, (6.2, 3.4, .95), (4.7, 5.9, 1.4), (0, .1, .58), (0, .3, .58), 56, 3),
    (at('rival.engine')-.1, 1, (-.9, -4.9, 2.3), (.35, -4.2, 1.75), (0, -1.1, .8), (0, -1.4, .78), 50, 2),
    (at('rival.size')-.1, 1, (1.8, -5.9, .8), (.3, -5.6, .62), (0, -.6, .62), (0, -1, .6), 52, 2),
    (at('rival.liter')+.35, 1, (1.7, 4.7, .82), (.2, 4.0, .62), (.35, 1.8, .55), (.1, 2, .5), 52, 2),
    (at('rival.power')+.15, 1, (6.4, -2.6, 1.1), (6.9, 1.6, .8), (0, -.1, .58), (0, .1, .56), 56, 3),
    (at('rival.torque')-.1, 1, (1.5, 5.0, 1.45), (.95, 4.1, 1.0), (.35, 1.4, .6), (.45, 1.75, .56), 47, 2),
    (at('rival.sprint')-.1, 1, (3.4, -.1, .72), (2.8, -2.0, .44), (.8, -1.1, .45), (.8, -1.25, .36), 54, 6),
    (at('rival.hundred')-.05, 1, (-.3, -6.2, .6), (.4, -8.4, .9), (0, -.6, .6), (0, 0, .6), 52, 2),
    (at('yield')-.2, 0, (1.2, -25, 19), (2.2, -19, 17), (1.5, -3.5, 0), (1.7, -2, 0), 58, 1),
    (pass1-.1, 0, (.2, .55, h+.18), (.1, .55, h+.12), (-2.0, 11, .5), (-2.6, 19, .55), 64, 1),
    (at('but')-.65, 1, (1.9, 7.4, 1.0), (.4, 6.0, .75), (0, 0, .6), (0, .5, .56), 50, 2),
    (at('must')-.3, 1, (-1.16, -.2, 1.0), (-1.18, -.75, .95), (-.2, -20, .95), (-.25, -13, .8), 47, 2),
    (at('right')-.1, 1, (1.2, -25, 18), (2.2, -18, 16), (1.6, -4, 0), (1.7, -1, 0), 58, 1),
]
# How the winner is shown; an episode can bring its own opening and ending.
ending = [] if hasattr(show, 'ending') else [
    (pass2+.35, 2, (2.2, 9.4, 1.4), (.9, 6.8, .95), (0, .1, .86), (0, .5, .84), 50, 2),
    (at('winner')-.25, 2, (.3, 5.9, 1.05), (-.15, 5.0, .9), (0, 1.4, .86), (0, 1.8, .84), 48, 2),
    (at('winner.model')-.1, 2, (5.6, 5.0, 1.5), (6.7, .2, 1.05), (0, .3, .8), (0, 0, .8), 56, 3),
    (at('winner.engine')-.1, 2, (2.0, 4.6, 1.0), (.8, 4.2, .78), (.42, 1.8, .66), (.3, 1.95, .64), 46, 2),
    (at('winner.fuel')-.1, 2, (-1.5, -6.3, .7), (.6, -6.1, .85), (0, -.6, .82), (0, -.4, .86), 53, 2),
    (at('winner.power')-.1, 2, (3.3, 2.7, .7), (2.6, .85, .42), (.75, 1.16, .42), (.75, 1.21, .32), 52, 6),
    (at('gag')-.35, 2, (1.5, 4.0, g+.5), (.35, 3.1, g+.22), (0, 0, g+.08), (0, 0, g+.1), 44, 2),
    (at('gag2')-.2, 2, (-.2, -6.2, 1.5), (.1, -4.3, 1.28), (0, -1.6, 1.08), (0, -1.7, 1.12), 45, 2),
    (at('lane')-.35, 2, (2.3, 9.4, 1.8), (1.9, 7.6, 1.15), (.85, -2, .8), (.6, -2, .85), 52, 2),
    (at('belongs')+.3, 2, (.05, .45, g+.16), (-.1, .45, g+.12), (0, 18, .5), (0, 26, .6), 61, 1),
    (at('forever')-.3, 2, (.9, -8.2, 1.4), (.2, -66, 33), (0, 0, .9), (1.2, -9, 0), 50, 1),
]
shots = [*getattr(show, 'opening', []), *shots]+(show.ending(at, pass2) if hasattr(show, 'ending') else ending)
# A shorter script leaves less room: skip a shot whose moment coincides with the next one.
shots = [row for row, after in zip(shots, [*shots[1:], (length,)]) if after[0]-row[0] > .05]
cuts = [row[0] for row in shots]+[length]
assert min(np.diff(cuts)) > .4, [(round(c, 2), round(d, 2)) for c, d in zip(cuts, np.diff(cuts)) if d <= .4]


def setup(t):
    i = bisect_right(cuts, t)-1
    begin, car, a, b, c, d, angle, samples = shots[i]
    f = (t-begin)/(cuts[i+1]-begin)
    if a[2] == 62:                      # the drop from the sky
        f = 1-(1-f)**1.55
    if i == len(shots)-1:
        f = smooth(f)
    origin = track(t)[car]*[1, 0, 0]
    eye = np.array(a)*(1-f)+np.array(b)*f+origin
    target = np.array(c)*(1-f)+np.array(d)*f+origin
    return i, car, eye, target, angle, samples
