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
