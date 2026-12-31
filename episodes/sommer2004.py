"""Sommer 2004: Porsche 911 Turbo, Mercedes SLR McLaren, and the man from Hilti, who always drives like this.

Every caption is (shown, spoken) or (shown, spoken, cue); cameras, panels and sound follow the cues.
"""
year = '2004'
seed = 2004
title = 'Sommer-2004-Hilti'
speed = 240                                          # km/h

# Five recordings of a few lines each: (line, words).
script = [
    [('hook', [('Roter', 'Roter'), ('Passat', 'Passat', 'hook.name'), ('im', 'im'), ('Rückspiegel', 'Rückspiegel.')]),
     ('who', [('Du', 'Du'), ('weißt', 'weißt,'), ('wer', 'wer'), ('das', 'das'), ('ist', 'ist.')]),
     ('year', [('Sommer', 'Sommer'), ('2004', 'zweitausendvier.')]),
     ('road', [('Deutsche', 'Deutsche'), ('Autobahn', 'Autobahn.', 'autobahn')])],
    [('hero', [('Du', 'Du'), ('fährst', 'fährst'), ('einen', 'einen'), ('Porsche', 'Porsche', 'hero.name'),
               ('911', 'neun elf', 'hero.model'), ('Turbo', 'Turbo.')]),
     ('hero.power', [('420', 'Vierhundertzwanzig'), ('PS', 'P S.', 'hero.ps')]),
     ('cruise', [('Linke', 'Linke'), ('Spur', 'Spur.')])],
    [('sudden', [('Plötzlich', 'Plötzlich:')]),
     ('flash', [('Linker', 'Linker'), ('Blinker', 'Blinker'), ('im', 'im'), ('Rückspiegel', 'Rückspiegel.', 'mirror')]),
     ('rival', [('Ein', 'Ein'), ('Mercedes', 'Mercedes', 'rival.name'), ('SLR', 'S L R', 'rival.model'), ('McLaren', 'McLaren.')]),
     ('rival.stats', [('626', 'Sechshundertsechsundzwanzig', 'rival.power'), ('PS', 'P S.', 'rival.ps')]),
     ('rival.sprint', [('Spitze', 'Spitze:'), ('334', 'dreihundertvierunddreißig.', 'rival.hundred')])],
    [('yield', [('Du', 'Du'), ('machst', 'machst'), ('Platz', 'Platz.', 'yield.now')]),
     ('but', [('Doch', 'Doch'), ('selbst', 'selbst'), ('der', 'der'), ('McLaren', 'McLaren'), ('muss', 'muss', 'must'),
              ('rechts', 'rechts', 'right'), ('rüber', 'rüber.', 'over')]),
     ('winner', [('Ein', 'Ein'), ('Volkswagen', 'Volkswagen', 'winner.name'), ('Passat', 'Passat', 'winner.model'),
                 ('Kombi', 'Kombi.', 'winner.body')]),
     ('red', [('Rot', 'Rot.')]),
     ('winner.engine', [('1,9', 'Eins Komma neun'), ('Liter', 'Liter'), ('TDI', 'T D I.', 'winner.fuel')]),
     ('winner.power', [('130', 'Hundertdreißig'), ('PS', 'P S.', 'winner.ps')])],
    [('man', [('Der', 'Der'), ('Mann', 'Mann'), ('von', 'von'), ('Hilti', 'Hilti.', 'man.name')]),
     ('hand', [('Eine', 'Eine'), ('Hand', 'Hand'), ('am', 'am'), ('Lenkrad', 'Lenkrad.', 'wheel')]),
     ('other', [('In', 'In'), ('der', 'der'), ('anderen', 'anderen:'), ('ein', 'ein'), ('Leberkäsbrötchen', 'Leberkäsbrötchen.', 'roll')]),
     ('boot', [('Im', 'Im'), ('Kofferraum', 'Kofferraum:'), ('40', 'vierzig', 'forty'), ('Kilo', 'Kilo'), ('Bohrhammer', 'Bohrhammer.', 'drill')]),
     ('date', [('Hat', 'Hat'), ('er', 'er'), ('einen', 'einen'), ('Termin', 'Termin?', 'termin')]),
     ('no', [('Nein', 'Nein.')]),
     ('always', [('Der', 'Der'), ('fährt', 'fährt'), ('immer', 'immer', 'always.word'), ('so', 'so.')])],
]
cars = ['turbo', 'slr', 'hilti', 'traffic']                     # hero, rival, winner, background traffic
sources = {'turbo': '8b9c0f74d8f144158b4c3ada55d1196e', 'slr': '378c7f3227a24ebe9859b4f9b936b2ef',
           'undercover': '7d552961613347118410a98ae9083a6e', 'golf': '3e40ac80ec044394999715a18e2dbe33',
           'heads': '355aa1074b38452d92176f90a1aa8bb2', 'manbody': 'db6fee7eeda44d4a9e330faa33ca93d2',
           'roll': '309a8e150acc4185aa26dd33d803ea93', 'te50': 'd202df2858274908839dfaa57f321370'}  # Sketchfab
credits = ('Porsche 911 Turbo (996) by Alex.Ka. (CC BY-NC 4.0), Mercedes-Benz SLR McLaren by IPfuentes, Hilti TE50 by JMCreative, '
           'heads by Jungle Jim, clothed body by bettarello, bread roll by plaggy, VW Golf IV by vasilebetivu62 (all CC BY 4.0), '
           'VW Passat Variant by KrStolorz')

# Specification panels: line of the script -> rows of (cue, label, value).
panels = {
    'hero': [('hero.name', 'PORSCHE', '911 TURBO')],
    'hero.power': [('hero.power', 'LEISTUNG', '420 PS'), ('hero.torque', 'TOPSPEED', '305 km/h')],
    'rival': [('rival.name', 'MERCEDES', 'SLR MCLAREN')],
    'rival.stats': [('rival.power', 'LEISTUNG', '626 PS'), ('rival.torque', '0 – 100', '3,8 s')],
    'rival.sprint': [('rival.hundred', 'TOPSPEED', '334 km/h')],
    'winner': [('winner.name', 'VOLKSWAGEN', 'PASSAT KOMBI')],
    'winner.engine': [('winner.engine', 'MOTOR', '1,9 L TDI')],
    'winner.power': [('winner.power', 'LEISTUNG', '130 PS')],
    'man': [('man', 'FAHRER', 'MANN VON HILTI')],
    'hand': [('wheel', 'LINKE HAND', 'LENKRAD')],
    'other': [('roll', 'RECHTE HAND', 'LEBERKÄSE')],
    'boot': [('drill', 'LADUNG', '40 KG HILTI')],
    'no': [('no', 'TERMIN', 'KEINER')],
}
bright = {'PASSAT', '2004', 'PORSCHE', '420', 'MERCEDES', '626', 'ROT', 'HILTI', 'LEBERKÄSBRÖTCHEN', 'BOHRHAMMER', 'NEIN', 'IMMER'}
teaser = ('AUTOBAHN, 2004', 'IM RÜCKSPIEGEL')
moments = {'hero.engine': ('hero.model', .02), 'hero.torque': ('hero.ps', .15), 'hero.sprint': ('hero.ps', .2),
           'rival.engine': ('rival.model', .2), 'rival.yield': ('must', .1), 'rival.torque': ('rival.ps', .15),
           'gag': ('man', 0.), 'lane': ('boot', 0.), 'forever': ('always', 0.)}
pauses = dict(hook=.12, who=.3, year=.55, road=.2, sudden=1., flash=.2, rival=.55, but=2.2, winner=1.6, red=.3, man=.6, hand=.4,
              other=.3, boot=.4, date=.5, no=.55, always=.4)
until = lambda at: {'hero.power': at('sudden')-.35, 'no': at('always.word')+.7}  # noqa: E731
reveal = True


def prologue(at, t):
    """How far behind your bumper the Passat is while the first words fall."""
    f = min(t/at('who'), 1.)
    return -14.5+4.6*(1-(1-f)**2)


def ease(t, a, b):
    x = min(max((t-a)/(b-a), 0.), 1.)
    return x*x*(3-2*x)


def acting(at, t):
    """(nod, tilt, turn) of the driver's head, the second head, and whether his eyes are shut, at second t."""
    from math import sin
    look = ease(t, at('no')-.38, at('no')+.10)-ease(t, at('always.word')+.35, at('always.word')+.75)
    beside = at('over')+1.15        # the McLaren slides past his passenger window
    look += .85*(ease(t, beside-.38, beside-.05)-ease(t, beside+.45, beside+.8))
    head = (.014*sin(2.1*t)+.02*look, .012*sin(1.3*t+1), -1.16*look+.035*sin(.9*t))
    shut = (t % 3.3) < .12 and not at('no')-.1 < t < at('always.word')+.4 or 0 < t-at('no')-.45 < .12
    return head, (0., 0., 0.), shut


def chewing(at, t):
    """Jaw movement in metres: he chews in peace, and stops only to look at you."""
    from math import pi, sin
    calm = 1-ease(t, at('no')-.5, at('no')-.2)+ease(t, at('always'), at('always')+.3)
    return .010*calm*max(0., sin(2*pi*1.55*t))


opening = [(0, 0, (.05, -2.5, 1.02), (-.05, -2.5, .98), (0, -14, .82), (0, -10.5, .84), 33, 1)]


def middle(at, yield1, pass1, yield2, pass2):
    return [
        (at('who')-.12, 2, (.75, 4.7, 1.55), (.2, 3.9, 1.45), (0, 1.55, .92), (0, 1.5, .93), 36, 1),
        (at('year')-.15, 0, (13, -52, 62), (3.2, -17, 9), (-3, 12, 0), (.2, 3, .5), 60, 1),
        (at('hero')-.3, 0, (2.5, 7.0, 1.3), (.5, 5.3, .78), (0, .6, .62), (0, 1.4, .58), 54, 2),
        (at('hero.model')-.05, 0, (5.6, 5.0, 1.25), (6.9, .8, .95), (0, .3, .62), (0, .05, .6), 55, 3),
        (at('hero.power')-.1, 0, (3.3, 2.9, .74), (2.7, .85, .42), (.78, 1.2, .43), (.78, 1.24, .33), 52, 5),
        (at('hero.ps')+.1, 0, (-1.2, -5.3, .72), (.7, -4.8, .66), (-.1, -1.9, .64), (.1, -2, .64), 54, 2),
        (at('cruise')-.12, 0, (.1, .35, 1.48), (-.2, .35, 1.42), (0, 16, .3), (0, 24, .5), 63, 1),
        (at('sudden')-.35, 0, (-1.24, -.35, 1.02), (-1.26, -.8, .98), (-.16, -24, .78), (-.22, -17, .72), 47, 2),
        (at('mirror')-.2, 0, (0, -2.5, 1.15), (.2, -2.5, 1.0), (0, -17, .74), (0, -13, .68), 36, 1),
        (at('rival')-.25, 1, (2.2, 8.6, 1.3), (.6, 5.9, .8), (0, .1, .65), (0, .7, .6), 50, 2),
        (at('rival.model')+.1, 1, (6.4, 3.4, .95), (5.0, 5.9, 1.4), (0, .1, .6), (0, .3, .6), 56, 3),
        (at('rival.power')-.1, 1, (1.8, -6.0, 1.0), (.3, -5.6, .75), (0, -.6, .66), (0, -1, .62), 52, 2),
        (at('rival.torque')-.1, 1, (1.7, 5.0, 1.1), (.9, 4.2, .85), (.35, 1.7, .62), (.42, 1.9, .6), 47, 2),
        (at('rival.sprint')-.05, 1, (3.4, -.2, .74), (2.8, -2.1, .46), (.85, -1.25, .45), (.85, -1.36, .36), 54, 6),
        (at('rival.hundred')-.05, 1, (-.3, -6.2, .7), (.4, -8.4, 1.0), (0, -.6, .64), (0, 0, .64), 52, 2),
        (at('yield')-.2, 0, (1.2, -25, 19), (2.2, -19, 17), (1.5, -3.5, 0), (1.7, -2, 0), 58, 1),
        (pass1-.1, 0, (.2, .35, 1.47), (.1, .35, 1.42), (-2.0, 11, .5), (-2.6, 19, .55), 64, 1),
        (at('but')-.4, 1, (-1.20, -.2, 1.06), (-1.22, -.75, 1.0), (-.2, -20, .95), (-.25, -13, .85), 44, 2),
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
        (at('man')-.1, 2, (.55, 3.0, 1.46), (.10, 2.5, 1.38), (-.30, 0, 1.0), (-.34, 0, 1.03), 26, 1),
        (at('hand')-.1, 2, (.03, -.66, 1.27), (-.02, -.56, 1.24), (-.25, .9, .90), (-.27, .9, .92), 60, 1),
        (at('other')-.08, 2, (.05, 2.1, 1.32), (-.15, 1.75, 1.27), (-.37, 0, 1.075), (-.38, 0, 1.075), 21, 1),
        (at('boot')-.1, 2, (.75, -3.3, 1.85), (.25, -2.72, 1.58), (0, -1.5, .84), (-.04, -1.5, .80), 47, 1),
        (at('date')-.1, 2, (3.2, 1.1, 1.33), (2.75, .95, 1.28), (0, 0, 1.0), (-.16, 0, 1.03), 21.5, 1),
        (at('always.word')+.75, 2, (.9, -8.6, 1.5), (.2, -60, 30), (0, 0, .9), (1.2, -9, 0), 50, 1),
    ]


# Headlights (sideways, forward, up), roof height and left indicators of the two pushers, in metres.
lamps = [(.70, 1.78, .62), (.66, 1.92, .63), (.60, 2.10, .66)]
roofs = [1.27, 1.28, 1.46]
indicators = [(.78, 1.86, .70), (.78, 2.02, .66)]

# Engine notes: (order, strength) per two crankshaft turns, tone range in Hz, revs against the template.
sounds = [
    dict(orders=[(3, .8), (6, 1), (9, .45), (12, .5), (18, .25), (24, .12)], growl=(80, 2300), revs=.80, turbo=.35),
    dict(orders=[(4, 1), (8, .8), (12, .45), (16, .3), (24, .15)], growl=(60, 2000), revs=.80, turbo=.45),
    dict(orders=[(2, .5), (4, 1), (6, .22), (8, .5), (12, .24), (16, .1)], growl=(55, 760), revs=1.08, clatter=.7),
]

# Original music, driving this time: D minor to F major. (bass, chord), and a hook of (sixteenth, note, length).
chords = [(38, [57, 62, 65, 69]), (46, [58, 62, 65, 70]), (41, [57, 60, 65, 69]), (36, [55, 60, 64, 67])]
hook = [[(0, 74, 2), (3, 74, 2), (6, 77, 2), (8, 81, 4), (12, 79, 2), (14, 77, 2)],
        [(0, 77, 3), (3, 74, 3), (6, 70, 4), (10, 74, 2), (12, 77, 4)],
        [(0, 81, 2), (3, 81, 2), (6, 79, 2), (8, 77, 4), (12, 72, 4)],
        [(0, 76, 3), (3, 79, 3), (6, 84, 4), (10, 79, 2), (12, 76, 4)]]
arpeggio = (0, 1, 3, 2)
last_chord = (41, 53, 57, 60, 65, 69)

# The narration, recorded by the workflow; the chosen take of each part. Eight times six seconds.
voice = 'voice-sommer2004-53045835178'
takes = [2, 1, 3, 3, 2]
tempo = 1.05
length = 48
bars = (6, 14, 23)
fixed = [('rival.name', 14.435), ('winner', 28.348), ('end', 44.3)]
