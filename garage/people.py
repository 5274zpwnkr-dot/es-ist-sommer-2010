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
        shader = next(x for x in tree.nodes if x.type == 'BSDF_PRINCIPLED')
        node = shader.inputs['Base Color'].links[0].from_node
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
    """Move one arm: joints shoulder, elbow, wrist, fingertip go from old to new, with soft joints."""
    p, n = data[:, :3], data[:, 3:6]
    axis = old[-1]-old[0]
    t = (p-old[0]) @ axis/(axis @ axis)
    away = np.linalg.norm(p-old[0]-t[:, None]*axis, axis=1)
    arm = (t > 0) & (away < reach*(1+1.2*smooth(t, .5, .8)))       # spread fingers count too
    s = t*np.linalg.norm(axis)
    marks = [(j-old[0]) @ axis/np.linalg.norm(axis) for j in old]
    q, m = p.copy(), n.copy()
    for k in range(3):
        a, b = frame(old[k+1]-old[k], up_old), frame(new[k+1]-new[k], up_new[k])
        turn = a.T @ b
        weight = smooth(s, marks[k]-soft, marks[k]+soft)*arm
        q += weight[:, None]*((p-old[k]) @ turn+new[k]-q)
        m += weight[:, None]*(n @ turn-m)
    data[:, :3], data[:, 3:6] = q, m/np.maximum(1e-9, np.linalg.norm(m, axis=1, keepdims=True))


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


def block(data, slot, hub=(0, 0, 0)):
    out = np.zeros((len(data), 16), 'f4')
    out[:, :6], out[:, 6:9], out[:, 9] = data[:, :6], .6, 24
    out[:, 13:15], out[:, 15] = data[:, 6:8], slot
    return out


def cut(data, good):
    tri = data.reshape(-1, 3, 8)
    return tri[good(tri[:, :, :3].mean(1))].reshape(-1, 8)


def couple(layers):
    """Oma at the wheel, Opa asleep beside her, in the coordinates of the Passat model."""
    out = []
    seat = np.array([.40, .06, .0])

    def add(name, data, picture):
        layers[name] = picture
        out.append(block(data, len(layers)-1))

    # Oma: both hands on the wheel, sitting close to it.
    body, cloth = load('womanbody.glb', .6)
    body = cut(body, lambda m: (m[:, 2] < .635) & (m[:, 2] > -.30))
    scale, base = .82, np.array([0, 0, .58])
    spot = seat+[0, .06, .955]
    for side in (-1, 1):
        old = [np.array([side*x, .02, z]) for x, z in ((.19, .52), (.50, .50), (.755, .475), (.95, .48))]
        def back(p):                                     # car to body coordinates
            return (np.array(p)-spot)/scale+base
        new = [old[0], back([.40+side*.215, -.12, .79]), back([.40+side*.165, -.36, .915]), back([.40+side*.075, -.50, .965])]
        bend(body, old, new, np.array([0, 0, 1.]), [np.array([0, 0, 1.])]*3, .16)
    place(body, base, scale, spot)
    add('oma body', body, cloth)
    head, face = load('grannies.glb', 1, 'Material_0')
    place(head, np.array([-1.6, 0, -.36]), .44, seat+[0, .03, .945], (.06, 0, 0))
    add('oma head', head, face)

    # Opa: arms down, head against the window.
    body, cloth = load('manbody.glb', .6)
    body = cut(body, lambda m: (m[:, 2] < .64) & (m[:, 2] > -.30))
    tri = body.reshape(-1, 3, 8)                    # drop what is left of the body's own white beard
    u, v = np.clip((tri[:, :, 6:8].mean(1)*1024).astype(int), 0, 1023).T
    tone = cloth[v, u, :3].astype(int)
    beard = (tri[:, :, 2].mean(1) > .48) & (tone.min(1) > 125) & (np.ptp(tone, axis=1) < 60)
    body = tri[~beard].reshape(-1, 8)
    spot = np.array([-.40, .20, .955])
    base = np.array([0, 0, .56])
    for side in (-1, 1):
        old = [np.array([side*x, .02, z]) for x, z in ((.20, .50), (.44, .24), (.62, .05), (.76, -.10))]
        new = [old[0], np.array([side*.29, -.02, .17]), np.array([side*.15, -.27, .06]), np.array([side*.02, -.33, .05])]
        bend(body, old, new, np.array([0, -1., 0]), [np.array([0, -1., .2])]*3, .15)
    place(body, base, .84, spot, (0, -.05, 0))
    add('opa body', body, cloth)
    head, face = load('grandpas.glb', 1, 'Material_0')
    head[:, 0] += 2.57
    face = shut_eyes(head, face, ((-.069, .035, .056, .042), (.113, .035, .056, .042)), (.12, -.08))
    place(head, np.array([.02, 0, -.36]), .43, spot+[-.01, -.02, .035], (.06, -.30, -.10))
    add('opa head', head, face)
    return out
