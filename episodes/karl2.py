"""Papa Karl: what is in the roof box? A Carrera GT flashes its lights at the wrong Škoda.

Parts are recorded per speaker, so `order` puts the lines into the order of the film.
"""
year = '2010'
seed = 4102
title = 'Papa-Karl-Dachbox'
speed = 200                                          # km/h


def line(*words):
    return [w if isinstance(w, tuple) else (w.strip(',.!?:').rstrip('.'), w) for w in words]


script = [
    [('hook', line('Ein', ('Porsche', 'Porsche', 'porsche'), 'gibt', 'Papa', ('Karl', 'Karl', 'karl.name'), ('Lichthupe', 'Lichthupe.', 'flash'))),
     ('mistake', line('Großer', 'Fehler.')),
     ('gt', line('Porsche', 'Carrera', ('GT', 'G T.'))),
     ('gt.power', line(('612', 'Sechshundertzwölf'), ('PS', 'P S.'))),
     ('skoda', line(('Škoda', 'Skoda'), ('Octavia', 'Oktavia.'))),
     ('skoda.power', line(('90', 'Neunzig'), ('PS', 'P S.'))),
     ('box', line('Und', 'eine', ('Dachbox', 'Dachbox.', 'dachbox')))],
    [('v200', line(('200', 'Zweihundert.'))),
     ('still', line('Der', 'Porsche', 'ist', 'noch', ('dran', 'dran.', 'dran'))),
     ('v300', line(('300', 'Dreihundert.'))),
     ('sweat', line('Der', 'Porsche', ('schwitzt', 'schwitzt.', 'schwitzt'))),
     ('v350', line(('350', 'Dreihundertfünfzig.'))),
     ('shifts', line('Papa', 'Karl', ('schaltet', 'schaltet.', 'schaltet'))),
     ('third', line('In', 'den', ('dritten', 'dritten.', 'dritten')))],
    [('smile', line('Papa', 'Karl', ('lächelt', 'lächelt.', 'laechelt'))),
     ('later', line('Zehn', 'Minuten', 'später.')),
     ('station', line('Tankstelle.')),
     ('second', line('Papa', 'Karl', 'ist', 'schon', 'beim', ('zweiten', 'zweiten', 'zweiten'), 'Stück', 'Kuchen.')),
     ('question', line('Was', 'ist', ('wirklich', 'wirklich', 'wirklich'), 'in', 'der', ('Dachbox', 'Dachbox?', 'end.box')))],
    [('darling', line('Schatz,', 'halt', 'mal', 'den', ('Kuchen', 'Kuchen.', 'kuchen'))),
     ('tdi', line(('1.9', 'Eins neun'), ('TDI', 'T D I.'))),
     ('rest', line('Den', 'Rest', 'vom', ('Motor', 'Motor.', 'motor')))],
    [('move', line('Mach', 'Platz,', ('Opa', 'Opa!', 'opa'))),
     ('what', line('Was', 'hast', 'du', 'da', 'drin?')),
     ('andbox', line('Und', 'in', 'der', ('Dachbox', 'Dachbox?', 'und.box')))],
]
order = ['hook', 'mistake', 'gt', 'gt.power', 'skoda', 'skoda.power', 'box', 'move', 'smile', 'darling', 'v200', 'still', 'v300', 'sweat',
         'v350', 'shifts', 'third', 'later', 'station', 'second', 'what', 'tdi', 'andbox', 'rest', 'question']

# Invented voices for the two characters, by part; the narrator reads the rest.
voices = {
    3: 'Ein deutscher Mann um die fünfzig mit sehr tiefer, rauer, kratziger Stimme. Er spricht langsam, trocken und völlig gelassen, '
       'selbstbewusst und charmant, mit einem leichten Grinsen. Kein Schreien.',
    4: 'Ein junger, reicher, arroganter deutscher Sportwagenfahrer mit heller, schnöseliger Stimme. Er spricht schnell, genervt und überheblich.',
}
