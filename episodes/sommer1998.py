"""Sommer 1998: Audi S4, Porsche 911 Carrera and a driving school Golf.

Every caption is (shown, spoken) or (shown, spoken, cue); cameras, panels and sound follow the cues.
"""
year = '1998'
seed = 1998
cars = ['audi', 'porsche', 'golf', 'bmw']           # hero, rival, winner, background traffic
sources = {'audi': '9ce3220522c547eba9d36ca7a37699c3', 'porsche': '537f06116f1f40d7bc0de28a7ab653da',
           'golf': '3e40ac80ec044394999715a18e2dbe33'}          # Sketchfab models
credits = ('Audi S4 by outpiston and Porsche 911 Carrera and BMW M3 by Ddiaz Design (CC BY-NC-SA 4.0), '
           'Volkswagen Golf IV by vasilebetivu62 (CC BY 4.0)')
speed = 240                                          # km/h, spoken by the narrator
voice = None                                         # release with the recorded takes
takes = [1, 1, 1, 1, 1]

# Five recordings of a few lines each: (line, words).
script = [
    [('year', [('Sommer', 'Sommer'), ('1998', 'neunzehnhundertachtundneunzig.')]),
     ('road', [('Du', 'Du'), ('bist', 'bist'), ('in', 'in'), ('Deutschland', 'Deutschland'), ('auf', 'auf'),
               ('der', 'der'), ('Autobahn', 'Autobahn', 'autobahn'), ('unterwegs', 'unterwegs.')]),
     ('hero', [('Du', 'Du'), ('fährst', 'fährst'), ('einen', 'einen'), ('Audi', 'Audi', 'hero.name'),
               ('S4', 'S vier.', 'hero.model')])],
    [('hero.engine', [('V6', 'V sechs,'), ('Biturbo', 'Biturbo,', 'hero.turbo'), ('2,7', 'zwei Komma sieben', 'hero.size'),
                      ('Liter', 'Liter,'), ('265', 'zweihundertfünfundsechzig', 'hero.power'), ('PS', 'P S,'),
                      ('400', 'vierhundert', 'hero.torque'), ('Newtonmeter', 'Newtonmeter.')]),
     ('hero.sprint', [('In', 'In'), ('5,6', 'fünf Komma sechs', 'hero.seconds'), ('Sekunden', 'Sekunden'), ('auf', 'auf'),
                      ('100', 'hundert.', 'hero.hundred')]),
     ('cruise', [('Du', 'Du'), ('fährst', 'fährst'), ('240', 'zweihundertvierzig,', 'cruise.speed'), ('linke', 'linke'),
                 ('Spur', 'Spur.')])],
    [('sudden', [('Plötzlich', 'Plötzlich:')]),
     ('flash', [('Lichthupe', 'Lichthupe'), ('im', 'im'), ('Rückspiegel', 'Rückspiegel.', 'mirror')]),
     ('rival', [('Ein', 'Ein'), ('Porsche', 'Porsche', 'rival.name'), ('911', 'neunhundertelf', 'rival.model'),
                ('Carrera', 'Carrera.', 'rival.badge')]),
     ('rival.engine', [('Sechs', 'Sechs'), ('Zylinder', 'Zylinder,'), ('3,4', 'drei Komma vier', 'rival.size'),
                       ('Liter', 'Liter,', 'rival.liter')]),
     ('rival.stats', [('300', 'dreihundert', 'rival.power'), ('PS', 'P S,'),
                      ('350', 'dreihundertfünfzig', 'rival.torque'), ('Newtonmeter', 'Newtonmeter.')])],
    [('rival.sprint', [('In', 'In'), ('5,2', 'fünf Komma zwei', 'rival.seconds'), ('Sekunden', 'Sekunden'), ('auf', 'auf'),
                       ('100', 'hundert.', 'rival.hundred')]),
     ('yield', [('Du', 'Du'), ('machst', 'machst'), ('Platz', 'Platz.', 'yield.now')]),
     ('but', [('Doch', 'Doch'), ('selbst', 'selbst'), ('der', 'der'), ('Porsche', 'Porsche'), ('muss', 'muss', 'must'),
              ('plötzlich', 'plötzlich', 'rival.yield'), ('rechts', 'rechts', 'right'), ('rüber', 'rüber.', 'over')])],
    [('winner', [('Ein', 'Ein'), ('Volkswagen', 'Volkswagen', 'winner.name'), ('Golf', 'Golf', 'winner.model'),
                 ('4', 'vier.')]),
     ('winner.engine', [('1,9', 'Eins Komma neun'), ('Liter', 'Liter'), ('Diesel', 'Diesel.', 'winner.fuel')]),
     ('winner.power', [('90', 'Neunzig'), ('PS', 'P S.', 'winner.ps')]),
     ('gag', [('Fahrschule', 'Fahrschule.')]),
     ('gag2', [('Erste', 'Erste'), ('Fahrstunde', 'Fahrstunde.')]),
     ('lane', [('Die', 'Die'), ('linke', 'linke'), ('Spur', 'Spur'), ('gehört', 'gehört', 'belongs'), ('ihm', 'ihm.')]),
     ('forever', [('Für', 'Für'), ('immer', 'immer.')])],
]
