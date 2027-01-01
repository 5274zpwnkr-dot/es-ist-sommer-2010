"""Papa Karl, part 1: a Škoda Octavia with a roof box, the whole family, and no breaks until Italy.

Every caption is (shown, spoken) or (shown, spoken, cue); cameras, speedometer and sound follow the cues.
"""
year = '2010'
seed = 4001
title = 'Papa-Karl-1'
speed = 200                                          # km/h

# Five recordings of a few lines each: (line, words).
script = [
    [('hook', [('Im', 'Im'), ('Rückspiegel', 'Rückspiegel:'), ('ein', 'ein'), ('Škoda', 'Skoda', 'skoda'), ('Octavia', 'Oktavia.')]),
     ('box', [('Mit', 'Mit'), ('Dachbox', 'Dachbox.', 'dachbox')]),
     ('karl', [('Drin', 'Drin'), ('sitzt', 'sitzt'), ('Papa', 'Papa', 'karl.name'), ('Karl', 'Karl.')]),
     ('goal', [('Ziel:', 'Ziel:'), ('Italien', 'Italien.', 'italy')]),
     ('breaks', [('Pausen:', 'Pausen:'), ('keine', 'keine.', 'none')])],
    [('v200', [('200', 'Zweihundert.')]),
     ('wee', [('Papa', 'Papa,'), ('ich', 'ich'), ('muss', 'muss'), ('mal', 'mal.')]),
     ('home', [('Hättest', 'Hättest'), ('du', 'du'), ('zu', 'zu'), ('Hause', 'Hause', 'hause'), ('gehen', 'gehen'), ('können', 'können.')]),
     ('v300', [('300', 'Dreihundert.')]),
     ('porsche', [('Ein', 'Ein'), ('Porsche', 'Porsche', 'porsche.name'), ('macht', 'macht'), ('Platz', 'Platz.', 'platz')]),
     ('says', [('Papa', 'Papa'), ('Karl', 'Karl'), ('sagt:', 'sagt:')]),
     ('geht', [('Geht', 'Geht'), ('doch', 'doch.')])],
    [('v350', [('350', 'Dreihundertfünfzig.')]),
     ('mama', [('Mama', 'Mama'), ('sagt:', 'sagt:')]),
     ('slower', [('Karl,', 'Karl,'), ('fahr', 'fahr'), ('langsamer', 'langsamer.')]),
     ('radio', [('Er', 'Er'), ('macht', 'macht'), ('das', 'das'), ('Radio', 'Radio', 'radio.word'), ('leiser', 'leiser.', 'leiser')])],
    [('v400', [('400', 'Vierhundert.')]),
     ('austria', [('Österreich', 'Österreich.')]),
     ('v401', [('401', 'Vierhunderteins.')]),
     ('gone', [('Nicht', 'Nicht'), ('mehr', 'mehr'), ('Österreich', 'Österreich.')])],
    [('v450', [('450', 'Vierhundertfünfzig.')]),
     ('there', [('Sind', 'Sind'), ('wir', 'wir'), ('bald', 'bald'), ('da', 'da?')]),
     ('since', [('Wir', 'Wir'), ('sind', 'sind'), ('seit', 'seit'), ('zehn', 'zehn'), ('Minuten', 'Minuten'), ('da', 'da.')]),
     ('shade', [('Ich', 'Ich'), ('such', 'such'), ('einen', 'einen'), ('Parkplatz', 'Parkplatz', 'parkplatz'), ('im', 'im'), ('Schatten', 'Schatten.')]),
     ('asks', [('Dann', 'Dann'), ('fragt', 'fragt'), ('Mama:', 'Mama:')]),
     ('oma', [('Karl', 'Karl'), ('wo', 'wo'), ('ist', 'ist'), ('eigentlich', 'eigentlich'), ('Oma', 'Oma?', 'oma.word')]),
     ('fetch', [('Wer', 'Wer'), ('holt', 'holt'), ('sie', 'sie'), ('ab', 'ab?')])],
]
