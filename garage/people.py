"""Seat real 3D people in a car: a sculpted head on a clothed body, with the arms bent at the joints."""
import io

import bpy
import numpy as np
from PIL import Image


def load(file, share=1., material=None):
    """Triangles of a model as (position, normal, uv), three rows each, and its colour picture."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=file)
    rows, image = [], None
    for obj in [o for o in bpy.context.scene.objects if o.type == 'MESH' and o.data.uv_layers]:
        if material and obj.active_material.name != material:
            continue
        if share < 1:
            bpy.context.view_layer.objects.active = obj
            obj.modifiers.new('thin', 'DECIMATE').ratio = share
            bpy.ops.object.modifier_apply(modifier='thin')
        mesh = obj.data
        mesh.calc_loop_triangles()
        get = lambda items, name, wide, kind: (lambda a: (items.foreach_get(name, a), a)[1])(np.empty(len(items)*wide, kind))  # noqa: E731
        loops, index = get(mesh.loop_triangles, 'loops', 3, 'i4'), get(mesh.loops, 'vertex_index', 1, 'i4')
        world = np.array(obj.matrix_world)
        v = get(mesh.vertices, 'co', 3, 'f4').reshape(-1, 3) @ world[:3, :3].T+world[:3, 3]
        n = get(mesh.corner_normals, 'vector', 3, 'f4').reshape(-1, 3) @ np.linalg.inv(world[:3, :3])
        uv = get(mesh.uv_layers.active.data, 'uv', 2, 'f4').reshape(-1, 2)
        rows.append(np.hstack((v[index[loops]], n[loops], uv[loops])))
        tree = obj.active_material.node_tree
        shader = next((x for x in tree.nodes if x.type == 'BSDF_PRINCIPLED'), None)
        node = shader.inputs['Base Color'].links[0].from_node if shader else next(
            x for x in tree.nodes if x.type == 'TEX_IMAGE')
        while node.type != 'TEX_IMAGE':
            node = next(i.links[0].from_node for i in node.inputs if i.links)
        image = node.image
    data = np.concatenate(rows).astype('f8')
    data[:, 3:6] /= np.linalg.norm(data[:, 3:6], axis=1, keepdims=True)
    picture = np.asarray(Image.open(io.BytesIO(image.packed_file.data)).convert('RGBA')
                         .resize((1024, 1024), Image.Resampling.LANCZOS))[::-1].copy()
    return data, picture


def smooth(x, a, b):
    t = np.clip((x-a)/(b-a), 0, 1)
    return t*t*(3-2*t)


def frame(along, up):
    along = along/np.linalg.norm(along)
    up = up-along*(up @ along)
    up /= np.linalg.norm(up)
    return np.array([along, up, np.cross(along, up)])


def bend(data, old, new, up_old, up_new, reach, soft=.045):
    """Move one arm: joints shoulder, elbow, wrist (and knuckles) to fingertip go from old to new, with soft joints."""
    p, n = data[:, :3], data[:, 3:6]
    axis = old[-1]-old[0]
    t = (p-old[0]) @ axis/(axis @ axis)
    away = np.linalg.norm(p-old[0]-t[:, None]*axis, axis=1)
    arm = (t > 0) & (away < reach*(1+1.2*smooth(t, .5, .8)))       # spread fingers count too
    s = t*np.linalg.norm(axis)
    marks = [(j-old[0]) @ axis/np.linalg.norm(axis) for j in old]
    q, m = p.copy(), n.copy()
    for k in range(len(old)-1):
        soft = min(soft, .4*(marks[k+1]-marks[k]))
        a, b = frame(old[k+1]-old[k], up_old), frame(new[k+1]-new[k], up_new[k])
        turn = a.T @ b
        weight = smooth(s, marks[k]-soft, marks[k]+soft)*arm
        q += weight[:, None]*((p-old[k]) @ turn+new[k]-q)
        m += weight[:, None]*(n @ turn-m)
    data[:, :3], data[:, 3:6] = q, m/np.maximum(1e-9, np.linalg.norm(m, axis=1, keepdims=True))


def bake(data, picture, chosen, color):
    """Repaint a picture through the shape it is wrapped around: color(position, old colour) -> new colour."""
    size = 1024
    source = picture.copy()
    for tri in data.reshape(-1, 3, 8)[chosen]:
        uv = tri[:, 6:8]*size
        lo, hi = np.floor(uv.min(0)).astype(int)-1, np.ceil(uv.max(0)).astype(int)+2
        if (hi-lo).max() > 300:
            continue
        gx, gy = np.meshgrid(np.arange(lo[0], hi[0]), np.arange(lo[1], hi[1]))
        e, f = uv[1]-uv[0], uv[2]-uv[0]
        area = e[0]*f[1]-e[1]*f[0]
        if abs(area) < 1e-9:
            continue
        dx, dy = gx+.5-uv[0, 0], gy+.5-uv[0, 1]
        b, c = (dx*f[1]-dy*f[0])/area, (e[0]*dy-e[1]*dx)/area
        edge = 1.5/max(1., abs(area)**.5)
        ok = (b > -edge) & (c > -edge) & (b+c < 1+edge) & (gx >= 0) & (gy >= 0) & (gx < size) & (gy < size)
        at = tri[0, :3]+b[ok][:, None]*(tri[1, :3]-tri[0, :3])+c[ok][:, None]*(tri[2, :3]-tri[0, :3])
        picture[gy[ok], gx[ok], :3] = color(at, source[gy[ok], gx[ok], :3].astype(float)).clip(0, 255)
    return picture


def shut_eyes(head, picture, eyes, skin_at):
    """Paint closed lids over the eyes, following the shape of the face."""
    size = 1024
    def texel(uv):
        return np.clip((uv*size).astype(int), 0, size-1)
    near = np.linalg.norm(head[:, [0, 2]]-np.array(skin_at), axis=1)+9*(head[:, 1] > 0)
    u, v = texel(head[near.argsort()[:40], 6:8]).T
    skin = np.median(picture[v, u, :3], axis=0)
    source = picture.copy()
    for tri in head.reshape(-1, 3, 8):
        middle = tri[:, :3].mean(0)
        if middle[1] > 0:
            continue
        for x, z, wide, high in eyes:
            if ((middle[0]-x)/wide)**2+((middle[2]-z)/high)**2 > 2.2:
                continue
            uv = tri[:, 6:8]*size
            lo, hi = np.floor(uv.min(0)).astype(int)-1, np.ceil(uv.max(0)).astype(int)+2
            gx, gy = np.meshgrid(np.arange(lo[0], hi[0]), np.arange(lo[1], hi[1]))
            e, f = uv[1]-uv[0], uv[2]-uv[0]
            area = e[0]*f[1]-e[1]*f[0]
            if abs(area) < 1e-9:
                continue
            dx, dy = gx+.5-uv[0, 0], gy+.5-uv[0, 1]
            b, c = (dx*f[1]-dy*f[0])/area, (e[0]*dy-e[1]*dx)/area
            edge = 1.5/max(1., abs(area)**.5)
            ok = (b > -edge) & (c > -edge) & (b+c < 1+edge) & (gx >= 0) & (gy >= 0) & (gx < size) & (gy < size)
            pos = tri[0, :3]+b[ok][:, None]*(tri[1, :3]-tri[0, :3])+c[ok][:, None]*(tri[2, :3]-tri[0, :3])
            dx, dz = (pos[:, 0]-x)/wide, (pos[:, 2]-z)/high
            lid = 1-smooth(np.hypot(dx, dz), .8, 1.15)
            tone = skin*(.93+.09*dz.clip(-1, 1))[:, None]
            lash = np.exp(-((dz+.42-.3*dx*dx)/.085)**2)*(abs(dx) < .92)
            fold = .35*np.exp(-((dz-.45+.35*dx*dx)/.09)**2)*(abs(dx) < .85)
            tone = tone*(1-.8*lash-.5*fold)[:, None]
            old = source[gy[ok], gx[ok], :3]
            picture[gy[ok], gx[ok], :3] = (old+lid[:, None]*(tone-old)).clip(0, 255)
    return picture


def place(data, origin, scale, spot, tilt=(0., 0., 0.)):
    """Scale about origin, tilt (nod, roll, turn in radians) and set down at spot."""
    a, b, c = tilt
    x = np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]])
    y = np.array([[np.cos(b), 0, np.sin(b)], [0, 1, 0], [-np.sin(b), 0, np.cos(b)]])
    z = np.array([[np.cos(c), -np.sin(c), 0], [np.sin(c), np.cos(c), 0], [0, 0, 1]])
    turn = (z @ y @ x).T
    data[:, :3] = (data[:, :3]-origin)*scale @ turn+spot
    data[:, 3:6] = data[:, 3:6] @ turn


def block(data, slot, kind=24, pivot=(0, 0, 0)):
    out = np.zeros((len(data), 16), 'f4')
    out[:, :6], out[:, 6:9], out[:, 9], out[:, 10:13] = data[:, :6], .6, kind, pivot
    out[:, 13:15], out[:, 15] = data[:, 6:8], slot
    return out


def cut(data, good):
    tri = data.reshape(-1, 3, 8)
    return tri[good(tri[:, :, :3].mean(1))].reshape(-1, 8)


def ribbon(a, b, up, over, wide, color, kind=24):
    """A taut strap from a to b that lies over whatever is in between, pulled tight like a string."""
    a, b = np.array(a, float), np.array(b, float)
    along = b-a
    span = np.linalg.norm(along)
    along /= span
    up = np.array(up, float)-along*(np.array(up, float) @ along)
    up /= np.linalg.norm(up)
    side = np.cross(along, up)
    q = over-a
    near = (abs(q @ side) < wide*.6) & (q @ along > 0) & (q @ along < span)
    points = sorted([(0., 0.), (span, 0.), *zip(q[near] @ along, q[near] @ up+.004)])
    hull = []
    for p in points:
        while len(hull) > 1 and ((hull[-1][0]-hull[-2][0])*(p[1]-hull[-2][1])
                                 >= (hull[-1][1]-hull[-2][1])*(p[0]-hull[-2][0])):
            hull.pop()
        hull.append(p)
    s, h = np.array(hull).T
    at = np.linspace(0, span, 40)
    high = np.interp(at, s, h)
    high = np.convolve(np.pad(high, 1, 'edge'), [.25, .5, .25], 'valid')
    line = a+at[:, None]*along+high[:, None]*up
    out = []
    for i in range(len(line)-1):
        run = line[i+1]-line[i]
        n = np.cross(side, run)
        n /= np.linalg.norm(n)
        n *= np.sign(n @ up)
        for k, (j, d) in enumerate(((0, -1), (0, 1), (1, 1), (1, 1), (1, -1), (0, -1))):
            out.append([*(line[i+j]+side*d*wide/2), *n, *color, kind, 0, 0, 0, d*.5+.5, at[i+j], -1])
    return np.array(out, 'f4')


def pie():
    """Tarte de Omi on a plain plate: shape, middle of the plate, middle of the tart, picture."""
    data, picture = load('cake.glb')
    plate, tart = np.array([.222, .132, data[:, 2].min()]), np.array([.247, .079])
    tri = data.reshape(-1, 3, 8)
    middle = tri[:, :, :3].mean(1)
    out = np.hypot(*(middle[:, :2]-plate[:2]).T)
    tri = tri[out < .735]
    middle = middle[out < .735]
    # A plain white plate with its blue rim, without the little figures.
    def white(at, old):
        rim, crust = np.hypot(*(at[:, :2]-plate[:2]).T), np.hypot(*(at[:, :2]-tart).T)
        blank = np.maximum(smooth(crust, .485, .505), (crust > .44) & (old[:, 2] > old[:, 0]-12))[:, None]
        blank = blank*(1-smooth(rim, .625, .64))[:, None]
        return old+blank*(np.array([226, 224, 218])*(.80+.2*smooth(crust, .48, .56))[:, None]-old)
    picture = bake(tri.reshape(-1, 8), picture, np.hypot(*(middle[:, :2]-plate[:2]).T) < .66, white)
    return tri.reshape(-1, 8).copy(), plate, tart, picture


def dessert(layers):
    """The tart on the back seat, belted in like a passenger."""
    data, plate, _, picture = pie()
    place(data, plate, .235, np.array([0, .72, .556]), (-.2, 0, .5))
    layers['cake'] = picture
    grey, metal, red = (.44, .45, .47), (.62, .64, .66), (.75, .05, .04)
    up = (0, -.6, .8)
    lap, high = data[:, :3], (0, -.9, .44)
    straps = [ribbon((-.30, .86, .52), (.30, .86, .52), up, lap, .046, grey),
              ribbon((.27, .99, .98), (-.29, .84, .53), high, lap, .046, grey)]
    lock = np.array([-.295, .84, .535])
    box = []
    for size, shift, color in (((.032, .05, .022), (0, 0, 0), (.06, .06, .07)), ((.02, .012, .012), (0, -.045, .012), red),
                               ((.03, .02, .012), (.02, .02, .016), metal)):
        for axis in range(3):
            for sign in (-1, 1):
                n = np.eye(3)[axis]*sign
                u, v = np.eye(3)[(axis+1) % 3], np.eye(3)[(axis+2) % 3]
                for a, b in ((-1, -1), (1, -1), (1, 1), (1, 1), (-1, 1), (-1, -1)):
                    box.append([*(lock+shift+(n+a*u+b*v)*size), *n, *color, 24, 0, 0, 0, 0, 0, -1])
    return [block(data, len(layers)-1), *straps, np.array(box, 'f4')]


OMA_EYES, OMA_SKIN = ((-.094, .003, .052, .036), (.094, .003, .052, .036)), (.12, -.08)


def trunk(body, x, front):
    """What a shoulder belt touches: the chest, not the arms."""
    return body[(abs(body[:, 0]-x) < .17) & (body[:, 1] > front), :3]


def match_skin(body, cloth, where, ratio):
    """Hands and neck take the complexion of the face; cloth next to them stays as it is."""
    chosen = where(body.reshape(-1, 3, 8)[:, :, :3].mean(1))
    return bake(body, cloth, chosen, lambda at, old: old*(1+(np.array(ratio)-1)*smooth(old[:, 0]-old[:, 2], 8, 30)[:, None]))


def couple(layers):
    """Oma at the wheel, Opa asleep beside her, in the coordinates of the Passat model."""
    out = []
    seat = np.array([.40, .06, .0])

    def add(name, data, picture, *moving):
        layers[name] = picture
        out.append(block(data, len(layers)-1, *moving))

    # Oma: both hands on the wheel, sitting close to it.
    body, cloth = load('womanbody.glb', .6)
    body = cut(body, lambda m: (m[:, 2] < .635) & (m[:, 2] > -.30))
    head, face = load('grannies.glb', 1, 'Material_0')
    head[:, 0] += 1.6
    cloth = match_skin(body, cloth, lambda m: (abs(m[:, 0]) > .75) | (m[:, 2] > .56) & (abs(m[:, 0]) < .1),
                       (.84, .86, .92))
    scale, base = .82, np.array([0, 0, .58])
    spot = seat+[0, .02, .925]
    for side in (-1, 1):
        old = [np.array([side*x, .02, z]) for x, z in ((.19, .52), (.50, .50), (.755, .475), (.85, .477), (.90, .478), (.95, .48))]
        def back(p):                                     # car to body coordinates
            return (np.array(p)-spot)/scale+base
        # Hands at a quarter to three, fingers closed around the rim.
        rim, near = np.array([.40+side*.152, -.43, .935]), np.array([0, .94, .34])
        grip = lambda out, up: back(rim+[side*out, 0, 0]+near*up)  # noqa: E731
        new = [old[0], back([.40+side*.215, -.19, .83]), grip(.030, .060), grip(.028, -.014), grip(.002, -.034), grip(-.030, -.012)]
        bend(body, old, new, np.array([0, 0, 1.]), [np.array([0, 0, 1.])]*2+[np.array([0, -.34, .94])]*3, .16)
    place(body, base, scale, spot)
    add('oma body', body, cloth)
    straps = [ribbon((.64, .30, 1.10), (.20, .12, .52), (0, -1, .1), trunk(body, .40, -.13), .046, (.13, .13, .14))]
    blink = shut_eyes(head, face.copy(), OMA_EYES, OMA_SKIN)
    place(head, np.array([0, 0, -.36]), .44, seat+[0, .03, .915], (.06, 0, 0))
    neck = seat+[0, .06, .945]
    add('oma head', head, face, 26, neck)
    layers['oma head, eyes shut'] = blink          # always the layer after the open eyes

    # Opa: arms down, head against the window.
    body, cloth = load('manbody.glb', .6)
    body = cut(body, lambda m: (m[:, 2] < .64) & (m[:, 2] > -.30))
    tri = body.reshape(-1, 3, 8)                    # drop what is left of the body's own white beard
    u, v = np.clip((tri[:, :, 6:8].mean(1)*1024).astype(int), 0, 1023).T
    tone = cloth[v, u, :3].astype(int)
    beard = (tri[:, :, 2].mean(1) > .48) & (tone.min(1) > 125) & (np.ptp(tone, axis=1) < 60)
    body = tri[~beard].reshape(-1, 8)
    head, face = load('grandpas.glb', 1, 'Material_0')
    head[:, 0] += 2.57
    cloth = match_skin(body, cloth, lambda m: (abs(m[:, 0]) > .61) & (m[:, 2] < .1) | (m[:, 2] > .55) & (abs(m[:, 0]) < .1),
                       (.80, .74, .78))
    spot = np.array([-.40, .20, .92])
    base = np.array([0, 0, .56])
    for side in (-1, 1):
        old = [np.array([side*x, .02, z]) for x, z in ((.20, .50), (.44, .24), (.62, .05), (.76, -.10))]
        new = [old[0], np.array([side*.29, -.02, .17]), np.array([side*.15, -.27, .06]), np.array([side*.02, -.33, .05])]
        bend(body, old, new, np.array([0, -1., 0]), [np.array([0, -1., .2])]*3, .15)
    place(body, base, .84, spot, (0, -.05, 0))
    add('opa body', body, cloth)
    straps.append(ribbon((-.64, .42, 1.10), (-.20, .26, .52), (0, -1, .1), trunk(body, -.40, -.05), .046, (.13, .13, .14)))
    face = shut_eyes(head, face, ((-.069, .035, .056, .042), (.113, .035, .056, .042)), (.12, -.08))
    place(head, np.array([.02, 0, -.36]), .43, spot+[-.01, -.02, .035], (.06, -.30, -.10))
    add('opa head', head, face, 27, spot+[0, 0, .03])
    return out+straps+dessert(layers)


def sandwich(layers, spot, tilt):
    """A bread roll cut open, with a thick slice of Leberkaese."""
    data, picture = load('roll.glb')
    low, high = data[:, :3].min(0), data[:, :3].max(0)
    middle, size = (low+high)/2, (high-low).max()
    data[:, :3] = (data[:, :3]-middle)/size
    gap = .11
    tri = data.reshape(-1, 3, 8)
    top = tri[:, :, 2].mean(1) > 0
    tri[top, :, 2] = np.maximum(tri[top, :, 2], 0)+gap
    tri[~top, :, 2] = np.minimum(tri[~top, :, 2], 0)-gap
    half = np.ptp(data[:, :2], axis=0)/2*.96
    around = np.linspace(0, 2*np.pi, 49)
    edge = np.stack((np.sign(np.cos(around))*abs(np.cos(around))**.55*half[0]*(1+.03*np.sin(5*around)),
                     np.sign(np.sin(around))*abs(np.sin(around))**.55*half[1]*(1+.03*np.cos(7*around))), 1)
    meat, crumb, crust = (.83, .52, .44), (.93, .85, .68), (.62, .33, .17)
    slab = []
    def quad(points, normal, color):
        for k in (0, 1, 2, 2, 3, 0):
            slab.append([*points[k], *normal, *color, 24, 0, 0, 0, 0, 0, -1])
    for a, b in zip(edge, edge[1:]):
        n = np.array([*(a+b), 0.])
        n /= np.linalg.norm(n)
        for z0, z1, grow, color in ((-gap*.95, gap*.55, 1.05, meat), (gap*.55, gap*.95, 1.04, crust),
                                    (-gap*1.5, -gap*.9, .95, crumb), (gap*.9, gap*1.5, .95, crumb)):
            quad([[*(a*grow), z0], [*(b*grow), z0], [*(b*grow), z1], [*(a*grow), z1]], n, color)
        for z, up, color in ((gap*.95, 1, crust), (-gap*.95, -1, meat)):
            quad([[0, 0, z], [*(a*1.05), z], [*(b*1.05), z], [0, 0, z]], (0, 0, up), color)
    slab = np.array(slab, 'f8')
    for part in (data, slab):
        part[:, 3:6] /= np.maximum(1e-9, np.linalg.norm(part[:, 3:6], axis=1, keepdims=True))
        place(part, np.zeros(3), .125, np.array(spot, float), tilt)
    layers['roll'] = picture
    return [block(data, len(layers)-1), slab.astype('f4')]


def salesman(layers, mood='hilti'):
    """The man from Hilti: one hand on the wheel, a Leberkaese roll in the other.

    In a hurry ("termin") both hands hold the wheel; then, and in his lunch break ("pause"), a drill rides beside him.
    """
    out = []

    def add(name, data, picture, *moving):
        layers[name] = picture
        out.append(block(data, len(layers)-1, *moving))

    body, cloth = load('manbody.glb', .6)
    body = cut(body, lambda m: (m[:, 2] < .64) & (m[:, 2] > -.30))
    tri = body.reshape(-1, 3, 8)
    u, v = np.clip((tri[:, :, 6:8].mean(1)*1024).astype(int), 0, 1023).T
    tone = cloth[v, u, :3].astype(int)
    beard = (tri[:, :, 2].mean(1) > .48) & (tone.min(1) > 125) & (np.ptp(tone, axis=1) < 60)
    body = tri[~beard].reshape(-1, 8)

    def jacket(at, old):                             # the olive jacket becomes a red work jacket
        olive = smooth(old[:, 1]-old[:, 2], 4, 16)*(1-smooth(old[:, 0]-old[:, 1], 28, 48))
        light = old.mean(1)/95
        return old+olive[:, None]*(np.array([178, 14, 22])*light[:, None]-old)
    cloth = bake(body, cloth, np.ones(len(body)//3, bool), jacket)
    cloth = match_skin(body, cloth, lambda m: (abs(m[:, 0]) > .61) & (m[:, 2] < .1) | (m[:, 2] > .55) & (abs(m[:, 0]) < .1),
                       (.92, 1.10, 1.28))
    scale, base, spot = .84, np.array([0, 0, .56]), np.array([.40, .13, .92])

    def back(p):
        return (np.array(p, float)-spot)/scale+base
    for side in (-1, 1):
        old = [np.array([side*x, .02, z]) for x, z in ((.20, .50), (.44, .24), (.62, .05), (.68, -.014), (.72, -.057), (.76, -.10))]
        if side > 0:                                 # left hand on the wheel
            rim, near = np.array([.552 if mood != 'termin' else .508, -.43, .935]), np.array([0, .94, .34])
            grip = lambda out, up: back(rim+[out, 0, 0]+near*up)  # noqa: E731
            new = [old[0], back([.61, -.13, .81]), grip(.034, .066), grip(.030, -.012), grip(.004, -.036), grip(-.030, -.014)]
            ups = [np.array([0, -.3, 1.])]*2+[np.array([0, -.34, .94])]*3
        elif mood == 'termin':                       # and so does the right one
            rim, near = np.array([.304, -.43, .935]), np.array([0, .94, .34])
            grip = lambda out, up: back(rim+[-out, 0, 0]+near*up)  # noqa: E731
            new = [old[0], back([.17, -.13, .81]), grip(.034, .066), grip(.030, -.012), grip(.004, -.036), grip(-.030, -.014)]
            ups = [np.array([0, -.3, 1.])]*2+[np.array([0, -.34, .94])]*3
        else:                                        # right hand brings the roll to the mouth
            new = [old[0], back([.12, -.11, .80]), back([.285, -.155, .965]), back([.325, -.17, 1.01]),
                   back([.355, -.20, 1.035]), back([.385, -.215, 1.035])]
            ups = [np.array([0, -1., .2])]*2+[np.array([-.5, -.8, .3])]*3
        bend(body, old, new, np.array([0, -1., 0]), ups, .15)
    place(body, base, scale, spot)
    add('driver body', body, cloth)
    strap = ribbon((.64, .30, 1.10), (.20, .14, .52), (0, -1, .1), trunk(body, .40, -.10), .046, (.10, .10, .11))
    head, face = load('heads.glb', 1, 'Material_0.011')
    head[:, 0] -= 2.96
    blink = shut_eyes(head, face.copy(), ((-.045, .078, .052, .036), (.136, .082, .050, .036)), (.17, -.03))
    place(head, np.array([0, 0, -.36]), .43, spot+[0, -.02, .035], (.04, 0, 0))
    tri = head.reshape(-1, 3, 8)
    middle = tri[:, :, :3].mean(1)                   # the sculpted bust must not show through the shoulders
    head = tri[~((middle[:, 2] < 1.0) & (np.hypot(middle[:, 0]-.40, middle[:, 1]-.15) > .078))].reshape(-1, 8)
    add('driver head', head, face, 26, spot+[0, 0, .03])
    layers['driver head, eyes shut'] = blink         # always the layer after the open eyes
    out += [strap, collar(body)]
    if mood != 'termin':
        out += sandwich(layers, (.362, -.165, 1.058), (.15, .1, .35))
    return out+drills(layers, 5 if mood != 'pause' else 0, mood != 'hilti')


def collar(body):
    """A stand-up jacket collar around the neck, open at the throat."""
    near = body[(body[:, 2] > .965) & (abs(body[:, 0]-.40) < .10) & (abs(body[:, 1]-.13) < .14), :3]
    middle = np.array([.40, (near[:, 1].min()+near[:, 1].max())/2])
    print('neck', near.min(0).round(3), near.max(0).round(3))
    rows, red = [], (.62, .035, .06)
    angles = np.linspace(-np.pi/2+.42, 1.5*np.pi-.42, 41)      # the gap faces forward (-y)
    rings = [[np.array([middle[0]+a*np.cos(q), middle[1]+b*np.sin(q), z+.012*np.sin(q)]) for q in angles]
             for a, b, z in ((.112, .100, .925), (.092, .086, .985), (.084, .078, 1.012), (.078, .072, 1.006), (.074, .068, .95))]
    for low, high in zip(rings, rings[1:]):
        for i in range(len(angles)-1):
            quad = low[i], low[i+1], high[i+1], high[i]
            n = np.cross(quad[1]-quad[0], quad[3]-quad[0])
            n /= max(np.linalg.norm(n), 1e-9)
            for k in (0, 1, 2, 2, 3, 0):
                rows.append([*quad[k], *n, *red, 24, 0, 0, 0, 0, 0, -1])
    return np.array(rows, 'f4')


def drills(layers, boot=5, colleague=False):
    """Hilti TE 50 rotary hammers: five side by side in the boot are forty kilos, and one may sit in front, belted in."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath='te50.glb')
    rows = []
    for obj in [o for o in bpy.context.scene.objects if o.type == 'MESH']:
        if len(obj.data.polygons) > 1500:
            bpy.context.view_layer.objects.active = obj
            weld = obj.modifiers.new('weld', 'WELD')
            weld.merge_threshold = 1e-3
            thin = obj.modifiers.new('thin', 'DECIMATE')
            thin.ratio = .22 if obj.active_material.name == 'Mat_1' else .10
            for name in ('weld', 'thin'):
                bpy.ops.object.modifier_apply(modifier=name)
        mesh, mat = obj.data, obj.active_material
        mesh.calc_loop_triangles()
        color = next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color']
        mapped = bool(color.links)
        if mapped:
            node = color.links[0].from_node
            while node.type != 'TEX_IMAGE':
                node = next(i.links[0].from_node for i in node.inputs if i.links)
            layers['drill'] = np.asarray(Image.open(io.BytesIO(node.image.packed_file.data)).convert('RGBA')
                                         .resize((1024, 1024), Image.Resampling.LANCZOS))[::-1].copy()
        world = np.array(obj.matrix_world)
        turn = np.linalg.inv(world[:3, :3])
        tint = (.86, .20, .05) if mapped else (.07, .07, .075) if mat.name == 'Mat.1_1' else (.80, .06, .04) if mat.name == 'PBR_1' else (.95,)*3
        for tri in mesh.loop_triangles:
            for loop, vertex in zip(tri.loops, tri.vertices):
                n = np.array(mesh.corner_normals[loop].vector) @ turn
                uv = mesh.uv_layers.active.data[loop].uv if mapped else (0, 0)
                rows.append([*(world @ [*mesh.vertices[vertex].co, 1])[:3], *(n/max(1e-9, np.linalg.norm(n))), *tint, 24, 0, 0, 0,
                             *uv, 0 if mapped else -1])
    one = np.array(rows, 'f8')
    one[one[:, 15] >= 0, 15] = list(layers).index('drill')
    middle = (one[:, :3].min(0)+one[:, :3].max(0))/2
    scale = .50/np.ptp(one[:, 0])
    out = []
    for k in range(boot):
        copy = one.copy()
        side = (k-2)*.185
        part = copy[:, :8].copy()
        # Lying on its side, bit to the front, brand to the viewer behind the tailgate.
        place(part, middle, scale, np.array([side, 1.62+.02*(-1)**k, .80]), DRILL_POSE)
        copy[:, :6] = part[:, :6]
        out.append(copy.astype('f4'))
    if colleague:
        copy = one.copy()
        part = copy[:, :8].copy()
        place(part, middle, scale*1.25, np.array([-.41, -.25, .90]), SEAT_POSE)
        copy[:, :6] = part[:, :6]
        out.append(copy.astype('f4'))
        near = copy[abs(copy[:, 1]-.0) < .5, :3]
        out.append(ribbon((-.64, .34, 1.08), (-.20, .10, .58), (0, -1, .1), near, .046, (.20, .21, .23)))
        out.append(ribbon((-.60, .10, .60), (-.20, .10, .58), (0, -1, .25), near, .046, (.20, .21, .23)))
    print('drills', len(one)//3, 'triangles each')
    return out


DRILL_POSE = (0., 0., 1.57)
SEAT_POSE = (-.14, 1.5, 0.)           # upright like a passenger, leaning back a little


def seat_one(layers, out, name, figure, head, spot, size, shirt=None, hands=None, turn=0., lean=0., big=1., kind=None, skin=(1, 1, 1), fix=0., round_=1., trousers=None, collar=.075, sink=0.):
    """One member of Papa Karl's family. Spot is the base of the neck, in car coordinates; hands are two wrist-to-finger poses.
    With a colour for the trousers, the figure is standing and keeps its legs."""
    body, cloth = load(figure, .6)
    woman = figure == 'womanbody.glb'
    body = cut(body, lambda m: (m[:, 2] < (.635 if woman else .64)) & (m[:, 2] > (-9 if trousers else -.30)))
    if not woman:
        tri = body.reshape(-1, 3, 8)
        u, v = np.clip((tri[:, :, 6:8].mean(1)*1024).astype(int), 0, 1023).T
        tone = cloth[v, u, :3].astype(int)
        beard = (tri[:, :, 2].mean(1) > .48) & (tone.min(1) > 125) & (np.ptp(tone, axis=1) < 60)
        body = tri[~beard].reshape(-1, 8)
    foot = body[:, 2].min()
    if shirt:
        def dye(at, old):                            # cloth takes the new colour, hands and neck do not
            bare = (abs(at[:, 0]) > (.74 if woman else .60)) & (woman | (at[:, 2] < .1)) | (at[:, 2] > (.565 if woman else .555)) & (abs(at[:, 0]) < .1)
            if trousers or figure == 'manbody.glb' and name != 'son':      # the inside of the collar is cloth too
                bare &= (at[:, 2] < .1) | (old[:, 0]-old[:, 2] > 48)
            light = (old.mean(1)/max(30., np.median(old.mean(1)))).clip(.35, 1.45)
            tone = np.where(at[:, 2:] < -.13, trousers, shirt) if trousers else np.array(shirt)
            fresh = np.where(bare[:, None], old*np.array(skin), tone*light[:, None]**.7)
            return np.where(at[:, 2:] < foot+.12, old, fresh) if trousers else fresh
        cloth = bake(body, cloth, np.ones(len(body)//3, bool), dye)
    base = np.array([0, 0, .58 if woman else .56])
    spot = np.array(spot, float)

    def back(p):
        return (np.array(p, float)-spot)/size+base
    for side in (-1, 1):
        if woman:
            old = [np.array([side*x, .02, z]) for x, z in ((.19, .52), (.50, .50), (.755, .475), (.95, .48))]
        else:
            old = [np.array([side*x, .02, z]) for x, z in ((.20, .50), (.44, .24), (.62, .05), (.76, -.10))]
        goal = (hands or {}).get(side)
        if goal is None:                             # hands in the lap
            new = [old[0], np.array([side*.29, -.04, .17]), np.array([side*.13, -.27, .06]), np.array([side*.01, -.33, .05])]
            ups = [np.array([0, -1., .2])]*3
        else:
            if len(goal) > 3:                        # closed around the rim: elbow, wrist, knuckles, two finger joints
                old = [np.array([side*x, .02, z]) for x, z in ((.20, .50), (.44, .24), (.62, .05), (.68, -.014), (.72, -.057), (.76, -.10))]
            new = [old[0], *map(back, goal)]
            ups = [np.array([0, -.3, 1.])]*2+[np.array([0, -.34, .94])]*(len(new)-3)
        bend(body, old, new, np.array([0, 0, 1.]) if woman else np.array([0, -1., 0]), ups, .16 if woman else .15)
    place(body, base, size, spot, (0, lean, 0))
    layers[name+' body'] = cloth
    out.append(block(body, len(layers)-1))
    skull, face = load(head[0], 1, head[1])
    if head[0] == 'bald.glb':                        # drawn in centimetres; same size and chin height as the others
        skull[:, :3] = (skull[:, :3]-[269.65, 4.6, 156.5])*.0305-[0, 0, .18]
        for side, lift in ((-1, .020), (1, .034)):   # half a smile, more on the left
            pull = np.exp(-((skull[:, 0]-side*.078)**2+(skull[:, 2]+.082)**2)/.034**2)*(skull[:, 1] < 0)
            skull[:, 2] += lift*pull
            skull[:, 0] += side*.35*lift*pull
    top = skull[skull[:, 2] > 0]
    skull[:, :2] -= (top[:, :2].min(0)+top[:, :2].max(0))/2
    if round_ < 1:                                   # a child's face is shorter below the eyes
        skull[:, 2] = np.where(skull[:, 2] < .08, .08+(skull[:, 2]-.08)*round_, skull[:, 2])
        skull[:, 2] -= (.08+(-.36-.08)*round_)+.36
        body[:, 2] = np.minimum(body[:, 2], spot[2]+.03*size)
    place(skull, np.array([0, 0, -.36]), .43*big, spot+[0, -.02, .035-sink], (.04, lean, turn+fix))
    tri = skull.reshape(-1, 3, 8)                    # the sculpted bust must not show through the shoulders
    middle = tri[:, :, :3].mean(1)-spot
    skull = tri[~((middle[:, 2] < .075*big) & (np.hypot(middle[:, 0], middle[:, 1]-.01) > collar*big))].reshape(-1, 8)
    layers[name+' head'] = face
    out.append(block(skull, len(layers)-1, *((kind, spot+[0, 0, .03]) if kind else ())))
    return body


KARL, TURN = ('bald.glb', None), 0.


def chain(body, spot):
    """A gold chain, lying on his chest."""
    spot, links = np.array(spot), []
    front = body[(abs(body[:, 0]-spot[0]) < .12) & (body[:, 1] < spot[1]), :3]
    for k in range(25):
        a = np.pi*k/24
        p = spot+[-.085*np.cos(a), 0, .055-.125*np.sin(a)**.8]
        near = front[np.hypot(front[:, 0]-p[0], front[:, 2]-p[2]) < .018]
        p[1] = (near[:, 1].min() if len(near) else spot[1]-.06)-.006
        links.append(p)
    path = np.array(links)
    path[1:-1, 1] = np.minimum(path[1:-1, 1], (path[:-2, 1]+path[2:, 1])/2)
    rows = []
    for a, b in zip(path, path[1:]):                 # a round cord of six sides
        run = (b-a)/np.linalg.norm(b-a)
        u = np.cross(run, [0, 1., 0])
        u /= np.linalg.norm(u)
        v = np.cross(run, u)
        for i in range(6):
            n, m = (np.cos(q)*u+np.sin(q)*v for q in (i*np.pi/3, (i+1)*np.pi/3))
            for base, side in ((a, n), (b, n), (b, m), (b, m), (a, m), (a, n)):
                rows.append([*(base+side*.0042), *side, .95, .70, .22, 16, 0, 0, 0, 0, 0, -1])
    return np.array(rows, 'f4')


def family(layers, wheel, radio=None, others=None):
    """Papa Karl at the wheel, Mama beside him, two children behind, and Oma's place, where only her cake is belted in.

    With a radio, only Papa Karl is seated again, one hand on the volume; the others stay as they are.
    """
    out, dark = [], (.10, .10, .11)
    centre, near = np.array(wheel), np.array([0, .92, .39])

    def grip(side):
        rim = centre+[side*.165, 0, 0]
        at = lambda out_, up: rim+[side*out_, 0, 0]+near*up  # noqa: E731
        return [centre+[side*.215, .30, -.11], at(.034, .066), at(.030, -.012), at(.004, -.036), at(-.030, -.014)]
    hands = {-1: grip(-1), 1: grip(1)}
    if radio is not None:                            # index finger on the volume knob
        r = np.array(radio, float)
        hands[-1] = [centre+[-.24, .46, -.20], r+[.075, .150, .055], r+[.0, .012, .0]]
    x = centre[0]
    karl = seat_one(layers, out, 'karl', 'manbody.glb', KARL, (x, .13, .90), .84, (232, 230, 224), hands, kind=26, skin=(.95, 1.12, 1.3), turn=TURN)
    out.append(chain(karl, (x, .13, .90)))
    if others:
        return out+others[len(out):]
    mama = seat_one(layers, out, 'mama', 'womanbody.glb', ('women.glb', 'Material_0.005'), (-.42, .15, .87), .80, (196, 62, 70), kind=27)
    out.append(ribbon((x+.24, .30, 1.08), (x-.20, .14, .50), (0, -1, .1), trunk(karl, x, -.10), .046, dark))
    out.append(ribbon((-.66, .30, 1.06), (-.22, .14, .50), (0, -1, .1), trunk(mama, -.42, -.10), .046, dark))
    children(layers, out)
    cake = dessert(layers)
    for piece in cake:
        piece[:, 1] += .16
        piece[:, 2] += .05
    return out+cake


def children(layers, out):
    dark = (.10, .10, .11)
    for name, figure, head, side, shirt, kind in (('son', 'manbody.glb', ('heads.glb', 'Material_0.002'), 1, (52, 112, 196), 28),
                                                  ('daughter', 'womanbody.glb', ('women.glb', 'Material_0.009'), -1, (238, 150, 60), 29)):
        spot = (side*.43, .98, .86)
        body = seat_one(layers, out, name, figure, head, spot, .62, shirt, kind=kind, big=.90, round_=.76 if name == 'son' else 1.)
        out.append(ribbon((side*.62, 1.14, 1.04), (side*.28, 1.0, .58), (0, -1, .1), trunk(body, side*.43, .75), .040, dark))


def grandma(layers):
    """Oma, standing at the rest area with an ice cream and her handbag."""
    out = []
    body, cloth = load('womanbody.glb', .6)
    print('standing', body[:, :3].min(0).round(2), body[:, :3].max(0).round(2))
    body = cut(body, lambda m: m[:, 2] < .635)
    size = .82
    foot = body[:, 2].min()
    spot = np.array([0, 0, (.58-foot)*size])
    for side in (-1, 1):
        old = [np.array([side*x, .02, z]) for x, z in ((.19, .52), (.50, .50), (.755, .475), (.85, .477), (.95, .48))]
        if side > 0:
            new = [old[0], np.array([.30, -.02, .25]), np.array([.20, -.27, .35]), np.array([.165, -.33, .395]), np.array([.10, -.36, .40])]
        else:
            new = [old[0], np.array([-.28, .03, .24]), np.array([-.31, -.02, .0]), np.array([-.31, -.04, -.09]), np.array([-.30, -.05, -.18])]
        bend(body, old, new, np.array([0, 0, 1.]), [np.array([side*.6, -.5, .6])]*4, .16)
    place(body, np.array([0, 0, .58]), size, spot)
    layers['oma body'] = match_skin(body, cloth, lambda m: m[:, 2] > 0, (1, 1, 1))
    out.append(block(body, len(layers)-1))
    head, face = load('grannies.glb', 1, 'Material_0')
    head[:, 0] += 1.6
    place(head, np.array([0, 0, -.36]), .44, spot+[0, .01, -.01], (.06, 0, 0))
    layers['oma head'] = face
    out.append(block(head, len(layers)-1, 28, spot))
    layers['oma head, eyes shut'] = shut_eyes(head, face.copy(), (), (0, 0)) if False else face
    cone, picture = load('ice.glb')
    low, high = cone[:, :3].min(0), cone[:, :3].max(0)
    hand = spot+(np.array([.125, -.385, .40])-[0, 0, .58])*size
    place(cone, np.array([*(low+high)[:2]/2, low[2]+.30*(high-low)[2]]), .24/(high-low)[2], hand, (.12, .06, 0))
    layers['ice'] = picture
    out.append(block(cone, len(layers)-1))
    return out
