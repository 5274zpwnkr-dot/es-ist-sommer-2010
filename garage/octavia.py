"""Papa Karl's car: the 1998 Škoda Octavia Combi with wheels, steering wheel, roof box and family."""
import sys

import bpy
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import models
import people

BLACK, GREEN = (.045, .047, .05), (.035, .235, .155)
red, amber, lamp = (16, (.66, .03, .035)), (16, (.95, .46, .07)), (16, (.80, .83, .86))
velour, dark = (24, (1, 1, 1)), (24, (.15, .15, .165))
paint = {'body': (8, GREEN), 'black': (1, BLACK), 'chrome': (5, (.6, .62, .65)), 'gray': (1, (.16, .17, .18)), 'glass': (25, BLACK),
         'seatl': velour, 'seatr': velour, 'kreslar': velour, 'salon': (24, (.47, .47, .45)), 'salona': (24, (.13, .13, .14)),
         **dict.fromkeys(('material', 'brake', 'braker', 'brakel', 'brake1', 'fara', 'faral', 'farar', 'fararl'), red),
         **dict.fromkeys(('material_38', 'material_44', 'plff', 'prff', 'material_52', 'material_53'), amber),
         **dict.fromkeys(('headlights', 'high', 'reversl', 'reversr'), lamp),
         **dict.fromkeys(('glass_invisible', 'ibishu_v6', 'g1m0', 'g32m3', 'g17m1', 'blue', 'Solaris_black', 'g12m0', 'g15m0', 'g15m7'))}


def parts(file):
    """Every mesh as (object, material, rows of position, normal, uv)."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=file)
    bpy.context.view_layer.update()
    for obj in [o for o in bpy.context.scene.objects if o.type == 'MESH' and o.active_material]:
        mesh = obj.data
        mesh.calc_loop_triangles()
        world = np.array(obj.matrix_world)
        v = np.array([x.co for x in mesh.vertices]) @ world[:3, :3].T+world[:3, 3]
        n = np.array([x.vector for x in mesh.corner_normals]) @ np.linalg.inv(world[:3, :3])
        n /= np.maximum(1e-9, np.linalg.norm(n, axis=1, keepdims=True))
        loops = np.array([t.loops for t in mesh.loop_triangles]).ravel()
        index = np.array([x.vertex_index for x in mesh.loops])
        uv = np.array([x.uv for x in mesh.uv_layers.active.data]) if mesh.uv_layers else np.zeros((len(index), 2))
        yield obj, obj.active_material, np.hstack((v[index[loops]], n[loops], uv[loops]))


def rows(data, kind, color, slot=-1, spins=0):
    out = np.zeros((len(data), 16), 'f4')
    out[:, :6], out[:, 6:9], out[:, 9], out[:, 12], out[:, 13:15], out[:, 15] = data[:, :6], color, kind, spins, data[:, 6:8], slot
    return out


def fabric():
    """Nineties seat cloth: charcoal with confetti."""
    rng = np.random.default_rng(1998)
    im = Image.new('RGBA', (1024, 1024), (62, 65, 74))
    pen = ImageDraw.Draw(im)
    for _ in range(420):
        x, y, a = *rng.uniform(0, 1024, 2), rng.uniform(0, 6.3)
        d = 17*np.array([np.cos(a), np.sin(a)])
        pen.line((x-d[0], y-d[1], x+d[0], y+d[1]), width=7, fill=[(88, 122, 150), (150, 70, 82), (92, 98, 110), (64, 128, 112)][rng.integers(4)])
    weave = rng.normal(0, 7, (1024, 1024, 1))
    out = np.asarray(im).astype(float)
    out[:, :, :3] += weave
    return out.clip(0, 255).astype('u1')


def press_in(data):
    """The patch behind the rear wheel arch stands off the side panel; lay its front edge back onto it."""
    side = np.sign(data[:, 0])
    edge = (abs(data[:, 1]-1.893) < .006) & (data[:, 2] > .795) & (data[:, 2] < .94) & (abs(data[:, 0]) > .79)
    low = (abs(data[:, 1]-1.96) < .003) & (abs(data[:, 2]-.667) < .004) & (abs(data[:, 0]) > .81)
    print('pressed', edge.sum(), low.sum())
    data[edge, 0] = side[edge]*(np.interp(data[edge, 2], [.754, .81, .851, .887, .94], [.811, .801, .791, .779, .770])+.001)
    data[low, 0] = side[low]*.811
    near = (data[:, 1] > 1.86) & (data[:, 1] < 2.16) & (data[:, 2] > .66) & (data[:, 2] < .95) & (abs(data[:, 0]) > .75)
    near &= data[:, 3]*side > .2
    tilt = np.interp(data[near, 2], [.66, .80, .95], [.10, .18, .30])
    smooth = np.stack((side[near], np.full(near.sum(), .10), tilt), 1)
    data[near, 3:6] = smooth/np.linalg.norm(smooth, axis=1, keepdims=True)


def radio_unit(layers):
    """A cassette radio with an orange display, in the middle of the dashboard."""
    im = Image.new('RGBA', (1024, 1024), (20, 21, 24))
    pen = ImageDraw.Draw(im)
    bold = lambda size: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', size)  # noqa: E731
    pen.rectangle((16, 30, 1008, 994), outline=(64, 67, 74), width=10)
    pen.rectangle((262, 110, 800, 470), fill=(52, 20, 4))
    pen.text((531, 290), VOLUME, font=bold(150), fill=(255, 150, 40), anchor='mm')
    pen.rectangle((262, 560, 800, 720), fill=(6, 6, 7), outline=(70, 73, 80), width=8)
    for k in range(6):
        pen.rectangle((262+k*92, 800, 262+k*92+76, 920), fill=(58, 61, 68))
        pen.text((262+k*92+38, 860), str(k+1), font=bold(70), fill=(235, 190, 120), anchor='mm')
    for x in (135, 905):
        pen.ellipse((x-92, 250, x+92, 750), fill=(74, 77, 84), outline=(130, 134, 142), width=10)
        pen.line((x, 270, x, 400), fill=(255, 160, 60), width=14)
    layers['radio'] = np.asarray(im)[::-1].copy()
    out, wide, high, deep = [], .105, .036, .10
    middle, face = np.array([0, -.215, .715]), np.array([0, .94, .34])
    across, up = np.array([-1., 0, 0]), np.array([0, -.34, .94])
    for n, u, v, a, b, d, slot in ((face, across, up, wide, high, 0, list(layers).index('radio')), (up, across, face, wide, deep, high, -1), (-up, across, face, wide, deep, high, -1),
                                   (across, up, face, high, deep, wide, -1), (-across, up, face, high, deep, wide, -1)):
        for i, j in ((-1, -1), (1, -1), (1, 1), (1, 1), (-1, 1), (-1, -1)):
            p = middle+n*d+u*i*a+(v*j*b if slot >= 0 else v*(j-1)*b)
            out.append([*p, *n, .06, .06, .07, 24, 0, 0, 0, (i+1)/2, (j+1)/2, slot])
    return np.array(out, 'f4')


def coach(layers):
    out = []
    layers['fabric'] = fabric()
    for obj, mat, data in parts('octavia98.glb'):
        name = mat.name.split('.0')[0] if mat.name.startswith('glass') else mat.name
        low, high = data[:, :3].min(0), data[:, :3].max(0)
        kind, color = paint.get(name, dark) or (0, 0)
        if not kind or (high-low)[0] < .25 and abs(low[0]) < .3 and abs(high[0]) < .3 and high[2] < .3:
            continue                                 # hidden engine parts and the loose spare wheels
        if name == 'body':
            if high[2] < .9 and not (high[1] > 1.9 or low[1] < -1.5 or high[2] > .8):
                continue                             # painted floor and axles, out of sight
            if len(data) > 60000:
                press_in(data)
        if name == 'glass' and high[1] < -1.9:
            continue                                 # clear headlamp covers, so the lamps show
        if name == 'glass' and low[1] > 2.2 and abs(low[0]+high[0]) > 1:
            kind, color = red
        if name == 'steer':                          # the model keeps its steering wheel lying flat
            people.place(data, data[:, :3].mean(0), 1., np.array(WHEEL), (-1.17, 0, 0))
        if name == 'body':                           # no bare paint inside the cabin
            tri = data.reshape(-1, 3, 8)
            m = tri[:, :, :3].mean(1)
            inside = (abs(m[:, 0]) < .70) & (m[:, 1] > -1.02) & (m[:, 1] < 1.9) & (m[:, 2] < .97)
            out.append(rows(tri[inside].reshape(-1, 8), 24, (.10, .10, .11)))
            data = tri[~inside].reshape(-1, 8)
        slot = -1
        if color == (1, 1, 1):
            slot = 0
            data[:, 6], data[:, 7] = data[:, 0]*2.1, (data[:, 2]-data[:, 1])*2.1
        out.append(rows(data, kind, color, slot))
    for obj, mat, data in parts('octavia2000.glb'):  # the same generation's wheels and badges
        low, high = data[:, :3].min(0), data[:, :3].max(0)
        tyre = high[2] < .15 and min(abs(low[0]), abs(high[0])) > .5 and high[1]-low[1] < .9
        badge = abs(low[0]) < .06 and abs(high[0]) < .06 and high[1]-low[1] > 3
        if not (tyre or badge):
            continue
        data[:, :3] += 0, .035, .585
        if badge:
            rear = data[:, 1] > 0
            data[rear, :3] += 0, .012, -.097
        if mat.name == 'rims':                       # plain alloy; the picture is almost black
            out.append(rows(data, 9, (.80, .82, .85), -1, 1))
            continue
        image = models.texture(mat)
        if not image:
            out.append(rows(data, 1, models.RUBBER, -1, int(tyre)))
            continue
        if image.name not in layers:
            layers[image.name] = np.asarray(Image.open(models.io.BytesIO(image.packed_file.data)).convert('RGBA')
                                            .resize((1024, 1024), Image.Resampling.LANCZOS))[::-1].copy()
        out.append(rows(data, 1, (.6, .6, .6), list(layers).index(image.name), int(tyre)))
    out.append(radio_unit(layers))
    chest = list(parts('roofbox.glb'))
    every = np.concatenate([d for *_, d in chest])[:, :3]
    low, high = every.min(0), every.max(0)
    for obj, mat, data in chest:
        tri = data.reshape(-1, 3, 8)
        logo = (abs(tri[:, :, 1]).min(1) > 14.4) & (tri[:, :, 2].min(1) > 8.65) & (tri[:, :, 2].max(1) < 11.2) & (tri[:, :, 0].min(1) > -13.6) & (
            tri[:, :, 0].max(1) < -4.4) if 'Rough' in mat.name else np.zeros(len(tri), bool)
        data = tri[~logo].reshape(-1, 8)
        people.place(data, np.array([0, 0, low[2]]), 2.05/(high-low)[0], np.array([0, .33, 1.475]), (0, 0, -np.pi/2))
        out.append(rows(data, 14 if 'Grey' in mat.name else 1, (.085, .09, .10) if 'Grey' in mat.name else BLACK))
    return out


WHEEL = (.415, -.435, .885)
VOLUME = 'VOL  2'
RADIO = (.065, -.205, .715)


def export():
    layers, people_in = {}, None
    body = coach(layers)
    for name, radio in (('octavia', None), ('octavia-radio', RADIO)):
        mine = dict(layers)
        people_in = people.family(mine, WHEEL, radio, people_in)
        mine = {**mine, **{k: v for k, v in known.items() if k not in mine}} if radio else mine
        known = mine
        car = np.concatenate(body+people_in).astype('f4')
        skin = car[car[:, 9] == 8][:, :3]
        scale = 4.513/np.ptp(skin[:, 1])
        spin = (car[:, 12] > 0) & (car[:, 9] < 24)
        origin = (skin.min(0)+skin.max(0))/2
        origin[2] = car[spin, 2].min()
        car[:, :3] = (car[:, :3]-origin)*scale
        head = car[:, 9] > 25
        car[head, 10:13] = (car[head, 10:13]-origin)*scale
        for axle in (-1, 1):
            own = spin & (np.sign(car[:, 1]) == axle)
            low, high = car[own, :3].min(0), car[own, :3].max(0)
            car[own, 10:13] = 0, (low[1]+high[1])/2, (low[2]+high[2])/2
        car = models.plates(car, mine, ((-1, .41, .26, .056), (1, .735, .26, .056)))
        for old, new in ((8, 14), (9, 17)):
            car[car[:, 9] == old, 9] = new
        assert np.isfinite(car).all()
        np.save(name+'.npy', car.astype('f4'))
        np.save(name+'-maps.npy', np.stack(list(mine.values())))
        print(name, len(car)//3, 'triangles', len(mine), 'maps', 'origin', origin.round(3), 'scale', round(float(scale), 4),
              car[:, :3].min(0).round(2), car[:, :3].max(0).round(2), flush=True)


def sign(name, text, high=.62, wide=1.5, lift=2.1, stars=False, post=.045, spread=.7):
    """A blue road sign on two posts, as a roadside prop seen by whoever drives towards it."""
    im = Image.new('RGBA', (1024, 1024), '#F4F5F2')
    pen = ImageDraw.Draw(im)
    pen.rounded_rectangle((14, 20, 1010, 1004), 50, fill='#0B4DA2')
    face = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
    size = 400
    while ImageFont.truetype(face, size).getlength(text) > 900:
        size -= 4
    tall = wide/high                                 # the picture is stretched to the sign's shape
    word = Image.new('L', (1024, 1024))
    ImageDraw.Draw(word).text((512, 512), text, font=ImageFont.truetype(face, size), fill=255, anchor='mm')
    word = word.resize((1024, int(1024*tall))).crop((0, int(512*(tall-1)), 1024, int(512*(tall+1))))
    im.paste('#F4F5F2', (0, 190 if stars else 0), word)
    if stars:
        for k in range(12):
            a = 2*np.pi*k/12
            x, y = 512+150*np.sin(a)/1, 290-150*tall*np.cos(a)*.62
            pen.polygon([(x+(17 if j % 2 == 0 else 7)*np.sin(np.pi*j/5), y-tall*(17 if j % 2 == 0 else 7)*np.cos(np.pi*j/5)) for j in range(10)], fill='#FFD012')
    out = []
    for x in (-spread*wide, spread*wide):
        out += models.tube((x, .05, 0), (x, .05, lift+2*high), post, (.5, .53, .56))
    for a, b in ((-1, -1), (1, -1), (1, 1), (1, 1), (-1, 1), (-1, -1)):
        out.append([a*wide, 0, lift+high+b*high, 0, -1, 0, 1, 1, 1, 18, 0, 0, 0, (a+1)/2, (b+1)/2, 0])
    for a, b in ((-1, -1), (1, 1), (1, -1), (1, 1), (-1, -1), (-1, 1)):
        out.append([a*wide, .02, lift+high+b*high, 0, 1, 0, .55, .57, .6, 1, 0, 0, 0, 0, 0, -1])
    np.save(name+'.npy', np.array(out, 'f4'))
    np.save(name+'-maps.npy', np.asarray(im)[::-1][None])


def scenery(name, file, high, kind=24):
    """A tree or parasol, standing on the ground at its own origin."""
    layers, out = {'blank': np.full((1024, 1024, 4), 255, 'u1')}, []
    for obj, mat, data in parts(file):
        image = models.texture(mat)
        color, slot = (1, 1, 1), -1
        if image:
            layers[image.name] = np.asarray(Image.open(models.io.BytesIO(image.packed_file.data)).convert('RGBA').resize((1024, 1024)))[::-1].copy()
            slot = list(layers).index(image.name)
        else:
            shader = next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
            color = tuple(c**.4545 for c in shader.inputs['Base Color'].default_value[:3])
        if name == 'cypress' and slot >= 0:          # sunlit, not black
            leaf = layers[image.name].astype(float)
            layers[image.name] = np.dstack((255*(leaf[:, :, :3]/255)**.62*[.98, 1.06, .80], leaf[:, :, 3])).clip(0, 255).astype('u1')
        if name == 'parasol':
            color = (.80, .10, .09) if mat.name[-1] in '135' else (.96, .94, .88) if 'shade' in mat.name else (.62, .50, .36)
            slot = -1
        out.append(rows(data, kind, color, slot))
    out = np.concatenate(out)
    low, top = out[:, :3].min(0), out[:, :3].max(0)
    out[:, :3] = (out[:, :3]-[*(low+top)[:2]/2, low[2]])*high/(top-low)[2]
    np.save(name+'.npy', out)
    np.save(name+'-maps.npy', np.stack(list(layers.values())))
    print(name, len(out)//3, 'triangles', out[:, :3].min(0).round(2), out[:, :3].max(0).round(2))


def oma():
    layers = {}
    data = np.concatenate(people.grandma(layers)).astype('f4')
    np.save('oma-ice.npy', data)
    np.save('oma-ice-maps.npy', np.stack(list(layers.values())))
    print('oma', data[:, :3].min(0).round(2), data[:, :3].max(0).round(2))


jobs = {'octavia': export, 'oma-ice': oma, 'cypress': lambda: scenery('cypress', 'cypress.glb', 9.), 'parasol': lambda: scenery('parasol', 'parasol.glb', 2.6),
        'austria': lambda: sign('austria', 'ÖSTERREICH', 1.9, 4.4, 5.2, True, .14, 1.5), 'italia': lambda: sign('italia', 'ITALIA', 1.9, 4.4, 5.2, True, .14, 1.5),
        'parcheggio': lambda: sign('parcheggio', 'PARCHEGGIO', .5, 1.9, 2.5),
        'rest': lambda: sign('rest', 'RASTSTÄTTE', .42, 1.5, 1.9)}
if __name__ == '__main__':
    for job in sys.argv[1:] or jobs:
        jobs[job]()
