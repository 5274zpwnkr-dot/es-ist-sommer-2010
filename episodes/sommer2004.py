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
