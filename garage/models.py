"""The garage: turn downloaded car models into one compact vertex format for the film renderer.

Surface kinds understood by scene.frag:
1 matte / textured   2 body paint chosen per car   3 dark glass   4 red lens
5 polished metal     6 lamp   8 glossy paint in its own colour   9 textured alloy
Richer versions used from the 1998 film on:
14 clear-coat paint   15 smoked glass   16 covered lamp   17 alloy   18 printed sign
19 clear-coat paint shaded by a texture, in a colour chosen per car
"""
import io
import sys

import bpy
import numpy as np
from PIL import Image, ImageDraw, ImageFont

BLACK = (.045, .05, .06)
RUBBER = (.075, .08, .09)

files = {'ferrari': '1999_ferrari_360_modena.glb', 'veyron': 'bugatti_veyron.glb',
         'passat': '2000_volkswagen_passat_variant_b5_fl_lpmp.glb', 'bmw': '2005_bmw_m3_e46.glb',
         'audi': 'audi.glb', 'porsche': 'porsche.glb', 'golf': 'golf.glb'}
lengths = {'ferrari': 4.477, 'veyron': 4.462, 'passat': 4.682, 'bmw': 4.492,
           'audi': 4.483, 'porsche': 4.430, 'golf': 4.149}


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


def audi(obj, mat, key):
    part = obj.replace('aud_s4_00_', '')
    if any(word in part for word in ('interior', 'seat', 'steering', 'fuel_', 'speed_', 'tach_')):
        return None
    wheel = 'wheel' in part
    if wheel:
        return {'tire': (1, RUBBER, True, True), 'inner_rim': (9, None, True, True),
                'outer_rim': (9, (.5, .52, .55), False, True), 'wheel_black': (1, BLACK, False, True),
                'chrome_rim': (9, (.75, .77, .8), False, True)}.get(mat, (9, (.7, .72, .75), False, True))
    return {'body': (8, (.99, .77, .045), False, False), 'chrome': (5, (.6, .62, .65), False, False),
            'window': (3, BLACK, False, False), 'black_glass': (3, BLACK, False, False),
            'black': (1, BLACK, False, False), 'rubber_trim': (1, BLACK, False, False),
            'textured_reflector': (5, (.55, .57, .6), False, False),
            'mirrorLeft': (5, (.4, .42, .45), False, False), 'mirrorRight': (5, (.4, .42, .45), False, False),
            **{m: (6, None, True, False) for m in ('reflector', 'head_light', 'detail_glass_red',
                                                   'reverse_light_lod0', 'tail_light_lod0', 'detail_glass_amber')},
            **{m: (1, None, True, False) for m in ('plastic2', 'misc', 'matte_colors', 'frame', 'emblem',
                                                   'bumper_frame', 'undercarriage')}}.get(mat)


def porsche(obj, mat, key):
    return {'CarPaint': (8, (.72, .02, .025), False, False), 'chassis': (1, None, True, False),
            'material': (6, None, True, False), 'windows': (3, BLACK, False, False), 'Interior': (9, None, True, True)}.get(mat)


def golf(obj, mat, key):
    return {'Extra20091Mtl': (6, None, True, False), 'Extra20111Mtl': (6, None, True, False),
            'Extra20041Mtl': (1, None, True, True), 'Extra20071Mtl': (8, None, True, False),
            'Extra20081Mtl': (1, None, True, False), 'Extra20161Mtl': (1, BLACK, False, False),
            'Extra20171Mtl': (1, None, True, False), 'Extra20131Mtl': (1, BLACK, False, False),
            'Extra20051Mtl': (9, None, True, True), 'Extra21Mtl': (3, BLACK, False, False),
            'Extra20141Mtl': (6, None, True, False)}.get(mat)


def repaint(name, mat, pixels):
    """Colour changes made in a texture: white Golf, number plates without a number."""
    x = pixels[:, :, :3].astype('f4')
    if (name, mat) == ('golf', 'Extra20071Mtl'):
        grey = x.mean(2, keepdims=True)
        plain = (np.ptp(x, axis=2, keepdims=True) < 26)*np.clip((grey-48)/60, 0, 1)
        clean = 236+(grey*1.42-236)*.3    # keep the panel shading, lose the grime
        x = x*(1-plain)+clean*np.array([1, 1, .985])*plain
    if (name, mat) in (('golf', 'Extra20091Mtl'), ('golf', 'Extra20111Mtl')):
        green = (x[:, :, 1] >= x[:, :, 0]) & (np.ptp(x, axis=2) < 70)
        x[green] = x[green].mean(1, keepdims=True)*np.array([.98, 1, 1.03])
    if (name, mat) == ('golf', 'Extra20051Mtl'):
        x *= np.where(x.mean(2, keepdims=True) > 90, 1.3, 1)    # brighter wheel covers
    if (name, mat) == ('golf', 'Extra20171Mtl'):
        x[60:965, 92:985] = 240
        x[60:965, 40:92] = 29, 63, 156
    if (name, mat) == ('porsche', 'chassis'):
        unit = x[90:440, 690:1024]                   # chrome inside the headlights, not porcelain
        grey = np.ptp(unit, axis=2) < 24
        unit[grey] = 255*(unit[grey]/255)**2.3*np.array([.8, .83, .88])
        lens = x[50:98, 24:232]                      # amber indicator above the red tail light
        pale = np.ptp(lens, axis=2) < 24
        lens[pale] = lens[pale].mean(1, keepdims=True)/255*np.array([255, 150, 62])
        for a, b, c, d in ((211, 252, 473, 590), (464, 516, 474, 592)):
            area = x[a:b, c:d]
            across = np.arange(d-c)
            stripe = across > d-c-17 if b > 400 else across < 17
            area[:] = 240
            area[:, stripe] = 29, 63, 156
    if (name, mat) == ('porsche', 'material'):
        x *= 1.7
        pixels[:, :, 3] = np.where(x.max(2) > 40, 255, 0)
    pixels[:, :, :3] = x.clip(0, 255)
    return pixels


def keep(name, car, layers):
    """Leave out parts that only show inside the car or carry a wrong badge."""
    tri = car.reshape(-1, 3, 16)
    middle, kind = tri[:, :, :3].mean(1), tri[:, 0, 9]
    good = np.ones(len(tri), bool)
    if name == 'porsche':
        inside = tri[:, 0, 12] > 0
        reach = np.min([np.hypot(middle[:, 1]-y, middle[:, 2]-.317) for y in (-1.188, 1.173)], axis=0)
        good = ~inside | (reach < .335) & (abs(middle[:, 0]) > .58)
        tyre = inside & (reach > .238)
        tri[tyre, :, 9], tri[tyre, :, 15], tri[tyre, :, 6:9] = 1, -1, RUBBER
        lamp = (tri[:, 0, 15] == layers.index('porsche chassis')) & (abs(middle[:, 1]) > 1.35) & (abs(middle[:, 0]) > .38)
        uv = tri[:, :, 13:15].mean(1)
        lamp &= (uv[:, 0] > .66) & (1-uv[:, 1] > .09) & (1-uv[:, 1] < .42)
        tri[lamp, :, 9] = 6
    if name == 'golf':
        good = ~((kind == 3) & (middle[:, 2] < .9) & (abs(middle[:, 1]) > 1.5))
        uv = tri[:, :, 13:15].mean(1)
        for x0, x1, y0, y1, count in ((0, .15, .27, .325, 5), (.744, .765, .213, .2225, 5),
                                      (0, .16, .36, .47, 6), (0, .1, .91, .99, 6)):
            good &= ~((uv[:, 0] > x0) & (uv[:, 0] < x1) & (1-uv[:, 1] > y0) & (1-uv[:, 1] < y1)
                      & (tri[:, 0, 15] == layers.index('golf Extra200%d1Mtl' % (7 if count == 5 else 8))))
    return tri[good].reshape(-1, 16)


def lettering(size, back, ink, border=None):
    im = Image.new('RGBA', (1024, 1024), back)
    pen, wide = ImageDraw.Draw(im), Image.new('RGBA', (size[0], size[1]), back)
    pen = ImageDraw.Draw(wide)
    if border:
        pen.rectangle((0, 0, size[0]-1, size[1]-1), outline=border, width=size[1]//16)
    font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', int(size[1]*.62))
    while pen.textlength('FAHRSCHULE', font=font) > size[0]*.9:
        font = font.font_variant(size=font.size-2)
    pen.text((size[0]/2, size[1]/2), 'FAHRSCHULE', font=font, fill=ink, anchor='mm')
    return np.asarray(wide.resize((1024, 1024), Image.Resampling.LANCZOS))[::-1]


def school(car, layers):
    """Driving school signs: a lit roof sign, magnets that follow the doors, and a rear window strip."""
    from scipy.interpolate import griddata
    red, white = '#D3121C', '#FAFAF6'
    layers['roof sign'] = lettering((1500, 420), white, red, red)
    layers['magnet'] = lettering((1600, 300), red, white)
    roof_slot, magnet_slot = len(layers)-2, len(layers)-1
    out = []

    def patch(points, normal, slot, kind, color=(1, 1, 1)):
        """points[row][column] from bottom left to top right as the viewer reads it."""
        rows, cols = len(points)-1, len(points[0])-1
        for i in range(rows):
            for j in range(cols):
                for a, b in ((0, 0), (0, 1), (1, 1), (1, 1), (1, 0), (0, 0)):
                    out.append([*points[i+a][j+b], *normal, *color, kind, 0, 0, 0,
                                (j+b)/cols, (i+a)/rows, slot])

    solid = car[(car[:, 9] == 8) & (car[:, 5] > .75)]
    here = solid[(abs(solid[:, 0]) < .4) & (abs(solid[:, 1]-.1) < .3)]
    top = float(here[:, 2].max())
    # Tapered sign on two feet, across the roof.
    y0, low, high = .08, top+.035, top+.215
    def ring(z, half, deep):
        return [np.array([sx*half, y0+sy*deep, z]) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    a, b = ring(low, .37, .085), ring(high, .345, .05)
    patch([[a[0], a[1]], [b[0], b[1]]], (0, -.98, .19), roof_slot, 18)
    patch([[a[2], a[3]], [b[2], b[3]]], (0, .98, .19), roof_slot, 18)
    patch([[a[1], a[2]], [b[1], b[2]]], (.99, 0, .14), -1, 8, (.95, .95, .93))
    patch([[a[3], a[0]], [b[3], b[0]]], (-.99, 0, .14), -1, 8, (.95, .95, .93))
    patch([[b[0], b[1]], [b[3], b[2]]], (0, 0, 1), -1, 8, (.95, .95, .93))
    for x in (-.24, .24):
        f, g = ([np.array([x+sx*.045, y0+sy*.07, z]) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                for z in (top-.03, low+.002))
        for i, n in enumerate(((0, -1, 0), (1, 0, 0), (0, 1, 0), (-1, 0, 0))):
            patch([[f[i], f[(i+1) % 4]], [g[i], g[(i+1) % 4]]], n, -1, 1, BLACK)
    # Door magnets, laid on the real door surface.
    for side in (-1, 1):
        skin = car[(car[:, 9] == 8) & (car[:, 3]*side > .3) & (car[:, 0]*side > .6)]
        ys, zs = np.linspace(-.52, .38, 13), np.linspace(.55, .72, 5)
        grid = [[(y*side, z) for y in ys] for z in zs]
        if side < 0:
            grid = [[(y, z) for y in ys[::-1]] for z in zs]
        flat = np.array(grid).reshape(-1, 2)
        # Magnets are stiff: a gentle curve just outside the outermost sheet metal.
        near = skin[(skin[:, 1] > -.6) & (skin[:, 1] < .46) & (skin[:, 2] > .5) & (skin[:, 2] < .76)]
        basis = lambda q: np.column_stack((np.ones(len(q)), q[:, 0], q[:, 1], q[:, 0]**2, q[:, 1]**2))
        fit = np.linalg.lstsq(basis(near[:, 1:3]), abs(near[:, 0]), rcond=None)[0]
        over = abs(near[:, 0])-basis(near[:, 1:3]) @ fit
        x = basis(flat) @ fit+np.quantile(over, .97)+.006
        pts = np.column_stack((x*side, flat)).reshape(len(zs), len(ys), 3)
        patch(pts, (side, 0, .05), magnet_slot, 18)
    # The front windows are wound down in this model: close them in the plane of the rear ones.
    for side in (-1, 1):
        pane = car[(car[:, 9] == 3) & (car[:, 0]*side > .4) & (car[:, 3]*side > .5) & (car[:, 1] < 1.2)]
        lay = np.linalg.lstsq(np.column_stack((np.ones(len(pane)), pane[:, 1:3])), pane[:, 0], rcond=None)[0]
        at = lambda y, z: np.array([lay @ (1, y, z)-side*.04, y, z])
        front = [at(-.8, .86), at(-.12, 1.31)]
        back = [at(.5, .86), at(.5, 1.31)]
        patch([[front[i], back[i]] for i in (0, 1)], np.median(pane[:, 3:6], axis=0), -1, 3, BLACK)
    glass = car[(car[:, 9] == 3) & (car[:, 1] > 1.2) & (car[:, 4] > .3)]
    xs, zs = np.linspace(.43, -.43, 9), np.linspace(1.0, 1.13, 4)
    flat = np.array([[(x, z) for x in xs] for z in zs]).reshape(-1, 2)
    depth = griddata(glass[:, [0, 2]], glass[:, 1], flat, 'linear')
    depth = np.where(np.isnan(depth), np.nanmedian(depth), depth)+.014
    pts = np.column_stack((flat[:, 0], depth, flat[:, 1])).reshape(len(zs), len(xs), 3)
    patch(pts, np.median(glass[:, 3:6], axis=0), magnet_slot, 18)
    print('school signs: roof', round(top, 3))
    return np.concatenate((car, np.array(out, 'f4')))


def plates(car, layers, spots):
    """Blank German plates: spots are (front -1 or rear 1, middle height, half width, half height)."""
    layers['number plate'] = plate()[::-1]
    out = []
    for end, height, wide, high in spots:
        skin = car[(car[:, 9] == 8) & (abs(car[:, 0]) < .27) & (abs(car[:, 2]-height) < .07)
                   & (car[:, 1]*end > 1.8) & (car[:, 4]*end > .5)]
        depth = skin[:, 1]*end
        y = end*(np.median(depth)+.02)
        for a, b in ((0, 0), (1, 0), (1, 1), (1, 1), (0, 1), (0, 0)):
            out.append([(a*2-1)*wide*-end, y, height+(b*2-1)*high, 0, end, 0, 1, 1, 1, 18, 0, 0, 0, a, b, len(layers)-1])
        print('plate', end, len(skin), round(float(y), 3))
    return np.concatenate((car, np.array(out, 'f4')))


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


def export(garage_name):
    # 'traffic' is the same Golf without its signs, in whatever colour the film asks for.
    name = 'golf' if garage_name == 'traffic' else garage_name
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
                label = f'{name} {mat.name}' if name in ('golf', 'porsche') else image.name
                if label not in layers:
                    pixels = np.asarray(Image.open(io.BytesIO(image.packed_file.data)).convert('RGBA')
                                        .resize((1024, 1024), Image.Resampling.LANCZOS)).copy()
                    if name == 'ferrari' and mat.name == 'material_13':
                        pixels = rosso(pixels)
                    if mat.name == 'Plate.001':
                        pixels = plate()[::-1].copy()
                    layers[label] = repaint(name, mat.name, pixels)[::-1]
                slot = list(layers).index(label)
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
    car = keep(name, car, list(layers))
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
    if name == 'audi':
        car = plates(car, layers, ((-1, .375, .26, .056), (1, .69, .17, .07)))
    if name == 'golf':
        car[:, 0] *= .905                # this model is drawn too wide
        if garage_name == 'golf':
            car = school(car, layers)
    if name in ('audi', 'porsche', 'golf'):
        for old, new in ((8, 14), (3, 15), (6, 16), (9, 17)):
            car[car[:, 9] == old, 9] = new
    if garage_name == 'traffic':
        car[car[:, 9] == 14, 9] = 19
    assert np.isfinite(car).all() and np.ptp(car[:, 1]) < 5.2, np.ptp(car, axis=0)
    np.save(garage_name+'.npy', car.astype('f4'))
    np.save(garage_name+'-maps.npy', np.stack(list(layers.values())))
    print(garage_name, len(car)//3, 'triangles', len(layers), 'maps', 'size', np.ptp(car[:, :3], axis=0).round(3),
          'hubs', hubs, flush=True)


if __name__ == '__main__':
    for name in sys.argv[1:] or files:
        export(name)
