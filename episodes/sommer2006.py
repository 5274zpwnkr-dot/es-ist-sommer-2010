"""Sommer 2006: Lamborghini Murcielago, Bugatti Veyron, and the man from Hilti, who has an appointment today.

Every caption is (shown, spoken) or (shown, spoken, cue); cameras, panels and sound follow the cues.
"""
year = '2006'
seed = 2006
title = 'Sommer-2006-Hilti'
speed = 240                                          # km/h

# Five recordings of a few lines each: (line, words).
script = [
    [('hook', [('Der', 'Der'), ('Mann', 'Mann'), ('von', 'von'), ('Hilti', 'Hilti.', 'hook.name')]),
     ('who', [('Heute', 'Heute'), ('hat', 'hat'), ('er', 'er'), ('einen', 'einen'), ('Termin', 'Termin.', 'who.date')]),
     ('year', [('Sommer', 'Sommer'), ('2006', 'zweitausendsechs.')]),
     ('road', [('Deutsche', 'Deutsche'), ('Autobahn', 'Autobahn.', 'autobahn')])],
    [('hero', [('Du', 'Du'), ('fährst', 'fährst'), ('einen', 'einen'), ('Lamborghini', 'Lamborghini', 'hero.name'),
               ('Murciélago', 'Mursiélago.', 'hero.model')]),
     ('hero.power', [('580', 'Fünfhundertachtzig'), ('PS', 'P S.', 'hero.ps')]),
     ('cruise', [('Linke', 'Linke'), ('Spur', 'Spur.')])],
    [('sudden', [('Plötzlich', 'Plötzlich:')]),
     ('flash', [('Linker', 'Linker'), ('Blinker', 'Blinker'), ('im', 'im'), ('Rückspiegel', 'Rückspiegel.', 'mirror')]),
     ('rival', [('Ein', 'Ein'), ('Bugatti', 'Bugatti', 'rival.name'), ('Veyron', 'Veyron.', 'rival.model')]),
     ('rival.stats', [('1001', 'Tausendeins', 'rival.power'), ('PS', 'P S.', 'rival.ps')]),
     ('rival.sprint', [('Spitze', 'Spitze:'), ('407', 'vierhundertsieben.', 'rival.hundred')])],
    [('yield', [('Du', 'Du'), ('machst', 'machst'), ('Platz', 'Platz.', 'yield.now')]),
     ('but', [('Doch', 'Doch'), ('selbst', 'selbst'), ('der', 'der'), ('Bugatti', 'Bugatti'), ('muss', 'muss', 'must'),
              ('rechts', 'rechts', 'right'), ('rüber', 'rüber.', 'over')]),
     ('winner', [('Ein', 'Ein'), ('Volkswagen', 'Volkswagen', 'winner.name'), ('Passat', 'Passat', 'winner.model'),
                 ('Kombi', 'Kombi.', 'winner.body')]),
     ('red', [('Rot', 'Rot.')]),
     ('winner.engine', [('1,9', 'Eins Komma neun'), ('Liter', 'Liter'), ('TDI', 'T D I.', 'winner.fuel')]),
     ('winner.power', [('130', 'Hundertdreißig'), ('PS', 'P S.', 'winner.ps')])],
    [('man', [('Der', 'Der'), ('Mann', 'Mann'), ('von', 'von'), ('Hilti', 'Hilti.', 'man.name')]),
     ('hand', [('Letztes', 'Letztes'), ('Mal', 'Mal:'), ('eine', 'eine', 'hand.one'), ('Hand', 'Hand'), ('am', 'am'),
               ('Lenkrad', 'Lenkrad.', 'wheel')]),
     ('other', [('Heute', 'Heute:'), ('beide', 'beide.', 'both')]),
     ('boot', [('Auf', 'Auf'), ('dem', 'dem'), ('Beifahrersitz', 'Beifahrersitz:', 'seat'), ('ein', 'ein'),
               ('Bohrhammer', 'Bohrhammer.', 'drill')]),
     ('belt', [('Angeschnallt', 'Angeschnallt.')]),
     ('date', [('Und', 'Und'), ('der', 'der'), ('Termin', 'Termin?', 'termin')]),
     ('always', [('Mittagspause', 'Mittagspause.', 'lunch')])],
]
cars = ['lamborghini', 'veyron', 'termin', 'traffic']           # hero, rival, winner, background traffic
props = ['pause', 'parking']                                    # the same Passat at lunch, and the sign beside it
sources = {'lamborghini': '2bb7c28088064b1bbbcf79eb2045a91b', 'undercover': '7d552961613347118410a98ae9083a6e',
           'golf': '3e40ac80ec044394999715a18e2dbe33', 'heads': '355aa1074b38452d92176f90a1aa8bb2',
           'manbody': 'db6fee7eeda44d4a9e330faa33ca93d2', 'roll': '309a8e150acc4185aa26dd33d803ea93',
           'te50': 'd202df2858274908839dfaa57f321370'}          # Sketchfab; the Veyron comes from the release Assets-2001

credits = ('Lamborghini Murcielago by Alex.Ka. (CC BY-NC 4.0), Bugatti Veyron by David_Holiday, Hilti TE50 by JMCreative, '
           'heads by Jungle Jim, clothed body by bettarello, bread roll by plaggy, VW Golf IV by vasilebetivu62 (all CC BY 4.0), '
           'VW Passat Variant by KrStolorz')

# Specification panels: line of the script -> rows of (cue, label, value).
panels = {
    'hero': [('hero.name', 'LAMBORGHINI', 'MURCIÉLAGO')],
    'hero.power': [('hero.power', 'LEISTUNG', '580 PS'), ('hero.torque', 'MOTOR', 'V12')],
    'rival': [('rival.name', 'BUGATTI', 'VEYRON')],
    'rival.stats': [('rival.power', 'LEISTUNG', '1001 PS'), ('rival.torque', 'MOTOR', 'W16')],
    'rival.sprint': [('rival.hundred', 'TOPSPEED', '407 km/h')],
    'winner': [('winner.name', 'VOLKSWAGEN', 'PASSAT KOMBI')],
    'winner.engine': [('winner.engine', 'MOTOR', '1,9 L TDI')],
    'winner.power': [('winner.power', 'LEISTUNG', '130 PS')],
    'man': [('man', 'FAHRER', 'MANN VON HILTI')],
    'hand': [('hand.one', 'LETZTES MAL', 'EINE HAND')],
    'other': [('both', 'HEUTE', 'BEIDE HÄNDE')],
    'boot': [('drill', 'BEIFAHRER', 'HILTI TE 50')],
    'always': [('lunch', 'TERMIN', 'MITTAGSPAUSE')],
}
bright = {'HILTI', 'TERMIN', '2006', 'LAMBORGHINI', '580', 'BUGATTI', '1001', 'PASSAT', 'ROT', 'BEIDE', 'BOHRHAMMER',
          'ANGESCHNALLT', 'MITTAGSPAUSE'}
teaser = ('DER MANN VON HILTI', 'HAT EINEN TERMIN')
moments = {'hero.engine': ('hero.model', .02), 'hero.torque': ('hero.ps', .15), 'hero.sprint': ('hero.ps', .2),
           'rival.engine': ('rival.model', .2), 'rival.torque': ('rival.ps', .15), 'rival.yield': ('must', .1),
           'gag': ('man', 0.), 'lane': ('boot', 0.), 'forever': ('always', 0.)}
pauses = dict(hook=.12, who=.3, year=.5, road=.2, sudden=1., flash=.2, rival=.55, but=2.2, winner=1.6, red=.3, man=.6, hand=.45,
              other=.4, boot=.5, belt=.35, date=.7, always=.75)
until = lambda at: {'hero.power': at('sudden')-.35, 'other': at('boot')-.15, 'boot': at('date')-.15}  # noqa: E731
reveal = True


def parked(at):
    return round(at('always')*30-4.5)/30    # between two pictures


def double(at, t):
    """Last time he held a roll, and he does again at lunch; in between both hands are on the wheel."""
    return 4 if t >= parked(at) or at('hand')-.1 <= t < at('both')-.14 else 2


def roadside(at, road):
    return [(5, 14.6, road(at('always'))-9.)]


def prologue(at, t):
    """How far behind your bumper the Passat is while the first words fall."""
    f = min(t/at('who'), 1.)
    return -13.5+4.1*(1-(1-f)**2)


def ease(t, a, b):
    x = min(max((t-a)/(b-a), 0.), 1.)
    return x*x*(3-2*x)


def acting(at, t):
    """(nod, tilt, turn) of the driver's head, the second head, and whether his eyes are shut, at second t."""
    from math import sin
    if t >= parked(at):                  # lunch: a happy nod, and a look at his colleague
        look = ease(t, at('always')+1.25, at('always')+1.7)-ease(t, at('always')+2.7, at('always')+3.1)
        return (.05*sin(3.1*t), .03*sin(1.6*t), -.75*look+.03*sin(.9*t)), (0., 0., 0.), (t % 2.1) < .13
    # In a hurry he looks at nothing but the road, not even at a Bugatti.
    return (.05+.006*sin(5.1*t), .005*sin(4.3*t), .012*sin(1.7*t)), (0., 0., 0.), (t % 4.9) < .10


def chewing(at, t):
    from math import pi, sin
    return .011*max(0., sin(2*pi*1.55*t)) if t >= parked(at) else 0.


opening = [(0, 0, (.05, -2.5, 1.02), (-.05, -2.5, .98), (0, -14, .82), (0, -10.5, .84), 33, 1)]


def middle(at, yield1, pass1, yield2, pass2):
    return [
        (at('who')-.12, 2, (.62, 4.3, 1.5), (.25, 3.8, 1.46), (-.10, 1.1, .95), (-.14, 1.0, .92), 35, 1),
        (at('year')-.15, 0, (13, -52, 62), (3.2, -17, 9), (-3, 12, 0), (.2, 3, .5), 60, 1),
        (at('hero')-.3, 0, (2.5, 7.0, 1.25), (.5, 5.5, .74), (0, .6, .58), (0, 1.4, .54), 54, 2),
        (at('hero.model')-.05, 0, (5.8, 5.0, 1.2), (7.1, .8, .9), (0, .3, .56), (0, .05, .54), 55, 3),
        (at('hero.power')-.1, 0, (3.4, 3.0, .74), (2.8, .95, .42), (.80, 1.3, .41), (.80, 1.34, .32), 52, 5),
        (at('hero.ps')+.1, 0, (-1.2, -5.5, .78), (.7, -5.0, .70), (-.1, -1.9, .62), (.1, -2, .62), 54, 2),
        (at('cruise')-.12, 0, (.1, .55, 1.33), (-.2, .55, 1.28), (0, 16, .3), (0, 24, .5), 63, 1),
        (at('sudden')-.35, 0, (-1.32, -.35, .98), (-1.34, -.8, .94), (-.16, -24, .78), (-.22, -17, .72), 47, 2),
        (at('mirror')-.2, 0, (0, -2.6, 1.12), (.2, -2.6, .97), (0, -17, .74), (0, -13, .68), 36, 1),
        (at('rival')-.25, 1, (2.2, 8.6, 1.3), (.6, 5.9, .82), (0, .1, .62), (0, .7, .58), 50, 2),
        (at('rival.model')-.05, 1, (6.4, 3.4, .95), (5.0, 5.9, 1.4), (0, .1, .6), (0, .3, .6), 56, 3),
        (at('rival.power')-.1, 1, (2.0, -6.0, .95), (.5, -5.6, .72), (0, -.6, .62), (0, -1, .58), 52, 2),
        (at('rival.torque')-.1, 1, (1.7, 5.0, 1.1), (.9, 4.2, .85), (.35, 1.7, .6), (.42, 1.9, .56), 47, 2),
        (at('rival.sprint')-.05, 1, (3.5, 3.0, .74), (2.8, 1.25, .46), (.90, 1.46, .45), (.90, 1.50, .37), 54, 6),
        (at('rival.hundred')-.05, 1, (-.3, -6.2, .7), (.4, -8.4, 1.0), (0, -.6, .6), (0, 0, .6), 52, 2),
        (at('yield')-.2, 0, (1.2, -25, 19), (2.2, -19, 17), (1.5, -3.5, 0), (1.7, -2, 0), 58, 1),
        (pass1-.1, 0, (.2, .55, 1.32), (.1, .55, 1.28), (-2.0, 11, .5), (-2.6, 19, .55), 64, 1),
        (at('but')-.4, 1, (-1.38, -.2, 1.08), (-1.40, -.75, 1.02), (-.2, -20, .95), (-.25, -13, .85), 44, 2),
        (at('right')-.1, 1, (1.2, -25, 18), (2.2, -18, 16), (1.6, -4, 0), (1.7, -1, 0), 58, 1),
    ]


def ending(at, pass2):
    return [
        (pass2-.5, 2, (.75, 7.3, 1.85), (.65, 6.7, 1.7), (.80, 0, .92), (.72, 0, .95), 46, 1),
        (at('winner.name')-.06, 2, (1.9, 7.6, 1.5), (.5, 5.4, 1.35), (0, .6, .86), (0, 1.1, .92), 46, 2),
        (at('winner.model')-.08, 2, (5.8, 5.0, 1.5), (6.6, .6, 1.05), (0, .3, .8), (0, .15, .8), 54, 3),
        (at('red')-.1, 2, (.25, 5.0, 2.0), (0, 3.9, 1.7), (0, 1.75, .85), (0, 1.6, .9), 40, 2),
        (at('winner.engine')-.1, 2, (-1.5, -6.5, .8), (.6, -6.3, .95), (0, -.6, .82), (0, -.4, .86), 53, 2),
        (at('winner.power')-.1, 2, (3.3, 2.9, .7), (2.6, 1.05, .42), (.75, 1.33, .42), (.75, 1.38, .32), 52, 6),
        (at('man')-.1, 2, (.35, 2.9, 1.42), (-.12, 2.3, 1.34), (-.30, 0, 1.05), (-.36, 0, 1.08), 25, 1),
        (at('hand')-.1, 2, (.03, -.66, 1.27), (-.02, -.56, 1.24), (-.25, .9, .90), (-.27, .9, .92), 60, 1),
        (at('both')-.14, 2, (-.38, -.02, 1.26), (-.40, .03, 1.22), (-.405, .48, .98), (-.405, .48, .97), 90, 1),
        (at('boot')-.1, 2, (-.10, 1.28, 1.24), (.10, 1.15, 1.22), (.34, 0, .98), (.36, 0, .96), 42, 1),
        (at('belt')-.1, 2, (.16, .92, 1.16), (.20, .84, 1.12), (.38, .1, .88), (.38, .1, .86), 40, 1),
        (at('date')-.1, 2, (-.10, 2.1, 1.28), (-.28, 1.6, 1.22), (-.37, 0, 1.11), (-.385, 0, 1.12), 21, 1),
        (parked(at), 2, (2.5, 7.4, 2.0), (1.35, 5.3, 1.7), (-.12, .8, .92), (-.16, .8, .98), 42, 1),
    ]


# Headlights (sideways, forward, up), roof height and left indicators of the two pushers, in metres.
lamps = [(.70, 1.75, .56), (.70, 1.80, .62), (.60, 2.10, .66)]
roofs = [1.13, 1.20, 1.46]
indicators = [(.80, 1.80, .62), (.78, 2.02, .66)]

# Engine notes: (order, strength) per two crankshaft turns, tone range in Hz, revs against the template.
sounds = [
    dict(orders=[(6, .8), (12, 1), (18, .55), (24, .5), (30, .2), (36, .14)], growl=(90, 3200), revs=.98),
    dict(orders=[(4, .5), (8, 1), (12, .5), (16, .7), (24, .3)], growl=(65, 2100), revs=.74, turbo=.5),
    dict(orders=[(2, .5), (4, 1), (6, .22), (8, .5), (12, .24), (16, .1)], growl=(55, 760), revs=1.14, clatter=.7),
]

# Original music, in a hurry this time: G minor to B flat major. (bass, chord), and a hook of (sixteenth, note, length).
chords = [(43, [58, 62, 67, 70]), (39, [58, 63, 67, 70]), (46, [58, 62, 65, 70]), (41, [57, 60, 65, 69])]
hook = [[(0, 79, 2), (2, 77, 1), (3, 79, 3), (6, 82, 2), (8, 79, 2), (11, 77, 2), (14, 74, 2)],
        [(0, 75, 2), (2, 77, 1), (3, 79, 3), (6, 82, 2), (8, 84, 4), (12, 82, 4)],
        [(0, 82, 2), (2, 81, 1), (3, 82, 3), (6, 77, 2), (8, 74, 2), (11, 77, 2), (14, 82, 2)],
        [(0, 81, 3), (3, 77, 3), (6, 84, 4), (10, 81, 2), (12, 77, 4)]]
arpeggio = (0, 2, 3, 1)
last_chord = (46, 58, 62, 65, 69, 74)

voice = 'voice-sommer2006-53175506330'
takes = [1, 1, 2, 3, 3]
tempo = 1.05
length = 48
bars = (6, 13, 22)
fixed = [('rival.name', 14.435), ('winner', 26.609), ('end', 43.1)]
