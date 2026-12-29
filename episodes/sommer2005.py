"""Sommer 2005: Ferrari F430, Porsche Carrera GT, and Oma Gerda with a cake that must not get cold.

Every caption is (shown, spoken) or (shown, spoken, cue); cameras, panels and sound follow the cues.
"""
year = '2005'
seed = 2005
cars = ['f430', 'carreragt', 'oma', 'traffic']                  # hero, rival, winner, background traffic
sources = {'f430': '2790d9ffd8ef4ca681d350a27c0ec0cb', 'carreragt': '0920bd50e34041269a6c5144eb1016e6',
           'undercover': '7d552961613347118410a98ae9083a6e', 'golf': '3e40ac80ec044394999715a18e2dbe33',
           'grannies': 'd8f44d39dfb54f558ece31be91b4652d', 'grandpas': 'dac02f08a19445a6b023bfd392958be4',
           'womanbody': '4feb40e2e72e47e6a73756afbf617967', 'manbody': 'db6fee7eeda44d4a9e330faa33ca93d2',
           'cake': 'd22ee921f0eb419f83c0a6305d8170a5'}  # Sketchfab
credits = ('Ferrari F430 by CGDELUXE, 2005 Porsche Carrera GT by koyd, VW Golf IV by vasilebetivu62, heads by Jungle Jim, '
           'clothed bodies by bettarello, apple pie by Wavebe (all CC BY 4.0), VW Passat Variant by KrStolorz')
title = 'Sommer-2005'
speed = 240                                          # km/h, spoken by the narrator

# Five recordings of a few lines each: (line, words).
script = [
    [('hook', [('Diese', 'Diese'), ('Frau', 'Frau'), ('ist', 'ist'), ('78', 'achtundsiebzig.', 'age')]),
     ('hurry', [('Und', 'Und'), ('sie', 'sie'), ('hat', 'hat'), ('es', 'es'), ('eilig', 'eilig.')]),
     ('year', [('Sommer', 'Sommer'), ('2005', 'zweitausendfünf.')]),
     ('road', [('Du', 'Du'), ('bist', 'bist'), ('in', 'in'), ('Deutschland', 'Deutschland'), ('auf', 'auf'),
               ('der', 'der'), ('Autobahn', 'Autobahn', 'autobahn'), ('unterwegs', 'unterwegs.')]),
     ('hero', [('Du', 'Du'), ('fährst', 'fährst'), ('einen', 'einen'), ('Ferrari', 'Ferrari', 'hero.name'),
               ('F430', 'F vierhundertdreißig.', 'hero.model')])],
    [('hero.engine', [('V8', 'V acht,'), ('4,3', 'vier Komma drei', 'hero.size'), ('Liter', 'Liter,'),
                      ('490', 'vierhundertneunzig', 'hero.power'), ('PS', 'P S.', 'hero.ps')]),
     ('hero.sprint', [('In', 'In'), ('4', 'vier', 'hero.seconds'), ('Sekunden', 'Sekunden'), ('auf', 'auf'),
                      ('100', 'hundert.', 'hero.hundred')]),
     ('cruise', [('Du', 'Du'), ('fährst', 'fährst'), ('240', 'zweihundertvierzig,', 'cruise.speed'), ('linke', 'linke'),
                 ('Spur', 'Spur.')])],
    [('sudden', [('Plötzlich', 'Plötzlich:')]),
     ('flash', [('Linker', 'Linker'), ('Blinker', 'Blinker'), ('im', 'im'), ('Rückspiegel', 'Rückspiegel.', 'mirror')]),
     ('rival', [('Ein', 'Ein'), ('Porsche', 'Porsche', 'rival.name'), ('Carrera', 'Carrera', 'rival.model'), ('GT', 'G T.')]),
     ('rival.engine', [('Zehn', 'Zehn'), ('Zylinder', 'Zylinder,', 'rival.liter')]),
     ('rival.stats', [('612', 'sechshundertzwölf', 'rival.power'), ('PS', 'P S.', 'rival.ps')])],
    [('rival.sprint', [('Spitze', 'Spitze:'), ('330', 'dreihundertdreißig.', 'rival.hundred')]),
     ('yield', [('Du', 'Du'), ('machst', 'machst'), ('Platz', 'Platz.', 'yield.now')]),
     ('but', [('Doch', 'Doch'), ('selbst', 'selbst'), ('der', 'der'), ('Porsche', 'Porsche'), ('muss', 'muss', 'must'),
              ('plötzlich', 'plötzlich', 'rival.yield'), ('rechts', 'rechts', 'right'), ('rüber', 'rüber.', 'over')])],
    [('winner', [('Ein', 'Ein'), ('Volkswagen', 'Volkswagen', 'winner.name'), ('Passat', 'Passat', 'winner.model'),
                 ('Kombi', 'Kombi.', 'winner.body')]),
     ('winner.engine', [('1,9', 'Eins Komma neun'), ('Liter', 'Liter'), ('TDI', 'T D I.', 'winner.fuel')]),
     ('winner.power', [('130', 'Hundertdreißig'), ('PS', 'P S.', 'winner.ps')]),
     ('oma', [('Am', 'Am'), ('Steuer', 'Steuer:'), ('Oma', 'Oma', 'oma.name'), ('Gerda', 'Gerda.')]),
     ('opa', [('Opa', 'Opa'), ('schläft', 'schläft.', 'sleeps')]),
     ('cake', [('Auf', 'Auf'), ('der', 'der'), ('Rückbank', 'Rückbank:'), ('ein', 'ein'), ('Apfelkuchen', 'Apfelkuchen.', 'cake.name')]),
     ('belt', [('Angeschnallt', 'Angeschnallt.')]),
     ('cold', [('Der', 'Der'), ('darf', 'darf'), ('nicht', 'nicht'), ('kalt', 'kalt', 'cold.word'), ('werden', 'werden.')])],
]
voice = 'voice-sommer2005-52622000708'
takes = [2, 3, 3, 1, 1]

# Specification panels: line of the script -> rows of (cue, label, value).
panels = {
    'hero': [('hero.name', 'FERRARI', 'F430')],
    'hero.engine': [('hero.engine', 'MOTOR', 'V8 SAUGER'), ('hero.size', 'HUBRAUM', '4.308 cm³')],
    'hero.power': [('hero.power', 'LEISTUNG', '490 PS'), ('hero.torque', 'DREHMOMENT', '465 Nm')],
    'hero.sprint': [('hero.seconds', '0–100 KM/H', '4,0 s'), ('cruise.speed', 'TOPSPEED', '315 km/h')],
    'rival': [('rival.name', 'PORSCHE', 'CARRERA GT')],
    'rival.engine': [('rival.engine', 'MOTOR', '5,7 L V10')],
    'rival.stats': [('rival.power', 'LEISTUNG', '612 PS'), ('rival.torque', 'DREHMOMENT', '590 Nm')],
    'rival.sprint': [('rival.hundred', 'TOPSPEED', '330 km/h')],
    'winner': [('winner.name', 'VOLKSWAGEN', 'PASSAT KOMBI')],
    'winner.engine': [('winner.engine', 'HUBRAUM', '1.896 cm³'), ('winner.fuel', 'MOTOR', 'R4 TDI')],
    'winner.power': [('winner.power', 'LEISTUNG', '130 PS')],
    'oma': [('oma.name', 'FAHRERIN', 'OMA GERDA')],
    'opa': [('opa', 'BEIFAHRER', 'SCHLÄFT')],
    'cake': [('cake.name', 'LADUNG', 'APFELKUCHEN')],
    'belt': [('belt', 'GURT', 'ANGELEGT')],
    'cold': [('cold.word', 'TEMPERATUR', 'NOCH WARM')],
}
bright = {'78', '2005', 'FERRARI', '240', 'PORSCHE', '612', 'PASSAT', 'OMA', 'GERDA', 'APFELKUCHEN', 'ANGESCHNALLT'}
teaser = ('AUTOBAHN, 2005', 'OMA AM STEUER')

# As in the last two episodes, the winner gets two extra bars.
lift = 20
fixed = [('rival.name', 24.87), ('winner', 44.75-2*240/138), ('end', 56.45)]
pauses = dict(hurry=.45, year=.7, oma=.6, opa=.75, cake=.8, belt=.45, cold=.7)
moments = {'hero.torque': ('hero.ps', .05), 'rival.size': ('rival.engine', 0.), 'rival.torque': ('rival.ps', .3),
           'gag': ('oma', 0.), 'lane': ('cake', 0.), 'forever': ('cold', 0.)}

reveal = True


def acting(at, t):
    """(nod, tilt, turn) of Oma's and Opa's heads, and whether Oma's eyes are shut, at second t."""
    from math import exp, sin

    def ease(a, b):
        x = min(max((t-a)/(b-a), 0.), 1.)
        return x*x*(3-2*x)

    # A calm look to the right, straight at whoever is driving the Ferrari, and back to the road.
    look = ease(at('oma.name')-.55, at('oma.name')+.2)-ease(at('opa')-.42, at('opa')+.25)
    oma = (.012*sin(1.9*t)+.02*look, .010*sin(1.3*t+1), -1.13*look+.030*sin(.9*t))
    shut = any(b < t < b+.13 for b in (1.05, at('oma.name')-.42, at('cold')+.12)) or (t % 3.7) < .12
    # Opa nods off a little further, and the next bump puts him back.
    since = t-at('opa')-.62
    slip = .16*ease(at('opa')-.3, at('opa')+.6)*(1. if since < 0 else exp(-5*since)*(1-1.6*sin(9*since)))
    opa = (.035*sin(1.7*t)+.55*slip+.006*sin(23*t), -.030*sin(1.7*t+.5)-.35*slip, .02*sin(1.1*t))
    return oma, opa, shut


# Her face first, then the view over her shoulder: no car to be recognised yet.
opening = [(0, 2, (-.30, 3.3, 1.54), (-.38, 2.75, 1.47), (-.38, 0, 1.01), (-.39, 0, 1.02), 15, 1),
           (2.31, 2, (-.04, -.66, 1.23), (-.07, -.52, 1.21), (-.32, .9, .95), (-.32, .9, .97), 58, 1)]


def ending(at, pass2):
    return [
        (pass2+.35, 2, (2.2, 9.6, 1.5), (.9, 6.6, 1.35), (0, .1, .92), (0, .5, .95), 47, 2),
        (at('winner')-.25, 2, (.3, 6.1, 1.35), (-.1, 5.0, 1.35), (0, 1.0, .92), (0, 1.0, .96), 44, 2),
        (at('winner.model')-.1, 2, (5.8, 5.2, 1.5), (7.0, .2, 1.05), (0, .3, .8), (0, 0, .8), 56, 3),
        (at('winner.engine')-.1, 2, (2.0, 4.8, 1.0), (.8, 4.4, .78), (.42, 1.9, .66), (.3, 2.05, .64), 46, 2),
        (at('winner.fuel')-.1, 2, (-1.5, -6.5, .7), (.6, -6.3, .85), (0, -.6, .82), (0, -.4, .86), 53, 2),
        (at('winner.power')-.1, 2, (3.3, 2.9, .7), (2.6, 1.05, .42), (.75, 1.33, .42), (.75, 1.38, .32), 52, 6),
        (at('oma')-.55, 2, (3.25, 1.15, 1.34), (2.75, .95, 1.27), (.02, 0, 1.02), (-.16, 0, 1.04), 21.5, 1),
        (at('opa')-.03, 2, (.02, .72, 1.15), (.06, .56, 1.13), (.38, -.2, .98), (.38, -.2, 1.0), 48, 1),
        (at('cake')-.15, 2, (.03, .00, 1.23), (.02, -.14, 1.18), (0, -.80, .53), (0, -.78, .50), 52, 1),
        (at('belt')-.15, 2, (.04, -.18, 1.06), (.10, -.26, 1.02), (.13, -.86, .46), (.13, -.86, .45), 54, 1),
        (at('cold')-.2, 2, (-.18, 2.9, 1.53), (-.36, 2.45, 1.45), (-.36, 0, 1.00), (-.39, 0, 1.01), 17, 1),
        (at('cold.word')+.62, 2, (.9, -8.6, 1.5), (.2, -60, 30), (0, 0, .9), (1.2, -9, 0), 50, 1),
    ]


# Headlights (sideways, forward, up), roof height and left indicators of the two pushers, in metres.
lamps = [(.78, 1.59, .66), (.66, 1.80, .62), (.60, 2.10, .66)]
roofs = [1.20, 1.16, 1.46]
indicators = [(.66, 1.95, .52), (.78, 2.02, .66)]

# Engine notes: (order, strength) per two crankshaft turns, tone range in Hz, revs against the template.
sounds = [
    dict(orders=[(4, .3), (8, 1), (12, .25), (16, .6), (24, .4), (32, .22)], growl=(100, 3600), revs=1.0),
    dict(orders=[(5, .5), (10, 1), (15, .5), (20, .6), (30, .35), (40, .15)], growl=(110, 3900), revs=.98),
    dict(orders=[(2, .5), (4, 1), (6, .22), (8, .5), (12, .24), (16, .1)], growl=(55, 760), revs=1.08, clatter=.7),
]

# Original music, sunny this time: F sharp minor to A major. (bass, chord), and a hook of (sixteenth, note, length).
chords = [(42, [57, 61, 66, 69]), (38, [57, 62, 66, 69]), (45, [57, 61, 64, 69]), (40, [56, 59, 64, 68])]
hook = [[(0, 73, 2), (2, 76, 2), (4, 78, 4), (8, 76, 2), (10, 73, 2), (12, 69, 4)],
        [(0, 74, 3), (3, 78, 3), (6, 81, 4), (10, 78, 2), (12, 74, 4)],
        [(0, 76, 2), (2, 73, 2), (4, 76, 4), (8, 81, 4), (12, 76, 4)],
        [(0, 71, 3), (3, 76, 3), (6, 80, 4), (10, 78, 2), (12, 76, 4)]]
arpeggio = (0, 2, 1, 3)
last_chord = (45, 57, 61, 64, 69)
