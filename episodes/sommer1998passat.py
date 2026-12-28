"""Sommer 1998: Audi S4, Porsche 911 Carrera and a family Passat on its way to Italy.

Every caption is (shown, spoken) or (shown, spoken, cue); cameras, panels and sound follow the cues.
"""
year = '1998'
seed = 1998
cars = ['audi', 'porsche', 'golf', 'traffic']           # hero, rival, winner, background traffic
sources = {'audi': '9ce3220522c547eba9d36ca7a37699c3', 'porsche': '537f06116f1f40d7bc0de28a7ab653da',
           'golf': '3e40ac80ec044394999715a18e2dbe33'}          # Sketchfab models
credits = ('Audi S4 by outpiston and Porsche 911 Carrera by Ddiaz Design (CC BY-NC-SA 4.0), '
           'Volkswagen Golf IV by vasilebetivu62 (CC BY 4.0)')
speed = 240                                          # km/h, spoken by the narrator
voice = 'voice-sommer1998-52339682119'            # release with the recorded takes
takes = [1, 3, 2, 3, 1]

# Five recordings of a few lines each: (line, words).
script = [
    [('hook', [('Warte', 'Warte,'), ('bis', 'bis'), ('du', 'du'), ('siehst', 'siehst,'), ('wer', 'wer'), ('alle', 'alle', 'hook.all'),
               ('überholt', 'überholt.')]),
     ('year', [('Sommer', 'Sommer'), ('1998', 'neunzehnhundertachtundneunzig.')]),
     ('road', [('Du', 'Du'), ('bist', 'bist'), ('in', 'in'), ('Deutschland', 'Deutschland'), ('auf', 'auf'),
               ('der', 'der'), ('Autobahn', 'Autobahn', 'autobahn'), ('unterwegs', 'unterwegs.')]),
     ('hero', [('Du', 'Du'), ('fährst', 'fährst'), ('einen', 'einen'), ('Audi', 'Audi', 'hero.name'),
               ('S4', 'S vier.', 'hero.model')])],
    [('hero.engine', [('V6', 'V sechs,'), ('Biturbo', 'Biturbo,', 'hero.turbo'), ('2,7', 'zwei Komma sieben', 'hero.size'),
                      ('Liter', 'Liter,'), ('265', 'zweihundertfünfundsechzig', 'hero.power'), ('PS', 'P S.', 'hero.ps')]),
     ('hero.sprint', [('In', 'In'), ('5,6', 'fünf Komma sechs', 'hero.seconds'), ('Sekunden', 'Sekunden'), ('auf', 'auf'),
                      ('100', 'hundert.', 'hero.hundred')]),
     ('cruise', [('Du', 'Du'), ('fährst', 'fährst'), ('240', 'zweihundertvierzig,', 'cruise.speed'), ('linke', 'linke'),
                 ('Spur', 'Spur.')])],
    [('sudden', [('Plötzlich', 'Plötzlich:')]),
     ('flash', [('Lichthupe', 'Lichthupe'), ('im', 'im'), ('Rückspiegel', 'Rückspiegel.', 'mirror')]),
     ('rival', [('Ein', 'Ein'), ('Porsche', 'Porsche', 'rival.name'), ('911', 'neunhundertelf', 'rival.model'),
                ('Carrera', 'Carrera.', 'rival.badge')]),
     ('rival.engine', [('3,4', 'Drei Komma vier'), ('Liter', 'Liter,', 'rival.liter')]),
     ('rival.stats', [('300', 'dreihundert', 'rival.power'), ('PS', 'P S.', 'rival.ps')])],
    [('rival.sprint', [('In', 'In'), ('5,2', 'fünf Komma zwei', 'rival.seconds'), ('Sekunden', 'Sekunden'), ('auf', 'auf'),
                       ('100', 'hundert.', 'rival.hundred')]),
     ('yield', [('Du', 'Du'), ('machst', 'machst'), ('Platz', 'Platz.', 'yield.now')]),
     ('but', [('Doch', 'Doch'), ('selbst', 'selbst'), ('der', 'der'), ('Porsche', 'Porsche'), ('muss', 'muss', 'must'),
              ('plötzlich', 'plötzlich', 'rival.yield'), ('rechts', 'rechts', 'right'), ('rüber', 'rüber.', 'over')])],
    [('winner', [('Ein', 'Ein'), ('Volkswagen', 'Volkswagen', 'winner.name'), ('Passat', 'Passat', 'winner.model'),
                 ('Kombi', 'Kombi.', 'winner.body')]),
     ('winner.engine', [('1,9', 'Eins Komma neun'), ('Liter', 'Liter'), ('TDI', 'T D I.', 'winner.fuel')]),
     ('winner.power', [('110', 'Hundertzehn'), ('PS', 'P S.', 'winner.ps')]),
     ('gag', [('Dachbox', 'Dachbox.')]),
     ('bikes', [('Zwei', 'Zwei'), ('Fahrräder', 'Fahrräder.')]),
     ('kids', [('Drei', 'Drei'), ('Kinder', 'Kinder.')]),
     ('baby', [('Baby', 'Baby'), ('an', 'an'), ('Bord', 'Bord.')]),
     ('tail', [('Und', 'Und'), ('ein', 'ein'), ('Fuchsschwanz', 'Fuchsschwanz.', 'tail.name')]),
     ('lane', [('Papa', 'Papa'), ('macht', 'macht'), ('keine', 'keine'), ('Pause', 'Pause.', 'pause')]),
     ('forever', [('Nicht', 'Nicht'), ('vor', 'vor'), ('Italien', 'Italien.', 'italy')])],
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
    'winner': [('winner.name', 'VOLKSWAGEN', 'GOLF IV')],
    'winner.engine': [('winner.engine', 'HUBRAUM', '1.896 cm³'), ('winner.fuel', 'MOTOR', 'R4 TDI')],
    'winner.power': [('winner.power', 'LEISTUNG', '90 PS')],
    'gag2': [('gag2', 'FAHRSTUNDE', 'NR. 1')],
    'lane': [('lane', 'TOPSPEED', '180 km/h')],
}
bright = {'1998', '240', 'AUDI', 'PORSCHE', '300', 'GOLF', 'FAHRSCHULE'}

# Headlights (sideways, forward, up) and roof height, in metres.
lamps = [(.60, 1.98, .60), (.62, 1.72, .60), (.55, 1.86, .60)]
roofs = [1.37, 1.27, 1.37]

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
