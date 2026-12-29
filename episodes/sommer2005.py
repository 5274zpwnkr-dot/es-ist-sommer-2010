"""Sommer 2005: Ferrari F430, Porsche Carrera GT, and Oma Gerda with a cake that must not get cold.

Every caption is (shown, spoken) or (shown, spoken, cue); cameras, panels and sound follow the cues.
"""
year = '2005'
seed = 2005
cars = ['f430', 'carreragt', 'oma', 'traffic']                  # hero, rival, winner, background traffic
sources = {'f430': '2790d9ffd8ef4ca681d350a27c0ec0cb', 'carreragt': '0920bd50e34041269a6c5144eb1016e6',
           'undercover': '7d552961613347118410a98ae9083a6e', 'golf': '3e40ac80ec044394999715a18e2dbe33',
           'grannies': 'd8f44d39dfb54f558ece31be91b4652d', 'grandpas': 'dac02f08a19445a6b023bfd392958be4',
           'womanbody': '4feb40e2e72e47e6a73756afbf617967', 'manbody': 'db6fee7eeda44d4a9e330faa33ca93d2'}  # Sketchfab
credits = ('Ferrari F430 by CGDELUXE, 2005 Porsche Carrera GT by koyd, VW Golf IV by vasilebetivu62, heads by Jungle Jim, '
           'clothed bodies by bettarello (all CC BY 4.0), VW Passat Variant by KrStolorz')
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
