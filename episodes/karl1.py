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
cars = ['octavia', 'turbo', 'octavia-radio', 'traffic']         # Papa Karl, the Porsche, Papa Karl with a hand on the radio
props = ['austria', 'italia', 'rest', 'cypress', 'parasol', 'oma-ice', 'parcheggio']
sources = {'octavia98': '0badfb448123432aa186175ccbf89849', 'octavia2000': '892e152237fa4e8bbeb6afb20169f0c2',
           'heads': '355aa1074b38452d92176f90a1aa8bb2', 'women': '8a9a546f928e4fdda786fa9708cdcec2',
           'bald': '78d5264b42a3476f98441d14d8c39da4', 'manbody': 'db6fee7eeda44d4a9e330faa33ca93d2', 'ice': '0037b41c414b45eeb1d651b2e3337e41',
           'cypress': '2c596282c551468ea6c6a129405e6b68', 'parasol': '1014ad7c8a4c4aa8ba5e88fc6151aa4f'}      # Sketchfab

bright = {'DACHBOX', 'ITALIEN', 'KEINE', '200', '300', '350', '400', '401', '450', 'PORSCHE', 'LEISER', 'ÖSTERREICH', 'SCHATTEN', 'OMA'}
panels = [('karl', 'goal', 'AM STEUER', 'PAPA KARL'), ('goal', 'breaks', 'ZIEL', 'ITALIEN'), ('breaks', 'v200', 'PAUSEN', 'KEINE')]
question = ('WER HOLT OMA AB?', "SCHREIB'S IN DIE KOMMENTARE")

voice = 'voice-karl1-53189117902'
takes = [1, 1, 1, 3, 2]
tempo = 1.04
length = 42
pauses = dict(hook=.15, box=.25, karl=.35, goal=.4, breaks=.3, v200=.75, wee=.4, home=.4, v300=.7, porsche=.4, says=.7, geht=.3,
              v350=.75, mama=.4, slower=.25, radio=.55, v400=1.25, austria=.4, v401=.45, gone=.3, v450=.75, there=.35, since=.95,
              shade=.4, asks=1., oma=.35, fetch=1.35)
fixed = [('end', 39.4)]


def pace(at):
    """What the speedometer shows: (second, km/h)."""
    rows = [(0, 188), (at('v200')-.5, 192), (at('v200')+.05, 200)]
    for cue, before, v in (('v300', 200, 300), ('v350', 300, 350), ('v400', 350, 400), ('v450', 401, 450)):
        rows += [(at(cue)-.9, before), (at(cue)+.1, v)]
        if v == 400:
            rows += [(at('v401')-.1, 400), (at('v401')+.02, 401)]
    return rows+[(arrive(at), 450), (arrive(at)+.55, 7), (100, 7)]


def arrive(at):                         # Italy, a car park
    return round((at('since')-.35)*30)/30


def alone(at):                          # the rest area, much further north
    return round((at('oma.word')+.62)*30)/30


def ease(t, a, b):
    x = min(max((t-a)/(b-a), 0.), 1.)
    return x*x*(3-2*x)


def acting(at, t):
    """(nod, tilt, turn) for Karl, Mama, son and daughter; negative turns look towards the passenger side."""
    from math import sin
    look = lambda a, b, soft=.25: ease(t, at(a), at(a)+soft)-ease(t, at(b), at(b)+soft)  # noqa: E731
    karl = [.03+.008*sin(5.1*t), .01*sin(1.9*t), .10+.012*sin(1.7*t)]
    mama = [.02+.008*sin(4.3*t), .015*sin(1.3*t), .02*sin(.9*t)]
    son = [.02+.01*sin(4.7*t), .03*sin(1.1*t), -.1+.03*sin(.8*t)]
    girl = [.02+.01*sin(5.3*t), .03*sin(1.4*t), .1+.03*sin(.7*t)]
    son[1] += .10*sin(7.5*t)*look('wee', 'home')     # he really has to go
    karl[0] += .12*ease(t, at('geht'), at('geht')+.2)*(1-ease(t, at('geht')+.3, at('geht')+.55))
    mama[2] += .75*look('mama', 'radio')             # she turns to him
    karl[2] -= .25*look('radio', 'leiser')
    girl[0] -= .10*look('there', 'since')
    karl[2] += .55*look('shade', 'asks')             # searching for shade on both sides
    karl[2] -= 1.0*(ease(t, at('parkplatz'), at('parkplatz')+.3)-ease(t, at('asks')-.2, at('asks')+.1))
    mama[2] += .70*ease(t, at('asks')+.2, at('asks')+.6)
    karl[2] -= .45*ease(t, at('oma')+.35, at('oma')+.7)
    son[2] -= .85*ease(t, at('oma')+.45, at('oma')+.8)           # both look at the empty seat
    girl[2] += .85*ease(t, at('oma')+.6, at('oma')+.95)
    if t >= alone(at):                               # Oma, unimpressed
        son = [.03+.02*sin(1.3*t), .02*sin(1.1*t), .55*(1-ease(t, alone(at)+.5, alone(at)+1.))]
    return karl, mama, son, girl


def chewing(at, t):
    """Papa Karl's jaw while he speaks."""
    from math import sin
    for a, b in ((at('home'), at('home')+1.25), (at('geht'), at('geht')+.45), (at('since'), at('asks')-.45)):
        if a-.03 <= t < b:
            return .010*abs(sin(11.5*(t-a)))
    return 0.


def shots(at):
    """start, scene, camera from -> to, aim from -> to, vertical field of view, shutter samples.

    Scenes: mirror, road (beside Papa Karl), radio (his hand on the volume), italy, oma. Driver on the left, road along +y.
    """
    return [
        (0, 'mirror', *[(0, 0, 0)]*4, 48, 1),
        (at('dachbox')-.25, 'road', (2.9, 5.2, 2.5), (1.9, 4.3, 2.15), (0, -.2, 1.35), (0, -.2, 1.5), 42, 2),
        (at('karl')-.1, 'road', (.35, 2.95, 1.50), (-.05, 2.35, 1.44), (-.34, 0, 1.0), (-.38, 0, 1.03), 32, 1),
        (at('goal')-.1, 'road', (2.9, -6.4, 1.7), (1.2, -7.4, 2.2), (0, -.2, .9), (0, 1.5, 1.0), 48, 2),
        (at('breaks')-.1, 'road', (0, 3.5, 1.5), (0, 3.0, 1.42), (0, 0, .97), (0, 0, .99), 42, 1),
        (at('v200')-.35, 'road', (6.6, 2.6, 1.0), (7.1, -1.0, 1.1), (0, .1, 1.45), (0, 0, 1.45), 48, 3),
        (at('wee')-.15, 'road', (-.06, -.02, 1.16), (-.10, -.12, 1.15), (-.40, -1.0, .93), (-.41, -1.0, .94), 50, 1),
        (at('home')-.15, 'road', (.02, 1.95, 1.37), (-.10, 1.70, 1.36), (-.39, 0, 1.06), (-.39, 0, 1.07), 27, 1),
        (at('v300')-.45, 'road', (1.5, 6.0, .55), (.5, 4.6, .62), (0, .6, .9), (0, .8, .95), 56, 3),
        (at('porsche')-.1, 'road', (.9, -7.4, 2.9), (.5, -6.2, 2.5), (.3, 9, .6), (.5, 9, .6), 50, 2),
        (at('says')-.35, 'road', (-2.5, 1.2, 1.25), (-2.3, .75, 1.2), (-.3, .05, 1.03), (-.32, .05, 1.05), 29, 1),
        (at('v350')-.4, 'road', (2.7, 2.5, .62), (2.25, 1.3, .42), (.75, 1.1, .42), (.75, 1.16, .33), 54, 5),
        (at('mama')-.1, 'road', (-.05, 2.2, 1.32), (.04, 1.95, 1.28), (.28, 0, 1.03), (.34, 0, 1.04), 33, 1),
        (at('radio')-.12, 'radio', (.24, -.34, 1.14), (.10, -.14, 1.00), (-.06, .36, .74), (-.04, .36, .70), 54, 1),
        (at('v400')-.95, 'road', (3.4, -9.5, 3.4), (.9, -8.3, 3.0), (0, 6, 1.5), (0, 9, 2.5), 58, 2),
        (at('v401')-.12, 'road', (-.9, 4.3, .9), (.5, 3.9, 1.25), (0, .5, 1.0), (0, .4, 1.0), 52, 2),
        (at('gone')-.1, 'road', (1.5, -8.0, 2.2), (.6, -7.4, 2.4), (0, 9, 3.0), (0, 9, 2.9), 56, 2),
        (at('v450')-.45, 'road', (-1.0, 7.5, .5), (.2, 4.4, .75), (0, 0, 1.0), (0, .4, .95), 62, 4),
        (at('there')-.12, 'road', (.06, -.02, 1.16), (.10, -.12, 1.14), (.40, -1.0, .92), (.41, -1.0, .93), 48, 1),
        (arrive(at), 'italy', (-5.2, 7.2, 2.3), (-4.3, 6.2, 1.9), (.6, 0, 1.2), (.4, 0, 1.1), 50, 1),
        (at('shade')-.12, 'italy', (.15, 2.5, 1.36), (-.05, 2.2, 1.32), (-.32, 0, 1.02), (-.36, 0, 1.04), 31, 1),
        (at('asks')-.3, 'italy', (-.18, 2.25, 1.33), (-.02, 2.0, 1.29), (.30, 0, 1.03), (.36, 0, 1.05), 30, 1),
        (at('oma')+.3, 'italy', (0, .28, 1.27), (0, .02, 1.20), (0, -1.0, .84), (0, -1.0, .78), 74, 1),
        (alone(at), 'oma', (1.2, -5.6, 1.5), (.45, -3.9, 1.35), (.3, 0, 1.25), (.10, 0, 1.12), 44, 1),
        (at('fetch')+.62, 'oma', (.10, -2.0, 1.42), (.05, -1.65, 1.40), (.04, 0, 1.28), (.05, 0, 1.28), 32, 1),
    ]


# Headlights and left indicator (sideways, forward, up), in metres.
lamps = (.56, 2.02, .62)
indicator = (-.74, 1.90, .62)

# Original music: a sunny holiday tune in C major. (bass, chord), and a hook of (sixteenth, note, length).
chords = [(48, [60, 64, 67, 72]), (43, [59, 62, 67, 71]), (45, [60, 64, 69, 72]), (41, [60, 65, 69, 72])]
hook = [[(0, 79, 3), (3, 76, 3), (6, 79, 2), (8, 84, 4), (12, 83, 2), (14, 81, 2)],
        [(0, 79, 3), (3, 74, 3), (6, 79, 2), (8, 83, 4), (12, 81, 2), (14, 79, 2)],
        [(0, 76, 3), (3, 81, 3), (6, 84, 2), (8, 88, 4), (12, 86, 2), (14, 84, 2)],
        [(0, 81, 3), (3, 84, 3), (6, 81, 2), (8, 79, 6), (14, 76, 2)]]
arpeggio = (0, 2, 1, 3)
last_chord = (48, 60, 64, 67, 72, 76)
diesel = dict(orders=[(2, .5), (4, 1), (6, .22), (8, .5), (12, .24), (16, .1)], growl=(55, 900), revs=1., clatter=.55)
boxer = dict(orders=[(3, .6), (6, 1), (9, .5), (12, .5), (18, .25)], growl=(85, 2600), revs=1., turbo=.4)

credits = ('Skoda Octavia Combi 1998 by szymonpasterczyk, Skoda Octavia 2000 (wheels) by tonielpro520, Thule Motion XL 800 by ProtoTech Workbench, '
           'bald head by Frolce, heads by Jungle Jim, '
           'clothed body by bettarello, ice cream by Halabalo067, apple pie by Wavebe, cypress by nenjo, parasol by stealth86, VW Golf IV by vasilebetivu62 (all CC BY 4.0), '
           'Porsche 911 Turbo by Alex.Ka. (CC BY-NC 4.0)')
