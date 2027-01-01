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
     ('gt', line('Porsche', 'Carrera', ('GT', 'G T.'), ('612', 'Sechshundertzwölf', 'gt.power'), ('PS', 'P S.'))),
     ('skoda', line(('Skoda', 'Skoda'), ('Octavia', 'Oktavia.'))),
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
order = ['hook', 'mistake', 'gt', 'skoda', 'skoda.power', 'box', 'move', 'smile', 'darling', 'v200', 'still', 'v300', 'sweat',
         'v350', 'shifts', 'third', 'later', 'station', 'second', 'what', 'tdi', 'andbox', 'rest', 'question']

# Invented voices for the two characters, by part; the narrator reads the rest.
voices = {
    3: 'Ein deutscher Mann um die fünfzig mit sehr tiefer, rauer, kratziger Stimme. Er spricht langsam, trocken und völlig gelassen, '
       'selbstbewusst und charmant, mit einem leichten Grinsen. Kein Schreien.',
    4: 'Ein junger, reicher, arroganter deutscher Sportwagenfahrer mit heller, schnöseliger Stimme. Er spricht schnell, genervt und überheblich.',
}
pitch = {3: .90, 4: .82}
voice = 'voice-karl2-53213477112'
takes = [6, 2, 3, 2, 4]                             # takes 4 to 6 are 1 to 3 of voice-karl2-53214980262
tempo = 1.05

cars = ['skoda', 'gt', 'traffic', 'traffic']
props = ['roofbox', 'karl-cake', 'karl-drive', 'karl-radio', 'karl-shift0', 'karl-shift1', 'karl-shift2', 'karl-shift3', 'mama', 'mama-cake',
         'driver', 'driver-wet', 'karl-stand', 'driver-stand', 'gas']
sources = {'octavia98': '0badfb448123432aa186175ccbf89849', 'octavia2000': '892e152237fa4e8bbeb6afb20169f0c2',
           'roofbox': '32331d6073bc409fb9329b42fb8e3bed', 'gas': '02a11319cb744999adddd7236a46bf8e',
           'bald': '78d5264b42a3476f98441d14d8c39da4', 'heads': '355aa1074b38452d92176f90a1aa8bb2',
           'women': '8a9a546f928e4fdda786fa9708cdcec2', 'womanbody': '4feb40e2e72e47e6a73756afbf617967',
           'manbody': 'db6fee7eeda44d4a9e330faa33ca93d2', 'cake': 'd22ee921f0eb419f83c0a6305d8170a5'}      # Sketchfab

bright = {'LICHTHUPE', 'FEHLER', 'GT', '612', '90', 'DACHBOX', 'OPA', 'KUCHEN', '200', '300', '350', 'SCHWITZT', 'DRITTEN', 'TANKSTELLE', 'TDI', 'MOTOR'}
panels = [('gt', 'skoda', [('PORSCHE', 'CARRERA GT'), ('LEISTUNG', '612 PS')], 'gt.power'),
          ('skoda', 'box', [('SKODA', 'OCTAVIA'), ('LEISTUNG', '90 PS')], 'skoda.power')]
question = ('WAS IST DA DRIN?', "SCHREIB'S IN DIE KOMMENTARE")

length = 45
pauses = dict(hook=.3, mistake=.35, gt=.55, skoda=.45, box=.25, move=1.0, smile=.5, darling=.3, v200=1.0, still=.25, v300=.7, sweat=.3,
              v350=.7, shifts=.3, third=.45, later=1.5, station=.25, second=.4, what=1.5, tdi=.45, andbox=.55, rest=.75, question=3.6)
pauses |= {'skoda.power': .25}
fixed = [('end', 42.3)]


def pace(at):
    """Papa Karl's speedometer: (second, km/h)."""
    return [(0, 176), (at('v200')-.6, 185), (at('v200')+.05, 200), (at('v300')-.8, 200), (at('v300')+.1, 300),
            (at('v350')-.6, 300), (at('v350')+.1, 350), (at('dritten')-.15, 350), (at('dritten')+1.1, 420), (100, 420)]


def arrive(at):                         # the filling station
    return round((at('later')-.45)*30)/30


def leave(at):                          # back on the road
    return round((at('motor')+.85)*30)/30


def rolls(at):                          # the Porsche comes in
    return round((at('what')-1.55)*30)/30


def knocks(at):
    """When something in the roof box moves: once early on, then three times, then for good."""
    k = leave(at)
    return [(at('dachbox')+.42, .6), (k+.50, .8), (k+.72, .8), (k+1.02, 1.3), (k+2.55, .8), (k+2.75, 1.), (at('end.box')+.55, 1.2), (at('end.box')+.78, 1.4), (at('end.box')+1.15, 1.6)]


def ease(t, a, b):
    x = min(max((t-a)/(b-a), 0.), 1.)
    return x*x*(3-2*x)


def acting(at, t):
    """(nod, tilt, turn) of Karl, Mama, the son (or the Porsche driver) and the daughter."""
    from math import sin
    hold = lambda a, b, soft=.25: ease(t, a, a+soft)-ease(t, b, b+soft)  # noqa: E731
    karl = [.03+.008*sin(5.1*t), .01*sin(1.9*t), .05+.012*sin(1.7*t)]
    mama = [.02+.008*sin(4.3*t), .015*sin(1.3*t), .02*sin(.9*t)]
    son = [.02+.01*sin(4.7*t), .03*sin(1.1*t), -.1+.03*sin(.8*t)]
    girl = [.02+.01*sin(5.3*t), .03*sin(1.4*t), .1+.03*sin(.7*t)]
    karl[1] += .10*hold(at('mistake'), at('gt'), .5)                      # a small tilt: big mistake
    karl[0] += .07*hold(at('mistake'), at('gt'), .5)
    karl[2] -= .75*hold(at('opa')-.1, at('laechelt'), .3)                 # he looks across, and back
    karl[2] -= .45*hold(at('darling')-.1, at('kuchen')+.2)
    mama[2] += .5*hold(at('darling')+.1, at('v200')-.5)
    if at('move')-.9 <= t < at('smile') or at('sweat')-.3 <= t < at('v350')-.3:       # the son's seat in this model is the driver of the Porsche
        angry = ease(t, at('move')-.5, at('move')-.1) if t < at('smile') else 0.
        son = [.05*sin(9*t)*angry+.03, .04*sin(3.1*t), .95*angry+.05*sin(2*t)]
        if t >= at('sweat')-.3:
            son = [.03+.03*sin(13*t), .04*sin(17*t), .55*ease(t, at('sweat')+.2, at('sweat')+.5)*(1-ease(t, at('schwitzt')+.15, at('schwitzt')+.45))]
    if arrive(at) <= t < leave(at):
        karl = [.05+.02*sin(2.1*t), .02*sin(1.3*t), .06*sin(.9*t)]
        karl[2] += .5*hold(rolls(at)+.1, at('what')-.35)
        karl[1] += .09*hold(at('rest')-.2, leave(at), .4)
        puffing = .05*sin(7.5*t)
        son = [.06+puffing, .03*sin(2.3*t), .03*sin(1.9*t)]
        son[0] -= .22*hold(at('andbox')-.1, at('und.box')+.5)              # up to the box
    if t >= leave(at):
        karl[0] -= .16*hold(leave(at)+1.05, leave(at)+1.9)
    return karl, mama, son, girl


def speaking(at, t):
    """Jaws: Papa Karl's and the Porsche driver's."""
    from math import sin
    def talk(spans, size, beat):
        return next((size*abs(sin(beat*(t-a))) for a, b in spans if a-.03 <= t < b), 0.)
    eating = [(at('second')-.2, at('second')+1.9), (at('what')+.1, at('tdi')-.4), (at('andbox')-.1, at('rest')-.45)]
    return (talk([(at('darling'), at('kuchen')+.4), (at('tdi'), at('tdi')+1.3), (at('rest'), at('motor')+.4)], .010, 11.5)
            or talk(eating, .007, 6.5)), talk([(at('move'), at('opa')+.35), (at('what'), at('what')+1.), (at('andbox'), at('und.box')+.5)], .009, 13.)


def shots(at):
    """start, scene, camera from -> to, aim from -> to, vertical field of view, shutter samples.

    Scenes: mirror, road (beside Papa Karl), porsche (beside the Porsche), station. Driver on the left, road along +y.
    """
    k, swap = leave(at), at('kuchen')+.30
    return [
        (0, 'mirror', *[(0, 0, 0)]*4, 46, 1),
        (at('mistake')-.2, 'road', (.05, 2.30, 1.42), (-.14, 1.75, 1.34), (-.30, 0, 1.03), (-.37, 0, 1.07), 29, 1),
        (at('gt')-.15, 'porsche', (1.9, 5.0, .75), (-.4, 5.0, .62), (0, .4, .62), (0, .4, .66), 46, 2),
        (at('skoda')-.15, 'road', (2.6, 5.6, 1.3), (1.5, 4.9, 1.05), (0, 0, .95), (0, 0, 1.0), 48, 2),
        (at('box')-.1, 'road', (2.3, 4.9, 1.35), (1.5, 3.9, 1.5), (0, .1, 1.55), (0, .1, 1.62), 38, 1),
        (at('move')-.75, 'porsche', (-2.1, .62, 1.14), (-1.62, .36, 1.05), (-.30, -.10, .84), (-.35, -.08, .87), 32, 1),
        (at('smile')-.2, 'road', (-.02, 1.90, 1.38), (-.12, 1.62, 1.35), (-.36, 0, 1.06), (-.38, 0, 1.08), 27, 1),
        (at('darling')-.1, 'road', (0, 3.15, 1.47), (0, 2.75, 1.41), (0, 0, .99), (0, 0, 1.0), 38, 1),
        (at('v200')-.55, 'road', (-1.9, 7.6, 1.5), (-1.5, 6.3, 1.35), (1.7, -1.0, .85), (1.5, -1.2, .9), 52, 3),
        (at('still')-.1, 'road', (3.0, 6.2, 1.55), (2.6, 5.6, 1.65), (.35, -2.5, .95), (.35, -2.5, 1.0), 50, 2),
        (at('v300')-.45, 'road', (1.6, 6.2, .5), (.5, 4.7, .6), (0, .4, 1.0), (0, .6, 1.02), 56, 3),
        (at('sweat')-.15, 'porsche', (-1.9, .50, 1.10), (-1.35, .28, 1.0), (-.34, -.10, .86), (-.36, -.09, .88), 31, 1),
        (at('v350')-.45, 'road', (2.7, 2.5, .62), (2.25, 1.3, .42), (.75, 1.1, .42), (.75, 1.16, .33), 54, 5),
        (at('shifts')-.1, 'road', (.20, -.42, 1.10), (.11, -.25, .98), (-.02, .16, .62), (-.02, .16, .61), 50, 1),
        (at('third')-.05, 'launch', (.9, -6.3, 1.5), (.5, -6.0, 1.3), (-.1, 6, 1.0), (-.1, 6, .95), 52, 2),
        (arrive(at), 'station', (8.6, -12.5, 2.6), (10.0, -10.0, 2.2), (19.2, 1.5, 2.1), (18.9, 1.0, 1.9), 52, 1),
        (at('second')-.15, 'station', (15.3, -2.5, 1.55), (15.9, -1.9, 1.55), (17.45, .25, 1.36), (17.42, .22, 1.42), 38, 1),
        (rolls(at), 'station', (14.9, 1.4, 1.0), (15.1, .7, 1.1), (15.75, -6, .85), (15.75, -6, 1.1), 48, 1),
        (at('what')-.3, 'station', (16.95, .75, 1.62), (16.85, .40, 1.60), (16.42, -1.4, 1.42), (16.42, -1.4, 1.48), 37, 1),
        (at('tdi')-.25, 'station', (15.95, -1.75, 1.56), (16.15, -1.45, 1.56), (17.42, .2, 1.45), (17.40, .2, 1.52), 33, 1),
        (at('andbox')-.2, 'station', (13.9, 1.2, 1.55), (14.25, 1.0, 1.55), (17.0, -.58, 1.36), (17.0, -.58, 1.42), 62, 1),
        (at('rest')-.35, 'station', (16.1, -1.5, 1.55), (16.45, -1.1, 1.56), (17.40, .2, 1.50), (17.38, .2, 1.55), 29, 1),
        (k, 'road', (2.5, -2.7, 2.15), (1.8, -2.1, 2.0), (0, .2, 1.66), (0, .2, 1.70), 42, 1),
        (k+1.45, 'road', (.24, -.34, 1.14), (.10, -.14, 1.00), (-.06, .36, .74), (-.04, .36, .70), 54, 1),
        (at('question')-.5, 'road', (2.7, -6.2, 2.0), (1.0, -5.4, 2.25), (0, 0, 1.25), (0, .4, 1.45), 46, 2),
    ]


lamps = (.60, 1.95, .60)                             # of the Carrera GT
flashes = (.35, .62, .89, 1.5, 1.77)                 # when he flashes them

# Original music: a cocky surf riff in E minor. (bass, chord), and a hook of (sixteenth, note, length).
chords = [(40, [59, 64, 67, 71]), (40, [59, 64, 67, 71]), (45, [60, 64, 69, 72]), (47, [59, 63, 66, 71])]
hook = [[(0, 76, 2), (2, 76, 1), (3, 79, 2), (6, 76, 2), (8, 74, 2), (10, 71, 2), (12, 74, 3)],
        [(0, 76, 2), (2, 76, 1), (3, 79, 2), (6, 81, 2), (8, 83, 4), (12, 81, 2), (14, 79, 2)],
        [(0, 81, 2), (2, 81, 1), (3, 84, 2), (6, 81, 2), (8, 79, 2), (10, 76, 2), (12, 79, 3)],
        [(0, 78, 3), (3, 75, 3), (6, 78, 2), (8, 83, 6), (14, 75, 2)]]
arpeggio = (0, 2, 1, 3)
last_chord = (40, 59, 64, 67, 71, 76)
diesel = dict(orders=[(2, .5), (4, 1), (6, .22), (8, .5), (12, .24), (16, .1)], growl=(55, 900), revs=1., clatter=.55)
ten = dict(orders=[(5, 1), (10, .6), (2.5, .2), (15, .28), (20, .12)], growl=(120, 3400), revs=1.)      # the Porsche's V10

credits = ('Skoda Octavia Combi 1998 by szymonpasterczyk, Skoda Octavia 2000 (wheels) by tonielpro520, Thule Motion XL 800 by ProtoTech Workbench, '
           '2005 Porsche Carrera GT by koyd, Lowpoly Gas Station by AspectStudio, bald head by Frolce, heads by Jungle Jim, '
           'clothed bodies by bettarello, apple pie by Wavebe, VW Golf IV by vasilebetivu62 (all CC BY 4.0)')
