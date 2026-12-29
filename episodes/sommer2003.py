"""Sommer 2003: BMW M3, Lamborghini Murcielago and a Passat that is not what it seems.

Every caption is (shown, spoken) or (shown, spoken, cue); cameras, panels and sound follow the cues.
"""
year = '2003'
seed = 2003
cars = ['m3', 'lamborghini', 'undercover', 'traffic']           # hero, rival, winner, background traffic
props = ['limit']
sources = {'lamborghini': '2bb7c28088064b1bbbcf79eb2045a91b', 'undercover': '7d552961613347118410a98ae9083a6e',
           'golf': '3e40ac80ec044394999715a18e2dbe33'}          # Sketchfab models; the M3 is in release assets-2001
credits = ('BMW M3 E46 by Ddiaz Design (CC BY-NC-SA 4.0), Lamborghini Murcielago by Alex.Ka (CC BY-NC 4.0), '
           'VW Passat Variant by KrStolorz, VW Golf IV by vasilebetivu62 (CC BY 4.0)')
title = 'Sommer-2003'
speed = 240                                          # km/h, spoken by the narrator
voice = 'voice-sommer2003-52571499176'
takes = [1, 3, 3, 3, 2]
dropped = ['wait']           # lines that were recorded but are left out
tempo = .96

# Five recordings of a few lines each: (line, words).
script = [
    [('hook', [('Diese', 'Diese'), ('zwei', 'zwei'), ('Männer', 'Männer'), ('lächeln', 'lächeln'), ('nie', 'nie.')]),
     ('wait', [('Warte', 'Warte,'), ('bis', 'bis'), ('du', 'du'), ('siehst', 'siehst,'), ('warum', 'warum.')]),
     ('year', [('Sommer', 'Sommer'), ('2003', 'zweitausenddrei.')]),
     ('road', [('Du', 'Du'), ('bist', 'bist'), ('in', 'in'), ('Deutschland', 'Deutschland'), ('auf', 'auf'),
               ('der', 'der'), ('Autobahn', 'Autobahn', 'autobahn'), ('unterwegs', 'unterwegs.')]),
     ('hero', [('Du', 'Du'), ('fährst', 'fährst'), ('einen', 'einen'), ('BMW', 'B M W', 'hero.name'),
               ('M3', 'M drei.', 'hero.model')])],
    [('hero.engine', [('Reihensechszylinder', 'Reihensechszylinder,'), ('3,2', 'drei Komma zwei', 'hero.size'),
                      ('Liter', 'Liter,'), ('343', 'dreihundertdreiundvierzig', 'hero.power'), ('PS', 'P S.', 'hero.ps')]),
     ('hero.sprint', [('In', 'In'), ('5,2', 'fünf Komma zwei', 'hero.seconds'), ('Sekunden', 'Sekunden'), ('auf', 'auf'),
                      ('100', 'hundert.', 'hero.hundred')]),
     ('cruise', [('Du', 'Du'), ('fährst', 'fährst'), ('240', 'zweihundertvierzig,', 'cruise.speed'), ('linke', 'linke'),
                 ('Spur', 'Spur.')])],
    [('sudden', [('Plötzlich', 'Plötzlich:')]),
     ('flash', [('Linker', 'Linker'), ('Blinker', 'Blinker'), ('im', 'im'), ('Rückspiegel', 'Rückspiegel.', 'mirror')]),
     ('rival', [('Ein', 'Ein'), ('Lamborghini', 'Lamborghini', 'rival.name'), ('Murciélago', 'Mursiélago.', 'rival.model')]),
     ('rival.engine', [('Zwölf', 'Zwölf'), ('Zylinder', 'Zylinder,', 'rival.liter')]),
     ('rival.stats', [('580', 'fünfhundertachtzig', 'rival.power'), ('PS', 'P S.', 'rival.ps')])],
    [('rival.sprint', [('In', 'In'), ('3,8', 'drei Komma acht', 'rival.seconds'), ('Sekunden', 'Sekunden'), ('auf', 'auf'),
                       ('100', 'hundert.', 'rival.hundred')]),
     ('yield', [('Du', 'Du'), ('machst', 'machst'), ('Platz', 'Platz.', 'yield.now')]),
     ('but', [('Doch', 'Doch'), ('selbst', 'selbst'), ('der', 'der'), ('Lamborghini', 'Lamborghini'), ('muss', 'muss', 'must'),
              ('plötzlich', 'plötzlich', 'rival.yield'), ('rechts', 'rechts', 'right'), ('rüber', 'rüber.', 'over')])],
    [('winner', [('Ein', 'Ein'), ('Volkswagen', 'Volkswagen', 'winner.name'), ('Passat', 'Passat', 'winner.model'),
                 ('Kombi', 'Kombi.', 'winner.body')]),
     ('winner.engine', [('1,9', 'Eins Komma neun'), ('Liter', 'Liter'), ('TDI', 'T D I.', 'winner.fuel')]),
     ('winner.power', [('130', 'Hundertdreißig'), ('PS', 'P S.', 'winner.ps')]),
     ('gag', [('Silber', 'Silber.')]),
     ('plain', [('Ganz', 'Ganz'), ('normal', 'normal.')]),
     ('too', [('Zu', 'Zu'), ('normal', 'normal.')]),
     ('lane', [('Im', 'Im'), ('Heckfenster', 'Heckfenster'), ('leuchtet', 'leuchtet', 'glow'), ('es', 'es'), ('rot', 'rot:', 'red')]),
     ('follow', [('Bitte', 'Bitte'), ('folgen', 'folgen.', 'follow.now')]),
     ('police', [('Zivilstreife', 'Zivilstreife.')]),
     ('forever', [('Erlaubt', 'Erlaubt'), ('waren', 'waren'), ('120', 'hundertzwanzig.', 'limit')])],
]

# Specification panels: line of the script -> rows of (cue, label, value).
panels = {
    'hero': [('hero.name', 'BMW', 'M3 E46')],
    'hero.engine': [('hero.engine', 'MOTOR', 'R6 SAUGER'), ('hero.size', 'HUBRAUM', '3.246 cm³')],
    'hero.power': [('hero.power', 'LEISTUNG', '343 PS'), ('hero.torque', 'DREHMOMENT', '365 Nm')],
    'hero.sprint': [('hero.seconds', '0–100 KM/H', '5,2 s'), ('cruise.speed', 'TOPSPEED', '250 km/h')],
    'rival': [('rival.name', 'LAMBORGHINI', 'MURCIÉLAGO')],
    'rival.engine': [('rival.engine', 'MOTOR', '6,2 L V12')],
    'rival.stats': [('rival.power', 'LEISTUNG', '580 PS'), ('rival.torque', 'DREHMOMENT', '650 Nm')],
    'rival.sprint': [('rival.seconds', '0–100 KM/H', '3,8 s'), ('rival.hundred', 'TOPSPEED', '330 km/h')],
    'winner': [('winner.name', 'VOLKSWAGEN', 'PASSAT KOMBI')],
    'winner.engine': [('winner.engine', 'HUBRAUM', '1.896 cm³'), ('winner.fuel', 'MOTOR', 'R4 TDI')],
    'winner.power': [('winner.power', 'LEISTUNG', '130 PS')],
    'plain': [('plain', 'AUFFÄLLIGKEIT', '0')],
    'police': [('police', 'POLIZEI', 'ZIVILSTREIFE')],
    'forever': [('forever', 'GEFAHREN', '240 km/h'), ('out', 'FÜHRERSCHEIN', 'WEG')],
}
bright = {'2003', '240', 'BMW', 'LAMBORGHINI', '580', 'PASSAT', 'FOLGEN', 'ZIVILSTREIFE', '120'}
teaser = ('AUTOBAHN, 2003', 'WARUM SO ERNST?')
limit = '120'

# As in the holiday episode, the winner gets two extra bars.
lift = 20
fixed = [('rival.name', 24.87), ('winner', 44.75-2*240/138), ('end', 56.45)]
pauses = dict(year=.7, gag=.45, plain=.35, too=.55, lane=.7, follow=.3, police=.55, forever=.6)
moments = {'hero.torque': ('hero.ps', .05), 'rival.size': ('rival.engine', 0.), 'rival.torque': ('rival.ps', .3),
           'out': ('limit', 1.15)}
beacon = (.30, .12, 1.52)            # the blue light on the Passat's roof


def alarm(at):
    """From here on the sign and the blue light are on."""
    return at('glow')-.1


def until(at):
    return {'winner.power': at('gag')-.2, 'plain': at('lane')-.3, 'police': at('forever')-.2}


def roadside(at, road):
    """The limit was there all along: signs on both sides, passed at 240."""
    y = road(at('cruise.speed')+1.25)
    return [(4, 11.9, y), (4, -3.2, y)]


# Two faces behind a windscreen, but not whose.
reveal = True
opening = [(0, 2, (.1, 6.0, 2.5), (0, 5.4, 2.4), (0, .85, 1.10), (0, .85, 1.10), 15.5, 1)]


def ending(at, pass2):
    return [
        (pass2+.35, 2, (2.2, 9.6, 1.4), (.9, 7.0, 1.0), (0, .1, .86), (0, .5, .84), 50, 2),
        (at('winner')-.25, 2, (.3, 6.1, 1.05), (-.15, 5.2, .9), (0, 1.4, .86), (0, 1.8, .84), 48, 2),
        (at('winner.model')-.1, 2, (5.8, 5.2, 1.5), (7.0, .2, 1.05), (0, .3, .8), (0, 0, .8), 56, 3),
        (at('winner.engine')-.1, 2, (2.0, 4.8, 1.0), (.8, 4.4, .78), (.42, 1.9, .66), (.3, 2.05, .64), 46, 2),
        (at('winner.fuel')-.1, 2, (-1.5, -6.5, .7), (.6, -6.3, .85), (0, -.6, .82), (0, -.4, .86), 53, 2),
        (at('winner.power')-.1, 2, (3.3, 2.9, .7), (2.6, 1.05, .42), (.75, 1.33, .42), (.75, 1.38, .32), 52, 6),
        (at('gag')-.2, 2, (6.8, -2.4, 1.2), (6.9, 1.2, 1.0), (0, -.1, .8), (0, .1, .8), 54, 4),
        (at('too')-.25, 2, (.1, 5.6, 1.7), (0, 4.9, 1.6), (0, .8, 1.07), (0, .8, 1.07), 18.5, 1),
        (at('lane')-.3, 2, (-.25, -5.6, 1.45), (0, -4.6, 1.32), (0, -2.1, 1.12), (0, -2.1, 1.12), 40, 2),
        (at('follow')-.2, 2, (.1, -4.9, 1.34), (0, -4.45, 1.28), (0, -2.1, 1.10), (0, -2.1, 1.10), 40, 2),
        (at('police')-.15, 2, (2.6, 7.6, 1.7), (1.7, 6.2, 1.25), (.3, .2, .98), (.2, .3, .96), 48, 2),
        (at('forever')-.2, 2, (.9, -8.6, 1.5), (.2, -66, 33), (0, 0, .9), (1.2, -9, 0), 50, 1),
    ]


# Headlights (sideways, forward, up), roof height and left indicators of the two pushers, in metres.
lamps = [(.62, 2.02, .60), (.70, 1.75, .56), (.60, 2.10, .66)]
roofs = [1.38, 1.13, 1.46]
indicators = [(.64, 1.80, .57), (.78, 2.02, .66)]

# Engine notes: (order, strength) per two crankshaft turns, tone range in Hz, revs against the template.
sounds = [
    dict(orders=[(3, .6), (6, 1), (9, .45), (12, .6), (18, .3), (24, .16)], growl=(80, 2400), revs=1.08),
    dict(orders=[(6, .8), (12, 1), (18, .55), (24, .5), (30, .2), (36, .14)], growl=(90, 3200), revs=.98),
    dict(orders=[(2, .5), (4, 1), (6, .22), (8, .5), (12, .24), (16, .1)], growl=(55, 760), revs=1.08, clatter=.7),
]
siren = [('police', -.1, 2.0, .55), ('limit', .75, 3.0, .8)]

# Original music in E minor: (bass, chord), and a hook of (sixteenth, note, length).
chords = [(40, [55, 59, 64, 71]), (36, [55, 60, 64, 67]), (43, [55, 59, 62, 67]), (38, [57, 62, 66, 69])]
hook = [[(0, 76, 3), (3, 79, 3), (6, 83, 4), (10, 81, 2), (12, 79, 4)],
        [(0, 79, 3), (3, 76, 3), (6, 72, 4), (10, 74, 2), (12, 76, 4)],
        [(0, 74, 3), (3, 79, 3), (6, 83, 4), (10, 79, 2), (12, 81, 4)],
        [(0, 81, 3), (3, 78, 3), (6, 74, 4), (10, 76, 2), (12, 78, 4)]]
arpeggio = (0, 1, 2, 3)
last_chord = (40, 55, 59, 64, 71)
