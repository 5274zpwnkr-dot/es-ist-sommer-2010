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
takes = [1, 1, 1, 1, 1]
tempo = 1.05
length = 30
pauses = dict(hook=.3, really=.45, track=.7, egg=.35, later=.9, wheels=.3, round=.4, bug=1., now=1.9, question=10.)
fixed = [('end', 28.6)]
