"""Turn the four uploaded cars into one compact vertex format for the film renderer.

Surface kinds understood by scene.frag:
1 matte / textured   2 body paint chosen per car   3 dark glass   4 red lens
5 polished metal     6 lamp   8 glossy paint in its own colour   9 textured alloy
"""
import io
import sys

import bpy
import numpy as np
from PIL import Image, ImageDraw, ImageFont

BLACK = (.045, .05, .06)
RUBBER = (.075, .08, .09)

files = {'ferrari': '1999_ferrari_360_modena.glb', 'veyron': 'bugatti_veyron.glb',
         'passat': '2000_volkswagen_passat_variant_b5_fl_lpmp.glb', 'bmw': '2005_bmw_m3_e46.glb'}
lengths = {'ferrari': 4.477, 'veyron': 4.462, 'passat': 4.682, 'bmw': 4.492}


# Each rule returns (kind, colour, use texture, spins with the wheel) or None to leave the part out.
def ferrari(obj, mat, key):
    if 'INTERIOR' in obj or '_INT_' in obj and not ('MIRROR' in obj or 'DOOR' in obj and 'ext' in obj):
        return None
    return {'tire': (1, RUBBER, True, True), 'material_10': (9, None, True, True),
            'rotor': (1, None, True, True), 'misc': (1, None, True, False),
            'material_13': (8, None, True, False), 'badges': (1, None, True, False),
            'lights': (6, None, True, False), 'Light_Emiss': (6, None, True, False),
            'Light_glass_Color': (6, None, True, False), 'glas_surr': (1, BLACK, False, False),
            'winsows': (3, BLACK, False, False), 'chassis': (1, BLACK, False, False)}.get(mat)


def veyron(obj, mat, key):
    part = int(obj.split('_')[1])
    if part in (2, 3, 9, 15, 16, 17, 18, 19, 20) and key != (610, 610, 610):
        return None
    if part in (21, 22, 23, 24):
        return 1, None, True, False
    if part == 4 or part == 5 and key[0] == 202:
        return 1, RUBBER, False, True
    if part == 5 and key[0] == 91:
        return 1, (.2, .21, .23), False, True
    if part == 13:
        return 9, (.66, .68, .71), False, True
    if part == 14:
        return 1, (.38, .39, .41), False, True
    if part == 10:
        return 8, (.33, .55, .83), False, False
    if part == 12:
        return 8, (.035, .055, .125), False, False
    if part == 5 or part == 11 or part == 7 and key[0] == 468:
        return 5, (.6, .62, .65), False, False
    if part == 15:
        return 6, (.9, .9, .92), False, False
    if part == 8:
        return 9, (.42, .45, .5), False, False
    return {191: (3, BLACK, False, False) if key[1] == 209 else (1, BLACK, False, False),
            376: (4, BLACK, False, False), 571: (4, BLACK, False, False), 533: None,
            610: None,
            738: (5, (.8, .8, .82), False, True)}.get(key[0], (1, BLACK, False, False))


def passat(obj, mat, key):
    if obj in ('Object_46', 'Object_51'):
        return None                       # steered front wheels, replaced below
    return {'Paint': (2, BLACK, False, False), 'Body': (1, None, True, False),
            'Glass': (3, BLACK, False, False), 'Wheel': (1, None, True, True),
            'Plate.001': (1, None, True, False), 'Black_plastic': (1, BLACK, False, False),
            'Red_lights': (4, BLACK, False, False), 'Light_wht': (6, (.86, .9, .94), False, False),
            'Light_orange': (6, (.95, .5, .08), False, False)}.get(mat)


def bmw(obj, mat, key):
    return {'cromo': (5, (.6, .62, .65), False, False), 'parrilla': (1, None, True, False),
            'bajo': (1, BLACK, False, False), 'llanta': (1, RUBBER, False, True),
            'M305': (2, BLACK, False, False), 'M305_plast': (1, None, True, False),
            'M305_luz': (6, None, True, False), 'M305_rin': (9, None, True, True),
            'M305_luz2': (4, BLACK, False, False), 'nglass': (3, BLACK, False, False),
            'vidrios': (3, BLACK, False, False), 'glass': (3, BLACK, False, False), 'd_glass': None,
            'disk': (1, None, True, False)}.get(mat)


def rosso(pixels):
    """Repaint the pale blue bodywork texture; leave badges, grilles and trim alone."""
    x = pixels[:, :, :3].astype('f4')
    blue = np.clip((1-x[:, :, 0]/np.maximum(x[:, :, 2], 1)-.07)/.12, 0, 1)*(x[:, :, 2] > 34)
    light = (x.mean(2)/125)[:, :, None]
    x = x*(1-blue[:, :, None])+np.array([204, 13, 11])*light*blue[:, :, None]
    pixels[:, :, :3] = x.clip(0, 255)
    return pixels


def sticker():
    """An original yellow window sign for the tailgate."""
    im = Image.new('RGBA', (1024, 1024))
    pen = ImageDraw.Draw(im)
    pen.polygon([(512, 8), (1016, 512), (512, 1016), (8, 512)], fill='#15161A')
    pen.polygon([(512, 40), (984, 512), (512, 984), (40, 512)], fill='#FFD012')
    for y, text, size in ((372, 'BABY', 190), (520, 'AN', 120), (662, 'BORD', 190)):
        font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', size)
        pen.text((512, y), text, font=font, fill='#15161A', anchor='mm')
    return np.asarray(im)


def plate():
    im = Image.new('RGBA', (1024, 1024), '#F4F5F2')
    ImageDraw.Draw(im).rectangle((0, 0, 104, 1024), fill='#1D3F9C')
    return np.asarray(im)


def texture(material):
    shader = next((n for n in material.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    nodes = [link.from_node for link in shader.inputs['Base Color'].links]
    while nodes:
        node = nodes.pop(0)
        if node.type == 'TEX_IMAGE':
            return node.image
        nodes.extend(link.from_node for i in node.inputs for link in i.links)


def export(name):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if bpy.ops.import_scene.gltf(filepath=files[name]) != {'FINISHED'}:
        raise ValueError('Cannot import '+name)
    layers, chunks = {}, []
    for obj in bpy.context.scene.objects:
        if obj.type != 'MESH' or not obj.data.polygons or not obj.active_material:
            continue
        mesh, mat = obj.data, obj.active_material
        coords = np.empty(len(mesh.vertices)*3, 'f4')
        mesh.vertices.foreach_get('co', coords)
        world = np.array(obj.matrix_world)
        v = coords.reshape(-1, 3) @ world[:3, :3].T+world[:3, 3]
        mesh.calc_loop_triangles()
        loops = np.empty(3*len(mesh.loop_triangles), 'i4')
        mesh.loop_triangles.foreach_get('loops', loops)
        index = np.empty(len(mesh.loops), 'i4')
        mesh.loops.foreach_get('vertex_index', index)
        normals = np.empty(3*len(index), 'f4')
        mesh.corner_normals.foreach_get('vector', normals)
        normals = normals.reshape(-1, 3) @ np.linalg.inv(world[:3, :3])
        normals /= np.maximum(1e-12, np.linalg.norm(normals, axis=1, keepdims=True))
        uv = np.zeros((len(index), 2), 'f4')
        if mesh.uv_layers:
            flat = np.empty(2*len(index), 'f4')
            mesh.uv_layers.active.data.foreach_get('uv', flat)
            uv = flat.reshape(-1, 2)
        keys = np.zeros((len(loops)//3, 3), int)
        if name == 'veyron' and mesh.color_attributes:
            layer = mesh.color_attributes[0]
            tint = np.empty(4*len(layer.data), 'f4')
            layer.data.foreach_get('color', tint)
            tint = tint.reshape(-1, 4)[:, :3]
            pick = loops if layer.domain == 'CORNER' else index[loops]
            keys = (tint[pick[::3]]*1000).round().astype(int)
        for key in np.unique(keys, axis=0):
            rule = globals()[name](obj.name, mat.name, tuple(int(k) for k in key))
            if not rule:
                continue
            kind, color, mapped, spins = rule
            ids = loops.reshape(-1, 3)[(keys == key).all(1)].ravel()
            slot = -1
            if mapped:
                image = texture(mat)
                if image.name not in layers:
                    pixels = np.asarray(Image.open(io.BytesIO(image.packed_file.data)).convert('RGBA')
                                        .resize((1024, 1024), Image.Resampling.LANCZOS)).copy()
                    if name == 'ferrari' and mat.name == 'material_13':
                        pixels = rosso(pixels)
                    if mat.name == 'Plate.001':
                        pixels = plate()[::-1].copy()
                    layers[image.name] = pixels[::-1]
                slot = list(layers).index(image.name)
            block = np.zeros((len(ids), 16), 'f4')
            block[:, :3], block[:, 3:6] = v[index[ids]], normals[ids]
            block[:, 6:9] = color or (.6, .6, .62)
            block[:, 9], block[:, 12] = kind, spins
            block[:, 13:15], block[:, 15] = uv[ids], slot
            if mat.name == 'Plate.001':
                x = block[:, 0]
                block[:, 13] = (x-x.min())/np.ptp(x) if v[:, 1].mean() < 0 else (x.max()-x)/np.ptp(x)
                block[:, 14] = .5
            chunks.append(block)
    car = np.concatenate(chunks)
    # Real length, centred, tyres standing on the road.
    body = car[np.isin(car[:, 9], [2, 8])][:, :3]
    scale = lengths[name]/np.ptp(body[:, 1])
    tyres = car[car[:, 12] > 0]
    origin = (body.min(0)+body.max(0))/2
    origin[2] = tyres[:, 2].min()
    car[:, :3] = (car[:, :3]-origin)*scale
    if name == 'passat':
        front = -1.345
        rear = car[car[:, 12] > 0].copy()
        middle = (rear[:, 1].min()+rear[:, 1].max())/2
        rear[:, 1] += front-middle
        car = np.concatenate((car, rear))
    spin = car[:, 12] > 0
    hubs = {}
    for axle in (-1, 1):
        own = spin & (np.sign(car[:, 1]) == axle)
        low, high = car[own, :3].min(0), car[own, :3].max(0)
        car[own, 11:13] = 0
        car[own, 10:13] = 0, (low[1]+high[1])/2, (low[2]+high[2])/2
        hubs[axle] = [round(float(q), 3) for q in (*car[own, 11:13][0], high[0], high[2]-low[2])]
    if name == 'passat':
        glass = car[(car[:, 9] == 3) & (car[:, 1] > 1.75) & (abs(car[:, 0]) < .62)
                    & (car[:, 4] > .3) & (car[:, 5] > 0)]
        # Lay the sign flat on the lower left of the rear window, just proud of the glass.
        n = np.median(glass[:, 3:6], axis=0)
        n /= np.linalg.norm(n)
        across = np.array([1., 0, 0])
        up = np.cross(n, across)
        up *= np.sign(up[2])
        height = 1.13
        depth = np.interp(height, *zip(*sorted((float(z), float(y)) for y, z in glass[:, 1:3])))
        middle = np.array([.36, depth, height])+n*.085
        quad = []
        for a, b in ((-1, -1), (1, -1), (1, 1), (1, 1), (-1, 1), (-1, -1)):
            quad.append([*(middle+across*a*.17+up*b*.17), *n, 1, 1, 1, 6, 0, 0, 0,
                         (1-a)/2, (1+b)/2, len(layers)])
        layers['sticker'] = sticker()[::-1]
        car = np.concatenate((car, np.array(quad, 'f4')))
        print('sticker', middle.round(3), n.round(3))
    assert np.isfinite(car).all() and np.ptp(car[:, 1]) < 5.2, np.ptp(car, axis=0)
    np.save(name+'.npy', car.astype('f4'))
    np.save(name+'-maps.npy', np.stack(list(layers.values())))
    print(name, len(car)//3, 'triangles', len(layers), 'maps', 'size', np.ptp(car[:, :3], axis=0).round(3),
          'hubs', hubs, flush=True)


if __name__ == '__main__':
    for name in sys.argv[1:] or files:
        export(name)
