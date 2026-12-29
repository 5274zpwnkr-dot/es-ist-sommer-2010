"""Sommer 2003: BMW M3, Lamborghini Murcielago and a Passat that is not what it seems.

Every caption is (shown, spoken) or (shown, spoken, cue); cameras, panels and sound follow the cues.
"""
year = '2003'
seed = 2003
cars = ['audi', 'porsche', 'holiday', 'traffic']           # hero, rival, winner, background traffic
sources = {'audi': '9ce3220522c547eba9d36ca7a37699c3', 'porsche': '537f06116f1f40d7bc0de28a7ab653da',
           'golf': '3e40ac80ec044394999715a18e2dbe33', 'holiday': '7d552961613347118410a98ae9083a6e',
           'roofbox': '32331d6073bc409fb9329b42fb8e3bed', 'bike-red': '577376dfd2f142359dbac143a49a2489',
           'bike-white': 'd5c7ab157aa84eb08e2deaee6165e764'}          # Sketchfab models
credits = ('Audi S4 by outpiston and Porsche 911 Carrera by Ddiaz Design (CC BY-NC-SA 4.0), VW Passat Variant by '
           'KrStolorz, VW Golf IV by vasilebetivu62, roof box by ProtoTech Workbench, bicycles by patrakeevasveta and '
           'Saushkin (CC BY 4.0)')
title = 'Sommer-1998-Passat'
speed = 240                                          # km/h, spoken by the narrator
voice = 'voice-sommer1998passat-52376814583'      # release with the recorded takes
takes = [1, 1, 1, 1, 3]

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
     ('rival', [('Ein', 'Ein'), ('Lamborghini', 'Lamborghini', 'rival.name'), ('Murciélago', 'Murcielago.', 'rival.model')]),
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
    'hero': [('hero.name', 'AUDI', 'S4')],
    'hero.engine': [('hero.engine', 'MOTOR', 'V6 BITURBO'), ('hero.size', 'HUBRAUM', '2.671 cm³')],
    'hero.power': [('hero.power', 'LEISTUNG', '265 PS'), ('hero.torque', 'DREHMOMENT', '400 Nm')],
    'hero.sprint': [('hero.seconds', '0–100 KM/H', '5,6 s'), ('cruise.speed', 'TOPSPEED', '250 km/h')],
    'rival': [('rival.name', 'PORSCHE', '911 CARRERA')],
    'rival.engine': [('rival.engine', 'MOTOR', '6-ZYL. BOXER'), ('rival.size', 'HUBRAUM', '3.387 cm³')],
    'rival.stats': [('rival.power', 'LEISTUNG', '300 PS'), ('rival.torque', 'DREHMOMENT', '350 Nm')],
    'rival.sprint': [('rival.seconds', '0–100 KM/H', '5,2 s'), ('rival.hundred', 'TOPSPEED', '280 km/h')],
    'winner': [('winner.name', 'VOLKSWAGEN', 'PASSAT KOMBI')],
    'winner.engine': [('winner.engine', 'HUBRAUM', '1.896 cm³'), ('winner.fuel', 'MOTOR', 'R4 TDI')],
    'winner.power': [('winner.power', 'LEISTUNG', '110 PS')],
    'gag': [('gag', 'GEPÄCK', 'DACHBOX')],
    'bikes': [('bikes', 'FAHRRÄDER', '2')],
    'kids': [('kids', 'KINDER', '3')],
    'tail': [('tail.name', 'TUNING', 'FUCHSSCHWANZ')],
    'lane': [('pause', 'PAUSEN', '0')],
    'forever': [('italy', 'ZIEL', 'ITALIEN')],
}
bright = {'1998', '240', 'AUDI', 'PORSCHE', '300', 'PASSAT', 'FUCHSSCHWANZ', 'ITALIEN', 'ALLE'}
teaser = ('AUTOBAHN, 1998', 'WER ÜBERHOLT ALLE?')

# The winner needs more time than usual, so everything after the Porsche's entrance comes two bars earlier.
lift = 20
fixed = [('rival.name', 24.87), ('winner', 44.75-2*240/138), ('end', 56.45)]
pauses = dict(year=.55, gag=.6, bikes=.4, kids=.4, baby=.4, tail=.85, lane=1., forever=.7)
moments = {'hero.torque': ('hero.ps', .05), 'rival.size': ('rival.engine', 0.), 'rival.torque': ('rival.ps', .3)}


def until(at):
    return {'winner.power': at('gag')-.2, 'kids': at('baby')-.15, 'lane': at('forever')-.3}


# Only the foxtail, never the car it belongs to.
opening = [(0, 2, (2.75, -2.75, 1.86), (2.25, -2.5, 1.9), (0, -2.33, 2.10), (0, -2.24, 2.08), 31, 7)]


def ending(at, pass2):
    return [
        (pass2+.35, 2, (2.4, 10.6, 1.7), (1.0, 7.9, 1.25), (0, .1, 1.2), (0, .5, 1.2), 52, 2),
        (at('winner')-.25, 2, (.4, 6.9, 1.0), (-.2, 5.9, .85), (0, 1.0, 1.2), (0, 1.2, 1.2), 54, 2),
        (at('winner.model')-.1, 2, (6.2, 5.4, 1.7), (7.5, .2, 1.3), (0, .2, 1.2), (0, 0, 1.2), 58, 3),
        (at('winner.engine')-.1, 2, (2.0, 4.9, 1.05), (.8, 4.5, .85), (.42, 1.9, .74), (.3, 2.05, .7), 46, 2),
        (at('winner.fuel')-.1, 2, (-1.9, -7.2, 1.0), (.6, -7.0, 1.2), (0, -.6, 1.2), (0, -.4, 1.25), 55, 2),
        (at('winner.power')-.1, 2, (3.3, 2.9, .7), (2.6, 1.05, .42), (.75, 1.33, .42), (.75, 1.38, .32), 52, 6),
        (at('gag')-.2, 2, (3.5, 2.7, 2.6), (2.7, 1.5, 2.25), (.3, 0, 1.75), (.3, -.1, 1.72), 44, 5),
        (at('bikes')-.15, 2, (-4.3, 1.5, 2.1), (-3.8, -.9, 2.0), (-.3, -.25, 2.0), (-.3, -.25, 2.0), 44, 7),
        (at('kids')-.15, 2, (3.7, -1.7, 1.4), (3.3, -1.0, 1.25), (.6, -.88, 1.16), (.6, -.88, 1.14), 43, 6),
        (at('baby')-.15, 2, (-.9, -5.7, 1.5), (-.62, -4.7, 1.35), (-.04, -2.1, 1.17), (-.22, -2.1, 1.16), 36, 2),
        (at('tail')-.25, 2, (1.9, -4.5, 2.0), (1.35, -4.2, 2.05), (0, -2.1, 1.95), (0, -2.2, 2.0), 42, 5),
        (at('lane')-.35, 2, (2.4, 10.4, 2.0), (2.0, 8.6, 1.5), (.85, -1.5, 1.15), (.6, -1.5, 1.2), 52, 2),
        (at('pause')+.1, 2, (.05, 1.0, 1.72), (-.1, 1.0, 1.66), (0, 18, .6), (0, 26, .7), 61, 1),
        (at('forever')-.3, 2, (1.4, -8.8, 1.9), (.2, -66, 33), (0, 0, 1.3), (1.2, -9, 0), 50, 1),
    ]


# Headlights (sideways, forward, up) and roof height, in metres.
lamps = [(.60, 1.98, .60), (.62, 1.72, .60), (.60, 2.10, .66)]
roofs = [1.37, 1.27, 1.46]

# Engine notes: (order, strength) per two crankshaft turns, tone range in Hz, revs against the template.
sounds = [
    dict(orders=[(3, .5), (6, 1), (9, .3), (12, .5), (18, .22), (24, .1)], growl=(70, 1700), revs=.82, turbo=.3),
    dict(orders=[(3, .65), (6, 1), (9, .42), (12, .62), (18, .34), (24, .2), (30, .1)], growl=(80, 2600), revs=1.14),
    dict(orders=[(2, .5), (4, 1), (6, .22), (8, .5), (12, .24), (16, .1)], growl=(55, 760), revs=1.08, clatter=.7),
]

# Original music, four one-bar chords in D minor: (bass, chord), and a hook of (sixteenth, note, length).
chords = [(38, [57, 62, 65, 69]), (34, [58, 62, 65, 70]), (29, [57, 60, 65, 69]), (36, [55, 60, 64, 67])]
hook = [[(0, 74, 2), (2, 77, 2), (4, 81, 4), (8, 79, 2), (10, 77, 2), (12, 76, 4)],
        [(0, 74, 4), (4, 77, 2), (6, 74, 2), (8, 70, 4), (12, 72, 4)],
        [(0, 72, 2), (2, 77, 2), (4, 81, 4), (8, 77, 4), (12, 79, 4)],
        [(0, 76, 4), (4, 79, 2), (6, 76, 2), (8, 74, 4), (12, 72, 4)]]
arpeggio = (0, 2, 1, 3)
last_chord = (38, 57, 62, 65, 69)
