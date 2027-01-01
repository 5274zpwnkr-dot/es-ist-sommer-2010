"""Everything for the roof box duel. People and box are models of their own, so each shot seats whom it needs.

All of them share the Škoda's coordinates; the Porsche driver has the Porsche's.
"""
import sys

import numpy as np

import models
import octavia
import people
from octavia import WHEEL, parts, rows
from people import KARL, block, chain, pie, place, ribbon, seat_one, trunk

ORIGIN, SCALE = np.array([0, .111, -.008]), .9419           # as octavia.py measures the car
DARK = (.10, .10, .11)
WHITE, SKIN = (232, 230, 224), (.95, 1.12, 1.3)
DRIVER = ('heads.glb', 'Material_0.017')


def save(name, out, layers, fit=True):
    car = np.concatenate(out).astype('f4')
    if fit:
        car[:, :3] = (car[:, :3]-ORIGIN)*SCALE
        head = car[:, 9] > 25
        car[head, 10:13] = (car[head, 10:13]-ORIGIN)*SCALE
    assert np.isfinite(car).all()
    np.save(name+'.npy', car)
    np.save(name+'-maps.npy', np.stack(list(layers.values()) or [np.full((1024, 1024, 4), 255, 'u1')]))
    print(name, len(car)//3, 'triangles', car[:, :3].min(0).round(2), car[:, :3].max(0).round(2), flush=True)


def grip(centre, side, reach=.165):
    rim, near = np.array(centre)+[side*reach, 0, 0], np.array([0, .92, .39])
    at = lambda out, up: rim+[side*out, 0, 0]+near*up  # noqa: E731
    return [np.array(centre)+[side*.215, .30, -.11], at(.034, .066), at(.030, -.012), at(.004, -.036), at(-.030, -.014)]


def cake(layers, spot, tilt=(0, 0, .5), eaten=False):
    """The tart on its plate; eaten: two pieces are gone."""
    data, plate, tart, picture = pie()
    extra = []
    if eaten:
        tri = data.reshape(-1, 3, 8)
        m = tri[:, :, :3].mean(1)
        angle, reach = np.arctan2(m[:, 1]-tart[1], m[:, 0]-tart[0]), np.hypot(*(m[:, :2]-tart).T)
        floor = np.median(m[(reach > .52) & (reach < .6), 2])
        gone = (angle > -2.2) & (angle < -.7) & (reach < .49)
        top = m[gone, 2].max()
        data = tri[~gone].reshape(-1, 8)
        for a in (-2.2, -.7):                        # the filling, where it was cut
            far = np.array([*(tart+.46*np.array([np.cos(a), np.sin(a)])), 0])
            near = np.array([*tart, 0])
            n = np.array([np.sin(a), -np.cos(a), 0])*(1 if a > -1 else -1)
            for p, z in ((near, floor), (far, floor), (far, top), (far, top), (near, top), (near, floor)):
                extra.append([*(p+[0, 0, z]), *n, 0, 0])
        for k in range(12):                          # and the plate underneath
            a, b = -2.2+1.5*k/12, -2.2+1.5*(k+1)/12
            for p in ((0, 0), (.5*np.cos(a), .5*np.sin(a)), (.5*np.cos(b), .5*np.sin(b))):
                extra.append([*(tart+np.array(p)), floor+.002, 0, 0, 1, 1, 0])
        extra = np.array(extra, float)
        place(extra, plate, .235, np.array(spot, float), tilt)
    place(data, plate, .235, np.array(spot, float), tilt)
    layers['cake'] = picture
    out = [block(data, len(layers)-1)]
    if eaten:
        fill = rows(extra, 24, (1, 1, 1))
        fill[:, 6:9] = np.where(extra[:, 6:7] > .5, (.90, .89, .86), (.80, .58, .24))
        out.append(fill)
    return out


def karl(name, hands, more=(), lever=None):
    layers, out = {}, []
    x = WHEEL[0]
    body = seat_one(layers, out, 'karl', 'manbody.glb', KARL, (x, .13, .90), .84, WHITE, hands, kind=26, skin=SKIN)
    out.append(chain(body, (x, .13, .90)))
    out.append(ribbon((x+.24, .30, 1.08), (x-.20, .14, .50), (0, -1, .1), trunk(body, x, -.10), .046, DARK))
    for spot, tilt in more:
        out += cake(layers, spot, tilt)
    if lever is not None:
        out.append(stick(lever))
    save(name, out, layers)


TRAY = np.array([.10, -.20, 1.00])                          # Papa Karl carries the tart like a waiter
LAP = np.array([-.42, -.24, .93])
GEAR = np.array([.0, -.06, .645])


def tray(centre, side, under=.035):
    c = np.array(centre)-[0, 0, under]
    return [c+[side*.10+.12, .26, -.24], c+[side*.02, .10, -.03], c+[side*-.02, -.06, .0]]


def mama(name, holding):
    layers, out = {}, []
    hands = {s: [LAP+[s*.27, .24, -.16], LAP+[s*.17, .07, -.03], LAP+[s*.07, -.03, -.025]] for s in (-1, 1)} if holding else None
    body = seat_one(layers, out, 'mama', 'womanbody.glb', ('women.glb', 'Material_0.005'), (-.42, .15, .87), .80, (196, 62, 70), hands, kind=27)
    out.append(ribbon((-.66, .30, 1.06), (-.22, .14, .50), (0, -1, .1), trunk(body, -.42, -.10), .046, DARK))
    if holding:
        out += cake(layers, LAP, (.10, 0, .5))
    save(name, out, layers)


def shift(k):
    """Hand on the lever, from neutral (0) up into third (3)."""
    knob = GEAR+[0, -.035*k, .004*k]
    karl(f'karl-shift{k}', {1: grip(WHEEL, 1), -1: [knob+[.17, .30, .02], knob+[.050, .100, .036], knob+[.014, .020, .020], knob+[-.014, -.030, -.004],
                                                    knob+[-.014, -.030, -.040]]}, lever=knob)


def stick(knob):
    """The gear lever: leather boot, steel rod and a round knob, turned on a lathe."""
    foot, out = np.array([0, -.05, .435]), []
    profile = [(0, .062), (.12, .050), (.30, .030), (.45, .016), (.47, .0065), (.80, .0065), (.82, .012), (.88, .021), (.95, .024), (1.02, .021), (1.07, .012), (1.09, 0)]
    for (h0, r0), (h1, r1) in zip(profile, profile[1:]):
        color = (.05, .05, .055) if h0 < .44 or h0 > .8 else (.62, .64, .67)
        for i in range(20):
            a, b = i*np.pi/10, (i+1)*np.pi/10
            p = lambda h, r, q: foot+(knob-foot)*h+[r*np.cos(q), r*np.sin(q), 0]  # noqa: E731
            slope = (r0-r1)/max(1e-3, (h1-h0)*.17)
            for h, r, q in ((h0, r0, a), (h0, r0, b), (h1, r1, b), (h1, r1, b), (h1, r1, a), (h0, r0, a)):
                n = np.array([np.cos(q), np.sin(q), slope])
                out.append([*p(h, r, q), *(n/np.linalg.norm(n)), *color, 16 if h0 > .8 else 24, 0, 0, 0, 0, 0, -1])
    return np.array(out, 'f4')


def skoda():
    layers = {}
    octavia.VOLUME = 'VOL 11'                        # when he turns it up, he means it
    body = octavia.coach(layers)
    count = len(list(parts('roofbox.glb')))
    box, body = body[-count:], body[:-count]
    save('roofbox', box, {})
    people.children(layers, body)
    car = np.concatenate(body).astype('f4')
    car[:, :3] = (car[:, :3]-ORIGIN)*SCALE
    spin, head = (car[:, 12] > 0) & (car[:, 9] < 24), car[:, 9] > 25
    car[head, 10:13] = (car[head, 10:13]-ORIGIN)*SCALE
    for axle in (-1, 1):
        own = spin & (np.sign(car[:, 1]) == axle)
        low, high = car[own, :3].min(0), car[own, :3].max(0)
        car[own, 10:13] = 0, (low[1]+high[1])/2, (low[2]+high[2])/2
    car = models.plates(car, layers, ((-1, .41, .26, .056), (1, .735, .26, .056)))
    for old, new in ((8, 14), (9, 17)):
        car[car[:, 9] == old, 9] = new
    save('skoda', [car], layers, False)


def drops(head, pivot, count=22):
    """Beads of sweat on forehead, temples and cheeks."""
    rng = np.random.default_rng(7)
    low, high = head[:, 2].min(), head[:, 2].max()
    size = high-low
    middle = head[:, 0].mean()
    front = head[(head[:, 4] < -.35) & (head[:, 2] > low+.45*size) & (head[:, 2] < low+.74*size) & (abs(head[:, 0]-middle) < .27*size)]
    front = front[(front[:, 2] > low+.645*size) | (abs(front[:, 0]-middle) > .17*size)]           # never on the eyes
    out, taken = [], []
    for p in front[rng.permutation(len(front))]:
        if any(np.linalg.norm(p[:3]-q) < .024 for q in taken):
            continue
        taken.append(p[:3].copy())
        r = rng.uniform(.0022, .0040)
        u, v = np.linspace(0, 2*np.pi, 9), np.linspace(0, np.pi, 6)
        ball = lambda a, b: np.array([np.cos(a)*np.sin(b), np.sin(a)*np.sin(b), np.cos(b)])  # noqa: E731
        for a0, a1 in zip(u, u[1:]):
            for b0, b1 in zip(v, v[1:]):
                for a, b in ((a0, b0), (a0, b1), (a1, b1), (a1, b1), (a1, b0), (a0, b0)):
                    n = ball(a, b)
                    out.append([*(p[:3]+n*[r, r*.8, r*(1.9 if n[2] < 0 else 1.2)]), *n, .66, .80, .88, 28, *pivot, 0, 0, -1])
        if len(taken) == count:
            break
    return np.array(out, 'f4')


SEAT = np.array([.36, .10, .722])


def porsche():
    """The Carrera GT with clear glass, leather seats and its window down on the driver's side."""
    car, maps = np.load('carreragt.npy'), np.load('carreragt-maps.npy')
    tri = car.reshape(-1, 3, 16)
    glass = tri[:, 0, 9] == 15
    side = glass & (abs(tri[:, :, 3].mean(1)) > .55)
    tri[glass, :, 9] = 25
    tri[glass, :, 6:9] = .045
    out = [tri[~(side & (tri[:, :, 0].mean(1) > 0))].reshape(-1, 16)]
    wheel = np.array([SEAT[0], -.42, .70])
    for obj, mat, data in parts('octavia98.glb'):
        if mat.name in ('seatl', 'seatr'):
            left = data[:, 0].mean() > 0
            centre = np.array([(data[:, 0].min()+data[:, 0].max())/2, (data[:, 1].min()+data[:, 1].max())/2, data[:, 2].min()])
            if data[:, 2].max()-data[:, 2].min() < .2 or abs(centre[0]) < .1:
                continue
            place(data, centre, .80, np.array([.36 if left else -.36, .12, .10]))
            out.append(rows(data, 24, (.42, .22, .13)))
        elif mat.name == 'steer':
            place(data, data[:, :3].mean(0), .92, wheel, (-1.17, 0, 0))
            out.append(rows(data, 24, (.07, .07, .08)))
    save('gt', out, dict(enumerate(maps)), False)
    for name, wet in (('driver', False), ('driver-wet', True)):
        layers, out = {}, []
        hands = {s: grip(wheel, s, .150) for s in (-1, 1)}
        seat_one(layers, out, 'driver', 'manbody.glb', DRIVER, SEAT, .74, (236, 120, 150), hands, kind=28, big=.88, collar=.070, sink=.030)
        if wet:
            out.append(drops(out[-1], SEAT+[0, 0, .03]))
        save(name, out, layers, False)


def standing(name, head, shirt, trousers, hands, kind, skin=(1, 1, 1), tart=None, wet=False):
    layers, out, size = {}, [], .93
    body, _ = people.load('manbody.glb', .6)
    spot = np.array([0, 0, (.56-body[:, 2].min())*size])
    hands = {s: [spot+np.array(p) for p in pose] for s, pose in hands.items()}
    body = seat_one(layers, out, name, 'manbody.glb', head, spot, size, shirt, hands, kind=kind, skin=skin, trousers=trousers, big=1.04, **({} if head == KARL else dict(collar=.070, sink=.030)))
    if head == KARL:
        out.append(chain(body, spot))
    if wet:
        out.append(drops(out[1], spot+[0, 0, .03]))
    if tart is not None:
        out += cake(layers, spot+tart, (.12, 0, .9), True)
    save(name, out, layers, False)


def station():
    """The filling station as it comes, without what is only inside the shop."""
    layers, out = {}, []
    for obj, mat, data in parts('gas.glb'):
        if obj.name.startswith(('Box_Open', 'Coin', 'Register', 'Snacks', 'Soda')):
            continue
        image = models.texture(mat)
        if image.name not in layers:
            layers[image.name] = np.asarray(models.Image.open(models.io.BytesIO(image.packed_file.data)).convert('RGBA').resize(
                (1024, 1024), models.Image.Resampling.NEAREST))[::-1].copy()
            layers[image.name][:, :, 3] = 255
        out.append(rows(data, 15 if mat.name == 'Palette.001' else 24, (1, 1, 1), list(layers).index(image.name)))
        out[-1][:, :3] *= .82
    save('gas', out, layers, False)


TART = np.array([-.20, -.40, -.20])
jobs = {
    'skoda': skoda, 'porsche': porsche, 'station': station,
    'karl-cake': lambda: karl('karl-cake', {1: grip(WHEEL, 1), -1: tray(TRAY, -1)}, [(TRAY, (.10, 0, .5))]),
    'karl-drive': lambda: karl('karl-drive', {1: grip(WHEEL, 1)}),
    'karl-radio': lambda: karl('karl-radio', {1: grip(WHEEL, 1), -1: [np.array(WHEEL)+[-.24, .46, -.20], np.array(octavia.RADIO)+[.075, .150, .055],
                                                                     np.array(octavia.RADIO)+[.0, .012, .0]]}),
    'shift': lambda: [shift(k) for k in range(4)],
    'mama': lambda: mama('mama', False), 'mama-cake': lambda: mama('mama-cake', True),
    'karl-stand': lambda: standing('karl-stand', KARL, WHITE, (52, 60, 84), {
        -1: [(-.30, .02, -.36), (-.24, -.26, -.28), (-.20, -.42, -.235)],
        1: [(.37, .10, -.28), (.23, .0, -.47), (.15, -.10, -.53)]}, 26, SKIN, TART),
    'driver-stand': lambda: standing('driver-stand', DRIVER, (236, 120, 150), (226, 220, 206), {
        -1: [(-.34, .08, -.30), (-.20, -.02, -.50), (-.12, -.10, -.53)],
        1: [(.32, -.02, -.34), (.28, -.28, -.20), (.24, -.50, -.10)]}, 28, wet=True),
}
if __name__ == '__main__':
    for job in sys.argv[1:] or jobs:
        jobs[job]()
