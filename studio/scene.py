"""The Autobahn, the three cars and the traffic, drawn with the shared Sommer renderer."""
import os
import sys
from pathlib import Path

import moderngl as gl
import numpy as np

shared = Path(__file__).resolve().parent.parent/'preview'
sys.path.append(str(shared))
from highway import highway  # noqa: E402

from episode import show  # noqa: E402

scale = 1 if os.getenv('PROOF') else 2
w, h = 540*scale, 960*scale
ctx = gl.create_standalone_context(backend='egl')
ctx.enable(gl.DEPTH_TEST)
program = ctx.program(vertex_shader=(shared/'scene.vert').read_text(),
                      fragment_shader=(shared/'scene.frag').read_text())
buffer = ctx.simple_framebuffer((w, h), components=3, samples=4)
resolved = ctx.simple_framebuffer((w, h), components=3)
buffer.use()

# Hero, challenger, winner and background traffic, by garage name.
names = show.cars
paint = {'silver': (.57, .595, .62), 'white': (.95, .95, .93), 'black': (.06, .07, .09),
         'green': (.07, .2, .16), 'blue': (.1, .2, .44), 'red': (.55, .06, .06), 'grey': (.34, .37, .41)}
traffic_paint = [paint[c] for c in ('blue', 'grey', 'green', 'white', 'black', 'red')]
maps, bodies = [], []
for name in names+getattr(show, 'props', []):
    body = np.load(name+'.npy')
    body[body[:, 15] >= 0, 15] += sum(map(len, maps))
    maps.append(np.load(name+'-maps.npy'))
    bodies.append(body)
maps = np.concatenate(maps)
atlas = ctx.texture_array((1024, 1024, len(maps)), 4, maps.tobytes())
atlas.build_mipmaps()
atlas.anisotropy = 8
atlas.use(1)
program['maps'] = 1
del maps
noise = ctx.texture((256, 256), 1, np.random.default_rng(42).bytes(256*256))
noise.build_mipmaps()
noise.use(0)
program['grain'] = 0
program['silhouette'].value = 0
program['detail'].value = 1.
program['alarm'].value = 0.


def geometry(data):
    return ctx.vertex_array(program, [(ctx.buffer(data.astype('f4').tobytes()), '3f 3f 3f 1f 3f 3f',
                                       'pos', 'norm', 'rgb', 'kind', 'hub', 'uv')])


# Tyre radius per car, front axle and rear axle share one spin angle.
radius = [float(b[(b[:, 12] > 0) & (b[:, 9] < 24), 12].mean()) for b in bodies[:4]]
clear = [b[b[:, 9] == 25] for b in bodies]            # clear windows are drawn last, over what is behind them
glass = [geometry(b) if len(b) else None for b in clear]
cars = [geometry(b[b[:, 9] != 25]) for b in bodies]
far = geometry(bodies[3][np.isin(bodies[3][:, 9], [2, 3, 4, 6, 15, 16, 19]) | (bodies[3][:, 12] > 0)])


def undergrowth():
    """A dark hedge behind the trees, so no bright sky shows between the trunks."""
    rows = []
    for side in (-1, 1):
        x = -4+side*39
        for y in range(-640, 1290, 6):
            top, after = (6+1.5*np.sin(k*.7)+np.sin(k*.23) for k in (y, y+6))
            a, b, c, d = (x, y, 0), (x, y+6, 0), (x, y+6, after), (x, y, top)
            rows += [(*p, -side, 0, .3, .12, .2, .085, 13, 0, 0, 0, 0, 0, -1) for p in (a, b, c, c, d, a)]
    return np.array(rows, 'f4')


# For an opening that gives nothing away: a tail on its antenna and no car.
tail = bodies[2].reshape(-1, 3, 16)
tail = tail[(tail[:, 0, 9] == 20) | ((tail[:, :, 2] > 1.7) & (abs(tail[:, :, 0]) < .03) & (tail[:, :, 1] > 1.6)).all(1)]
teaser = geometry(tail.reshape(-1, 16)) if len(tail) else None

road = geometry(np.concatenate((highway(), undergrowth())))
del bodies


def draw(shape, move, sign=-1, color=(1, 1, 1), spin=0., yaw=0.):
    program['yaw'].value = yaw
    program['move'].value = tuple(map(float, move))
    program['signY'].value = sign
    program['paint'].value = color
    program['spin'].value = spin
    shape.render()


def pane(i, *place):
    if glass[i]:
        ctx.enable(gl.BLEND)
        buffer.depth_mask = False
        draw(glass[i], *place)
        buffer.depth_mask = True
        ctx.disable(gl.BLEND)


def begin(positions, eye, vp, travel, clock):
    buffer.clear(.55, .75, .98)
    program['cars'].write(np.asarray(positions, 'f4').tobytes())
    program['eye'].value = tuple(map(float, eye))
    program['vp'].write(vp.T.astype('f4').tobytes())
    program['travel'].value = travel
    program['clock'].value = clock


def finish():
    ctx.copy_framebuffer(resolved, buffer)
    return np.frombuffer(resolved.read(components=3, alignment=1), 'u1').reshape(h, w, 3)[::-1]


def project(vp, point):
    x, y, z, q = vp @ [*point, 1]
    return (x/q+1)*w/2, (1-y/q)*h/2, q


def lens(eye, target, angle):
    """Camera matrix from a position, an aim point and a vertical field of view."""
    eye, target = np.asarray(eye, float), np.asarray(target, float)
    forward = (target-eye)/np.linalg.norm(target-eye)
    right = np.cross(forward, [0, 0, 1])
    right /= np.linalg.norm(right)
    view = np.eye(4)
    view[:3, :3] = [right, np.cross(right, forward), -forward]
    view[:3, 3] = -view[:3, :3] @ eye
    focal = 1/np.tan(np.deg2rad(angle)*.5)
    return np.array([[focal*h/w, 0, 0, 0], [0, focal, 0, 0], [0, 0, -1.00008, -.2], [0, 0, -1, 0]]) @ view


def flare(frame, vp, point, power, color=(205, 226, 255), grow=1.):
    x, y, q = project(vp, point)
    if q < 1 or not (0 <= x < w and 0 <= y < h) or power <= 0:
        return
    size = max(1.7*scale, 33*scale/q)*grow
    reach = int(size*12)
    l, u, r, b = max(0, int(x)-reach), max(0, int(y)-reach), min(w, int(x)+reach), min(h, int(y)+reach)
    dy, dx = np.ogrid[u:b, l:r]
    a, c = (dx-x)/size, (dy-y)/size
    glow = 1.45*np.exp(-(.44*a*a+c*c))+.53*np.exp(-.052*(a*a+c*c))+.29*np.exp(-.019*a*a-7*c*c)
    if grow > 1:                         # an orange lamp must stay orange on yellow paint
        glow = 1.1*np.exp(-.5*(a*a+c*c))+.22*np.exp(-.05*(a*a+c*c))
        cover = (.45*power*glow).clip(0, 1)[:, :, None]
        frame[u:b, l:r] += cover*(np.array(color)+[0, 95, 90]*(cover > .985)-frame[u:b, l:r])
        return
    frame[u:b, l:r] += (power*glow)[:, :, None]*np.array(color)
