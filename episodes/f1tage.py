"""Sixteen days of a home-made Formula racing game, from a blue block to a full grid."""
year = '2026'
seed = 5161
title = 'F1-16-Tage'


def line(*words):
    return [w if isinstance(w, tuple) else (w.strip(',.!?:').rstrip('.'), w) for w in words]


script = [
    [('hook', line('Das', 'ist', 'mein', ('Formel-1-Auto', 'Formel eins Auto.', 'auto'))),
     ('really', line('Ja,', ('wirklich', 'wirklich.', 'wirklich')))],
    [('track', line('Und', 'das', 'soll', ('Spielberg', 'Spielberg', 'spielberg'), 'sein.')),
     ('egg', line('Sieht', 'aus', 'wie', 'ein', ('Spiegelei', 'Spiegelei.', 'ei')))],
    [('later', line('Fünf', 'Tage', 'später:')),
     ('wheels', line('Es', 'hat', ('Räder', 'Räder.', 'raeder'))),
     ('round', line('Sogar', ('runde', 'runde.', 'runde')))],
    [('bug', line('Dann', 'parkt', 'die', ('KI', 'Ka I'), 'ihr', 'Auto', 'in', ('meinem', 'meinem.', 'meinem'))),
     ('now', line(('16', 'Sechzehn'), 'Tage', ('später', 'später.', 'spaeter')))],
    [('question', line('Welche', ('Strecke', 'Strecke', 'strecke'), 'soll', 'als', 'Nächstes', ('rein', 'rein?', 'rein')))],
]
voice = 'voice-f1tage-53275109884'
takes = [1, 3, 1, 3, 3]
tempo = 1.05
length = 28
pauses = dict(hook=.25, really=.35, track=.6, egg=.4, later=.8, wheels=.4, round=.35, bug=1., now=1.2, question=9.6)
fixed = [('end', 25.7)]

# Shots: when each picture starts. They are filmed by game/capture.js.
shots = lambda at: [0, at('really')-.07, at('track')-.2, at('later')-.2, at('wheels')-.07, at('bug')-.2, at('now')-.2,  # noqa: E731
                    15.3, 17.1, 18.5, 19.9, 21.2, 22.4, at('question')-.15, 25.35]
days = {0: (0, 'ERSTE VERSION'), 3: (5, 'VERSION 14'), 5: (15, 'VERSION 23'), 6: (16, 'VERSION 25'), 10: (16, 'REGEN'), 11: (16, 'NACHT'), 12: (16, 'SPA'),
        13: (16, 'VERSION 25')}
bright = {'FORMEL-1-AUTO', 'WIRKLICH', 'SPIELBERG', 'SPIEGELEI', 'RÄDER', 'RUNDE', 'KI', 'MEINEM', '16', 'STRECKE'}
question = ('WELCHE STRECKE?', "SCHREIB'S IN DIE KOMMENTARE")

chords = [(45, [57, 60, 64, 69]), (41, [57, 60, 65, 69]), (48, [55, 60, 64, 67]), (43, [55, 59, 62, 67])]
hook = [[(0, 76, 3), (3, 74, 1), (4, 72, 2), (6, 76, 4), (12, 79, 2), (14, 76, 2)],
        [(0, 77, 3), (3, 76, 1), (4, 72, 2), (6, 69, 4), (12, 72, 2), (14, 74, 2)],
        [(0, 76, 3), (3, 79, 1), (4, 84, 4), (10, 83, 2), (12, 79, 4)],
        [(0, 74, 3), (3, 79, 1), (4, 83, 4), (10, 79, 2), (12, 74, 4)]]
arpeggio = (0, 2, 1, 3)
last_chord = (33, 57, 60, 64, 69, 76)
six = dict(orders=[(3, 1), (6, .55), (1.5, .25), (9, .3), (12, .12)], growl=(110, 3600), revs=1., turbo=.16)      # a 1.6 litre V6 turbo
